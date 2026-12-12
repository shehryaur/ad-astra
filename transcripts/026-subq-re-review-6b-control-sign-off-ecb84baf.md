# SubQ re-review 6b: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aecb84baf-3136-4ec2-8187-15e17a81c023`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:08:59.621Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:08:59.622Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review spacerace/control/ + spacerace/tests/test_control.py at HEAD (9dda2fa or later). Contract (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt and docs_actions.body.txt. Deterministic 1 s control daemon; reads the ingestor's SQLite store; idempotent action batches; receipts have no idempotency key, so at most one unresolved batch company-wide and each batch owns the next n receipts after its floor with tick >= min_tick.

Latest change (9dda2fa): `contended` flag frozen at a batch's first attempt (1 if another batch in the epoch was still open without all receipts); min_tick = first-attempt tick when uncontended, accepted-send tick when contended; 'already' no longer consumes the tick's send slot; lock keyed on st_dev/st_ino; LockUnsupported handled in cmd_run.

Sign-off: with repro scripts (real ControlLoop + SQLite store), verify (a) an older open batch's late receipts in [B.first_tick, B.sent_tick) no longer reach a contended batch B, (b) an uncontended batch whose first attempt executed behind a 5xx still gets its receipts after a dedup retry, (c) earlier guarantees hold (no automatic re-buy, stale-epoch keys never resent, abandon timing, bounded settle, held launch needs on-pad + full tanks). Then any remaining path to double-spend, double-launch, all-mission stall or false success. Run `cd spacerace && timeout 180 uv run pytest -q`. Keep the investigation to about 30 minutes.

IMPORTANT: your FINAL message must be the full written report in plain text, not a tool call and not a plan. First line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; then ranked defects (file:line, scenario, consequence, minimal fix); then nitpicks. If time runs short, stop and write the report with what you verified.

### Assistant · 2026-12-12T10:09:08.606Z

I'll start by pulling the repo and reading the contract and code.

### Assistant · 2026-12-12T10:16:23.635Z

Now let me set up an independent repro harness (real `ControlLoop` + SQLite store) in /tmp.

### Assistant · 2026-12-12T10:19:14.333Z

Findings are emerging. Let me probe two more paths: duplicate missions on one assembly, and the contended-batch false failure.

### Assistant · 2026-12-12T10:23:07.616Z

VERDICT: DEFECTS

Review of spacerace/control at 9dda2fa (repo HEAD is e6a1c65; control/ and test_control.py are unchanged since 9dda2fa, no local edits). Suite: `cd spacerace && timeout 180 uv run pytest -q` -> 244 passed in 3.5 s, three runs, no flakes. Repro harness: /tmp/rr/repro.py, repro2.py, repro3.py, repro4.py (real ControlLoop + Ledger + StoreReader over the real ingestor schema in SQLite, MockTransport client).

SIGN-OFF ITEMS (all verified with my own repros, not just the shipped tests)

(a) Older open batch's late receipts in [B.first_tick, B.sent_tick) no longer reach a contended B. VERIFIED. O sent at tick 10 with no receipts, B's first attempt at 40 (503), retry accepted at 60: O's receipts at ticks 45 and 55 are not counted for B (receipts == []). `contended` is frozen at 1 and `tick` stays 40 while `sent_tick` is 60. Caveat, measured: the window is [first, sent) with `tick >= min_tick`, so a receipt at exactly tick 60 IS counted, and when the first POST is accepted (the normal case) sent_tick == tick and the window is empty - see risk R1.

(b) Uncontended batch whose first attempt executed behind a 5xx still gets its receipts after a dedup retry. VERIFIED. contended == 0, receipts at tick 11 arrive before the retry, retry at tick 20 returns deduplicated: receipts [seq 2, 3] are still attributed and the mission reaches await_weather.

(c) Earlier guarantees hold. VERIFIED: held launch requires on-pad AND full tanks (ok receipt + on pad + 100 t stays in_flight with no actions; on pad + 520.1 t goes back to await_weather with attempt 1; in transit never relaunches); abandon timing (not abandoned 1 s after an attempt, abandoned at 11 s of quiet); bounded settle under a per-tick receipt trickle (send happens after SETTLE_MAX_TICKS); stale-epoch key never resent (no new POST, mission failed); no automatic re-buy after a fuel-batch timeout (one key, mission failed).

RANKED DEFECTS

