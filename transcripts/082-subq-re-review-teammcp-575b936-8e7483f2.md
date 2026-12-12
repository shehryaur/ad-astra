# SubQ re-review: teammcp (575b936)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A8e7483f2-75e9-4549-8102-b4067a7dc415`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:30:40.384Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:30:40.385Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-mcp-rr origin/main` (must include 575b936); remove at the end.

Adversarial re-review of spacerace/teammcp/ (read-only MCP server over the team SQLite store, which is shared with a live ingestor writing in WAL mode). Commit 575b936 claims: per-query monotonic deadline via progress handler (default 3 s), SQLITE_LIMIT_LENGTH 1 MB, 2 MB response budget with truncated flag, blobs as '<blob N bytes>', clamp_limit handles inf/NaN/huge, load_extension denied by authorizer and keyword check (incl. double-quoted), _current_epoch = max(stream_cursor, packets), status row-capped.

Try to break it: queries that evade the deadline (single huge step like sorting, LIKE on huge string, `WITH RECURSIVE` in a subquery, nested window functions, `printf('%.*c', ...)`, zeroblob in ORDER BY); bypass read-only (ATTACH, PRAGMA writable_schema, VACUUM INTO, temp tables/triggers, `pragma_*` table-valued functions, comments/unicode tricks in keyword check); the response budget with many small rows vs few huge cells; memory blowup before the budget check (does fetchmany materialize?); WAL checkpoint(TRUNCATE) succeeds while/after queries; concurrent writer not blocked; connection leak on errors. Write throwaway tests to prove defects. Run `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`.

FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 350 words. Finish within 30 minutes. No real network.

### Assistant · 2026-12-12T11:40:17.162Z

VERDICT DEFECTS

1. spacerace/teammcp/db.py:105-130 (query_deadline), HIGH
Scenario: the deadline only counts VM opcodes, so one expensive opcode evades it. `SELECT x LIKE '%aaaa…(10k)' FROM t` over a 999 000-byte column ran 11.9 s with TEAMMCP_QUERY_TIMEOUT_S=3 (cost grows linearly with pattern length; a ~1 MB pattern ⇒ minutes). It also pins the WAL read snapshot: `PRAGMA wal_checkpoint(TRUNCATE)` from the writer returned busy=1 for 5.4 s during the query. Recursive CTEs and windows were correctly interrupted; LIKE was not.
Minimal fix: in `_cap_value_size`, also `conn.setlimit(sqlite3.SQLITE_LIMIT_LIKE_PATTERN_LENGTH, 1000)` (and a modest SQL_LENGTH), and check the wall clock per row in `_collect` so multi-row expensive steps stop between rows. `conn.interrupt()` won't help: it can't break a function call already executing.

2. db.py:250 (`if rows and used + size > budget`), HIGH
Scenario: the first row is always admitted. One row of 20 (and 100) `printf('%.*c',900000,65)` columns returned 18 MB / 90 MB JSON with truncated=False against a 2 MB budget; at SQLITE_MAX_COLUMN=2000 that is ~2 GB in a single fetch.
Minimal fix: drop `rows and` so an oversized first row yields `[], truncated=True`.

3. db.py:226-236 (`_value_bytes`), MEDIUM
Scenario: the budget counts raw value bytes, not what is serialized. 2095 rows of a 1000-NUL string counted as 2 MB but produced 12.6 MB of JSON (`\u0000` is 6 bytes); non-ASCII is up to 3× under ensure_ascii.
Minimal fix: count `len(json.dumps(value))` (same encoding as the MCP serializer).

4. server.py:238 (strategy_log), MEDIUM
Scenario: `recent_decisions(conn, limit)` materializes up to 1000 rows × 1 MB `decision_json` and parses them before `budget_rows` runs, so the budget never bounds memory.
Minimal fix: stream with `fetchmany` and apply the budget per row, or cap bytes in SQL.

5. server.py:121-128 (status), LOW
Scenario: the row cap is applied after `snapshot()` materialized everything, and no byte budget exists; `supervisor/status.py:150` runs `SELECT … FROM control_missions ORDER BY created_tick` with no LIMIT.
Minimal fix: push LIMIT into the status queries and budget the serialized snapshot.

Held: read-only enforcement (ATTACH/PRAGMA/VACUUM/`pragma_*` table functions/quoting tricks all blocked), clamp_limit, `_current_epoch`, checkpoint after aborted queries, no connection/fd leak on errors, 1 MB value cap. Suite: 525 passed, 1 pre-existing unrelated failure (`test_kickoff.py`); `tests/test_teammcp.py` 43 passed.
