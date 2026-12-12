# mining.md — lunar rare-earth programme (research child, data to tick ~3,310)

Status: mining is a GO by user decision; this file is the fastest safe route. **V** = verified (source), **A** = assumed.
No game actions, no spend, no `/v1/catalog`, no `/state`. Free reads: `/SKILL.md`, `/v1/schema`, `/v1/rfps` ×2, `/v1/leaderboard` ×2,
`/v1/market/macro` ×2, `/v1/market/orderbook` ×2, `/v1/p2p/listings`, `/v1/comms`, `/v1/health` ×1. Scratch + sims: `runs/swarm/mining/*.py`.
**Verdict:** go in stages. $2k now, about $0.4M at risk until the pathfinder has landed and measured the ore, about $2.7M to the
first tonne in LEO. The first tonne must reach leo_freeflyer by about **tick 8,900** for the programme to repay itself (§9).

## 0. Three facts that shape everything
- **Nobody knows where the ore is. V:** catalog nodes carry no deposits (docs: "zero deposits/quirks", Fog of War); our DB has 204
  `assay_discovery` rows, all Earth pads, all empty; `geoscan_cells` has 0 rows. Only hints: the protocol's example scan cell near
  Shackleton (rare_earths 0.004, water_ice 0.062) and a bolide event "+0.15 rare_earths grade". Grade is unknown within a factor of 50.
- **Only the Moon is fast enough. V (our `astro/` Kepler + Lambert, which reproduce server state vectors to < 1 km for LEO nodes and
  NEAs at 15 cached ticks):** leo_freeflyer → llo_depot costs **3.90 km/s** in the best windows, 96–164 h = **11–19 ticks**.
  NEAs take 580–1,670 ticks one way (Ryugu 4.5 km/s, arrive t5240; Apophis 6.0 km/s, arrive t5453, product back at Earth t6372 at best).
- **Landed mass is 16 % of LEO mass. V arithmetic** (rocket equation, hydrolox Isp 473 s at ε 120, docs dry-mass formula, which
  reproduces lifter_x2: 43.12 t vs receipt 43.1 t). Each x2 flight puts 23.6 t + 3.4 t of residual hydrolox in LEO (V, 6 flights).

## 1. Site
- **Primary: `malapert_ridge`** (lat −86.0, lon 2.9). V catalog: `high_illumination`, solar_flux 0.95 (best lit lunar node), ambient
  220 K, g 1.622, airless; touchdown limit 7.5 m/s, slope limit 28° (V docs). Near side: cos(lat)·cos(lon) = +0.07 > −0.05, so no blackout.
- It lies under `llo_depot` (100 km, inc 89.2°, period 1.96 h: V catalog), so every tick offers a descent and a catapult shot (A).
- Backup: `shackleton_rim` (flux 0.63, 210 K; doc example assay water_ice 0.058). Not `shackleton_crater` (40 K, flux 0: needs
  nuclear power). Not the equatorial/mare nodes (`standard_lunar`: 41 lit / 41 dark ticks, V `lunar_cycle_ticks` 82) unless forced.
- **The final site is chosen by scan, not by this file.** The pathfinder scans from LLO; land-anywhere targeting
  (`target_body/lat/lon`, V docs) lets us take the best cell: rare_earths highest, slope < 15°, boulder_hazard < 0.3.
- If the polar swathes show rare_earths < 0.02, scan the near-side KREEP region (about lat +20, lon −40: A, real-world geology)
  and accept half output from the 41-tick night.

## 2. Hardware (catalog `modules[]` mass / import_cost × 0.97; all V unless marked)
| item | build | mass | cost | notes |
|---|---|---|---|---|
| `moon_pf1` pathfinder | frame_orbital + 20 t hydrolox stage (3 × 12 kN) + sensor_suite + 40 m² solar + 8 m² radiator | dry ≈ 7.0 t (A) | ≈ $95k (A) | free design receipt gives both; 20 t prop → 6.2 km/s |
| `mine_rig_m` | frame_mobile + extractor + processor + 2 solar_array + radiator + mass_driver | 14.8 t | $168.8k | draw 137 kW vs 228 kW at flux 0.95; heat 121 vs reject 192 kW |
| `moon_lander_l2` | frame_orbital + 70 t hydrolox stage (4 × 35 kN), cargo 16 t | dry ≈ 9.5 t (A) | ≈ $130k (A) | lands 14.8 t with 8 % Δv margin |
| `moon_tug_t1` | frame_orbital + 64 t hydrolox stage (1 × 60 kN) + heatshield module, cargo 8 t | dry ≈ 10.0 t (A) | ≈ $120k (A) | LLO → LEO with 5 t, propulsive |
- Output (A formula: extractor 2.4 t/tick × grade; processor one 1.6 → 0.48 t batch per tick; warm-up 0.38 → 1.12, V constants):
  refined_rare = min(0.48, 0.72 × grade) t/tick. Grade 0.02 → 0.014 (1 t per 70 ticks); 0.05 → 0.036 (28 ticks); 0.15 → 0.108 (9 ticks).
