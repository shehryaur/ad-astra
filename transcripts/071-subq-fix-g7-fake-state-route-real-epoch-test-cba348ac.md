# SubQ fix G7: fake state route + real epoch test

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Acba348ac-2ea2-4bf8-88c4-c72d547b79bc`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:20:03.703Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:20:03.704Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Make a clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add -b g7-fixes /private/tmp/g7-fixes origin/main`, work there, and at the end `git pull --rebase origin main`, run the full suite, `git push origin HEAD:main`, then remove the worktree.

Fix these review findings (files: spacerace/fakeserver/app.py, spacerace/fakeserver/world.py, spacerace/tests/test_e2e_supervisor.py; touch nothing else unless needed):
1. fakeserver/app.py build_app has no GET /v1/company/state route. After server.reset_epoch(), the real ingestor (ingestor/runner.py ~149-158) calls fetch_state() for cold recovery and gets 404, so no state_snapshots row is written for the new epoch. Add a minimal handler matching the documented shape (check spacerace/docs_snapshot and protocol.txt ~126 for fields: company_id, tick, cash, assemblies, inventory, etc.) and assert in the e2e that state_snapshots has a row for the new epoch and the log has no "cold recovery failed".
2. tests/test_e2e_supervisor.py ~134,163-166: the epoch assertion is tautological (removing the stale-epoch guard in control/loop.py ~241-245 still passes). Make it real: inject 429s on one batch key so it is retrying (ledger next_retry_at set), then reset_epoch, then assert no POST with that key in the new epoch, no duplicate receipt, and the ledger row ends stale/abandoned. Prove it: temporarily remove the guard and confirm the test FAILS, then restore.
3. fakeserver/app.py ~104-116: 503_after_execute / drop_after_execute faults override responses even when the batch was not executed (400/429). Only apply them when the real status is 200. Add a small test for drop_after_execute (client sees a transport error, action stays queued).
Nits if cheap: assert /status HTTP 200; assert reset_epoch 1012 close code / stream_epoch_transitions row; make free_port robust (bind to port 0 and pass the socket or retry).

Keep the e2e under ~40 s and non-flaky (run it 3x). No real network/Anthropic/Azure calls. Never commit tokens, *.db, .env. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

FINAL message must be plain text: commit SHA, test counts, e2e timings, and the guard-removal proof result. Under 250 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:36:44.154Z

Commit: 1b618d9b62cd13f759a00a03cab22eb0f27fca61

Full suite: 569 passed (55.56 s) after final rebase; pushed to origin/main.

E2E supervisor: 3 consecutive runs passed in 29.06 s, 29.62 s, 29.82 s.

Guard-removal proof: temporarily disabled both stale-epoch checks in control/loop.py. The e2e FAILED after 33.01 s: the 429-retrying relocate batch was resent into the new epoch and never became abandoned. Restored both checks; the e2e then passed 3x.

Also verified: GET /v1/company/state returns the documented snapshot shape, the new epoch gets a state_snapshots row with no "cold recovery failed" log, post-execute faults only override HTTP 200 responses, drop_after_execute produces a transport error with the action still queued, reset_epoch closes the stream with 1012, and /status returns HTTP 200.
