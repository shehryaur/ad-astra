# Mining D: orbit assembly, refuelling and haul operations

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A103efc0b-d9d9-46db-bb1f-92bbe645dfb8`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:24:25.499Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:24:25.500Z

Act as the implementation sub-agent for this task.

You are work package D of a lunar mining programme in the live game "Space Race". Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read first: runs/swarm/mining.md (the whole plan; you own section 5 item D and the stage-1 flight), runs/swarm/BRIEF.md (house rules), docs_snapshot/actions.txt and protocol.txt, runs/swarm/cache/live_v1_schema_t2008.json (server v18.3: exact fields of build_assembly, deploy_kit, refuel_assembly, transfer_propellant, dock_assemblies, launch_transit, scan_surface_swathe, fire_mass_driver, scrap_assembly, transfer_cargo, set_policy; the 3-tier pass/command-queue rules), and our working flight tooling: tools/resupply_watch.py (functions tick(), q(), receipt(), schema_ok(), pad_lock(), fly()/_fly(): the proven build-launcher / buy fuel+cargo / refuel / bind ascent_x3 / launch on clear weather / wait for arrival / deploy kits / scrap sequence for our lifter_x2 rocket bp-38376, 23.6 t to leo_freeflyer, ~3.4 t hydrolox left in its upper stage), tools/fly_x2.py, and control/client.py (CompanyClient.submit_actions with idempotency keys). Do not start sub-agents. STRICT: you write code and a runbook only — NO game actions, no spending, no stands; do not run your tools against the live server except with a --dry-run that only prints the action JSON; do not edit existing files (tools/resupply_watch.py etc. are imported by running daemons); do not touch live stations or background processes. Never call GET /v1/catalog or /v1/company/state. Never print the API token.

Vehicles already designed on the server (tick 3367): moon_pf1 bp-39788 (frame_orbital + 20 t hydrolox stage + sensor_suite, dry 6.1 t, $41k), moon_lander_l2 bp-39789 (dry 9.5 t, 70 t hydrolox, cargo 16 t), moon_tug_t1 bp-39790 (dry 9.7 t, 64 t hydrolox, heatshield, cargo 8 t), rig mine_rig_m bp-39791 (14.8 t). Other agents are writing the descent program (flight_sw/moon_descent.py), the transfer planner (tools/moon_transfer.py, prints launch_transit JSON with tof_hours), and the site programs (flight_sw/site_mine_v1.py, site_pathfinder_v1.py); assume those interfaces.

Deliver:
1. tools/moon_ops.py — a library plus CLI of small, individually testable steps, each of which submits one batch and waits for the specific ok receipt (pattern like resupply_watch.receipt), aborting with a clear message on any ok:false: 
   a. `pathfinder-flight`: build moon_pf1 as a packed kit (first check in the schema/docs whether a design_parametric_vehicle blueprint can be built with packed:true; the action fails for free if not — handle both outcomes and describe the fallback of launching it as an assembly riding as cargo/kit), build a lifter_x2, buy fuel plus 14.2 t LOX + 2.4 t LH2 as cargo (check the mass adds to <= 23.6 t with the 6.1 t kit; recompute the split), launch to leo_freeflyer, deploy the kit, refuel_assembly the pathfinder from node inventory in the arrival tick, transfer_propellant the launcher's residual into it, bind its site program and flight programs, scrap the launcher. 
   b. `depart`: send the launch_transit JSON produced by tools/moon_transfer.py for a given assembly one tick before the window, confirm the transit receipt, record the server's dv/orbit text for calibration. 
   c. `scan`: scan_surface_swathe from lunar orbit over a list of (lat, lon, radius) swathes covering the south polar sites and the near-side KREEP region, and an ingest step that reads recon_geoscan / assay_discovery packets from spacerace.db stream_packets and ranks cells by rare_earths grade, slope and boulder hazard (check the ingestor's geoscan_cells table and whether it is being filled; if the ingestor does not persist those packet kinds, read them from stream_packets directly). 
   d. `land`: launch_transit / land-anywhere to the chosen cell with the descent program bound. 
   e. `mine-stack`: the four-flight assembly for the lander + rig (which flight carries what, refuelling each arrival tick so node storage never overflows — find the node storage limit in the docs/catalog economy params — and how the rig rides on the lander: cargo vs kit vs dock_assemblies). 
   f. `shoot`: fire_mass_driver from the rig to llo_depot when it holds >= 0.4 t refined_rare; `haul`: tug round trip llo_depot -> leo_freeflyer with transfer_cargo/custody steps. 
   Every step takes --dry-run (print JSON only) and uses deterministic idempotency keys.
2. runs/swarm/mining/D_ops.md (under 110 lines): the runbook — for each step the exact command, the receipts that prove it, what can go wrong and the safe abort; a table of every action in the chain marked PROVEN (we have a live ok receipt for that action kind: look in spacerace.db action receipts), DOCUMENTED (schema/docs say it works that way) or UNKNOWN, with the free probe that would settle each UNKNOWN (e.g. fire_mass_driver destination leo_freeflyer; packed build of a parametric vehicle; refuel_assembly in orbit from node inventory; whether launch_transit from an orbital node needs a bound program); pass/comms constraints at lunar orbit and on the surface (command queue, light lag in ticks, blackout rule for far-side or polar sites); and the cash and tick budget of stage 1 recomputed from real receipt prices in spacerace.db (lifter $169,778, fuel ~$116k, LOX/LH2 spot prices with the AMM impact for the extra cargo).
Final message: which steps are ready to run as-is, which UNKNOWNs block stage 1, and the exact first command the orchestrator should run.

### Assistant · 2026-12-12T21:24:36.440Z

Now the schema.

### Assistant · 2026-12-12T21:37:27.610Z

I wrote `tools/moon_ops.py` (about 840 lines) and the runbook `runs/swarm/mining/D_ops.md` (70 lines). Nothing has run against the live server. Each step was only run with `--dry-run`, which prints the batch JSON and makes no HTTP calls. I tested the receipt-waiting logic and the cell ranking against a throwaway local database. No existing files were changed, and no actions, stands, catalog or state calls were made.

**Changed from your brief (all are flags if you disagree):**
- **Ascent program:** the tool binds `ascent_x4`, not `ascent_x3`. `resupply_watch` and `beam_expand` switched to it at tick 3598. `--ascent` overrides.
- **Cargo split:** the 6.1 t kit plus 14.61 t LOX and 2.44 t LH2 makes 23.15 t, under the 23.6 t limit. In orbit the tool moves 2.53 t LOX and 0.41 t LH2 of the launcher's 3.7 t residual, which tops the pathfinder up to 20 t.
- **Pad lock:** flights take the same pad lock as the daemons and wait up to 10 minutes for it.

**Ready to run as-is (receipt patterns copied from real receipts):**
- `upload` — all three programs exist and pass `tools/lint_vm.py`, but only upload after packages A and C sign off.
- `pathfinder-flight` up to orbit: build lifter, buy fuel and cargo, refuel, bind, launch on clear weather, arrival, scrap. Every action in that part has live ok receipts. In orbit, `deploy_kit` and site binding are proven too.
- `ingest`: the ingestor does fill `geoscan_cells` (0 rows so far), and the step also reads the raw `stream_packets` as a fallback.
- `stack-flight` 1–4, `fuel-flight` and `deploy` reuse the same proven flight sequence. The rig rides in the lander's `kits:[...]` as a stowed kit and is deployed on the surface. I didn't use `dock_assemblies`.

**What could block stage 1, in order:**
1. **Packing a parametric vehicle as a kit.** Not yet known. It is the first paid step and fails for free if refused. The fallback, `--kit-mode repack`, builds it unpacked and then repacks it; that action is documented but has never been tried. If both are refused, we need a launcher whose top stage is the pathfinder (a new design and one $2,000 stand).
2. **Refuelling in orbit from node stock, and moving the launcher's residual.** Neither has ever been done. The tool falls back automatically from `transfer_propellant` to `refuel_assembly` with `from_assembly_id`. If both fail, the pathfinder has 17.05 t. Package B's model (`moon_transfer.py`) says that is enough only if the descent costs about 1,870 m/s; at B's default of 2,400 m/s even the full 20 t falls short by 62 m/s. **Don't launch stage 1 until package A has measured the descent Δv.**
3. **Moving between orbits with `tof_hours`, and whether that needs a bound program.** Never flown. B's planner assumes no program is needed.
4. **Scanning from lunar orbit.** Unknown. If it only works on the surface, land at Malapert and use the survey results instead.

I couldn't run the free probes for 2–4. They are listed in the runbook table and each costs $0 if refused. The most useful one: order a `beam_one` station (it has no rocket stage) to `launch_transit` to `llo_depot`. The refusal text should show the server's Δv rule and whether a program is required.

**Planner window:** `depart` takes whichever window `moon_transfer --max-dv 4.0` prints first. In my dry runs that was ticks 3645, 3650 and then 3757, even though the planner lists cheaper windows at 3607, 3612 and 3655. Check its full output, and if you want a different window pass that window's JSON with `--action-file … --now` at window−1.

**Cost:** stage 1 comes to about $319.5k: kit $40,192, lifter $169,778, fuel $105,642, extra cargo $3,919. Up to about $330k at older fuel prices. Stage 2 is about $1.38M.

**Exact first command** (once A has signed off on the descent; start it about 10–15 ticks before the chosen window):
```
cd ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace && uv run -q python -m tools.moon_ops --tag s1 pathfinder-flight
```
To review it first, add `--dry-run` after `--tag s1`. If the kit build is refused, re-run with `--from-sub kit --kit-mode repack --attempt 1`.

Files are in `systems-of-intelligence/spacerace`:
- `tools/moon_ops.py`
- `runs/swarm/mining/D_ops.md`
