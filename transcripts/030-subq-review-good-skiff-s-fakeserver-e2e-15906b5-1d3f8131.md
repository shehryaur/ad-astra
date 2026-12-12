# SubQ review: good-skiff's fakeserver + e2e (15906b5)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A1d3f8131-a69e-4839-bb95-19d7a2b65802`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:22:59.363Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:22:59.364Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull; review commit 15906b5: spacerace/fakeserver/, spacerace/tests/test_e2e.py, spacerace/docs_snapshot/, dev dependency changes in spacerace/pyproject.toml / uv.lock. Purpose: an in-process fake match server (aiohttp, 127.0.0.1) so the real ingestor + control CLI + control loop can be tested end to end through first orbit with no network and no money.

Check fidelity against the official contract (docs_snapshot/ in the repo, and plain text in /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt, docs_actions.body.txt, docs_flight-vm.body.txt): packet envelope {seq,tick,kind,data}, hello fields, stream_lagged, GET /v1/company/stream paging (has_more, limit 1..1000, min_available_seq, 16-tick ring eviction), ws-ticket single use + 60 s expiry, POST actions response {ok, company_id, queued, deduplicated}, deny_unknown_fields per action, 64-action cap, receipts timing (executed at next tick boundary), flight stand responses and fees/refunds per docs_flight-vm. Where the fake is MORE lenient than the real server (accepts something the real one rejects) our tests could pass while production fails: list each such gap. Also: is the e2e test deterministic (no sleeps racing, ports, leaked threads/tasks), and does it truly exercise the production paths (not mocks of them)? Is aiohttp dev-only (not in the runtime image)? Run `cd spacerace && timeout 180 uv run pytest -q tests/test_e2e.py` 5 times.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); fidelity gaps; nitpicks. Terse.

### Assistant · 2026-12-12T10:32:35.194Z

VERDICT: DEFECTS

Ranked defects
1. fakeserver/world.py:289-313 (_fly) - the flight runs on our sim with STARTER_LIFTER's nominal propellant; asm.tanks_t is only read afterwards to compute "burned". Scenario (verified): upload/bind/launch with empty tanks -> receipt ok -> orbit_achieved. Consequence: the e2e would pass even if the fuel step bought nothing or the wrong commodity; the real server would RUD/fail. Minimal fix: pass the loaded tank state (or required_load_t check) into the flight and fail the receipt when short.
2. fakeserver/world.py:324-364 (flight_stand/_stand_error) - body spaceport_id (also body_node_id/body_id/node_id/target_node aliases) is passed to Catalog.spaceport without validation -> KeyError -> HTTP 500. Verified with spaceport_id="nope". Real returns 400. Fix: validate the id in _stand_error and return "unknown spaceport".
3. fakeserver/vm.py:47-59 (compile_step) - exec() into a namespace without "__builtins__" gets full Python builtins (VM_BUILTINS is incomplete: len/min/max/range/round come from real builtins; verified len works), and no op budget (4,000/step, 12M/flight), recursion depth 16, collection 256 or 65,536 B mem is enforced. Consequence: a program that passes our linter but blows the real VM budget still "flies" -> false PASS. Fix: namespace["__builtins__"] = {} plus the documented builtins, and add the budgets.
4. fakeserver/world.py:220-235 (_spot_trade) - every delta_tonnes < 0 is rejected ("no provenance-backed ... to sell") even with inventory (verified). Docs (docs_snapshot/actions.txt:177) say negative delta sells. The fake is stricter, so no sell path can ever be exercised. Fix: debit inventory and credit cash for sells.
5. fakeserver/app.py:118 - int(after_seq) raises ValueError -> 500 on /ws/company/stream?after_seq=x. Fix: validate and 400 before upgrade.
6. tests/test_e2e.py:111,153 - sqlite connections leaked: fly_mission's reader is never closed and Ledger(StoreReader.open(db).conn) opens one inline. Fix: close in finally.
7. tests/test_e2e.py:126-130,176-178 - timing-derived rather than deterministic: weather is cleared on the 8th loop pass (not a tick count), and seqs == range(1, ...) assumes the ingestor connects within the server's 16-tick retention window (and backfill beats eviction). Passed 5/5 locally (~1.3 s each) but can flake on a loaded machine. Fix: drive ticks explicitly (pause the tick task / call world.advance from the test) or seed from hello.min_available_seq.

