# SubQ review: gleeful's ingestor T3 (2bea4a5)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A15cf33b4-5003-4100-a607-3dd67685b2bc`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:30:43.057Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:30:43.058Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull; review commit 2bea4a5 (and its parents' ingestor state): spacerace/ingestor/ (schema.sql, store.py, runner.py, transport.py, backfill.py, session.py) and its tests. Changes: stream_gaps.filled_at TEXT (NULL = still a hole) set when a later backfill fills a gap; open_gaps() ignores filled rows; cold recovery fetches GET /v1/company/state exactly once per epoch reset (never on ordinary reconnects) and persists it; backfill moved out of the WS frame handler (runs after the WS loop exits, then reconnects with the post-backfill after_seq). Contract (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt (section 4: hello, stream_lagged, epoch reset, buffer_evicted_before_seq; DSN metering: 1 full snapshot per 32 ticks free, overage $2.5k-25k), docs_skill.body.txt.

Check: (1) can a packet ever be lost or double-persisted across the new backfill-then-reconnect flow (seq ordering, (stream_epoch, seq) idempotency, cursor advanced atomically with the packet, a stream_lagged arriving mid-backfill, the 16-tick ring evicting while backfilling)? (2) filled_at correctness: only mark a gap filled when every seq in [from_seq, to_seq] was actually persisted afterwards; partial fills; epoch boundaries. The control plane (spacerace/control/worldview.py gaps_after) treats an unfilled gap after a batch's receipt floor as fail-closed, so false 'filled' = a misattributed receipt, false 'unfilled' = a lost mission. (3) cold recovery: exactly once per epoch reset even across process restarts and repeated hellos; never inside the 32-tick metering window twice (a second full pull costs $2.5k+); failure/retry behavior must not loop on a paid endpoint; where the snapshot is stored and whether anything reads it. (4) token never logged. Run `cd spacerace && timeout 180 uv run pytest -q` (in a clean state; if the working tree has other agents' WIP, use `git worktree add /tmp/wt-review origin/main`).

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T10:40:58.592Z

VERDICT: DEFECTS

Ranked defects

1. spacerace/ingestor/store.py:323-331 (+ spacerace/control/worldview.py:134-137)
   Scenario: `filled_at` is added lazily by ALTER only on the first fill. A long-running control plane calls `gaps_after` early and caches `PRAGMA table_info(stream_gaps)` forever; after the ingestor ALTERs the table it keeps querying without the `filled_at IS NULL` filter. Reproduced: same StoreReader still returns the filled row, a fresh reader returns none.
   Consequence: the annotation never takes effect in the normal deployment (control and ingestor both running), so a filled gap still fails batches closed = lost mission. The whole feature is inert.
   Minimal fix: create the column eagerly (`Store.open` runs the ALTER once, and put it in schema.sql for fresh DBs) and/or stop caching PRAGMA in StoreReader.

2. spacerace/ingestor/runner.py:102-104
   Scenario: `backfill_stream` persists pages, then a later page raises TransportError. `self._cursor` is only assigned on success, so it stays stale while the store cursor advanced. The reconnect uses the stale after_seq; hello records `ws_hello_buffer_evicted` and the next packet records `ws_seq_jump` for seqs already stored. Reproduced: packets 10-15 all stored, open_gaps still `[(0,11,14,...)x2]`.
   Consequence: false-unfilled gaps for data that was never lost; control fails closed after the floor = lost mission, plus redundant replay.
   Minimal fix: in the except, `self._cursor = self._store.read_cursor()` before returning; annotate after `record_gap` in `_on_hello` (or make record_gap skip already-covered ranges) so stale rows can't stick.

3. spacerace/ingestor/runner.py:148-160, spacerace/ingestor/store.py:342-359
   Scenario: the snapshot is written to `state_snapshots` and the only reader is `has_state_snapshot` (existence). Nothing consumes `payload_json`; control/worldview.py reads telemetry_pulse/action_receipts/flight_logs only.
   Consequence: the paid full pull does not re-bootstrap anything. After a reset the control plane stays blind until the next telemetry_pulse; the fetch's only observable effect is suppressing future fetches.
   Minimal fix: have StoreReader.latest_view fall back to the newest state_snapshots payload for the epoch (or explicitly document it as ops-only and stop paying for it).

