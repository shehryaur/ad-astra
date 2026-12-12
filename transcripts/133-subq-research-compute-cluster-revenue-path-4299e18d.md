# SubQ research: compute-cluster revenue path

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A4299e18d-abea-483b-91e2-d0bc8c1d53a0`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:06:07.649Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:06:07.649Z

Act as the research sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (read-only; do NOT edit or commit anything). Sources: spacerace/docs_snapshot/*.txt (the organizers' docs), FLIGHT_ECONOMICS.md, spacerace/control/ (what we implement), spacerace/harness/TEMPLATES.md.

Question (decision input for the match in ~5 hours): FLIGHT_ECONOMICS claims a compute cluster at 4.5 PFLOPs earns ~$2,702/tick if ~180 kWe can be powered and radiated. Over ~9,000 remaining ticks that is ~$24M, dwarfing launch costs (~$0.75M) and making it the key revenue lever. Establish EXACTLY from the docs (quote file:line for every claim):
1. The compute-cluster revenue formula (what earns, per tick, how it is paid: cash to us? market price? decays with competition/Q?), power and thermal requirements, and whether it must be in orbit/on a body, and how it counts in NEV (1.10x active off-Earth infrastructure?).
2. The full action sequence to get one operating, starting from our state after first orbit (cash, one pad, starter blueprint): which blueprint/modules (register_blueprint vs design_parametric_vehicle modules), build_assembly packed kit vs built in place, launch as cargo (mass/volume vs 13.5 t LEO class), deploy_kit, power (solar modules? subscribe_power_grid?), radiators, set_policy recipe/duty_cycle, site autonomy needs; required fields for each action; costs from the docs (catalog prices may be match-day).
3. Which of those actions our control plane lacks (we have build_assembly + RFP in progress; list the rest).
4. Risks/unknowns that need organizer answers or match-day catalog checks.
5. A minimal plan: the fewest new actions to get revenue flowing by tick ~2,000, and expected NEV impact by match end with explicit assumptions.

IMPORTANT: FINAL message MUST be plain text even if out of time: sections 1-5, concise, with file:line citations. Under 500 words. Hard stop 30 minutes. No network.

### Assistant · 2026-12-12T13:09:18.096Z

Note: FLIGHT_ECONOMICS.md and TEMPLATES.md are absent from the working tree (it is 126 commits behind origin/main); I read them at origin/main. Docs snapshot files are identical in both.

1. COMPUTE REVENUE
orbital_compute pays $620/PFLOP-tick base, Q_cap 90, price P=P_base/(1+0.65*Q_world/Q_cap) (physics.txt:211,214). A compute_cluster is 4.5 PFLOPs nominal at 180 kWe continuous, multiplied by thermal junction factor (1.0 at 218-335 K, linear derate to 385 K, 0 outside) and high_gain_pass downlink cap min(raw PFLOPs, pass_bandwidth_kbps/1200) (physics.txt:197). LEO pass bandwidth clamps at 500,000 kbps (physics.txt:202), so full 4.5 PFLOPs in a pass: $2,790/tick at Q=0, $2,702 with our own 4.5 PFLOP (FLIGHT_ECONOMICS.md:150-154). It appears as orbital_compute_revenue_usd counters (protocol.txt:86,221-222); docs do not state cash-settlement timing. NEV adds 1.10x appraised active off-Earth infrastructure (physics.txt:220). No doc says compute must be in orbit; the curve is named orbital_compute and downlink is pass-gated; off-Earth compute needs site autonomy (flight-vm.txt:20). Heat is rejected by radiators via the T^4 formula; bus nominal 238-345 K, runaway >395 K (physics.txt:187,190).

2. ACTION SEQUENCE
1) register_blueprint {name, frame, modules} (actions.txt:126), modules compute_cluster + solar_array + battery_bank + radiator (actions.txt:45-49); design_parametric_vehicle is for vehicles (actions.txt:127).
2) build_assembly {blueprint_id, node_id=Earth pad, packed:true} -> PayloadKit; cash builds only on Earth, scaled by manufacturing_cost_mult (actions.txt:151).
3) launch_transit {assembly_id, destination_node, launch_azimuth_deg, kits:[kit]} (actions.txt:165-168) within the 13.5 t LEO class (quickstart.txt:157); 4 launches/tick cap (actions.txt:34).
4) deploy_kit {kit_id} (actions.txt:152).
5) upload_site_autonomy {name, source}, then bind_site_autonomy {assembly_id, program_id} (actions.txt:136-137; flight-vm.txt:20).
6) Power: solar modules, or subscribe_power_grid {target_node, provider_assembly_id, max_kw, max_price_per_kwh} to a public beamer (actions.txt:189); set_utility_tariff if selling (actions.txt:187).
7) set_policy {assembly_id, duty_cycle?, recipe?, enabled?} (actions.txt:172; flight-vm.txt:74).
Documented costs: pad $650k (actions.txt:143); fuel ~$0.66M at tariff prices plus LCH4 [CATALOG] (FLIGHT_ECONOMICS.md:61-76); power $0.85/kWh example (actions.txt:88). Module mass, power, heat rejection and build cost are [CATALOG] (actions.txt:49).

3. CONTROL-PLANE GAPS
control/ has launch_transit, spot_trade, refuel_assembly, upload/bind_flight_software, credit, market orders, listings, pad tariff, earth_surface_transfer and Earth return. Missing for compute: register_blueprint, design_parametric_vehicle (new launcher), deploy_kit, repack_assembly, upload_site_autonomy, bind_site_autonomy, set_policy, subscribe_power_grid, set_utility_tariff. build_assembly and submit_rfp_bid are in progress per the brief, not in this checkout.

4. RISKS / ORGANIZER OR CATALOG CHECKS
Exact modules[] schema and frame choice; whether compute must be orbital and revenue is cash-settled per tick; pass duty cycle; power/thermal sizing (180 kWe, eclipse battery, radiator area); kit mass/volume and whether a second launcher is needed after first orbit; whether compute has a recipe; site-autonomy HITL ($750/run, quickstart.txt:110); Q_world crowding; match-day build costs; 80-blueprint cap (actions.txt:32).

5. MINIMAL PLAN
Assume a fueled starter-class launcher at Earth. Six new action kinds: register_blueprint, build_assembly (packed kit), deploy_kit, upload_site_autonomy, bind_site_autonomy, set_policy; plus existing spot_trade/refuel/launch_transit. Revenue can start by ~tick 300-500, before 2,000, if module costs fit.
NEV: one cluster from tick 2,000 = 8,080 ticks. At 10% pass duty, Q_world=4.5: 8,080*2,702*0.10 = $2.18M; 50% duty $10.9M; continuous $21.8M. With rivals adding 45 PFLOP (Q_world=49.5), multiply by 0.737: $1.61M / $8.0M / $16.1M. Add +0.10x build cost net (1.10x active), subtract ~$0.75M fuel and credit interest. Assumes one cluster, no RUD, full downlink during passes.
