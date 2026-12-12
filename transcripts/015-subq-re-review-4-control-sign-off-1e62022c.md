# SubQ re-review 4: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A1e62022c-4063-49a5-ab8a-73af4480a6e1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:29:18.350Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:29:18.351Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (6b35d9d or later): spacerace/control/ + spacerace/tests/test_control.py. Contract (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt and docs_actions.body.txt. It is a deterministic 1 s control daemon for a hackathon space sim reading the ingestor's SQLite store (spacerace/ingestor/schema.sql, store.py, runner.py) and submitting idempotent action batches.

Three rounds fixed many issues. The latest (6b35d9d): abandon batches unsendable for 10 min; capped backoff; current epoch = max(stream_cursor, packets); write-ahead 'pending' row before the first POST; upsert keeps rowid; timeouts and grace from the accepted send (last_sent_at/sent_tick); receipts counted only if tick >= send tick; settle wait bounded to 3 ticks and never on the first tick; schema migration; weather hold cap 600 ticks.

Sign-off round: (1) verify those fixes with repro scripts; (2) check for regressions they introduced — e.g. a 'pending' row left by a crash: does it block forever or get resent correctly; does the tick>=send-tick filter drop a legitimate receipt if the server stamps receipts with the queue tick or if the ingestor's tick for a receipt can be lower than our view.tick at send; can abandon fire while a request is in flight; does migration run safely while the ingestor holds the DB; (3) anything else that can double-spend, double-launch, stall all missions, or report false success. Run `cd spacerace && uv run pytest -q` (one known unrelated lint failure may show).

FINAL message must be the report in plain text, not a tool call. Start with exactly one line "VERDICT: CLEAN" (no defect that could affect a real match) or "VERDICT: DEFECTS", then ranked defects (file:line, scenario, consequence, minimal fix), then nitpicks separately. Terse.

### Assistant · 2026-12-12T09:29:19.389Z

I'll start by pulling the repo and examining the code under review.

### Assistant · 2026-12-12T09:41:52.520Z

VERDICT: DEFECTS

Verification: `uv run pytest -q` -> 197 passed, 1 failed (the known unrelated `test_lint_vm.py::test_both_flight_programs_lint_clean`). All spacerace/tests/test_control.py cases pass (54). The 6b35d9d fixes for abandon, backoff cap, epoch=max(cursor,packets), write-ahead row, rowid-preserving upsert, settle bound and weather cap reproduce as intended; the receipt-tick filter and the migration have the regressions below (repro scripts in /tmp/ctrlreview).

DEFECTS (ranked)

1. control/loop.py:60-63 (same filter at loop.py:104-105) - receipt attribution uses the accepted-send tick, not the batch's first attempt.
   Scenario: the first POST is accepted by the server but the client sees a 5xx/timeout/transport reset (or the process dies between the write-ahead 'pending' row and the response). The actions execute and their receipts are stored. The retry gets 200 `deduplicated:true` (or, after a restart, another send), `mark_sent` stamps `sent_tick` with the later tick, and `receipts_after(..., min_tick=sent_tick)` drops the batch's own receipts. `_batch_status` then times out after 8 ticks and the mission fails ("not rebuying" / "not resubmitting").
   Consequence: a purchase/upload/launch that actually executed is discarded and the mission dies; no double spend, but a whole mission is lost per occurrence.
   Reproduced: retry-after-503-with-dedup (sent_tick=20, receipts at tick 11 -> 0/2 seen -> mission failed) and crash-after-write-ahead (pending row, receipts at 11, restart send at 20 -> 0/2 -> failed).
   Minimal fix: keep `sent_tick` only for the timeout/grace math and filter receipts by the row's first-attempt tick (`info["tick"]`, already preserved by `record_batch`); or do not advance `sent_tick` when the 200 response has `deduplicated:true`. Verified on a /tmp copy: both repros then advance to await_weather and all 54 control tests still pass.

2. control/loop.py:99-101 vs 190-207 - abandon can fire in the same tick immediately after an attempt whose outcome is unknown.
   Scenario: a retrying batch is ~599 s old; its mission POSTs (5 s request) which crosses RETRY_GIVEUP_S and returns 503; the next mission's `_unresolved_batch` then abandons it and sends a new batch in that same tick (new floor, new min_tick).
   Consequence: if the just-POSTed request landed, its receipts carry a later seq and a tick >= the new batch's min_tick, so they can satisfy or fail the new batch (false success / false failure), and a new batch is sent while the abandoned one is still unresolved.
   Reproduced with a scripted clock (keys `a:fuel:0` POSTed, then abandoned, then `b:fuel:0` sent in one tick).
   Minimal fix: record an attempt stamp (last_attempt_at) and refuse to abandon within a few seconds of it, or compute the blocker once per tick before any dispatch and abandon only on a tick where no POST was made.

3. control/ledger.py:74-78 - the startup migration can kill the daemon.
   Scenario: the ingestor (or a large backfill transaction) holds the SQLite write lock for longer than busy_timeout (5 s) when `python -m control run` starts; `ALTER TABLE` (or `executescript`) raises `OperationalError: database is locked`, and cmd_run has no handler, so the daemon exits with a traceback.
   Reproduced with a second connection holding a write transaction: migration FAILED after 5.3 s: OperationalError: database is locked.
   Consequence: the control plane cannot start mid-match.
   Minimal fix: retry the migration with backoff (or catch OperationalError in cmd_run, log, and exit with a clear nonzero code); the instance lock already serializes it against other control processes.

NITPICKS
- loop.py:187-188 + 164: `_dispatch` returns "sent" for an already-sent batch without any POST, yet sets `sent_this_tick` and blocks other missions for that tick.
- loop.py:99, 190: rows migrated with `first_sent_at = 0` never hit the abandon path (`if info["first_sent_at"] and ...`), so a stuck retrying row from an old DB blocks every mission indefinitely.
- ledger.py:74-78: check-then-ALTER is not atomic across processes; the daemon and `python -m control first-orbit` (which takes no instance lock) can both ALTER and the second crashes with "duplicate column name".
- loop.py:210: `response.get(...)` assumes a JSON object; a non-object 200 body quarantines the mission after the batch was already marked sent.
- missions.py:230-233: a launch judged "held" after 10 ticks of on-pad telemetry rotates the attempt and relaunches under a new key; a delayed execution of the first launch (or lagging telemetry) could double-launch. The 10-tick wait makes it unlikely, but nothing at the key/epoch level prevents it.
- __main__.py:133-144: the single-instance lock is keyed on the DB path string, so two daemons started with different spellings (relative/absolute/symlink) of the same store both run and break receipt attribution.
- worldview.py:120-127 (ingestor-side, out of scope): gap rows are permanent, so a gap recorded before a later backfill fills it will fail a mission closed.