4. spacerace/ingestor/runner.py:148-160
   Scenario: dedupe is per epoch only. Two epoch resets inside one 32-tick metering window (two restarts/deploys, or a first pull at match start followed by an early restart) issue two full pulls.
   Consequence: the second `GET /v1/company/state` is billed $2,500-$25,000; no code notices.
   Minimal fix: remember the last snapshot's server tick (already stored in `state_snapshots.tick`) and skip/defer when `current_tick - last_tick < 32`, logging the decision.

5. spacerace/ingestor/backfill.py:27-30 (only cold-recover call is runner.py:145)
   Scenario: an epoch change is first seen in an HTTP backfill page: apply_page records `backfill_epoch_changed` and resets the cursor. The next hello has the same epoch, so plan_hello does not reset and `_cold_recover` is never called for that epoch (test_backfill_epoch_change_resets_during_lag does not assert state calls).
   Consequence: an epoch reset can permanently miss its one cold-recovery snapshot.
   Minimal fix: set a pending-cold-recovery flag when apply_page changes epoch and consume it (deferred, like the backfill) before/after the next reconnect.

6. spacerace/ingestor/runner.py:141-145, 150-152
   Scenario: `reset_cursor` is committed before `fetch_state`; a crash in between (or a fetch that fails) leaves the epoch present with no snapshot. On restart hello has the same epoch -> no reset -> no retry. The log says "will retry on the next reset", but a reset for that epoch may never recur.
   Consequence: cold recovery is lost for that epoch; also one failed paid call is not retried even though state was never captured.
   Minimal fix: persist a pending intent at reset time (or check on startup: cursor epoch has no snapshot -> fetch once).

7. spacerace/ingestor/backfill.py:46-49 (and runner.py:117-119, which never calls it)
   Scenario: `mark_filled_gaps` runs only when a page yielded at least one new packet, and only on the backfill path. A page containing only duplicates that already cover a gap, or a gap covered by WS replay, is never annotated.
   Consequence: false-unfilled gaps stay open -> fail-closed -> lost mission.
   Minimal fix: run `mark_filled_gaps(cursor.stream_epoch)` after every page (and after hello gap recording), not only when `persisted`.

8. spacerace/ingestor/runner.py:89-95, 97-106
   Scenario: a successful backfill with zero progress still returns True, so `run` reconnects immediately with no sleep. A persistently lagged stream spins mint-ticket/connect/backfill with no backoff.
   Consequence: unbounded request rate against the server (and ticket churn) instead of the capped backoff the contract asks for.
   Minimal fix: return whether the cursor advanced; fall back to normal backoff when it did not.

Contract deviation: docs_protocol §4 says a non-null `hello.buffer_evicted_before_seq` should "trigger a single cold-recovery state resync if needed"; runner.py:126-132 only logs the gap (no snapshot). Decide and document whether eviction counts as "needed".

Token handling: clean. TransportError messages carry only exception type names, config repr hides the token, and the ticket is never logged by the ingestor.

Nitpicks
- runner.py:145: `_cold_recover` is awaited inside the frame handler for up to HTTP_TIMEOUT_S (15 s) before reconnecting; the new epoch's 16-tick ring can evict its replay while waiting. Deferring it like the backfill (or fetching in parallel with replay) would be safer.
- runner.py:158: the snapshot tick is hello's `current_tick`, not the tick in the fetched body.
- backfill.py: persist_packet labels HTTP-page holes "ws_seq_jump"; misleading in the audit trail.
- store.py:310-318: `open_gaps` orders by from_seq only, mixing epochs.
- README.md:83-85 and PLAN.md:83-85 are now stale ("cold recovery not implemented", "gap rows are permanent").
- Test gaps: no coverage for a failed backfill followed by reconnect, same-epoch restart (no refetch), the 32-tick window, a WS-filled gap, or filled_at epoch isolation.
- Tests pass: `cd spacerace && uv run pytest -q` -> 324 passed.
