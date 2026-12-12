# Mining A: lunar powered-descent program that passes the stand

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A2ba7c962-b045-462d-a9d1-53a37232f4bd`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:24:25.366Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:24:25.367Z

Act as the implementation sub-agent for this task.

You are work package A of a lunar mining programme in the live game "Space Race". Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read first: runs/swarm/mining.md (the whole plan; you own section 5 item A), runs/swarm/BRIEF.md (house rules), docs_snapshot/flight-vm.txt and docs_snapshot/physics.txt (flight VM grammar, powered_descent contract, airless equations), runs/swarm/cache/live_v1_schema_t2008.json (current server v18.3: telem keys and command keys by phase). Do not start sub-agents. Do not touch our live stations, the background processes (repair_watch, resupply_watch, watchdog, rfp_watch, wtb_broadcast, supervisor, intel_watch), control/, or flight_sw/ascent_*.py and site_*.py. No game actions except the paid stand runs below. Never call GET /v1/catalog or /v1/company/state. Never print the API token (it is in ../.env; load with `set -a; . ../.env; set +a`).

Goal: a `def step(telem, mem)` powered_descent program that lands our two lunar vehicles on the real server stand, plus a local twin that matches the stand.

Known facts (VERIFIED on the server at tick 3377, file runs/swarm/mining/stand_pf1_result_*.json — read it, it has the full telemetry trace): the powered_descent stand for body_node_id malapert_ridge starts in a 100.00 km CIRCULAR lunar orbit (v_tangential 1633.8 m/s, v_radial 0, mass 9.332 t for moon_pf1 with fuel_fraction 0.22), reports slope 4.0 deg, hazard 37%, max touchdown 7.5 m/s, and fails with 'powered descent did not reach surface within 2400s'. Our first script (runs/swarm/mining/descent_v0.py: small deorbit burn then coast) only fell to 87 km in 885 s, so a Hohmann-style coast is too slow: the whole descent must finish inside 2400 s. Vehicles (designed on the server, receipts at tick 3367): moon_pf1 = bp-39788, dry 6.1 t, 20 t hydrolox, 3 x 12 kN engines (36 kN), pathfinder, lands empty; moon_lander_l2 = bp-39789, dry 9.5 t, 70 t hydrolox, 4 x 35 kN (140 kN), lands with a 14.8 t payload (payload_mass_t 14.8). Use fuel_fraction 0.22 for both (what is left after the ~4.0 km/s transfer). Hydrolox vacuum Isp about 473 s at expansion ratio 120 (check physics.txt). min_throttle 0.32 per ignited engine; active_engines can be reduced; pitch_deg must be commanded explicitly (no default retrograde).

Do:
1. Rebuild the twin (start from runs/swarm/mining/descent_twin.py; write your own runs/swarm/mining/descent_twin2.py) so that, fed descent_v0.py, it reproduces the stand trace above (altitude, speed, mass vs time) closely; note any term you had to add (rotating frame, downrange, thrust model, throttle semantics — the trace shows throttle 0.1067 in the first sample).
2. Design the guidance for a 2400 s limit from a 100 km circular orbit: e.g. continuous braking with a pitch programme that trades horizontal velocity for descent rate, then a vertical terminal phase with a speed-vs-altitude profile, engine count/throttle scheduling for the final metres, touchdown under 4 m/s (limit 7.5) with at least 8% of the loaded propellant left. Budget the delta-v honestly and report it (the plan assumed 1.87 km/s; say what it really is and what that does to fuel_fraction margins).
3. Verify in the twin with dispersions (thrust +-3%, mass +-2%, start altitude +-2 km), 20/20 for each vehicle. Respect the VM limits (Python subset: no try/lambda/class/imports beyond what flight-vm.txt allows, `== None` not `is None`, ops per step). Lint with `uv run -q python tools/lint_vm.py <file>`.
4. Paid stand runs, budget at most 5 runs ($10,000 total), never auto-retry a request: POST via our client — `uv run -q python - <<'E'` with `from control.client import CompanyClient; import os; c=CompanyClient(os.environ['SPACERACE_API_URL'],os.environ['SPACERACE_API_TOKEN']); r=c.run_flight_stand(body)` where body = {"blueprint_id": "bp-39788", "phase": "powered_descent", "body_node_id": "malapert_ridge", "payload_mass_t": 0.0, "fuel_fraction": 0.22, "script": <source>} (lander: bp-39789, payload_mass_t 14.8). Save every request (without the script) and full result to runs/swarm/mining/stand_A_<n>.json. Only spend a run when the twin says 20/20. Target: one pass for moon_pf1 and one pass for moon_lander_l2.
5. Deliver flight_sw/moon_descent.py (the final program, one file that works for both vehicles) and runs/swarm/mining/A_descent.md (under 80 lines): what the stand start state is, the guidance, delta-v and fuel margins for each vehicle, twin vs stand comparison, the stand results with costs, and any implication for the vehicle designs (e.g. needs more thrust or propellant: give the exact revised design_parametric_vehicle JSON; designing is free but do NOT submit it, just give it).
Final message: pass/fail per vehicle, dollars spent, and anything the orchestrator must change in the plan.

### Assistant · 2026-12-12T21:32:01.136Z

Both vehicles landed on the real server stand on the first try, for **$4,000** (2 of the 5 allowed runs, no retries). One program, `flight_sw/moon_descent.py`, worked unchanged for both.

| vehicle | outcome | touchdown | fuel left | flight time | Δv used |
|---|---|---|---|---|---|
| moon_pf1 (bp-39788, ff 0.22) | **PASS** | 1.07 m/s | 1.32 t (30 %) | 1725 s | 1855 m/s |
| moon_lander_l2 (bp-39789, 14.8 t payload, ff 0.22) | **PASS** | 1.16 m/s | 3.73 t (24 %) | 1733 s | 1846 m/s |

**The twin** (`runs/swarm/mining/descent_twin2.py`) matches the stand exactly. Fed `descent_v0.py`, its altitude, speed and mass agree with the old trace at all 59 samples to the printed precision (0.00 m altitude, 0.000 kg mass). It also predicted both new runs exactly: same touchdown speed, fuel left, time and Δv. The only real fix was the Moon's rotation: the server uses a flat 4.62 m/s, while the old twin used 0.32 m/s. The 0.1067 throttle in the trace is just how the stand reports it (0.32 × 1 of 3 engines); thrust is the docs formula.

**Why v0 failed and what replaces it:** a small burn down to a 13 km low point takes about 3,400 s to get there, past the 2400 s limit. The new program:
1. Burns about 60 m/s at the start into a steep orbit whose low point is 150 km below the surface.
2. Coasts until about 20 km, with ignition triggered by how hard the braking burn would have to push upward.
3. Brakes at about 97 % thrust, steered to a gate at 200 m, sinking at 12 m/s.
4. Descends vertically on a speed-vs-altitude profile, using 2 engines on the lander and 1 on pf1.

Landings take 1,700–1,770 s. The twin passed 20/20 per vehicle with thrust ±3 %, mass ±2 % and start altitude ±2 km. The program passes `tools/lint_vm.py` and peaks at about 1,200 ops per step (CPython count) against the 4,000 limit.

**What the plan should change:**
- **Mass on the stand is lower than on the design receipts.** pf1 flew at 4.93 t without propellant against a 6.1 t receipt. The lander flew at 5.36 t + 14.8 t payload against 9.5 t + 14.8 t. A live flight may use the receipt masses. At receipt mass the twin still lands both with good margins:
  - pf1: 20.6 % of its propellant left.
  - Loaded lander: 14.4 % left (13.3 % in the worst dispersion case).
- **Descent Δv is 1.85–1.88 km/s, so the plan's 1.87 km/s is right.** Fuel margins are larger than the plan assumed.
- **Lowest workable fuel_fraction** (thrust 3 % low, 8 % propellant kept): 0.194 for the loaded lander at receipt mass, i.e. a transfer of up to about 4.23 km/s. For pf1 it is 0.17.
- **No design changes are needed**, so there is no revised design JSON. Keep fuel_fraction 0.22 until the first live transfer shows the real transfer cost.
- **Not yet checked:** the 37 % boulder hazard had no effect on the stand. A live descent from llo_depot may not start from the same circular 100 km orbit. The program reads its state from telemetry each step, but compare the first live start state with the stand's.
- **Upload and bind are not done.** They need your OK; the action JSON is in `A_descent.md`.

Files are in `runs/swarm/mining`:
- A_descent.md
- descent_twin2.py
- stand_A_1.json
- stand_A_2.json
- stand_A_post.py
