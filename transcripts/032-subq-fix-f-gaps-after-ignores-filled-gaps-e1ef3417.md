# SubQ fix F: gaps_after ignores filled gaps

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae1ef3417-7c5d-4cef-ad09-c4519baa13e6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:25:10.330Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:25:10.331Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main). Scope ONLY: spacerace/control/worldview.py and a NEW test file spacerace/tests/test_worldview_gaps.py. Another agent is editing control/loop.py, ledger.py, __main__.py and tests/test_control.py right now: do not touch those. Do not edit spacerace/ingestor/ (owned by another agent).

Change: StoreReader.gaps_after(epoch, floor_seq) currently returns every stream_gaps row in the epoch with to_seq > floor, and control fails a batch closed on any. The ingestor owner is adding a nullable column `filled_at TEXT` to stream_gaps (NULL = still a hole; a timestamp = a later backfill filled it). Make gaps_after ignore rows where filled_at IS NOT NULL, but only when that column exists (check via PRAGMA table_info(stream_gaps), cached per connection), so it works both before and after the ingestor change lands. Behavior must be unchanged when the column is absent.

Tests in the new file: with the current schema (spacerace/ingestor/schema.sql, no filled_at) gaps are returned as before; after `ALTER TABLE stream_gaps ADD COLUMN filled_at TEXT`, a row with filled_at set is ignored and a row with NULL is returned; epoch scoping and to_seq > floor unchanged. `cd spacerace && timeout 180 uv run pytest -q` green. Commit "fix(control): ignore stream gaps a later backfill filled (filled_at)" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T10:27:07.428Z

Commit: 7537016 ("fix(control): ignore stream gaps a later backfill filled (filled_at)"), pushed to origin/main.

Tests: full suite green - 273 passed (including 3 new tests in spacerace/tests/test_worldview_gaps.py).
