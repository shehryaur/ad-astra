# Mining B: Earth-orbit to lunar-orbit transfer planner

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3Ad205c625-78a2-4fec-8c83-c5bd826a0c02`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:24:25.410Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:24:25.413Z

Act as the implementation sub-agent for this task.

You are work package B of a lunar mining programme in the live game "Space Race". Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read first: runs/swarm/mining.md (the whole plan; you own section 5 item B), runs/swarm/BRIEF.md (house rules), docs_snapshot/physics.txt and actions.txt (launch_transit, explicit tof_hours, 3D patched-conic Lambert, transfer modes, capture burns), runs/swarm/cache/live_v1_schema_t2008.json (current server v18.3 action schema: launch_transit fields now list tof_hours and launch_azimuth_deg as optional; transfer_mode hohmann|lambert|fast_burn|low_energy), and the scratch work in runs/swarm/mining/ (porkchop_moon.py, windows.py, windows2.py, lunar_dv.py, frames.py, moonfit.py, moon_elements.json, earthfit.py). Our astrodynamics library is astro/ (Kepler propagation, Lambert). Do not start sub-agents. STRICT: no game actions, no spending, no test stands; do not touch live stations, background processes, control/, flight_sw/. Never call GET /v1/catalog (use runs/swarm/cache/catalog.json, tick 3288, which has nodes with orbital_elements and state_vector) or /v1/company/state. Free reads allowed: /v1/schema, /SKILL.md, /v1/health (URL and token in ../.env; never print the token).

Goal: a tool the orchestrator can run at any tick to get an executable, verified transfer plan between our LEO node and lunar orbit, and back.

Deliver tools/moon_transfer.py (stdlib + our astro/ only; runnable as `uv run -q python -m tools.moon_transfer --tick <T> [--from leo_freeflyer --to llo_depot] [--max-dv 4.3] [--horizon 400]`):
1. Ephemeris: propagate leo_freeflyer, llo_depot, lunar_gateway and the Moon from the catalog elements in the server's frame (frames.py found server (x,y,z) = our (x,z,-y)); validate against every cached catalog you can find (runs/swarm/cache/*.json, runs/swarm/cache/launch/cat_*.json, runs/catalog.json — different ticks) and report the position error per node per tick. sim_hours per tick is 8.64.
2. Transfer search: for each departure tick in the horizon and tof in a sensible grid (24..200 h), solve the patched-conic transfer the way physics.txt says the server evaluates it (ejection burn from the LEO node orbit, capture burn into the destination orbit) and list the best windows: departure tick, tof_hours, ejection dv, capture dv, total dv, arrival tick. Do the same for the return leg llo_depot -> leo_freeflyer, with and without an aerobrake capture (catalog node field atmosphere_aerobrake_max; say exactly how the docs define it). State clearly which parts follow the docs and which are your assumption about the server.
3. Vehicle check: given a vehicle (dry mass, propellant, Isp; defaults for moon_pf1: dry 6.1 t, 20 t hydrolox, Isp 473 s; moon_lander_l2: dry 9.5 t, 70 t, payload 14.8 t; moon_tug_t1: dry 9.7 t, 64 t, payload 5 t) print propellant used per burn, what is left at arrival, and for the lander what is left for a descent needing D m/s (parameter, default 2,400 m/s — another agent is measuring the real figure) — flag any negative margin.
4. Action builder: print the exact launch_transit JSON for the chosen window ({"kind":"launch_transit","assembly_id":...,"destination_node":"llo_depot","tof_hours":...,"transfer_mode":...,"cargo":...,"kits":...}), and for a landing the land-anywhere form (target_body / target_lat_deg / target_lon_deg or destination_node malapert_ridge) per the schema; say what must be bound to the vehicle beforehand (which flight phases need programs for an orbital departure, a capture, a descent).
5. A calibration hook: a function that takes one real action receipt text (the server prints dv and orbit in its receipt summaries) and reports the difference from the tool's prediction, so the first live transfer can be used to correct the model.
Also write runs/swarm/mining/B_transfer.md (under 80 lines): validation errors, the next 12 outbound and 12 return windows from tick 3400 with dv and tof, the propellant margins for the three vehicles in the best and a typical window, the open questions the first live receipt will answer, and anything in mining.md's vehicle sizing that your numbers contradict (give corrected design JSON if so; do not submit it).
Final message: the next three outbound windows and whether each of the three vehicles closes its delta-v budget.

### Assistant · 2026-12-12T21:34:24.376Z

Now restructure the vehicle section: return window = first/cheapest return after arrival, plus a per-window summary for the next 3 windows.

### Assistant · 2026-12-12T21:38:47.517Z

I've written `tools/moon_transfer.py` and `runs/swarm/mining/B_transfer.md` (79 lines). None of the three vehicles reliably closes its delta-v budget: the pathfinder closes in two of the next three windows with very little to spare, and the lander and the tug do not close as designed.

Ticks run about 2.5 s each now (3446 when I started, 3760 when I finished), so the 3457/3462 windows have passed. Build the JSON early and post it while the server tick is T−1.

**Next three outbound windows (leo_freeflyer → llo_depot, from tick 3760):**

| Departure tick | tof (h) | Total delta-v (m/s) | moon_pf1 | moon_lander_l2 (descent 2,400 m/s) | moon_tug_t1 (out empty, back with 5 t) |
|---|---|---|---|---|---|
| 3762 | 152.699 | 4,087 | closes, +0.09 t | **short by 1.86 t** | propulsive **short by 2.53 t**; aerobraking +5.03 t |
| 3767 | 113.078 | 4,298 | **short by 0.12 t** | **short by 2.62 t** | propulsive **short by 2.82 t**; aerobraking +4.51 t |
| 3800 | 172.829 | 3,886 | closes, +0.32 t | **short by 1.02 t** | propulsive **short by 1.79 t**; aerobraking +5.73 t |

Tonnes are usable propellant left at the end, with LH2 boil-off (0.22 %/tick) counted. The tool builds the action for 3800 (first window under 4.0 km/s): `{"kind":"launch_transit","assembly_id":…,"destination_node":"llo_depot","tof_hours":172.829,"transfer_mode":"lambert"}`, posted at tick 3799. Note 3800 sits close to a 180° transfer angle, where the cost jumps sharply if the server's numbers differ slightly from ours. 3805 (129.873 h, 3,933 m/s) is the steadier choice.

**What the tool does**
- **Ephemeris:** it matches all 15 cached catalogs (ticks 31 to 3288) for the Moon, leo_freeflyer, llo_depot and lunar_gateway, to within 2e-8 km in position and under 0.001 m/s in velocity.
- **Moon fix:** the catalog's `moon` node is a surface point, not the Moon's centre. The old fit in `moon_elements.json` was therefore 1,737 km short; the real orbit is a = 384,400 km, e = 0.0549, with the gateway's angles.
- **Other findings:** the gateway sits at 0.849 × the Moon's position. Velocities use each body's real gravity constant, not the published period.
- **Modes:** window search both ways, the vehicle check, the action builder (including both landing forms) and a `--calibrate` hook that matches a receipt against each transfer model.

**Assumptions the first live receipt has to settle**
- **Departure time:** I assume the server uses the execution tick's LEO position. The same tof one tick late or early costs 10–12.7 km/s, so this is the biggest risk. Make the first transfer the pathfinder's and run `--calibrate` on its receipt.
- **How the server computes the burns:** I assume an Earth-centred transfer from the LEO node with a lunar Oberth capture. If the server treats it like an interplanetary transfer around the Sun, every tick costs about 4.1–4.4 km/s. The windows above stay acceptable under either model.
- **Aerobraking:** no doc defines `atmosphere_aerobrake_max`. I assumed a heatshield removes 60 % of the capture burn at leo_freeflyer.

**Where `mining.md`'s vehicle sizing is wrong**
- **Lander:** the "8 % margin" only holds if descent is about 1,870 m/s. At 2,400 m/s the loaded lander is short in every window. A corrected design with 90 t of propellant (about one more launch) closes with +2.1 t; the JSON is in the report, not submitted.
- **Tug:** it only closes if it is refuelled at llo_depot (+17 t left) or aerobraking works. Flying the round trip on its own 64 t fails, partly because of boil-off while waiting about 40 ticks for a return window.
- **Pathfinder:** to add margin, carry 1 t of LOX/LH2 as cargo and refuel from it at llo_depot.
- **Return windows:** there are more cheap ones than `mining.md` lists (3400, 3476, 3516 and 3552 are under 4.02 km/s).

I made one free read each of `/v1/health`, `/v1/schema` and `/SKILL.md`, plus a few `/v1/health` calls from `--tick now`. No catalog or state pulls and no actions.

Files are in `runs/swarm/mining/`:
- `B_transfer.md`
- `B_out_t3400.txt`
- `B_out_t3446.txt`
- `B_out_now.txt`
- `B_sizing.py`
- `B_cache/`
