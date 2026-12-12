# SubQ review: teammcp (bd37bfa)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aef166756-c276-4a65-b451-745980e34864`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:48:58.164Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:48:58.165Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-mcprev origin/main`; remove it at the end. Target: spacerace/teammcp/ + tests/test_teammcp.py (commit bd37bfa). It is a READ-ONLY MCP server (official `mcp` Python SDK) over our ground-segment SQLite store for Claude Code / strategy agents; it must never write, never expose secrets, and never hurt the live ingestor/control loop that share the DB.

Try to break it: (1) read-only escape via `query`: multiple statements, comments hiding statements, `WITH ... INSERT`, `PRAGMA`, `ATTACH`, `VACUUM INTO`, `load_extension`, recursive CTE bombs, huge LIMIT/OFFSET, functions like randomblob(1e9); does mode=ro actually hold (URI parsing, a path containing '?')? (2) lock impact: can a long read block the ingestor's WAL writes or checkpoints (busy_timeout, statement timeouts / progress handler)? (3) output size: can a tool return megabytes that blow up the client? (4) MCP SDK usage correctness for the installed `mcp` version (inspect the package), stdio entry point `python -m teammcp`, error handling returned as tool errors not crashes; (5) no token or sr- strings exposed; (6) tests meaningful. Run `cd /tmp/wt-mcprev/spacerace && uv sync -q && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T10:54:47.496Z

VERDICT: DEFECTS

Target: `spacerace/teammcp/` + `tests/test_teammcp.py` @ bd37bfa. `uv run pytest -q` → 380 passed (26 in test_teammcp). Read-only itself held under every probe (multi-statement, comments, `WITH…INSERT/DELETE`, `PRAGMA`, pragma table-functions, `ATTACH`, `VACUUM INTO`, `load_extension` incl. quoted form, `REPLACE`, `?`/`#`/`%` in the DB path, path `we?mode=rw.db`): mode=ro + authorizer + validation all held, no write succeeded. `python -m teammcp` serves over stdio on the installed mcp 2.3.0; invalid SQL comes back as `is_error=True` and the server survives. No token/sr- exposure found.

Ranked defects:

1. HIGH - `spacerace/teammcp/db.py:132` (read_query): no statement timeout or progress handler. Input `query("WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT COUNT(*) FROM c")` (also `... SELECT x FROM c ORDER BY x DESC`) never returns; killed at 5s (exit 124). Expected: abort after a deadline. Actual: runs forever in a worker thread, and even a client cancel/timeout cannot interrupt the SQLite call. While active it pins a WAL read snapshot: with an open read statement, `PRAGMA wal_checkpoint(TRUNCATE)` returned busy `(1, 12384, 254)` and the WAL stayed 51 MB while the writer kept appending; a passive checkpoint is likewise blocked, so the WAL (and disk) grows without bound next to the ingestor. Minimal fix: in read_query set `conn.set_progress_handler(deadline_check, 10_000)` (monotonic deadline, return 1 to abort), clear it in `finally`, map "interrupted" to a tool error.

2. HIGH - `spacerace/teammcp/db.py:133` + `spacerace/teammcp/server.py:174` (MAX_QUERY_ROWS): row limit does not bound bytes. Input `query("SELECT zeroblob(10000000) AS z FROM t")` over 100 rows returned 1 GB (measured 1.03 GB peak RSS); with the 5000-row limit and a populated table that is tens of GB, and a single cell may be 1 GB (`randomblob(1e9)`), serialized ~6x as `\u0000` escapes (1 MB blob → 6 MB JSON text, verified over MCP). Expected: bounded result size. Actual: OOM of server or client. Minimal fix: `conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)` on the query connection plus a total-byte budget while collecting rows (stop/truncate once exceeded).

3. LOW - `spacerace/teammcp/server.py:52` (`_current_epoch`): uses `MAX(stream_epoch) FROM stream_packets` instead of `stream_cursor`. Input: cursor epoch 4, packets only epoch 3 → `receipts()`/`packets()`/`flights()` return epoch-3 rows. Expected: the cursor's current epoch. Actual: the newest epoch that happens to have packets. Minimal fix: read `stream_cursor.stream_epoch` when the table exists, fall back to MAX(stream_packets).

Nitpicks:
- `spacerace/pyproject.toml:9`: `mcp>=2.3.0` has no upper bound; `from mcp.server.mcpserver import MCPServer` is a 2.x-specific path (uv.lock pins 2.3.0, so only a future-resolve risk).
- `tests/test_teammcp.py`: no tests for limit clamping (`query(limit=10**9)`, negative), URI-special-char paths, pragma table-functions, `WITH … INSERT` or `VACUUM INTO`, defense-in-depth authorizer (validation bypassed), or a stdio smoke test. `test_tools_never_return_the_api_token` is weak: nothing in teammcp reads `SPACERACE_API_TOKEN`, so it only guards against a future read.
- `db.py:_scrub`: double-quoted identifiers are treated as strings, so `SELECT "load_extension"('x')` passes validation (SQLite then denies it); `_authorizer` also allows every SQLITE_FUNCTION. Deny `load_extension` by name in the authorizer as a third layer.
- `server.py:57` `status()` returns all missions/all packet-kind counts from the supervisor snapshot with no row cap (unbounded output if the mission table grows).
- `db.py:clamp_limit`: `int(float("inf"))` raises OverflowError, which is not caught (unreachable through MCP's int schema, but a direct-call crash).