- Export: `fire_mass_driver` to `llo_depot`, 0 propellant, ≈ 600–630 kWh per tonne at 1.63–1.68 km/s (V formula, A speed);
  the rig stores 365 kWh, so about 0.5 t per shot, one shot per tick from surplus power.

## 3. Staged plan (ticks are game mechanics only; engineering time is the real limit — see §5)
| stage | what flies | proves / gate | ticks | cash |
|---|---|---|---|---|
| **0** now | nothing: free designs, twin, one $2,000 stand | G0: design receipts within limits; stand lands ≤ 5 m/s with ≥ 10 % fuel | — | **$2k** (≤ $10k with re-runs) |
| **1** pathfinder | 1 × x2: `moon_pf1` kit 7.0 t + 16.6 t LOX/LH2 cargo; top up with the stage's 3.4 t residual | kit-packed vehicle, refuel in orbit, transfer with our `tof_hours`, LLO capture, scans + downlink, live powered descent, surface survival. **G1:** landed, health ≥ 0.9, and a cell with rare_earths ≥ 0.02 | launch 5 + window 0–110 (typ. 35) + transit 11–19 + scans 6–12 + descent 1 = **≈ 45–150** | **≈ $390k** |
| **2** mine (build the kits on Earth during stage 1, they keep their value stowed; launch only after G1) | 4 × x2: lander 9.5 t + rig 14.8 t + 70 t propellant (13 t surplus goes to the tug) | **G2:** rig deployed, `dep_rare_earths` > 0, `inv_refined_rare` rising at ≥ 0.01 t/tick for 20 ticks | 4 launches 12–20 (timed to a window) + transit 11–19 + deploy 2 + first tonne 9–70 = **≈ 40–150** | **≈ $1.44M** |
| **3** haul (tug leaves LEO with stage 2) | 2.3–2.7 × x2: tug 10 t + 54–62 t propellant | first shot caught at `llo_depot`; **G3:** first ≥ 1 t of refined_rare in `leo_freeflyer` inventory | shot 1 + window ≤ 42 + transit 11–19 = **≈ 15–65** | **≈ $0.89M** |
| **4** use | yard kit (owned) + avionics + silicon on 1 × x2 | semis recipe yields; first beam satellite earns | ≈ 30 | ≈ $0.45M |
- **Earliest first tonne at leo_freeflyer: stage 0 + about 100–365 ticks.** Total cash to that point **≈ $2.7M** (range $2.3–3.3M).
- Stage-1 loading: 16.6 t cargo = 14.2 t LOX + 2.4 t LH2, `refuel_assembly` into `moon_pf1` in the arrival tick, then
  `transfer_propellant` of the launcher's 3.4 t residual, then scrap the launcher. A: `scan_surface_swathe` works from LLO;
  if it only works on the surface, the pathfinder lands at Malapert and reads that one site (`dep_*` telemetry, survey level per 6 ticks).
- Windows, if the server honours orbital phase (V our planner: `porkchop_moon.py`, `windows.py`, `windows2.py`; A that the server
  does): outbound below 4.02 km/s at ticks 3457, 3500, 3612, 3650, 3805, 3843, 3993, 4036; at ≤ 4.3 km/s also 3350, 3424, 3462,
  3617, 3655, 3693, 3762 (28 ticks in 1,000, longest gap 112). Return ≤ 4.3 km/s about every 38 ticks (3364, 3401, 3441, 3476,
  3517, 3552, 3592 …); below 4.02 km/s only 3592, 3704, 4235. Vehicles have 8 % Δv margin at 3.9 km/s and ~1.5 % at 4.3 km/s:
  use the cheap windows for the loaded lander. The stage-1 receipt tells us the server's real Δv rule.
- Stage 1 is deliberately one flight and no cargo of value. It exercises every new phase except the catapult and the return leg;
  those are first run with the first half-tonne, not with a full load.
