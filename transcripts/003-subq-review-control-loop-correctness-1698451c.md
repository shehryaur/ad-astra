# SubQ review: control loop correctness

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A1698451c-34ff-4856-9766-eab5955251fe`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T08:45:36.624Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T08:45:36.625Z

Act as the review sub-agent for this task.

Review only; do not edit files. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Target: spacerace/control/ (client.py, worldview.py, missions.py, ledger.py, loop.py, __main__.py) and spacerace/tests/test_control.py. It is a deterministic 1-second control daemon for a hackathon space sim: it reads a SQLite store written by spacerace/ingestor/ (schema in spacerace/ingestor/schema.sql, writer in store.py) and submits idempotent action batches over REST. The server API contract is saved as text: /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/docs_protocol.body.txt, docs_actions.body.txt, docs.body.txt and cb_hybrid-swarm-architecture.body.txt in that same folder (read protocol and actions fully).

Hunt for real bugs: idempotency (same key after crash/restart, already_submitted semantics, dedup responses with queued=0), state persistence races between ingestor writes and loop reads (WAL, transactions), receipt attribution (receipts carry no idempotency key; the mission counts receipts in a tick window — can another mission's or a stale receipt be misattributed? off-by-one on tick windows; receipts for deferred off-Earth commands), mission timeouts vs the 16-tick server window, weather hold logic, what happens if telemetry stops (tick doesn't advance), exception handling in run_forever, retry/backoff vs Retry-After, never retrying metered test-stands, token leakage in logs/errors, HTTP 400 handling, the fuel threshold vs actual tank load (asm fuel_t semantics), and exact action field names against deny_unknown_fields (spot_trade, refuel_assembly, upload_flight_software, bind_flight_software, launch_transit). Run `cd spacerace && uv run pytest -q`.

Report: ranked concrete defects (file:line, scenario, consequence, fix), then missing tests. Be terse; say explicitly where you found nothing.

### Assistant · 2026-12-12T08:52:01.380Z

Reviewed at HEAD `9da1bbf` (the control package changed while I was reviewing; findings are against the current files). `cd spacerace && uv run pytest -q` → **87 passed**.

## Ranked defects

1. **Receipt attribution is unkeyed and window-only** — `control/missions.py:87-89` (`_window_receipts`), used at `:126-129`, `:164-167`, `:194`; `control/worldview.py:62-67`.
   `receipts_since` returns every receipt in `[step_tick+1, step_tick+9]` with no idempotency key / command id / mission filter.
   - Another mission's (or a manual curl's, or the strategic layer's) failed receipt fails this mission; two unrelated ok receipts satisfy `await_bind` (`len(window) >= 2`). Verified: a `mission-B` receipt makes `m1` FAILED; two unrelated receipts move it to `await_weather`.
   - Delayed receipts of a previous attempt land in the next attempt's window and are counted for it (verified).
   - `action_receipts` is keyed `(stream_epoch, seq)` (`ingestor/schema.sql`), so a receipt replayed after an epoch reset counts twice and alone satisfies `len >= 2` (verified).
   Fix: correlate on `created_id`/`command_id` (or action kinds from `control_submissions.actions_json`), keep at most one in-flight batch per mission, dedupe by `created_id`, and scope the window to the attempt's key.

2. **`await_fuel` advances on tank fuel alone** — `control/missions.py:131-133`.
   No refuel receipt is required and no per-propellant mixture is checked. Residual/pre-existing fuel ≥ `min_fuel_t` (494 t) sends the mission to `upload` while the refuel batch is still queued (verified: proceeds at tick 11 with `fuel_t=520`, refuel not executed). If the refuel later fails, the launch already happened. `min_fuel_t` is also 95 % of 520 t, so 26 t short is accepted, and `fuel_t` is a total (a wrong mixture passes).
   Fix: require `view.tick > step_tick` and a successful `refuel_assembly` receipt (or per-component levels), and use the full load as the threshold.

3. **Every non-400 HTTP error is retried forever, one POST per second** — `control/loop.py:59-66`.
   401/403/404/402/409/422 are all classified `"retry"`; no backoff. Verified: three ticks → three POSTs on 401, mission stays `fuel`. An expired token or payment-required condition spams the API and the log indefinitely.
   Fix: 401/403 fatal (stop, loud log), 402/409/422 rejected/paused, only 429/5xx/transport retry with backoff.

4. **Launch is not re-checked against weather and a held launch is unrecoverable** — `control/missions.py:176-191` and `:193-200`.
   `await_weather` → `launch` is persisted, then the launch is sent on the next tick with no clearance re-check. Per the ICD, `weather_override` false "holds safely on scrub". `in_flight` has no timeout transition (only a note after 40 ticks) and never returns to `await_weather`, so a scrub at execution time stalls the mission forever.
   Fix: re-check `clearance` in `launch`; treat a held/not-launched receipt as `await_weather`; add a real `in_flight` timeout.

5. **No staleness watchdog; tick-based timeouts freeze when telemetry stops** — `control/worldview.py:41`, all `tick - step_tick` checks in `missions.py`.
   If the ingestor/WS dies, `view.tick` stays constant and no timeout ever fires; `await_weather`/`in_flight` hold forever. After a stream-epoch reset with a regressed tick, deltas go negative. Reads are per-statement (no long-lived snapshot), so `latest_view` and `receipts_since` can also come from different commits.
   Fix: track `received_at`/last server tick and alarm/stop when stale; one read transaction per tick if consistency matters.

6. **Receipts after `step_tick+9` are dropped forever** — `control/missions.py:87-89`.
   Off-Earth commands are deferred (`queued_for_pass_tick`, `execute_tick` in `action_receipts`), and an ingestor lag > 8 ticks loses receipts from the 16-tick ring. The mission then fails "receipts missing" although the command will execute. Safe (it no longer re-buys), but a false failure.
   Fix: match by `command_id`, use `execute_tick`/`queued_for_pass_tick` for the deadline.

7. **No per-mission isolation in the loop** — `control/loop.py:32-53`, `:75`.
   One stepper exception (e.g. `KeyError` on old `data_json`, or `json.loads` in `active_missions`) aborts the tick for every later mission and repeats every tick. Fix: try/except per mission and quarantine/fail the bad one.

8. **`run` starts with no ingestor schema** — `control/__main__.py:92-96`, `control/worldview.py:41-45`.
   On an empty/foreign DB, `latest_view` raises `OperationalError: no such table: stream_packets` (verified) and `run_forever` logs it once per second forever. Fix: verify required tables at startup and exit with a clear message.

9. **HTTP budget can stall the loop past the 16-tick window** — `control/client.py:22`, `:56-82`, `:120-128`.
   15 s timeout × 4 attempts ≈ 60 s of blocking inside a 1 s loop; `Retry-After` is slept inline and only parsed as a number (HTTP-date ignored). Long stalls lose receipts from the server ring.
   Fix: short per-attempt timeout + overall deadline, cap the Retry-After sleep, parse HTTP-date.

10. **Minor:** 200 with a non-JSON body raises `ValueError` outside `ClientError` (`client.py:71,97,117`) so the submission isn't recorded (next tick re-POSTs the same key; safe but noisy). The 64-action **per-tick** aggregate cap is not enforced across missions (`loop.py:34-52`). `cmd_status`/`cmd_first_orbit` open SQLite without WAL/busy timeout and `status` writes DDL (`__main__.py:80-81,107-108`), so they can hit `database is locked` while the ingestor runs. `save_mission` ignores `rowcount` (`ledger.py:55-60`).

## Where I found nothing

- **Action field names vs `deny_unknown_fields`:** `spot_trade` (`node_id, commodity, delta_tonnes`), `refuel_assembly` (`assembly_id, lox_tonnes, lch4_tonnes, lh2_tonnes`), `upload_flight_software` (`name, phase, source`), `bind_flight_software` (`assembly_id, phase, program_id`), `launch_transit` (`assembly_id, destination_node, launch_azimuth_deg`) all match `docs_actions.body.txt`; `ascent`/`booster_landing` are valid FlightPhase values, and the fuel numbers match the quickstart exactly.
- **Token leakage:** no path prints or stores the bearer token; transport errors only use the exception type name, and `_safe_json` returns the response body. (Only a caveat: httpx debug logging, if enabled, would log headers.)
- **Metered stands:** correctly single-attempt with no retry (`client.py:112-118`).
- **400 handling:** correctly fails the mission and does not retry (`loop.py:65`).
- **WAL read/write race:** I found no real stale-snapshot bug; each statement is autocommit with a 5 s busy timeout. The only issue is non-atomic multi-statement reads (#5).
- **Crash/restart idempotency of the happy path:** the key is deterministic and the submission ledger short-circuits re-sends; the crash window (submitted, not recorded) resends the same key and the server dedups it. This part is sound.

## Missing tests

Cross-mission receipt attribution (ok and failed); delayed receipt after a timeout; duplicate receipt across epochs; pre-existing/residual fuel skipping refuel; partial/wrong-mixture load; launch under scrub / held-launch receipt; 401/403/402 classification (no infinite retry); frozen telemetry tick; restart with `already_submitted` short-circuit; deferred off-Earth receipts with `execute_tick`; empty DB / missing ingestor schema; client exhausted 502s, transport reset, HTTP-date Retry-After, non-JSON 200; WAL concurrency with separate reader and writer connections; per-mission exception isolation; the 64-action per-tick aggregate cap.
