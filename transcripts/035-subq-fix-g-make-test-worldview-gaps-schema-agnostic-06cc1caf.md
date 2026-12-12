# SubQ fix G: make test_worldview_gaps schema-agnostic

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A06cc1caf-6c04-45f1-946a-c57ffc60b844`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:28:39.644Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:28:39.644Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main). Scope ONLY spacerace/tests/test_worldview_gaps.py (and spacerace/control/worldview.py only if strictly needed). Do not touch ingestor/ (another agent is adding `filled_at TEXT` to stream_gaps in spacerace/ingestor/schema.sql right now) or any other file.

Problem: tests in spacerace/tests/test_worldview_gaps.py run `ALTER TABLE stream_gaps ADD COLUMN filled_at TEXT` on a DB built from spacerace/ingestor/schema.sql. Once the ingestor schema itself includes filled_at, that ALTER fails with "duplicate column name: filled_at", and the "old schema without filled_at" test no longer has an old schema.
Fix: make the tests independent of which schema version is checked in. Build the 'old schema' case explicitly (create stream_gaps without filled_at yourself, or drop/recreate that one table in the test DB) and add the column in the 'new schema' case only if PRAGMA table_info shows it is absent. Keep the three behaviors covered: (1) no filled_at column -> all gaps after floor returned; (2) filled_at present: non-NULL ignored, NULL returned; (3) epoch scoping and to_seq > floor. Verify by temporarily simulating both schemas (e.g. run the test file against a copy of schema.sql with the column added in /tmp, not by editing the repo's schema.sql). `cd spacerace && timeout 180 uv run pytest -q` green. Commit "test(control): gap tests independent of ingestor schema version" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T10:30:32.010Z

0a1bb7c

Tests: 276 passed on a clean origin/main checkout with my change, verified against both the checked-in schema and a /tmp copy of schema.sql with `filled_at` added (and 3/3 in test_worldview_gaps.py). In the shared working tree the full suite shows 291 passed, 1 failed in test_control.py from another agent's in-flight uncommitted changes (untouched by this commit).
