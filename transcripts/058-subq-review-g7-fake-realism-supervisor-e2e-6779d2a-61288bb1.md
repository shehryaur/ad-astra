# SubQ review: G7 fake realism + supervisor e2e (6779d2a)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A61288bb1-a82f-4444-acf2-cef4a75daa6a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:06:26.933Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:06:26.933Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-g7 origin/main`; remove at the end. Target: commit 6779d2a: spacerace/fakeserver/ (ws-ticket single use + 60 s expiry, 64 actions/tick and 4 launches/tick -> 429 + Retry-After, HITL 16/10 ticks + Semaphore(2), inject_faults '429'/'503_after_execute'/'drop_after_execute', reset_epoch, POST log) and tests/test_e2e_supervisor.py (real `python -m supervisor` subprocess against the fake: no re-buy after 503-after-execute, 429 backoff timing, epoch reset mid-mission with no old-epoch key resent, readiness/backup/lease checks). Contract: spacerace/docs_snapshot/.

Check: (1) fault injection semantics are faithful (503_after_execute really executes then fails the response; drop_after_execute closes without a response; 429 queues nothing); (2) reset_epoch matches the documented hello/epoch behavior; (3) the supervisor e2e is deterministic and not flaky (timing assertions like gap >= 1.5/3.5/7.5 s on a loaded machine; subprocess cleanup; ports; temp dirs); run it 5 times and report timings; (4) it actually exercises production paths (no monkeypatched control/supervisor internals); (5) any fake leniency that hides a real failure. Run `cd /tmp/wt-g7/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); flakiness data; nitpicks. Terse.

### Assistant · 2026-12-12T11:18:04.975Z

VERDICT: DEFECTS

1. fakeserver/app.py:183-195 (build_app) — no GET /v1/company/state route.
   Scenario: e2e calls server.reset_epoch() at await_weather; the real ingestor sees the epoch change and calls fetch_state() (ingestor/runner.py:149-158).
   Consequence: 404 -> "cold recovery failed (state snapshot failed: HTTPStatusError); will retry on the next reset" in the supervisor log; no state_snapshots row for the new epoch is ever written. protocol.txt:126 documents this cold-recovery step, so reset_epoch does not faithfully match the documented epoch behavior, and the test passes over a real failure.
   Minimal fix: add a minimal /v1/company/state handler (company_id, tick, cash, assemblies, inventory) and assert in the e2e that state_snapshots has the new epoch (or that the log has no cold-recovery failure).

2. tests/test_e2e_supervisor.py:134,163-166 — epoch assertion is tautological.
   Scenario: reset happens in await_weather, after every old batch is already 'sent'; sent batches are never redispatched, so `before & after` is empty regardless of the stale-epoch guard.
   Evidence: I removed control/loop.py:241-245 (the `prev["epoch"] != view.epoch -> "stale"` guard) from a scratch copy and tests/test_e2e_supervisor.py still passed.
   Consequence: false confidence in "no old-epoch key resent"; the double-execution risk the guard exists for is untested.
   Minimal fix: reset while a batch is retrying (inject 429s on a key, wait until ledger status is retrying/next_retry_at set, then reset), assert no POST with that key in the new epoch, no duplicate receipt, and the ledger row becomes stale/abandoned.

3. fakeserver/app.py:104-116 (actions) — 503_after_execute/drop_after_execute are applied even when submit_actions did not execute the batch.
   Scenario: inject a 503 fault on a batch that is invalid (400) or over the queue cap (429).
   Consequence: client sees 503 (or a dropped connection) although nothing was queued; the real 400/429 is masked for one retry, contradicting the docstring "processed and queued, then the client sees a 503".
   Minimal fix: only override the response when `status == 200`; otherwise return the real status and do not drop the transport.

Flakiness data
- e2e 5x sequential: all pass, 24.94 / 25.77 / 25.45 / 25.73 / 25.03 s.
- e2e 4x concurrent: all pass, 25.23 / 25.69 / 25.00 / 25.26 s.
- Full suite (`uv sync -q && timeout 600 uv run pytest -q`): 397 passed, 38.56 s (run twice).
- Backoff gaps observed: ~2 / 4 / 8 s; floors 1.5 / 3.5 / 7.5 s are lower bounds, so load only widens them. Only upper bound is MISSION_TIMEOUT_S=90 vs ~25 s actual (~3.5x headroom). No flakes observed.

Nitpicks
- drop_after_execute has no test (I verified manually: client gets RemoteProtocolError, action stays queued).
- reset_epoch's 1012 close code and the stream_epoch_transitions row are not asserted.
- tests/test_e2e_supervisor.py:38-41 free_port() is a bind-close-rebind TOCTOU; another process can take the port.
- fakeserver/app.py:235-239 run_stand holds world.lock for the whole sim, so Semaphore(2) admits two but executes one at a time.
- `on_actions` callback is dead API; action_posts records the pre-fault world status (200) rather than what the client saw (503), which the test implicitly depends on.
- Monkeypatching control_cli.PROJECT_ROOT / CATALOG_CACHE is path-level, not behavioral, but is the only non-production override in the e2e.
- /status HTTP status code is not asserted.
- Pre-existing (not this commit): fakeserver/world.py:135 comments out "connected"/"retention_window_ticks" in whoami().
