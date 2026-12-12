# SubQ fix J: worldview re-checks filled_at column

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Afe96c8d9-c34f-4764-9079-533bef0acd44`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:41:54.507Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 7

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:41:54.508Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixj origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/control/worldview.py and spacerace/tests/test_worldview_gaps.py.

Bug (reviewer-reproduced): StoreReader caches `PRAGMA table_info(stream_gaps)` per connection forever. The ingestor adds the `filled_at` column lazily (ALTER on first fill) while the control loop is already running, so a long-lived StoreReader never learns the column exists and keeps returning filled gaps -> control fails batches closed for gaps that were actually filled (lost missions). Fix: do not cache a negative result: if the cached info says the column is absent, re-check PRAGMA (cheap) on each gaps_after call; once present, cache it. Add a test: create the reader, call gaps_after (no column), then ALTER TABLE stream_gaps ADD COLUMN filled_at TEXT from another connection and fill a row, call gaps_after on the SAME reader and assert the filled row is ignored. Keep existing tests green (they already handle both schema versions). `cd /tmp/wt-fixj/spacerace && uv sync -q && timeout 180 uv run pytest -q` green. Commit "fix(control): re-check stream_gaps.filled_at until it exists (lazy ingestor ALTER)" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T10:41:55.294Z

I'll start by setting up the worktree and examining the relevant files.

### Assistant · 2026-12-12T10:42:19.688Z

Now I'll implement the fix in `worldview.py`:

### Assistant · 2026-12-12T10:42:24.151Z

Now the regression test:

### Assistant · 2026-12-12T10:42:44.673Z

All green. Let me confirm the new test actually guards the bug by running it against the unfixed reader:

### Assistant · 2026-12-12T10:42:47.835Z

Confirmed: the test fails on the unfixed reader and passes with the fix. Now commit and push:

### Assistant · 2026-12-12T10:42:53.325Z

Commit 5236e0c pushed to origin main. Test count: 354 passed (includes the new regression test `test_reader_sees_filled_at_added_lazily_by_another_connection`, which fails on the unfixed reader and passes with the fix).
