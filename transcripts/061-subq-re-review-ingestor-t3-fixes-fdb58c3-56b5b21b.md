# SubQ re-review: ingestor T3 fixes (fdb58c3)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A56b5b21b-a4c4-43e1-a0d7-7cae1247a843`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:07:52.401Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:07:52.401Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-t3r origin/main`; remove at the end. Target: spacerace/ingestor/ and its tests at origin/main (merge fdb58c3 of branch t3-defects). Contract: spacerace/docs_snapshot/protocol (hello, stream_lagged, epoch reset, buffer_evicted_before_seq, DSN metering: 1 full snapshot per 32 ticks free, overage $2.5k-25k).

A prior review found 8 defects; the author claims fixes: eager stream_gaps.filled_at (schema + one ALTER in Store.open); cursor reloaded from the store after a failed backfill and no gap recorded over already-persisted seqs; mark_filled_gaps after every page, hello and replay; cold recovery when an epoch change is first seen in a backfill page and at startup when the current epoch has no snapshot; 32-tick deferral against a second paid full pull; zero-progress backfill backs off; snapshot tick from the body; epoch-ordered open_gaps. Verify each with scratch repros (real Store over schema.sql, fake HTTP/WS transports as in the tests). Then hunt: any way to lose or double-persist a packet; any false 'filled' (gap marked filled while a seq is missing) or false open gap; any path to two paid GET /v1/company/state within 32 ticks (including restarts, repeated hellos, backfill-seen epochs) or a retry loop on that paid endpoint; token in logs. The control plane fails a batch closed on an unfilled gap overlapping its receipts, so false open gaps lose missions. Run `cd /tmp/wt-t3r/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T11:19:49.302Z

VERDICT: DEFECTS

All 8 claimed fixes verified (eager `filled_at` + single ALTER, cursor reload, gap dedupe, mark-filled on page/hello/replay, cold-recovery guards, 32-tick deferral, zero-progress backoff, body tick, epoch-ordered `open_gaps`). Full suite: 417 passed. New findings below, ranked.

1. Same-epoch seq regression keeps the dead stream's rows and silently drops the new stream's packets
   - `ingestor/runner.py:160` (`reset_cursor(server_epoch)`), `ingestor/store.py:69-78`, `ingestor/store.py:136-142` (`INSERT OR IGNORE`), `ingestor/session.py:39-40`
   - Scenario: hello with `latest_seq < stored_seq` in the same epoch (the ICD's "restarted/reset" case). Cursor resets to 0, but epoch-keyed rows are never purged. Repro: 5 old packets stored, restart replays 1..3 -> all three new packets are IGNOREd (old payload stays), stale 4..5 remain, cursor 3.
   - Consequence: real packet/receipt/DM loss under an existing key; the control plane reads stale receipts as new (`receipts_after(epoch, floor)` returns the dead stream's high seqs); `_range_is_persisted` can suppress a genuine hole (repro: `record_gap(0,3,6)` is skipped) and stale rows can falsely mark a gap filled. The epoch's cold snapshot also survives the reset (`has_state_snapshot`), so no re-bootstrap.
   - Minimal fix: on a `seq_regressed` reset, delete that epoch's rows (stream_packets, action_receipts, events, dm_received, and invalidate state_snapshots/stream_epoch_transitions for it) before replaying, or key packets by a server generation as well as epoch.

2. The 32-tick paid-pull guard is bypassed whenever the reset tick is unknown
   - `ingestor/runner.py:117-119` (`self._pending_cold = (result.epoch_changed, None)`), `:185-195` (guard only applies to `isinstance(tick, int)`), `ingestor/backfill.py:11-16,34`
   - Scenario: snapshot at tick 100; a backfill page reveals an epoch change (page's `current_tick` is dropped by `BackfillResult`); the next reconnect drops before its hello -> `_cold_recover(epoch, None)` fetches. Repro: second `GET /v1/company/state` at tick 102, 2 ticks after the first. Same bypass for a malformed hello (no `current_tick`).
   - Consequence: two full pulls inside one 32-tick window ($2.5k-$25k overage each).
   - Minimal fix: carry the page's `current_tick` into `BackfillResult`/`_pending_cold`; when the tick is unknown, defer unless no snapshot exists at all (or fall back to a wall-clock/attempt floor).

3. A failed paid state GET is retried on every reconnect with no guard
   - `ingestor/runner.py:196-200` (failure records nothing), `:167-178` (every hello re-schedules)
   - Scenario: `fetch_state` fails; each hello schedules it again. Repro: 5 attempts at ticks 10..14 (one per reconnect, 0.5s backoff), unbounded.
   - Consequence: a retry loop against a metered endpoint; a timeout after server receipt is charged again each round.
   - Minimal fix: persist an attempt row (epoch, tick/attempt time) before the GET and apply the 32-tick guard to attempts, not just successful snapshots.

4. The paid GET and the snapshot commit are not atomic: a restart re-pulls
   - `ingestor/runner.py:196-204`, `ingestor/store.py:350-356`
   - Scenario: GET succeeds, process is killed/rolled before `save_state_snapshot` commits. Repro: next process at tick+1 issues a second GET (no snapshot to defer against).
   - Consequence: two charged full pulls within 32 ticks on a rollout/crash.
   - Minimal fix: write an intent row (`epoch`, `requested_tick`) in the DB before the GET and use it as the last-pull tick for the deferral; upsert the snapshot afterwards.

5. On an epoch-change hello the eviction gap is recorded against the old epoch
   - `ingestor/runner.py:142-147` (before the reset at `:160`), `ingestor/session.py:36-38` (`evicted_gap` against the old cursor regardless of epoch)
   - Scenario: hello(epoch=1, evicted=9) with cursor (0,5). Repro: gap `(0,6,8)` recorded; epoch 1's real hole 1..8 is never recorded.
   - Consequence: a meaningless forever-open gap in the old epoch, and a real hole in the current epoch the control plane cannot fail closed on.
   - Minimal fix: decide the epoch first; on reset record `1..evicted-1` in the new epoch, otherwise keep today's `last_seq+1..evicted-1`.

6. A deferred cold recovery is only retried on the next reconnect
   - `ingestor/runner.py:186-195`
   - Scenario: reset at tick 110 with a snapshot at 100 -> deferred, pending cleared; while the stream stays up no hello re-schedules it. Repro: 0 GETs for epoch 1 across ticks 110/111.
   - Consequence: an epoch can stay without a snapshot indefinitely if the ring replay had evictions; only a reconnect after tick 132 recovers it.
   - Minimal fix: keep `(epoch, due_tick)` and retry when a packet tick reaches `last_tick + 32`.

Nitpicks
- `ingestor/runner.py:64-65`: backoff resets to 0.5s on any stream that connected and immediately dropped, so a flapping server gives a 0.5s reconnect/ticket-mint loop.
- `ingestor/store.py:126-129`: frames with a non-int `tick` or non-dict `data` are dropped silently; log once so loss is visible.
- `ingestor/store.py:141-142` + `:205-207`: if a `flight_playback` lacked a required field it is stored raw but never normalized on replay (`inserted == 0`), so it is permanently absent from `flight_logs`.
