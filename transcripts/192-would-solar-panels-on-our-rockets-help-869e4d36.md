# Would solar panels on our rockets help?

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A869e4d36-b00c-4895-a91a-d962afa71dea`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T20:31:14.907Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T20:31:14.908Z

Act as the research sub-agent for this task.

You are a research child in a swarm playing "Space Race" (a live business sim; score = company net value at match end). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. First read runs/swarm/BRIEF.md (rules and background; its 'where we stand' section is out of date — the current state is below). Do not start sub-agents. NO game actions and NO spending. Do not call GET /v1/catalog (costs ~$266; use the cached runs/swarm/cache/catalog.json), /v1/company/state, or any test stand. You may read runs/swarm/*.md, docs_snapshot/, runs/swarm/cache/live_v1_schema_t2008.json (current server schema, v18.3), spacerace.db (read-only: `sqlite3 -readonly`), and the code in sim/, astro/, control/, flight_sw/. Do not edit any file except your report.

Current state (tick ~2175 of 10,080): two compute stations at leo_freeflyer (station-v3b-1 asm-37704; station-fab-1 asm-37938, which also carries a fabricator). Debris there erodes station health ~1%/tick; a loop repairs them with repair_assembly, which uses structural_parts at the node (stock ~9.6 t, 19 t metals). Each launch we fly a 2-stage launcher (design bp-37001 'lifter_clone_v1', frame_launcher, 10 slots, cargo 13.5 t; a new design bp-38376 'lifter_x2', dry 43.1 t, cargo 26 t, stage 1 expended, $175k) to leo_freeflyer, deploy kits/cargo, then scrap_assembly the launcher on arrival (yields ~20 t metals + ~13 t structural_parts at the node). Compute price is $445/PFLOP-tick; a station has one compute_cluster (4.5 PFLOP, 180 kW) and earns ~$1,900/tick.

The user's question: would adding solar panels to the rockets help in any way? Answer it rigorously from the rules and our data. Consider at least:
1. What 'adding solar' to a launcher can mean in the rules: solar_array modules in the frame_launcher's slots (register/design options: design_parametric_vehicle has modules?, solar_area_m2?, radiator_area_m2?), and what it costs in mass, dollars and payload.
2. What an unpowered launcher in orbit suffers (events in spacerace.db: 'unautonomous/unpowered' debris strikes, cryo_ullage and coolant anomalies, thermal runaway, Kessler break-ups of our launchers at ticks 397-478) and whether solar + a bound step_site program would let a launcher stay safely in orbit instead of being scrapped — and whether that is worth anything (NEV counts active fleets; scrap gives parts we need for repairs).
3. Could a launcher carry useful modules so that it becomes the station itself (e.g. frame_launcher with compute_cluster + solar_array + radiator in its 10 slots, or a fabricator), removing the separate kit and its $178k cost, or adding a compute cluster per launch for only the module cost (compute_cluster $72k, solar_array $15k, radiator $9k)? Check slot limits, whether modules on a frame_launcher operate in orbit, mass impact on payload to leo_freeflyer (use the payload table in runs/swarm/launch.md and cache/launch/payload.txt), and whether vacuum_only or other rules block it.
4. Could solar on a launcher/tug power anything else useful: transfer_power to co-located stations, a power_beamer utility tariff, or raising a station's own array count (the 8-slot frame_orbital limit) by docking.
5. Anything the rules say about docking (dock_assemblies) that would let a launcher's modules add to a station.
Report file: runs/swarm/solar_rockets.md (under 120 lines): a direct yes/no per idea, each claim marked VERIFIED (cite the doc line, catalog field or DB row) or ASSUMED, the single best idea if any with its exact blueprint/design JSON and the one cheap check (free action or one stand run) that would prove it before money is spent. Your final message is a short summary of that report.

### Assistant · 2026-12-12T20:45:53.932Z

**No — solar panels on the rockets would not help in any form.** The report is at `runs/swarm/solar_rockets.md` (111 lines). I made no game actions, spent nothing and made no server calls.

## Why not
- **The rocket is already powered at our node.** A launcher with zero generation sits at 60 kWh and power ratio 1.0 whenever one of our stations with a surplus is there. Alone, or beside a station in deficit, it sits at 0 kWh (verified from telemetry across nine launchers). We also scrap it 1–3 ticks after arrival.
- **It is wasted on scrap.** Scrap yield is 0.75 × blueprint dry mass × health, whatever the mass is, so a $14,550 array becomes about 0.64 t of metal and parts.
- **It needs a radiator too.** By the docs formula, one array puts the launcher near 340–353 K and three run it past 395 K. That is my arithmetic, not flown.
- **There is no ascent mass for it.** Array plus radiator is 1.85 t and $23.3k. The lifter_x2 has flown four times at 23.4–23.6 t; the fourth, at tick 2403, missed perigee (139.5 km against a 145 km limit), was lost, and left 43.3 t of debris at our node.

## The other ideas
| idea | verdict | main reason |
|---|---|---|
| Keep the launcher in orbit instead of scrapping | No | It erodes like a station; holding it at health would take about 0.23 t parts/tick, as much as five stations (launcher repair rate is assumed from the station formula). |
| Launcher as the station (cluster or fabricator in its 10 slots) | No | Rules allow it, but it can never be scrapped, its repair bill would be about 2.5× per cluster, and it is appraised at 0.80 not 0.88. |
| `transfer_power` from a solar launcher | No | The node already shares power automatically. |
| `power_beamer` with a tariff | No | $423/tick at best with no known buyer, against about $900 from the same power in our own cluster. |
| `solar_power_transmitter` on the rocket | No | Vacuum-only; the tick-1937 receipt refused it. |
| Docking to pass the 8-slot limit | No | Docs say nothing about docked modules sharing slots or power; we have no docking program. |
| Endgame: stop scrapping the last one or two launchers | Yes, no solar involved | A live lifter_x2 counts $135.8k × health in NEV against $19.1k as scrap. |

## Best idea (not a solar rocket)
Because power is shared at the node, arrays do not have to sit on the frame that uses them, and the fleet over-builds solar: about 420 kW is idle at health 0.87 (fleet as of tick 2444).

- **`compute_dense_v1`:** `frame_orbital` with 2 `compute_cluster`, 4 `radiator`, 2 `solar_array` (8 of 8 slots). It is 13.5 t and $236,680 for 9 PFLOP, against two v3b kits at 21.6 t and $356,960. That saves 8.1 t and $120k per launch and restores ascent margin.
- **What is not proven:** it must import about 230 kW. Imports are certain only at a few kW, and 25–70 kW if generation scales with health. Which craft is starved if the pool runs short is also unknown.
- **Fallback:** `compute_lite_v1` (a v3b minus two arrays, 9.1 t, $149,380) imports about 47 kW, inside the range already seen.

The exact `register_blueprint` JSON for both is in the report.

## The one cheap check
A free 2-tick load probe on one v3b (asm-38504): a small site program, given in the report, adds 270 kW of heater and cryocooler load, forcing a 168 kW import.

- **Pass:** its battery stays ≥ 80 kWh at power ratio 1.0, its bus warms ≥ 8 K, and no other station dips. Then build the dense kit.
- **Fail:** use `compute_lite_v1` or stay on v3b.
- **Inconclusive:** no temperature rise means those two actuators do not draw on the live server.

It costs no cash and risks about $2.4k of one station's revenue. It does mean binding an unqualified program to a live station for up to two ticks, and neither actuator has ever been used by us.
