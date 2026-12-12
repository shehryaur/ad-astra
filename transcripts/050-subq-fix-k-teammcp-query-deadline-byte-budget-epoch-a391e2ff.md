# SubQ fix K: teammcp query deadline + byte budget + epoch

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aa391e2ff-509e-4daf-bc9e-3cb3ac52aa83`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:55:06.168Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:55:06.169Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixk origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/teammcp/ and spacerace/tests/test_teammcp.py (and the mcp version pin in spacerace/pyproject.toml/uv.lock).

Reviewer-verified defects in the read-only MCP server over our SQLite store (shared with the live ingestor):
1. HIGH db.py read_query: no deadline. A recursive CTE runs forever and pins a WAL read snapshot, so checkpoints fail and the WAL grows without bound next to the ingestor. Fix: per query `conn.set_progress_handler(check, 10_000)` returning 1 once a monotonic deadline (default 3 s, env TEAMMCP_QUERY_TIMEOUT_S) passes; clear in finally; map the interrupted error to a clear tool error. Apply the same deadline to every tool's queries, not only `query`.
2. HIGH row limit doesn't bound bytes (zeroblob/randomblob, huge strings -> GB results). Fix: `conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)` on query connections, plus a total response budget (default 2 MB, env TEAMMCP_MAX_BYTES) while collecting rows: stop and return a truncated=true flag. Render blobs as a short '<blob N bytes>' placeholder, never raw.
3. LOW server.py _current_epoch: use stream_cursor.stream_epoch when the table exists (max with MAX(stream_packets.stream_epoch)), matching control/worldview.py.
Nits: deny load_extension by name in the authorizer as a third layer; treat double-quoted identifiers in _scrub so `"load_extension"(...)` is rejected by validation; cap status() output (missions/packet kinds) to a sane row count; clamp_limit handles inf/NaN; pin `mcp>=2.3,<3`.
Tests: recursive CTE aborts within the deadline; a WAL checkpoint (TRUNCATE) succeeds after an aborted query; zeroblob/randomblob results are bounded and truncated=true; limit clamping (huge, negative, inf); cursor epoch ahead of packets; `"load_extension"('x')` rejected. `cd /tmp/wt-fixk/spacerace && uv sync -q && timeout 240 uv run pytest -q` green. Commit "fix(teammcp): query deadline, byte budget, cursor epoch, extra load_extension guard" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.
