# URGENT SubQ fix: receipt floor vs pre-connect gap

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A4cc0f9e4-6544-4d2c-89ff-3a2a79ffc59f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:31:40.907Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:31:40.908Z

Act as the implementation sub-agent for this task.

URGENT showstopper. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-floor origin/main`; commit there, `git pull --rebase origin main` (another delegate is concurrently editing control/__main__.py and control/missions.py upload code; resolve conflicts keeping both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/loop.py, spacerace/control/missions.py (_gap_detail / batch status only), control/worldview.py or the store reader if needed, + tests.

Bug (reproduced on a fresh clone): when the supervisor first connects to a server that has run > 16 ticks, the ingestor records a permanent gap seq 1..N (ws_hello_buffer_evicted / ws_seq_jump) in the current epoch. control/loop.py ~306 sets a new batch's receipt_floor_seq = reader.max_receipt_seq(epoch), which is 0 before any action_receipt exists, so missions._gap_detail (~325) / gaps_after(epoch, 0, ...) matches the pre-connection eviction gap and _batch_status fails closed AFTER the fuel buy+load executed: "fuel: stream gap after receipt floor (1..11 ws_hello_buffer_evicted)". Every first spend after a cold start against a long-running server fails this way (this is exactly the 10:30 match scenario).

Fix: at a batch's FIRST send attempt, set receipt_floor_seq = max(reader.max_receipt_seq(epoch), the ingested stream cursor last_seq for that epoch) (receipts for this batch can only appear after its POST, so nothing at or below the cursor at send time can be ours). Persist it as today. Keep all fail-closed semantics for gaps that overlap (floor, ...] — a real gap AFTER the floor must still fail closed (outcome_unknown per 9812b4f). Check the contended-batch logic (min_tick, contended flag, abandoned-batch grace window) stays consistent with the new floor, and the reset-generation logic from 82c67f6. Also check every other place that computes a floor or calls gaps_after/_gap_detail (economy missions, qualify, return, strategist-enqueued actions) uses the same helper.
Regression tests: (1) e2e: start the fakeserver, advance > 16 ticks (or 30+) BEFORE starting the supervisor, then fly first-orbit to done (use existing e2e helpers; keep it fast by fast ticks); (2) unit: pre-connection gap below cursor ignored; gap after floor still fails closed; (3) cursor ahead of max_receipt_seq with interleaved foreign receipts.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, what changed, e2e result. Under 150 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T12:32:58.494Z

Now I understand the flow. Let me implement the fix.

### Assistant · 2026-12-12T12:40:24.492Z

Commit 9cd67c9 pushed to origin/main; worktree removed. Full suite: 795 passed.

What changed: added StoreReader.ingested_seq(epoch) (cursor last_seq, with a stream_packets MAX(seq) fallback) and ControlLoop.receipt_floor(view) = max(max_receipt_seq, ingested_seq), used at a batch's first send in _dispatch. Retries still never move the floor forward, so contended batches, abandoned-batch grace, and reset-generation handling are unchanged. Gaps overlapping (floor, ...] still fail closed.

Tests added: unit tests for a pre-connection eviction gap below the cursor being ignored, a gap after the floor still failing closed as outcome_unknown, cursor-ahead-of-receipts with interleaved foreign receipts, plus an ingested_seq epoch-scoping test. E2E: start fakeserver, advance 30 ticks before the ingestor connects, then fly first-orbit to done. It passes with the fix and reproduced the exact bug without it: "fuel: stream gap after receipt floor (1..14 ws_hello_buffer_evicted)".