- What stage 1 will also flush out ("stuff like the atmosphere"): LH2 boil-off 0.22 %/tick (V catalog); command queueing outside a
  pass (the Moon is in our dish cone about 65 % of ticks, A); llo_depot debris 0.97 t / 4.3 % risk (V catalog t1808: bind an
  evading site program on arrival); LLO sunlit fraction 0.60 (V docs); real slope and boulder hazard; landing-plume wear 0.035
  (V catalog `plume_ejecta_base_wear`: land the mine ≥ one cell away from the pathfinder or add a `landing_pad`); night and freeze < 218 K.

## 4. STAGE 0 — do now ($0)
One batch, all free (design and registration cost nothing; receipts print dry mass and cost):
```
{"actions":[
 {"kind":"design_parametric_vehicle","name":"moon_pf1","frame":"frame_orbital","cargo_capacity_t":1.0,
  "stages":[{"name":"PF-S1","propellant":"hydrolox","propellant_mass_t":20.0,"engine_count":3,"thrust_per_engine_kn":12.0,"nozzle_expansion_ratio":120.0,"reusable":false,"dry_mass_t":0.0}],
  "modules":["sensor_suite"],"solar_area_m2":40.0,"radiator_area_m2":8.0},
 {"kind":"design_parametric_vehicle","name":"moon_lander_l2","frame":"frame_orbital","cargo_capacity_t":16.0,
  "stages":[{"name":"L2-S1","propellant":"hydrolox","propellant_mass_t":70.0,"engine_count":4,"thrust_per_engine_kn":35.0,"nozzle_expansion_ratio":120.0,"reusable":false,"dry_mass_t":0.0}],
  "solar_area_m2":20.0,"radiator_area_m2":8.0},
 {"kind":"design_parametric_vehicle","name":"moon_tug_t1","frame":"frame_orbital","cargo_capacity_t":8.0,
  "stages":[{"name":"T1-S1","propellant":"hydrolox","propellant_mass_t":64.0,"engine_count":1,"thrust_per_engine_kn":60.0,"nozzle_expansion_ratio":120.0,"reusable":false,"dry_mass_t":0.0}],
  "modules":["heatshield"],"solar_area_m2":20.0,"radiator_area_m2":8.0},
 {"kind":"register_blueprint","name":"mine_rig_m","frame":"frame_mobile","modules":["extractor","processor","solar_array","solar_array","radiator","mass_driver"]},
 {"kind":"register_blueprint","name":"mine_rig_s","frame":"frame_static","modules":["extractor","processor","solar_array","solar_array","radiator","mass_driver","battery_bank"]}],
 "idempotency_key":"mine-s0-designs-01"}
```
Pass (G0a): each receipt says "Earth/Orbital" (not vacuum-only); `moon_pf1` dry ≤ 7.3 t; `moon_lander_l2` dry ≤ 10.0 t;
`moon_tug_t1` dry ≤ 10.5 t; both rigs registered (`mine_rig_m` is preferred, 14.8 t; `mine_rig_s` is 18.6 t and needs a 5th flight).
If `moon_pf1` is heavier, drop `radiator_area_m2`, then cut `solar_area_m2` to 20. If frame_orbital is refused with a stage, retry `frame_launcher`.
Then one **$2,000** stand run, after the `moon_pf1` receipt (the body is ready as a file; the script passes `tools/lint_vm.py`):
```
POST /v1/company/test-stand/flight      body = runs/swarm/mining/stand_descent_pf1.json, which is:
{"blueprint_id":"moon_pf1","phase":"powered_descent","body_node_id":"malapert_ridge","payload_mass_t":0.0,
 "fuel_fraction":0.22,"script":"<contents of runs/swarm/mining/descent_v0.py>"}
```
Pass (G0b): outcome success; touchdown ≤ 5.0 m/s (limit 7.5); ≥ 10 % of the loaded fuel left; no slope RUD. Whatever the
outcome, save the returned telemetry: its first sample gives the server's starting altitude and velocity, which nobody knows yet.
`fuel_fraction` 0.22 = fuel left after a 4.0 km/s transfer (4.4 of 20 t; by coincidence also 15.4 of 70 t for the lander).
- Local twin (V `descent_twin.py`, docs' airless equations, RK4 0.5 s, 9 thrust dispersions each): `descent_v0.py` lands 45/45 for
  `moon_pf1` (2.6–3.3 m/s, 12–15 % fuel left) and 45/45 for the loaded lander (2.9–3.9 m/s, 13–16 % left) from five **assumed**
  starts: 15 km periapsis, 100 km circular, 15 km circular, 30 km at −40 m/s, 50 km at −80 m/s. Descent uses ≈ 1.87 km/s.
- If the stand fails, read the trace, fix in the twin, re-run (≤ 4 more runs). Then `stand_descent_l2.json` (lander + 14.8 t) once: $2,000.
First paid step after G0: `build_assembly` of `moon_pf1` with `packed:true` (≈ $95k). If a parametric vehicle cannot be packed
as a kit the action fails for free, and the plan changes to a launcher whose third stage is the lander (tell me).

## 5. Work packages to start in parallel now (one agent each)
- **A. Descent GNC + airless twin.** Own `runs/swarm/mining/descent_v0.py` (deorbit to a 13 km periapsis, coast, full-thrust
  braking with a vertical-speed profile, then engine-out terminal descent at 1.5 m/s) and `descent_twin.py`; move them to
  `flight_sw/moon_descent.py` and `sim/`. Calibrate the twin's start state, slope and `divert_cmd_ms` handling from the G0b trace;
  add seeded slope/boulder cases and the docs' 4,000 ops/step check (`harness/vm_budget.py`). Deliver 20/20 landings ≤ 4 m/s for
  both `moon_pf1` (7 t dry) and `moon_lander_l2` (24 t landed), then upload and bind. No lunar ascent program is needed (export is by catapult).
- **B. Transfer planner.** Turn `runs/swarm/mining/porkchop_moon.py` + `windows.py` into `tools/moon_transfer.py`: given the
  current tick, print the next departure ticks and `tof_hours` for leo_freeflyer → llo_depot and back, with Δv, for thresholds 4.0
  and 4.3 km/s. Moon elements are fitted in `moon_elements.json` (rms 50 km over ticks 31–1808); server frame = our Kepler
  frame with (x, y, z) → (x, z, −y) (V `frames.py`). Add the action builder: `launch_transit` with `destination_node`,
  `tof_hours`, `cargo`, `kits`, posted one tick before departure. After the first live receipt, fit the server's Δv model
  (does LEO phase matter? is the capture an Oberth burn at 1,837.4 km?).
- **C. Mine site autonomy.** Write `flight_sw/site_mine_v1.py` (`step_site`, ≤ 2,400 ops/tick): `extract_target: "rare_earths"`,
  `recipe: "refine_rare_earths"`, duty from the power balance (137 kW full draw), `drill_rpm` held inside `drill_bit_temp_k` /
  `auger_glaze_mm` / `auger_motor_amps` limits with `bakeout_kw` and `purge_valve_open`, `eds_dust_sweep_kw` on `solar_dust_coat`,
  `heater_kw` to stay above 238 K in the dark, hibernate on `ticks_to_lighting_change`, `evade_conjunction` for the LLO craft.
  Qualify on the $750 autonomy stand (`lunar_night`, `silica_glaze`; 72 ticks; health ≥ 0.95, no VmError). Plus a 20-line pathfinder program.
- **D. LEO assembly and haul operations.** Control-plane missions for: several x2 flights to one stack (`deploy_kit`,
  `refuel_assembly` from node inventory in the arrival tick so storage never fills, `transfer_propellant` from each spent upper
  stage, then `scrap_assembly` it); `scan_surface_swathe` and geoscan ingestion into `geoscan_cells`; `fire_mass_driver` to
  `llo_depot` every tick the rig holds ≥ 0.4 t; tug round trip. Two free probes to script: `fire_mass_driver` with
  `destination_node: "leo_freeflyer"` (if accepted, no tug is needed at all) and a tug return with the heatshield (catalog
  `atmosphere_aerobrake_max` 0.6 at leo_freeflyer; if it cuts the 3.07 km/s capture by 60 %, propellant per trip halves: 54 → 27 t).
- **E. Consumer side.** Fly the yard kit, prove `fabricate_zero_g_semiconductors` and the vacuum build (see diversify_beam.md),
  so metal is used the tick it arrives. Independent of A–D.

## 6. Shipyard and power satellites near the mine? No — haul the metal.
- `solar_power_transmitter` pays only from Earth orbital shells: coupling geo 1.00, meo/sso 0.88, LEO 0.62 (V docs). Lunar orbit is not listed.
- A satellite built at LLO (Bluehats' public yard asm-38083 is there, $5,500/t: V `/v1/rfps` t3094) would need its 21 t of parts
  and 4.8 t of avionics hauled out from Earth and its own 27.8 t hauled back. Refined metal is 4.1 t per six-transmitter satellite.
- Later: lunar metal reaches `geo_ring` for ≈ 1.9–2.1 km/s (A, classical) vs 3.9 km/s to LEO, and a transmitter there makes ≈ 2.7× the MWh (1.00 × ~0.98 vs 0.62 × 0.59).

## 7. Shortcuts checked
- **Sellers. V:** no refined_rare or rare_earths order, listing or broadcast exists (orderbook t3094: our bid ord-38988, 4 t at
  $80k, is the only refined_rare order; 49 listings, none for it; comms empty). World `rare_metals` supply is 0.0 at t3094.
- **co-36912 (8090 Inc)** holds both awards (thorium $980k by t9560; refined_rare $631.8k by t6000; bonds $161k) and has delivered
  nothing; NEV fell $4.16M → $2.94M, assets $1.2M → $0.61M. No evidence of a working source (V leaderboard t3148, intel.jsonl).
- **Bluehats** listed its llo_depot yard at t1701, about 1,100 ticks after its first assets; its asset value has been flat at
  $1.27–1.34M for 1,400 ticks since. So reaching lunar orbit took a competent team ~1,100 ticks, and nobody has mined in 3,100.
- `commission_shipyard_build` uses *our* co-located BOM (V docs): it saves a yard, not the metal. No public yard is left at leo_freeflyer.
- **Price worth paying:** a tonne at leo_freeflyer replaces about $200k of Earth-built hardware (A), so bids up to ~$150k/t are
  sound; delivered on an Earth pad (`transfer_cargo`, provenance kept) it is worth the same minus $12k/t lift. Raise the bid.
- **RFPs/consortiums. V:** all ten tenders *buy* deliveries to Earth; none supplies material; 0 consortiums. `wave_rfp_2400`
  shows refined_rare tenders recur at $63–79k/t: a second outlet once we have a source and a reentry path.
- **Likely open door, not yet tried (INFERRED):** `vacuum_only` flipped between 480 kW (compute_v3b: false) and 840 kW solar
  (beam_v1: true) in our own blueprints (V snapshot t2666). A one-transmitter kit (420 kW; frame_orbital + transmitter + radiator,
  7.8 t, $107.7k) should therefore be Earth-buildable for cash, like compute kits, with no refined_rare. 55 MWh/tick is being sold
  by rivals with zero rare-metal supply in the world. Free probe: register it and `build_assembly … packed:true` (fails free, or
  costs $108k for a usable test satellite). This does not replace mining (six per frame is 3× cheaper per MWh) but it earns sooner.

## 8. Risks, ranked
1. **Grade.** Unknown; below ~0.02 the rig makes under 1 t per 70 ticks. Stage 1 exists to measure it before $2.3M more is spent.
2. **Powered descent is new to us**; booster landing and reentry have never succeeded live. The twin's 45/45 rests on assumed starts. Mitigation: G0b, package A, stage 1.
3. **Transfer model and windows** (phase sensitivity, capture rule, LH2 loss) — settled by the first receipt; keep 8 % Δv margin.
4. **Unproven actions:** packing a parametric vehicle as a kit, `refuel_assembly` in orbit, `fire_mass_driver` custody at
   llo_depot, node storage limits, mass_driver on a mobile frame. Each fails for free or is seen in stage 1.
5. **Return haul cost:** 54 t of propellant per 5 t propulsive (≈ $130k/t), 27 t if aerobraking works (≈ $64k/t).
6. **Time.** 6,770 ticks remain; each agent work package is realistically 250–700 ticks. Run A–E in parallel from now.

## 9. Break-even and my assessment
- A tonne in LEO feeds 1.46 transmitters ≈ $665/tick gross at today's $376/MWh (A: 0.686 t per transmitter incl. home-grown
  semis; 1.33 MWh/tick each; mechanism unproven, see diversify_beam.md) and costs $64–130k to haul plus ≈ $90k of other BOM.
- With $2.7M sunk and steady delivery after the first tonne, repayment takes about 910 ticks at grade 0.05, 1,150 at 0.02 and
  2,040 at 0.004 (A, `breakeven.py`). So the first tonne must be in LEO by **tick ≈ 9,170 / 8,930 / 8,040**.
- Honest odds: ten links are new to us, and the two teams ahead of us (Bluehats in LLO since t1701, 8090 Inc with the tenders)
  have produced nothing. I put a first tonne by tick 5,000 at roughly one in four (judgement, A). The gates keep the loss to
  ≈ $0.4M if the ore or the landing fails; do not launch stage 2 ($1.44M) before G1, and run the one-transmitter kit probe (§7) as the hedge.
