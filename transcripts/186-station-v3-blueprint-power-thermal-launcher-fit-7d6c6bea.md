# Station v3 blueprint: power, thermal, launcher fit

- Thread id: `thread:delegated-task:command%3Amcp%3A6d2e86ed-cf06-4696-9e2b-d6b72f6458af%3Adelegate-task%3A7d6c6bea-04a1-45e4-9068-edefb4e1955b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:35:46.791Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:35:46.794Z

Act as the design sub-agent for this task.

First read ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace/runs/swarm/BRIEF.md in full and obey its rules. You are the STATION DESIGNER in a swarm.

Your question: what is the cheapest compute-station blueprint that runs its compute_cluster at 100% duty continuously (through eclipse), stays in the 238–335 K band, and fits on a launcher we can build — and what does it earn per dollar?

Do:
1. Pull GET /v1/catalog (cache to runs/swarm/cache/catalog.json) and read docs_snapshot/actions.txt + physics.txt for module specs: compute_cluster, solar_array, battery_bank, radiator, nuclear_core, comms_relay, power draw, heat rejection, mass, cost, solar_area_m2/radiator_area_m2 parametric options, eclipse fraction per orbit node, solar flux, dish/pass visibility per node.
2. Reverse-engineer why compute_v2 (bp-37132, 12.9 t, $188k; look at its registration in spacerace.db action_receipts / control_missions and in control/ or scripts/) only sustains a fraction of 180 kW: compute its real solar generation and battery budget per 8.64 h tick against live telemetry of asm-37139 in spacerace.db.
3. Design `compute_v3`: module list / parametric spec with a full power budget (generation in sun, eclipse fraction, battery to bridge, margin for repair_kw 20 and heater), thermal budget (heat_gen vs heat_reject), mass, build cost. Consider more than one compute_cluster per station if revenue per launch dollar improves, and check whether the pass-bandwidth cap (pass_bandwidth_kbps/1200 PFLOPs) or the market price curve limits it. Compare candidate orbit nodes (leo_return, leo_freeflyer, sso_polar, meo_ring, geo_ring…) for eclipse, dish visibility fraction, launcher delta-v/payload, and debris.
4. Check launcher fit: what our existing launcher blueprint (the 'launcher-N' builds, $190,682) can lift to each candidate node, using our local sim in sim/ and astro/ if useful. If v3 needs a bigger launcher, spec it and its cost.
5. Use the local twin (sim/) to simulate the station's power/thermal over 50+ ticks if it supports step_site; otherwise do the arithmetic explicitly.

No spending, no registering blueprints. Report file: runs/swarm/design.md. Must contain: the exact blueprint JSON/CLI the orchestrator can register with `uv run -q python -m control blueprint ...` (check its --help), expected $/tick at current price, total cost (kit + launcher), payback ticks, chosen node with launch azimuth, and the top 3 risks.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:41:45.180Z

Orchestrator update (keep working on your task): (1) station asm-37139 became a wreck at tick ~936 and was shattered at tick 970 (+9.8 t more debris at leo_freeflyer) — we have zero assets. (2) COST ALERT: something charges us $240–315 every few ticks; it matches excess pulls of GET /v1/company/telemetry or /v1/company/state (or hosted-MCP tools returning company state). Do not call those. If you have called them, stop and say so in your report. See the new section at the end of runs/swarm/BRIEF.md. (3) runs/swarm/results.md now exists (action audit: each kit needed a $190k launcher + ~$110k fuel; check payload fill — can one launch carry 2+ kits?).

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:42:48.973Z

Orchestrator data (tick 1022, VERIFIED; files runs/swarm/cache/macro_now.json, leaderboard_now.json, catalog_now2.json): compute price has fallen to $311/PFLOP-tick (50% of base; world supply 144 PFLOP vs 29 at t723) — redo all revenue and payback numbers at $311 and at $250, not $515. The leader Banjo Aeronautics (co-36927) appears to run ~100 PFLOP on ~$2.2M of appraised assets (≈ $20k/PFLOP vs our ≈ $109k/PFLOP), so a one-cluster station is not competitive: design for the maximum clusters per launch the launcher, power, heat and the pass-bandwidth cap allow, and state $ per PFLOP delivered. Also cost a beamed-energy variant (solar_power_transmitter; market is empty: 7.5 of 120 MWh cap, $461/MWh) with the same rigor. Debris now: sso_polar 100%, leo_equatorial 64%, leo_freeflyer 47%, leo_return 20%, geo_ring 8.4%, meo_ring 2.8%, eml2_halo 0.28%, eml4_shipyard 0.12%. The user's hard rule: no spending on guesses — every number in your design must be VERIFIED by catalog arithmetic or a local-sim run, and you must list what a $750 autonomy stand run should confirm before any build.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:44:02.200Z

Orchestrator: cash-leak cause found. Every GET /v1/catalog bills ~$266 (DSN downlink fee). STOP fetching /v1/catalog and kill any polling loop you started; use runs/swarm/cache/catalog.json (tick 1022). See 'COST ALERT 2' at the end of runs/swarm/BRIEF.md. Continue your task.

### Assistant · 2026-12-12T19:45:46.197Z

The report is in `runs/swarm/design.md`. My recommendation is not to build yet: `compute_v3` is power- and heat-safe on paper, but payback is 267–479 ticks at $311–$250 and an unexplained health decay would prevent any payback.

**Disclosure:** I called `GET /v1/catalog` twice (ticks 877 and 1043) before COST ALERT 2, so about $530 of the leak is mine. I started no loops and never called `/v1/company/state` or `/telemetry`.

## Why compute_v2 failed
- **It lost health, not power.** Generation fitted from battery slopes is 360 kW × 0.59 × health, so 212 kW at full health against a 188.5 kW draw. That only sustains full duty above health 0.89, and three debris strikes took it to 0.58.
- **Everything scales with health.** Revenue is 4.5 × duty × health × price, and radiator capacity scales the same way; both fit the telemetry.
- **No eclipse bridging is needed.** The server averages sunlight over the tick; the battery sat full for 100 ticks. A `battery_bank` is unnecessary.
- **`repair_kw` does nothing in orbit.** The energy balance closes with zero repair draw, and health never rose.
- **Unexplained decay.** Health fell 0.47% per tick (multiplicative) from tick 665 until the wreck, regardless of duty. It started on the tick the first program with `auto_repair` plus running compute was bound. The cause is unknown and is the top risk.

## compute_v3
The blueprint is in `runs/swarm/compute_v3.json`: `frame_orbital` with 1 `compute_cluster`, 4 `solar_array`, 3 `radiator` (8 of 8 slots).

| Budget | Value |
|---|---|
| Mass | 11.8 t |
| Build cost | $187,210 |
| Power | 283 kW generated vs 188.5 kW drawn; full duty down to health 0.67 |
| Heat | 195 kW vs 570 kW rejection; 285 K at full health, 296 K at health 0.7 |

Register with `uv run -q python -m control blueprint register --file runs/swarm/compute_v3.json`. My 60-tick power/thermal model (`runs/swarm/cache/design_station_sim.py`) gives $1,116/tick at $274 with no brownouts.

Two clusters do not fit one 8-slot frame (they need 10+ slots). The pass-bandwidth cap is 125 PFLOP and is not binding.

## Launcher and node
- **Node:** `leo_freeflyer`, azimuth 73.691 (or 106.309), zero plane change, as flown at tick 575. Debris there is 12.4 t / 42% risk, mostly ours. `leo_return` is now cleaner (18% risk) and sunnier, but I did not simulate it without the booster reserve.
- **Launcher:** the existing clone is capped at 13.5 t cargo. In the launch agent's calibrated sim, the same two stages with stage 1 expended lift 23.6 t in 9 of 9 dispersion cases with 3.2 t of fuel left.
- **`lifter_x2`:** the action JSON is in `runs/swarm/lifter_x2_action.json` (cargo 26 t, stage 1 non-reusable). Its cost is unknown until the design receipt prints it; I assumed about $190k.

## Economics at health 1.0

| Option | Total cost | $/PFLOP | $/tick at $311 / $250 | Payback ticks |
|---|---|---|---|---|
| 1 × compute_v3 on the clone | $488k | $108k | 1,267 / 1,018 | 385 / 479 |
| 2 × compute_v3 on `lifter_x2` | $675k | $75k | 2,533 / 2,036 | 267 / 332 |
| compute_v3 + `beam_v1` | $662k | — | 2,473 / 2,224 | 267 / 297 |

The price was $274 at tick 1043 with world supply at 182 PFLOP. We cannot reach the leader's roughly $20k/PFLOP from LEO with 8-slot frames; the kits alone are $41.6k/PFLOP.

The beamed-energy variant `beam_v1` (2 `solar_power_transmitter` + 1 `radiator`, 11.6 t, $173.6k) works out to 2.65 MWh/tick, about $1,206/tick. That figure is catalog arithmetic only: we have never flown one, and I could not confirm how its revenue is credited (target node, 0.82 efficiency, sun factor).

## Before any build
1. Register the three blueprints (free) to confirm the 8-slot limit and read the `lifter_x2` cost and dry mass.
2. Run the $750 autonomy stand on `kessler_debris` for 72 ticks with `auto_repair` off. It must show survival, final health ≥ 0.95, no brownouts and bus < 335 K.
3. Run it again with `auto_repair` on, same seed, to test whether that causes the decay. The stand takes no blueprint, so it tests the program only.
4. Run the $2,000 flight stand at 23.6 t payload with zero stage-1 reserve; go only with ≥ 2 t of propellant left.

## Top risks
1. The 0.47%/tick health decay, cause unknown.
2. Compute price collapse: supply went from 29 to 182 PFLOP in 320 ticks, and at 400 PFLOP the price is $164.
3. Unflown launch assumptions: two kits per launch, the cargo cap being the kit-mass limit, and a thin 3.2 t fuel margin. Any one failing loses the $675k.
