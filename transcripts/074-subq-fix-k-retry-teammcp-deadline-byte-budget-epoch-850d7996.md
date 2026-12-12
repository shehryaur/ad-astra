# SubQ fix K (retry): teammcp deadline + byte budget + epoch

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A850d7996-e0db-457d-baa6-37e4321dd723`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:23:56.769Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 7

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:23:56.770Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-fixk2 origin/main`; commit there, `git pull --rebase origin main`, `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/teammcp/ and spacerace/tests/test_teammcp.py (and the mcp version pin in spacerace/pyproject.toml/uv.lock).

Reviewer-verified defects in the read-only MCP server over our SQLite store (shared with the live ingestor):
1. HIGH db.py read_query: no deadline. A recursive CTE runs forever and pins a WAL read snapshot, so checkpoints fail and the WAL grows next to the ingestor. Fix: per query `conn.set_progress_handler(check, 10_000)` returning 1 once a monotonic deadline (default 3 s, env TEAMMCP_QUERY_TIMEOUT_S) passes; clear in finally; map the interrupt to a clear tool error. Apply to every tool's queries, not only `query`.
2. HIGH row limit doesn't bound bytes (zeroblob/randomblob, huge strings). Fix: `conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)` on query connections (guard if Python lacks setlimit), plus a total response budget (default 2 MB, env TEAMMCP_MAX_BYTES) while collecting rows: stop and return truncated=true. Render blobs as '<blob N bytes>', never raw.
3. LOW server.py _current_epoch: use stream_cursor.stream_epoch when that table exists (max with MAX(stream_packets.stream_epoch)), matching control/worldview.py.
Nits: deny load_extension by name in the authorizer; treat double-quoted identifiers in _scrub so `"load_extension"(...)` is rejected; cap status() output row counts; clamp_limit handles inf/NaN; pin `mcp>=2.3,<3` if compatible with uv.lock.
Tests: recursive CTE aborts within the deadline; WAL checkpoint(TRUNCATE) succeeds after an aborted query; zeroblob/randomblob bounded with truncated=true; limit clamping (huge, negative, inf); cursor epoch ahead of packets; `"load_extension"('x')` rejected. `cd /private/tmp/wt-fixk2/spacerace && uv sync -q && timeout 300 uv run pytest -q` green.
Commit "fix(teammcp): query deadline, byte budget, cursor epoch, extra load_extension guard" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. No real network/Anthropic/Azure.

Your FINAL message MUST be plain text (not a tool call): commit hash, test count. Finish within 30 minutes; if blocked, report what you have.

### Assistant · 2026-12-12T11:23:59.516Z

I'll start by reading the skill instructions, then set up the worktree.

### Assistant · 2026-12-12T11:24:01.272Z

The REA skill isn't relevant to this ordinary coding task. Setting up the clean worktree now.

### Assistant · 2026-12-12T11:26:16.677Z

Now I'll write the new `db.py`.

### Assistant · 2026-12-12T11:26:45.493Z

Now updating the tests and adding new coverage.

### Assistant · 2026-12-12T11:28:45.141Z

The MCP framework only forwards `ToolError` messages to the client. I'll map the deadline error at the tool boundary while keeping the `QueryTimeout` type catchable.

### Assistant · 2026-12-12T11:30:28.072Z

Pushed and worktree removed.

commit: 575b936 (rebased onto origin/main, pushed to main)
tests: 43 passed in tests/test_teammcp.py; full suite 512 passed

What changed in `spacerace/teammcp/`:
- db.py: per-query monotonic deadline via a 10k-step progress handler (TEAMMCP_QUERY_TIMEOUT_S, default 3s), cleared in finally and mapped to a clear QueryTimeout tool error; SQLITE_LIMIT_LENGTH=1MB on connections (guarded); lazy row collection with a 2MB response budget (TEAMMCP_MAX_BYTES) returning truncated; blobs rendered as `<blob N bytes>`; clamp_limit handles inf/NaN/huge; double-quoted identifiers stay visible to the keyword check and the authorizer denies load_extension by name.
- server.py: every tool query goes through the deadline/budget path, row tools return `{"rows": [...], "truncated": bool}`, `_current_epoch` takes max(cursor, packets) like control/worldview.py, status output is row-capped and its timeout is surfaced as an MCP ToolError.
- pyproject/uv.lock: `mcp>=2.3,<3` (lock specifier only; resolved 2.3.0 unchanged).
