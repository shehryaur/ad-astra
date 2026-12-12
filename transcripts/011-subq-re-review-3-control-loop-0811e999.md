# SubQ re-review 3: control loop

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0811e999-d547-4b1a-9b54-c65c1a9ad944`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:18:26.439Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:18:26.440Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp is fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (b250ca2 or later). Target: spacerace/control/ + spacerace/tests/test_control.py: a deterministic 1 s control daemon for a hackathon space sim that reads the ingestor's SQLite store (spacerace/ingestor/schema.sql, store.py) and submits idempotent action batches. Contract (plain text, read fully): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt and docs_actions.body.txt.

Two earlier review rounds fixed: receipt attribution (one unresolved batch company-wide; batch owns the next n receipts after a floor recorded at first send; retrying batches block; sent batches block until all receipts or 3x timeout; new sends wait for receipt seq to be stable one tick), never resending a key first tried in an older epoch, floor/tick/first_sent_at never moving on retry, stream-gap fail-closed, wall-clock 30 s receipt timeout, epoch-scoped flight playbacks from raw stream_packets, rejected terminal after crash, single-instance flock, single-attempt client in the loop with persisted backoff, HITL qualify command (single paid call, --yes).

Job: (1) verify each fix is correct and complete, with throwaway repro scripts; (2) find anything still wrong, especially paths to double-spend, double-launch, a mission stuck forever, or a false success; (3) check new deadlock/liveness risks introduced by the stricter blocking (e.g., can a never-completing batch block all missions for the whole match? can the settle check starve sends if receipts keep arriving every tick from unrelated activity?). Run `cd spacerace && uv run pytest -q` (one known unrelated failure in test_lint_vm may appear).

FINAL message must be the report (not a tool call): ranked concrete defects (file:line, scenario, consequence, minimal fix), verified-sound claims, missing tests. Terse.

### Assistant · 2026-12-12T09:22:11.186Z

Now let me verify the fixes and probe edge cases with throwaway repros.

### Assistant · 2026-12-12T09:25:48.958Z

All repros are confirmed. Final report:

# Control-plane review (HEAD `b250ca2`, `spacerace/control/` + `test_control.py`)

Test run: `uv run pytest -q` → **175 passed, 1 failed** (`test_lint_vm.py::test_both_flight_programs_lint_clean`, from the uncommitted working-tree `lint_vm.py`/`test_lint_vm.py` edits, unrelated to control).

## Defects, ranked

**1. A permanently retrying batch blocks every mission for the whole match (liveness).**
`control/loop.py:90-91` (`_unresolved_batch` returns a `retrying` batch unconditionally), `control/ledger.py:114-115`.
Scenario: server/network returns 503/500/non-JSON-200 indefinitely for `a:fuel:0`. `a` retries forever (no retry cap, no age cap) and `open_batches` always yields it, so `b`, `c`, … never send a batch. Repro: 200 ticks (~100 min), 800 retries of `a`, zero `b` POSTs, both missions still active.
Consequence: one bad batch silently ends all mission throughput; the daemon looks alive.
Minimal fix: cap retries/age (e.g. 10–15 min). On the cap, fail the mission, mark the batch `abandoned` (excluded from `open_batches`) and log loudly. This accepts the same late-receipt risk the 3× grace already accepts; alternatively halt the loop (`raise`) so no new batch can be mis-attributed. Also `2.0 ** retries` overflows after ~1024 retries (`ledger.py:115`) → quarantine; use `2.0 ** min(retries, 5)`.

**2. Epoch reset is invisible until a new-epoch packet arrives → a key first tried in an old epoch is resent.**
`control/worldview.py:71-73` (`current_epoch` = `MAX(stream_epoch) FROM stream_packets`), checks at `control/loop.py:130-134` and `:164-167`.
Scenario: server restarts; the ingestor's `reset_cursor` immediately sets `stream_cursor.stream_epoch=2` (`ingestor/runner.py`, `store.py`), but no epoch-2 packet is persisted yet. For up to `STALE_AFTER_S` (10 s) the loop still sees epoch 1 and a due `retrying` batch is resent under the old key; the server's dedup memory may be gone after the reset (the code's own comment at `loop.py:165`), so the batch can execute twice.
Repro: `stream_cursor` epoch 2, packets epoch 1, retrying `m1:fuel:0` → POST happens and mission advances.
Consequence: double purchase/launch in the exact case fix #2 was meant to prevent.
Minimal fix: `current_epoch = max(stream_cursor.stream_epoch, MAX(stream_packets.stream_epoch))` (cursor is always ≥ packets because `persist_packet` advances both in one transaction). Same hole for a seq-regression reset that keeps the epoch, and for a crash between POST and `record_batch` (no row exists to compare): consider a pre-POST write-ahead row with epoch/floor.

**3. No schema migration: an existing `control_batches` from the previous release breaks the daemon.**
`control/ledger.py:26-41` (`CREATE TABLE IF NOT EXISTS` with the new `first_sent_at`), selected at `:90`.
Scenario: DB created before commit `7588717`, then run the new daemon. `batch()` raises `OperationalError: no such column: first_sent_at` inside the per-mission `try`, so each mission is quarantined as `failed` (`stepper error …`), one per tick, with no clear operator message. Repro confirmed. The README keeps `spacerace.db` across runs.
Minimal fix: `PRAGMA table_info(control_batches)`; `ALTER TABLE control_batches ADD COLUMN first_sent_at REAL NOT NULL DEFAULT 0` when absent.

**4. Receipt timeout and late-receipt grace are measured from the *first attempt*, not the successful send.**
`control/missions.py:132` (`view.tick - info["tick"]`, `age_s`), `control/loop.py:96-97`, `control/ledger.py:118-122`.
Scenario: a batch retries for >8 ticks / 30 s (429/502 storm), then the resend returns 200. The next tick it is already "timeout" and the mission fails although the actions just executed; the 3× grace also expires immediately, so the next batch can be sent and steal its receipts.
Repro: retrying at t=0/tick=10, sent at t=100/tick=40 → `_batch_status` returns `timeout` one tick later.
Consequence: money spent/launch executed while the mission fails; misattribution window opens early. (No double-spend by itself.)
Minimal fix: add `last_sent_at` (and `last_attempt_tick`), updated on every successful send, and use those for the receipt timeout/grace; keep `first_sent_at`/`floor` frozen for resend safety.

**5. Late receipts from an abandoned batch are attributed to the next batch → false success / false failure.**
`control/worldview.py:104-109` (`receipts_after` = next n receipts after floor, no tick/ownership filter), docstring claim at `control/loop.py:84-89` ("late receipts land on nobody").
Scenario: batch A (older, timed out at grace) has late ok receipts; B is then sent with floor = current max; A's receipts arrive first. `receipts_after(floor, n_B)` returns A's receipts and `_batch_status` says **ok** for B. Repro: A's two late receipts make an upload/bind batch B "ok" even though B's own receipts are later. If A's late receipt were `ok=False`, B would be falsely failed instead.
Consequence: B advances without its own evidence (e.g. launch with unbound software → RUD; false failure of a good batch).
Minimal fix: filter receipts by `tick >= batch_send_tick` (a receipt's tick is its execution tick, which is never before the batch was sent); this excludes the common late-receipt case. Residual store-and-forward cases remain inherent to keyless receipts.

**6. The settle check can starve new sends indefinitely.**
`control/loop.py:101-107`.
Scenario: any unrelated activity writes one receipt per tick (another agent/curl on the same company, or a trickle of late receipts from an abandoned 64-action batch). `max_receipt_seq` changes every tick, `settled` is always False, and no new key is ever dispatched. Repro: 59 ticks, one receipt each, zero POSTs, mission still in `fuel`.
Consequence: silent send starvation for as long as receipts keep arriving; no timeout.
Minimal fix: bound the wait (e.g. at most 2–5 ticks, then send with the floor read at dispatch), or only require settle when the last receipt could belong to an unresolved batch.
Minor related: on the first tick after restart `_last_receipt_mark is None` ⇒ `settled=True`; initialize to `False` so the first send also waits one tick.

**Minor:** `cmd_status` creates an empty DB when the path doesn't exist (`__main__.py`); `await_weather` has no cap (a permanently scrubbed/unknown clearance holds a mission forever); `record_batch`'s `INSERT OR REPLACE` resets `rowid`/`updated_at`, which is what `open_batches` orders by.

## Verified sound

- Serialized dispatch: at most one unresolved batch company-wide, one send per tick, retrying batches block, sent batches block until n receipts or 3× timeout, floor recorded at first send (`loop.py:83-99`, `:139-149`).
- Known epoch change (packet present): never resends; mission fails (`loop.py:130`, `:164`; test passes).
- Retry never moves floor/tick/`first_sent_at` (`ledger.py:118-122`; regression test passes).
- Stream-gap fail-closed after floor (`worldview.py:112-120`, `missions.py:126-130`).
- Wall-clock 30 s receipt timeout exists (`missions.py:132`) — see defect 4 for its origin.
- Flight playbacks read from raw `stream_packets` scoped to the epoch (`worldview.py:124-142`; test passes).
- `rejected` is terminal after a crash (`loop.py:169-170`; test passes).
- Single-instance `flock` (`__main__.py:133-145`; in-process test passes, cross-process semantics correct).
- Loop client is single-attempt with persisted exponential backoff (`client.py:40-50`, `loop.py:172-176`; tests pass).
- Metered HITL stand is never retried (`client.py:117-135`; test passes); `qualify` requires `--yes` and makes exactly one paid call (`__main__.py:92-130`).
- Auth errors stop the daemon (`loop.py:177-179`; test passes).

## Missing tests

- Epoch reset detected via `stream_cursor` (defect 2).
- Retry-forever liveness cap (defect 1).
- Upgrade from the previous `control_batches` schema (defect 3).
- Receipt timeout after a long retry storm (defect 4).
- Late-receipt misattribution across the grace boundary (defect 5).
- Settle starvation under continuous receipts (defect 6), and first-tick settle after restart.
- `qualify` `--yes` gate / single paid call (no test at all).
- Cross-process lock (current test is in-process only).
