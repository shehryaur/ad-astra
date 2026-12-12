# SubQ re-review 2: control loop

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A3720ab7c-76af-422e-883a-7466e1de8716`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:02:00.467Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:02:00.468Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch files in /tmp are fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence at commit fc4ffe1 or later. Target: spacerace/control/ (client.py, worldview.py, ledger.py, missions.py, loop.py, __main__.py) + spacerace/tests/test_control.py. It is a deterministic 1 s control daemon for a hackathon space sim. It reads a SQLite store written by spacerace/ingestor/ (schema.sql, store.py) and submits idempotent action batches over REST. Server contract (plain text, read fully): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/docs_protocol.body.txt and docs_actions.body.txt in the same folder.

Design claims to verify or break (read the module docstrings): receipts carry no idempotency key, so the loop keeps at most ONE unresolved batch company-wide and a batch owns the next n_actions receipts after the receipt seq floor recorded at send time, scoped to the current stream epoch; purchase keys never rotate (no automatic re-buy); 401/403 stop, 400/402/404/409/422 fail the mission, 429/5xx/non-JSON-200 retry the same key with persisted backoff; stale telemetry (>10 s by received_at) holds all missions; per-mission exception isolation; launch re-checks weather; held launches return to await_weather; an in-flight mission never relaunches.

Try hard to construct concrete failing scenarios: a 5xx where the first attempt actually executed (floor recomputed on retry — are its receipts lost, and is the outcome safe?); receipts arriving out of order or interleaved with a deferred off-Earth receipt; a batch that times out then its late receipts land inside the next batch's window; ingestor received_at timezone/format vs the staleness parser; ledger.sent_batches LIMIT 32 hiding an unresolved batch; tick regression within an epoch; two loop processes on one DB; anything that can double-spend cash or double-launch. Run `cd spacerace && uv run pytest -q`; write throwaway repro scripts in /tmp.

Report: ranked concrete defects (file:line, scenario, consequence, minimal fix) and missing tests; explicitly list the claims you verified as sound. Terse.

### Assistant · 2026-12-12T09:12:46.402Z

Review of `spacerace/control/` @ fc4ffe1. `uv run pytest -q`: 113 passed. Throwaway repros: `/tmp/repro_control.py` (each numbered defect below was reproduced unless marked *reasoned*).

## Ranked defects

**1. A `retrying` batch from an old epoch is re-POSTed into the new epoch** — `control/loop.py:128-143`
- Scenario: batch `m1:fuel:0` sent in epoch 1 gets a 5xx and is recorded `retrying` (mission state stays `fuel`). Server restarts/resets → epoch 2. Next tick the stepper re-emits the key; `_dispatch` only checks `sent`/backoff, not `prev["epoch"]`, so it POSTs the old key to the new server and re-records it with epoch 2 and a new floor (repro 8).
- Consequence: if server-side idempotency dedup did not survive the epoch reset (it is not guaranteed across a restart), the whole batch executes twice — `spot_trade` buys execute again → **double-spend of cash**. Even if dedup survives, the first execution's receipts are permanently lost and the mission later fails on timeout.
- Fix: at `_dispatch:128`, if `prev is not None and prev["epoch"] != view.epoch`, never resend; return a terminal outcome and fail the mission. Also preserve the original floor (see #2).

**2. Receipt floor is overwritten on a cross-tick retry** — `control/loop.py:133` + `control/ledger.py:113-117`
- Scenario: first attempt gets 5xx but actually executed; its receipts are persisted before the retry. The retry recomputes `floor = max_receipt_seq()` (now past those receipts) and `INSERT OR REPLACE` stores it; the retry then dedups (200). `receipts_after(new_floor, n)` is empty forever (repro 1).
- Consequence: mission falsely fails ("fuel 0/4 receipts; not rebuying") although the fuel was bought/loaded and the rocket is fueled; launch batches fail after a real launch. Safe from double-spend, but loses the mission and real cash.
- Fix: `record_batch` must never advance `receipt_floor_seq` for an existing key (keep `MIN(existing, new)` / write it only on the first record).

**3. A `retrying` batch does not block the next batch** — `control/loop.py:74-82` (only `status='sent'` is inspected) + `:102-104`
- Scenario: mission a's batch is `retrying`, mission b dispatches in the same tick at the same floor (repro 2). a's receipts then fill b's window.
- Consequence: the "at most ONE unresolved batch company-wide" invariant is broken; b advances (`upload`) on a's receipts. For `await_bind` there is no telemetry guard, so a false `ok` advances to `await_weather` → `launch` with unbound ascent software (RUD risk). Also enables the held-launch path to relaunch.
- Fix: treat `retrying` (and any non-terminal) batch as a blocker in `_unresolved_batch`, not just `sent`.

**4. Late / leftover receipts are attributed to the next batch** — `control/loop.py:77,80` + `control/worldview.py:104-109`
- Scenario: a timed-out batch (or one with a failed receipt, skipped by `all(r["ok"])`) leaves receipts in flight; the next batch reuses the same floor and its window takes them (repro 3: b's window = a's 4 receipts). Same effect from ingestor lag (floor read before unpersisted old receipts land) and from evicted/gapped receipts (`stream_gaps` is never consulted).
- Consequence: false `ok`/`failed` for the wrong mission; false `upload/bind` success can lead to launching without bound software.
- Fix: keep a batch blocking until all `n` receipts or timeout; before sending, require `max_receipt_seq` to be stable for ≥1 tick; check `stream_gaps` covers `[floor, floor+n]` and fail the mission on a gap.

**5. `flight_logs` are not epoch-scoped** — `control/worldview.py:111-116`, `ingestor/schema.sql:57-67`
- Scenario: new epoch with a lower tick; an old ascent log for the same assembly has `tick >= step_tick` (repro 4).
- Consequence: a mission that never launched this epoch is marked `done` (or `failed`) from a stale flight. `worldview.py`'s docstring claim "Every query is scoped to the current stream epoch" is false here.
- Fix: add `stream_epoch` to `flight_logs` (ingestor) and filter on it, or bound by the mission's epoch start tick.

**6. `sent_batches` is not epoch-scoped and `LIMIT 32` can hide an unresolved batch** — `control/ledger.py:98-102`
- Scenario: after an epoch/tick reset, ≥32 old-epoch `sent` rows have a higher tick and sort first; the current unresolved batch falls outside the limit (repro 5).
- Consequence: `_unresolved_batch` returns `None` → a second batch is sent → same misattribution as #3.
- Fix: `WHERE status='sent' AND stream_epoch = ?` (pass the view epoch) and drop the limit or order by rowid/`updated_at`.

**7. No single-instance lock; blocker check and dispatch are not atomic** — `control/loop.py:84-112`, whole `control/` (no lock/`BEGIN IMMEDIATE`)
- Scenario: two loop processes on one DB (overlapping supervisor restart, user runs twice) both see no blocker and both POST before either records (repro 7 with a barrier in the handler).
- Consequence: two batches in flight → misattribution (#3/#4 class). Same-key sends are safe (batch idempotency), different-mission sends are not.
- Fix: hold an exclusive lock (e.g., `BEGIN IMMEDIATE` around check+send+record, or an OS lock file) for the daemon's lifetime.

**8. Receipt timeouts are tick-based, so a paused/frozen/regressed tick disables them** *reasoned* — `control/missions.py:127`, `control/loop.py:77`
- Scenario: match paused (`paused` exists in `/v1/health`), or a telemetry tick regression; `view.tick - info["tick"]` stays ≤ 8 (or negative).
- Consequence: a lost receipt blocks/awaits forever (liveness), even though telemetry is fresh; `in_flight` also never reaches `FLIGHT_GIVEUP_TICKS`.
- Fix: also time out on wall clock (`received_at`/`clock()`), and clamp negative deltas.

**9. A `rejected` batch is re-POSTed after a crash** *reproduced (1 POST)* — `control/loop.py:128-132`
- Scenario: `record_batch(rejected)` committed, process dies before `save_mission(FAILED)`; next tick `_dispatch` falls through to POST again (repro 6).
- Consequence: contradicts "400/402/404/409/422 fail the mission, nothing is retried"; usually a duplicate 400, but a transient 409/402 could flip to success or re-charge.
- Fix: treat `prev["status"] == "rejected"` as terminal in `_dispatch` and fail the mission.

**10. Deferred off-Earth receipts break the window** *latent* — `control/missions.py:127`, window logic
- A store-and-forward action (`command_queued`, receipt deferred to `execute_tick`) cannot produce `n` receipts within 8 ticks → the batch always times out, and its late receipt poisons the next window. No current `first_orbit` action targets off-Earth, but the ledger is generic. Fix: exclude deferred receipts or wait on `execute_tick`/`command_id`.

**11. Client retries block the "1 s" loop** *reasoned* — `control/client.py:37,65-90`
- Up to 4 attempts × 5 s timeout + 2.75 s sleeps ≈ 23 s inside one `tick_once`; `run_forever` then just doesn't sleep. Also `get_json` raises a raw `ValueError` on a non-JSON 200 (`client.py:101`). Fix: cap total retry time or move all retries to the ledger's persisted backoff.

## Missing tests
- cross-tick retry: floor not advanced / receipts still attributed (#2)
- `retrying` batch blocks other missions (#3)
- late receipts after timeout / after a failed receipt are not attributed to the next batch (#4)
- receipt gap/eviction (`stream_gaps`) handling
- `flight_logs` from an old epoch (#5)
- `sent_batches` with >32 rows / epoch reset (#6)
- two concurrent loops on one DB (#7)
- old-epoch `retrying` batch is not re-POSTed (#1)
- frozen/paused/regressed tick timeout (#8)
- `rejected` batch after a crash (#9)
- `_age_s`: non-UTC/ISO/fractional `received_at` → `inf` (documented hold), future timestamp clamp

## Verified sound
- Purchase key never rotates: `fuel:0` is fixed; `refuel:N` only rotates after a verified short tank and spends no cash (`missions.py:137-167`, test `test_only_one_purchase_key_can_ever_exist`).
- 401/403 stop the daemon (`loop.py:137`, `__main__.py` returns 3).
- 400/402/404/409/422 fail the mission (`loop.py:139`, `:108-111`).
- 429/5xx/non-JSON-200 retry the same key with persisted backoff (`ledger.py:109-110`), modulo #1/#2.
- Stale telemetry >10 s holds all missions: `received_at` is SQLite `CURRENT_TIMESTAMP` (UTC, second resolution; the ingestor never sets it explicitly), and `_age_s` parses exactly that as UTC (`worldview.py:41-48`).
- Per-mission exception isolation (`loop.py:117-121`).
- Launch re-checks weather (`missions.py:194-197`); held launches return to `await_weather` with a new attempt (`:214-225`).
- "In-flight never relaunches" holds for timeout/epoch/failed receipts (`:218-219`); the held path deliberately relaunches, so the claim is qualified, not absolute.
- `action_receipts` queries (`max_receipt_seq`, `receipts_after`) are epoch-scoped.
- Metered test-stand posts are never retried (`client.py:_single_post`).
- No double-spend or double-launch found in the normal single-process flow; the only concrete double-execute path is #1, and a double-launch needs #3/#4 misattribution plus `on_pad` being wrong after a successful launch (`missions.py:220-225`).