1. spacerace/control/loop.py:143-152 (_contended), with loop.py:106-130 (_unresolved_batch) - an abandoned batch is not a contender, so its late receipts are attributed to the next batch.
   Scenario (repro4, realistic): O is a batch that was never accepted (5xx retries, one attempt actually landed server-side), so it is abandoned after 600 s. In the same tick B sends a new batch. `_contended` iterates only `open_batches()` (pending/sent/retrying), O is "abandoned", so contended = 0 and min_tick = B's first tick (40). O's receipts then arrive with tick 41 and are handed to B as its receipts.
   Consequence: measured in repro4: B (an upload mission) sees O's two ok receipts, advances upload -> await_bind -> await_weather without its own upload ever executing. Because `receipts_after` takes the first n receipts by seq, the misattribution is sticky: B's real receipts are permanently shadowed by O's. This is a false "ok" for an action that did not run; for a launch batch it feeds the held-launch path (on-pad+full) and for a fuel batch the tank check is the only thing left. Abandonment happens exactly when an attempt's outcome is unknown, i.e. when late receipts are most expected, so excluding it defeats the intent of the contended fix.
   Minimal fix: treat a batch abandoned within the late-receipt horizon as a contender. E.g. keep `abandoned_at` on the row and in `_contended`/`_unresolved_batch` include batches with status 'abandoned' and now - abandoned_at <= LATE_RECEIPT_GRACE * RECEIPT_TIMEOUT_S (or simply set contended = 1 when any batch in the epoch was abandoned this tick/session).

2. spacerace/control/ledger.py:197 (ON CONFLICT ... sent_tick = excluded.sent_tick with -1, called from loop.py:_dispatch then mark_sent) - the accepted-send tick is written in two transactions.
   Scenario (repro h_crash_between_record_and_mark): `record_batch(key, ..., "sent")` upserts sent_tick = -1, then `mark_sent(key, view.tick)` sets it. A crash, or a sqlite "database is locked" on the second write (busy_timeout is 5 s while the ingestor writes), leaves a sent row with sent_tick = -1. `receipt_min_tick` then falls back to info["tick"] even when contended == 1.
   Consequence: the contended protection silently disappears for that batch - exactly the (a) window reopens - and in the lock-error case tick_once quarantines the mission as failed right after a successful send. Note the same upsert also resets last_sent_at-dependent state only via mark_sent, so the row is inconsistent until the next attempt.
   Minimal fix: pass the send tick into `record_batch` and write `sent_tick = excluded.sent_tick` where the excluded value is the real tick for status 'sent' (keep prev for other statuses), so status and sent_tick land atomically; keep mark_sent as a no-op or drop it.

RESIDUAL RISKS (paths I could not close, not necessarily bugs)

R1. Post-send misattribution (loop.py:47-60, worldview.py:receipts_after). The window only excludes receipts before the accepted send. An older batch that executes after B's send is indistinguishable, and repro a-boundary shows O's receipts at tick == sent_tick are accepted (`tick >= min_tick`), and repro contended_first_send_accepted shows the contended window is empty when the first POST is accepted - the common case. Consequence: B's ok/ok from O, sticky as in defect 1, and a false success at the action level (the DONE transition itself is protected by flight_playback). The `>=` is deliberate (enqueue-time validation-failure receipts carry the send tick), so the boundary is inherently ambiguous with tick-only filtering.

R2. Contended batch whose first attempt executed is guaranteed to fail (repro contended_first_attempt_executed: mission failed, "upload/bind: 0/2 receipts; not resubmitting"). This is the documented tradeoff in receipt_min_tick, but it is a definite mission death for a batch that did execute, and for the fuel mission it ends first-orbit. Combined with the absence of a per-assembly guard (D4) it invites an operator to re-enqueue under a new mission id, which then buys fuel again.

3. No per-assembly mission uniqueness (missions.py:first_orbit_data / ledger.add_mission only dedups on mission_id). Scenario (repro3): two active first_orbit missions for asm_starter_lifter_1 under different ids. The receipt serialization delays the second send, but as soon as the first fuel batch is resolved both keys are POSTed: ['first-orbit-1:fuel:0', 'first-orbit-1-retry:fuel:0'] - two spot_trade+refuel batches for one assembly. Minimal fix: refuse add_mission when another non-terminal mission has the same assembly_id.

4. Lock edge cases (__main__.py:160-190). `open(path, "w")` failures are not converted to LockUnsupported, and cmd_run only catches LockUnsupported, so e.g. an unwritable temp dir gives a traceback instead of exit 5 (repro h_lock_file_open_failure: FileNotFoundError escapes). Also the lock name contains os.getuid(), so two daemons run by different users on the same store do not exclude each other, and the nonexistent-DB fallback (realpath hash) and the existing-DB key (st_dev/st_ino) are different names - harmless today only because cmd_run exits on a DB without ingestor tables.

NITPICKS
- loop.py:58 `sent_tick is not None` is dead: the column is NOT NULL.
- Rows migrated from an older schema get contended = 0, so pre-upgrade batches keep the first-attempt window forever.
- __main__.py:181 opens the lock file with "w" (truncate) on every start; "a" avoids clobbering another process's file content for no benefit.
- gabs_after is fail-closed for the whole epoch; a gap record after the floor fails every later batch whose floor precedes it, even if the gap is far from our receipts (intended, but worth a comment).
- Test coverage gaps: no test for an abandoned batch as contender, none for sent_tick atomicity, none for the tick == sent_tick boundary, none for two missions on one assembly.
