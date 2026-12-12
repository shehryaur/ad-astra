# Moon-to-orbit haul: mass driver, tug, hydrogen that lasts

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A3b8dea04-c554-4959-825a-88d3d594be68`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:49:43.793Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:49:43.794Z

Act as the implementation sub-agent for this task.

You are building the Moon-to-Earth-orbit haul leg of a lunar rare-metal business in the live game "Space Race" (match ends tick 10,080; now ~3,960). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read: runs/swarm/BRIEF.md (house rules), runs/swarm/mining.md, runs/swarm/mining/B_transfer.md (transfer planner; return windows; the tug as designed does not close), D_ops.md (tools/moon_ops.py steps `shoot`, `haul`, `probe-md-leo`, `transfer`), C_site.md, docs_snapshot/physics.txt (mass_driver energy formula, Carnot zero-boil-off rule lines 191-194, propellant table, aerobraking), docs_snapshot/actions.txt, runs/swarm/cache/live_v1_schema_t2008.json (server v18.3: fire_mass_driver, launch_transit transfer_mode/entry fields, transfer_cargo, dock/undock, refuel/transfer_propellant), runs/swarm/cache/catalog.json (modules mass_driver, heatshield, propellant_tank, cargo_bay, thrusters incl. ion/ntp vacuum-only notes; node fields atmosphere_aerobrake_max; recipes electrolyze_ice). Do not start sub-agents. STRICT: no spending, no stands; do not touch live stations or background processes; do not edit tools/resupply_watch.py; you may extend tools/moon_ops.py with new steps (keep --dry-run) and tools/moon_transfer.py. Free server actions you MAY send via control.client.CompanyClient.submit_actions (fresh idempotency keys; receipts in spacerace.db): design_parametric_vehicle and register_blueprint for candidate designs only. Never call GET /v1/catalog or /v1/company/state. Never print the API token.

Verified live facts: transfer leo_freeflyer -> llo_depot was charged 4,517 m/s and 16.07 t of a 19.94 t hydrolox load on a 6.1 t-dry craft (planner said 3,933); hydrolox burns at a fixed mixture so usable propellant ~ 7 x LH2 mass, and LH2 boils off ~0.22 %/tick with our small cryocooler arrangement (a lander ran dry and crashed because of it); in-orbit refuel_assembly from node inventory, transfer_propellant between craft, kit-packing a parametric vehicle and scan_surface_swathe from llo_depot all work. Our rocket lifts 23.6 t to leo_freeflyer per flight (~$350k with today's fuel prices). A mine rig with a mass_driver is planned at lunar lat 18, lon -27 (near side, 41-tick day / 41-tick night), producing up to ~0.3-0.48 t refined_rare per tick; the scan also shows water_ice 0.15 there and up to 1.8x in polar cells.

Goal: the cheapest reliable way to move refined metal from the lunar surface to leo_freeflyer (where our shipyard and buyers are) and/or to an Earth-return capsule, at a steady several tonnes per 20 ticks. Deliver:
1. Mass driver: exact rule for what nodes it can reach from the surface (docs say 'from an airless low-g body into an orbital catch node': llo_depot only? lunar_gateway, eml points, leo_freeflyer, geo_ring?), energy per tonne vs launch speed, pod size (<= 25 t per module per shot), who has custody at the catch node (does it need our assembly there?), and the rig power needed for a given t/tick. Write the free probes as exact JSON (fire_mass_driver refused-for-free variants) for the orchestrator to send once a rig exists.
2. Tug options from llo_depot to leo_freeflyer, each with a closed propellant budget at the SERVER's transfer cost (scale planner values by 4517/3933 unless you can derive the real rule from the receipt in runs/swarm/mining/D_calibration.jsonl and physics.txt) and realistic boil-off: (a) hydrolox tug with a heatshield using aerobraking at leo_freeflyer (find how atmosphere_aerobrake_max 0.6 is applied; entry fields on launch_transit); (b) a storable-propellant tug (methalox/kerolox Isp from the physics propellant table; no boil-off problem) — compare payload per tonne of propellant; (c) refuelling the tug at llo_depot from lunar ice (a small ice rig + electrolyze_ice on a processor: t/tick of LOX+LH2, delivered by the same mass driver) so no propellant comes from Earth; (d) vacuum-only engines (ion, NTP) are probably blocked without a shipyard and rare inputs — confirm in two lines. Give design_parametric_vehicle JSON for the best one or two, submit them for free receipts, and report real dry mass and cost.
3. True zero-boil-off: from the Carnot rule compute the cryocooler power and radiator area a tug/lander needs to hold N tonnes of LH2 in LEO (where our node shares abundant power) and in lunar orbit (own solar only), the mass penalty, and whether loading LH2 last / methalox descent stages are simply better. State a design rule the other agents can apply.
4. Operations: extend tools/moon_ops.py with whatever steps are missing for a full haul cycle (shoot -> catch -> load tug -> depart on a return window -> aerocapture or burn -> transfer_cargo to node inventory -> refuel -> go back), all --dry-run tested; a cycle timeline in ticks; tonnes delivered per 100 ticks per tug; cost per tonne delivered.
5. runs/swarm/mining/H_haul.md (under 110 lines, VERIFIED/ASSUMED marked): the recommended chain, hardware to order with costs, number of rocket flights to set it up, the first three commands, and the unknowns with their free probes.
Final message: the recommended chain in five lines, setup cost and flights, tonnes per 100 ticks, cost per tonne, top risks.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:56:32.116Z

Orchestrator — URGENT, speed over polish: income is falling and the user wants metal in Earth orbit well before tick 5000. News: pathfinder 2 landed at (18,-27) at tick 3975; transfer on the 3955 window was charged 4,433 m/s (16.04 t of 19.99 t); descent 1,838 m/s. LH2 and LOX held in node inventory also boil off (LH2 ~0.9 %/tick, LOX ~0.45 %/tick observed at leo_freeflyer), so load propellant into the vehicle on arrival. Within the next few minutes put an INTERIM runs/swarm/mining/H_haul.md on disk with just: the recommended haul chain, the exact design JSON of the haul craft (submit it for a free receipt), how many rocket flights and what cargo to set it up, and the order to do it in, so I can start building it in parallel with the mine flights. Then keep refining. If the cheapest reliable first delivery is simply 'the mass driver shoots to llo_depot and a small storable-propellant tug with a heatshield brings 5 t to leo_freeflyer', say exactly that with numbers.

### Assistant · 2026-12-12T21:57:10.853Z

While receipts arrive, write the interim file.

### Assistant · 2026-12-12T21:59:39.464Z

The interim plan is on disk at `runs/swarm/mining/H_haul.md` (78 lines). It answers the haul question but not all five items you asked for.

**Recommended chain:**
1. The mass driver shoots refined_rare to `llo_depot`.
2. A small **hydrolox** tug with a heatshield (`haul_tug_h45`, bp-41979) picks it up there.
3. The tug returns to `leo_freeflyer` in a return window and aerobrakes there instead of burning to capture.
4. The metal ends up in our `leo_freeflyer` inventory. The tug refuels and flies back out in the next outbound window, about 38 ticks later.
5. Propellant always goes into the tug in the batch it arrives, never left in node inventory. The tug carries extra LH2 to cover in-tank boil-off.

**A storable-propellant tug is not the cheapest; hydrolox is.** On the same 43 t of propellant loaded at `leo_freeflyer`:

| tug (free design receipts, tick 4211) | dry mass | kit cost | payload back to LEO |
|---|---|---|---|
| `haul_tug_h45`, hydrolox | 8.4 t | $44.5k | ≈ 7.0 t |
| `haul_tug_m64`, methalox | 8.1 t | $42.0k | ≈ 0.5 t (7.8 t only with a full 64 t, i.e. 3 flights) |
| `haul_tug_h64`, hydrolox | 10.0 t | $50.1k | 4.0 t (15.3 t with a full 64 t, 3 flights) |

LH2 boil-off costs hydrolox only about 1.2 % extra LH2 over a 40-tick trip, so switching propellant buys nothing.

**Real transfer cost:** a model with an Oberth burn at both ends matches the two live receipts (4,404 vs 4,517 and 4,445 vs 4,433 m/s). The planner's model is about 450 m/s too low. On the better model:
- Outbound: 4.39–4.45 km/s.
- Return: 0.85 km/s to leave lunar orbit plus about 3.6 km/s to capture at LEO, so about 4.4 km/s.
- Return with aerobraking: about 2.44 km/s, if the capture burn is cut by 60 %.

All budgets add 150 m/s margin per leg.

**Setup: one tug kit and 2 rocket flights, about $595k, for a first delivery of about 7 t (about $85k/t).**
- Flight 1: tug kit plus `{"lox":12.64,"lh2":2.11}`, plus the lifter's leftover 3.0–3.7 t, gives about 18 t aboard.
- Flight 2: about 23 t more fills it to roughly 44–45 t.
- Later trips: 2 propellant flights for about 7 t (about $79k/t). With `haul_tug_h64`, 3 flights for 15.3 t (about $54k/t).
- Each beam lifter's 3.0–3.7 t of leftover hydrolox can be moved into the tug before scrapping, for free.

**First three commands** (each tested with `--dry-run`):
1. `uv run -q python -m tools.moon_ops --tag h1 stack-kits tugh`
2. `uv run -q python -m tools.moon_ops --tag h1 fuel-flight tugh --kits tugh --n 1` — deploys the kit, refuels it, moves the lifter's leftover propellant into it and scraps the lifter, all in the arrival batch. Then bind `site_pathfinder_v1` to the tug so it dodges debris.
3. `uv run -q python -m tools.moon_ops --tag h1 fuel-flight tugh --n 2`, then `haul out --who tugh`.

Next outbound windows (it is now about tick 4211): 4219–4224, 4255, 4288–4293, 4331–4341. Next returns: 4235, 4275, 4311, 4351.

**Changes to `tools/moon_ops.py`:**
- Added the `tugh` vehicle to `stack-kits`, `deploy`, `fuel-flight` and `haul --who`.
- `fuel-flight` now deploys a tug kit and fills it in the arrival batch.
- New step `md-probes` sends one 0.01 t `fire_mass_driver` per catch node (`leo_freeflyer`, `lunar_gateway`, `eml2_halo`, `geo_ring`, `llo_depot`), each in its own batch. With no stock on the rig they are refused for free. "Insufficient refined_rare" means that node is accepted. **If `leo_freeflyer` is accepted, no tug is needed.**

Another agent was editing `moon_ops.py` at the same moment and overwrote my first edits. My lines are now separate additions next to theirs.

**Top risks:**
1. **Aerobraking is unproven and decides everything.** Without it the return costs about 4.4 km/s and even the 64 t tug brings back under 1 t. The first return trip, with 1–5 t, is the test; its receipt will show the Δv.
2. It is unknown whether shots landing at `llo_depot` go into our inventory, and whether we need an assembly there to catch them. Have the tug at `llo_depot` before the first shot.
3. `llo_depot` has about a 3.7 % collision risk, so the tug needs the debris-dodging program bound.
4. Windows: the planner's `--max-dv 4.0` uses the low model, so check each window against the better one.

**Not done yet:** the cryocooler power and radiator rule, a full costing of making propellant from lunar ice, the cycle timeline and tonnes per 100 ticks, the remaining haul-cycle steps in `moon_ops.py`, and the final report.