Fidelity gaps (fake MORE lenient than the real server)
- ws-ticket: no 60 s expiry, no company scope check, unlimited tickets and sockets (world.py:119-128, app.py:106-129).
- No rate limits/429 at all: 64 queued/tick across batches (world.py:166-177), 4 launches/tick, HITL 16 runs/10 ticks + Semaphore(2), HTTP token bucket. ControlLoop's 429/backoff paths can never fire in e2e.
- launch_transit (actions.py:34-39, world.py:272-287): tof_hours, entry_fpa_deg, cargo, kits, transfer_mode and target_lat/lon are accepted and ignored; no range checks; a missing destination is accepted at enqueue (real: 400) and only fails at execution.
- refuel_assembly (world.py:236-250): silently clamps to inventory/room and returns ok even when 0 t loads; from_assembly_id ignored; loads regardless of the assembly's node.
- flight stand (world.py:324-364): payload_mass_t, fuel_fraction, entry_speed_ms, entry_fpa_deg, wind_shear_ms and the body/node aliases are accepted and ignored; program_id/booster_program_id are accepted fields but never resolved (400 missing_program instead of flying an uploaded gnc-*); bool passes as a number for azimuth; no 429/503; runtime script errors become 500 instead of 200 + charge.
- Weather (world.py:272-287): only clearance == "scrub" holds; weather_override always succeeds with none of the documented 1.65x shear / lightning RUD risk.
- Flight evidence is self-referential (fakeserver/vm.py:67-84): outcomes come from our own sim.ascent/sim.booster on our own program; flight_playback omits peak_mach, peak_g_load, peak_heat_wm2, delta_v_expended_ms and always has empty events/telemetry/booster_telemetry (world.py:300-310).
- Outcome vocabulary (vm.py:26): only "orbit" -> "orbit_achieved"; docs_snapshot/protocol.txt:342 shows "success", so control/missions.py:228's documented branch is never exercised, and other sim outcomes (rud_ground, timeout, ...) pass through unmapped.
- Payload shapes: whoami lacks physical_off_earth_assets_value / beamed_power_revenue_usd / orbital_compute_revenue_usd (world.py:104-111); hello always buffer_evicted_before_tick=None (world.py:133-143); command_queue_len always 0 (world.py:194-206); telemetry is always high_gain_pass with no pass gating (world.py:50-58); /v1/health lacks default_match_ticks, tick_ms, registration_locked, companies; no JSON 404 catch-all (plain aiohttp 404 vs documented {"error":"not_found",...}); no gzip.
- stream_lagged (app.py:184-197): lag injection is server-global, and take_lag clears _lag_pending even when packets == []; natural lag can never occur because the per-subscriber queue is unbounded, so the notice is only ever injected.
- Only 5 of 48 action kinds exist; the rest are a plain 400 (stricter, fine, but 43 kinds untestable).

Nitpicks
- aiohttp is dev-only: pyproject [dependency-groups].dev, Dockerfile does `uv sync --frozen --no-dev` and copies no fakeserver/tests; no runtime import of fakeserver or docs_snapshot (grep clean).
- docs_snapshot text matches the supplied crawl bodies (only HTML header/footer lines differ); provenance README is good.
- No thread leaks: after pytest, threading.enumerate() shows only MainThread; the server binds port 0 (ephemeral) and the fixture joins both threads.
- _pump cancels the getter/receiver futures without awaiting them; FakeServer.stop is fine but silently returns if start failed.
- The e2e exercises the real ingestor, CLI, CompanyClient, StoreReader, Ledger and ControlLoop, but not the supervisor's control thread (leader lease, staleness gate).
- test_fakeserver.py: 8 passed.
