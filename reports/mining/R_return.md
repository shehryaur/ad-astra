# R — Earth-return capsule: result (PASS on the stand ×4 in a row, $10,000 spent, tick ~4480)

**Verdict.** `ret_cap_v3` (bp-42676, dry 5.3 t, 4.0 t methalox, $42,318) + `flight_sw/reentry_v2.py` lands 8.0 t at our 1,240 m pad at
2.4–3.2 m/s: 3 passes at the LEO entry state (8,010 m/s, −3.5°, up to 2.4 t left-over propellant) and 1 at 11,000 m/s, −6.0°. Ablator left
82–87 % (LEO) / 52 % (lunar); peak 5.7 g of 14.5. Deorbit burn, landing node and cargo provenance are untested (live flight only).

## 1. Rules (V = verified on the stand or from receipts, A = assumed)
- V Success means: no burn-through, peak ≤ 14.5 g, no skip-out, touchdown ≤ 8.0 m/s. A **hard impact is a RUD** (R1: 8.56 m/s, the vehicle is lost).
- V Stand = home pad (h_asl = alt + 1,240 m, v_rot 465.1·cos 23.7°); entry 110 km, 8,010 m/s inertial, −3.5° = our live t629 deorbit
  (flt-37183). Telemetry capped at 60 samples (0–590 s).
- V **Chutes alone are not enough at Alice Springs.** The server deploys a drogue at ~10.1 km AGL (CdA ≈ 100·(D/4)^1.9 m²)
  and a main at ~2.7 km AGL (CdA ≈ 3,143 m², about constant in D, inflating over ~50 s). Then v_td = √(2mg/(ρ·CdA)) with ρ = 1.063 at
  the pad: **13.0 t gives 8.56 m/s**. Chute-only limit ≈ 11.3 t at Alice Springs, ≈ 13 t at sea level. The "14 t" in the docs is
  an upper cap, not a pass guarantee. R1's diagnostic asked for "sea-level landing engines (ε ≤ 24) … TWR ≥ 1.1".
- V Throttle in atmospheric_reentry gives **retrograde** thrust (R3/R5: speed −130 m/s per 10 s while burning at entry) with the
  docs' backpressure η. A terminal retro burn under the main lands at ~2.5 m/s using ~0.1 t.
- V Lift: effective L/D = 0.50 at lift_to_drag 0.65 (cap or ×0.77; L/D costs no mass). g_load = √(D² + L²) incl. out-of-plane lift.
- V Heating/ablation exactly as the docs (R_n 0.45 D); twin peak heat ±0.01 %. Under chutes bank_deg beacons 100·ablator/ablator₀.
- V Design masses (11 free receipts): chutes +0.4–0.5 t, heatshield ≈ 0.025·D² + ablator, cargo_capacity +0.033 t/t; stand mass ≈ receipt −0.1 t.
- V Packed parametric kits (moon_pf1 t3765, design × 0.97), deploy_kit + refuel_assembly from node stock at leo_freeflyer (t3770)
  all work; orbital launch_transit receipts print Δv and propellant (trn-40837).
- V Deorbit propellant comes out of the vehicle's own tanks before the entry interface (t629: 3.40 → 1.00 t, then entry at 14.9 t).
  INFERRED ≈ 500–700 m/s. v3 carries **≈ 900 m/s** at 8 t of cargo (Isp 360.6 s, ε 20) and burns any excess retrograde in the
  entry until it is ≤ 13.7 t.
- A launch_transit from leo_freeflyer with `destination_node:"earth_alice_springs"` (a catalog node) lands at the pad and puts the
  cargo into that pad's inventory with off-Earth provenance (SKILL: "physically returned provenance-backed … exports").
  Fallback node: `earth` ("Earth Orbital Spaceport", market hub). A bad destination is a free 400.
- A Single-use for costing (after landing it is an idle assembly at the pad; repack/relaunch unproven).
- A Sale: `spot_trade` delta < 0 at the pad; rare_metals supply 0 now, so 8 t clears near base ($58.5k refined_rare, $92k thorium_isotopes).

## 2. Design (submitted, free): bp-42676 `ret_cap_v3`
```
{"kind":"design_parametric_vehicle","name":"ret_cap_v3","frame":"frame_orbital","cargo_capacity_t":8.5,
 "stages":[{"name":"RV3-S1","propellant":"methalox","propellant_mass_t":4.0,"engine_count":1,"thrust_per_engine_kn":200.0,
            "nozzle_expansion_ratio":20.0,"reusable":false,"dry_mass_t":0.0}],
 "heatshield":{"diameter_m":5.0,"ablator_mass_t":0.35,"lift_to_drag":0.65,"has_chutes":true}}
```
- Sea-level engine (ε 20, 200 kN, 1-atm TWR 1.26–1.29) for the terminal burn. Ablator 0.35 t covers lunar entry (52 % left); LEO-only
  would pass with 0.2 t. 5.3 + 8 + 4 = 17.3 t on the 23.6 t lifter. Deletable probes: bp-41581/2/3, 41764–7, 41907 (v1), 42422 (v2, passed R2–R4).

## 3. Program: flight_sw/reentry_v2.py (lint OK; telem.get with fallbacks; only v18.3 schema keys)
aoa 30° for maximum drag and lift. Bank tracks an altitude-rate reference, with a skip guard and full lift-up above 6 g. Excess
propellant is burned retrograde above 40 km until the mass is ≤ chute_max − 0.3 t, keeping 0.12 t in reserve. Under chutes: aoa 0;
below 400 m the program uses a look-ahead retro law to reach 3 m/s at 1 m, and keeps a hover throttle once lit. Twin dispersion
sweep (atm ±1.5 %, thrust ±3 %, entry −2.5…−6.5°, 8 / 11 km/s, left-over 0.2–4 t, cargo 6/8 t, main-chute D-scaling 0 / 0.5): 480/480 pass,
touchdown ≤ 5 m/s, ablator ≥ 30 %, landed mass ≤ 14 t.
Twin: `runs/swarm/mining/reentry_twin_R.py` (R1 replay: altitude to 0.1 m through 400 s, touchdown 8.569 vs 8.559 m/s).

## 4. Stand runs (5 of 6; $2,000 each; no retries; stand_R_<n>.json)
| n | blueprint | cargo | left-over prop | entry | result | td | peak g / heat | ablator left |
|---|---|---|---|---|---|---|---|---|
| 1 | v1 bp-41907 (ε60, D4) | 8.0 | 0.15 | 8,010 / −3.5 | **RUD hard impact** (chutes only) | 8.56 | 5.55 / 897 k | 82 % |
| 2 | v2 bp-42422 | 8.0 | 0.30 | 8,010 / −3.5 | success | 3.22 | 5.55 / 653 k | 82 % |
| 3 | v2, seed 7 | 8.0 | 1.50 (burn-off) | 8,010 / −3.5 | success | 2.55 | 5.57 / 649 k | 85 % |
| 4 | v2 | 8.0 | 0.30 | **11,000 / −6.0** | success | 3.15 | 5.65 / 1,879 k | 52 % |
| 5 | **v3 bp-42676**, seed 11 | 8.0 | 2.40 (burn-off) | 8,010 / −3.5 | success | 2.40 | 5.59 / 628 k | 86 % |
Spent **$10,000**. Twin predictions before each run: td ±0.6 m/s, ablator and peak g/heat to the digit.

## 5. Cost per tonne returned (8 t per capsule)
Capsule kit $42,318 × 0.97 = **$41.0k**. Methalox 3.12 t LOX + 0.88 t LCH4 ≈ **$0.8k**. Lift: 9.3 t of a lifter_x2 flight
(≈ $280k / 23.5 t = $11.9k/t) ≈ **$110.7k**. Total **≈ $152k per capsule ≈ $19k per tonne**; ≈ $14k/t if the capsule can be
repacked and reused (A). Revenue for 8 t: refined_rare ≈ $460k, thorium_isotopes ≈ $725k. Two capsules per lifter fit (18.6 t).

## 6. Ground commands for one return flight (in order; the lifter steps are the proven fly_x2 path)
```
1 {"kind":"build_assembly","blueprint_id":"bp-42676","node_id":"earth_alice_springs","packed":true,"label":"retcap-1"}
2 {"kind":"spot_trade","node_id":"earth_alice_springs","commodity":"lox","delta_tonnes":3.12}, same for "lch4" 0.88
3 lifter_x2 build / refuel / bind ascent as usual, then
  {"kind":"launch_transit","assembly_id":"<lifter>","destination_node":"leo_freeflyer","launch_azimuth_deg":73.691,
   "kits":["retcap-1"],"cargo":{"lox":3.12,"lch4":0.88}}
4 at leo_freeflyer, one batch (as pf1 did t3770):
  {"kind":"deploy_kit","kit_id":"retcap-1","label":"retcap-1"}, {"kind":"refuel_assembly","assembly_id":"retcap-1","lox_tonnes":3.12,"lch4_tonnes":0.88},
  {"kind":"upload_flight_software","name":"reentry_v2","phase":"atmospheric_reentry","source":"<flight_sw/reentry_v2.py>"}
5 {"kind":"bind_flight_software","assembly_id":"retcap-1","phase":"atmospheric_reentry","program_id":"reentry_v2"}
6 (refined_rare / thorium_isotopes must be in our leo_freeflyer inventory)
  {"kind":"launch_transit","assembly_id":"retcap-1","destination_node":"earth_alice_springs","cargo":{"refined_rare":8.0},
   "entry_fpa_deg":-3.5,"tof_hours":1.0}
   (if rejected 400: same with "destination_node":"earth")
7 after flight_playback success and the cargo shows in pad inventory: {"kind":"spot_trade","node_id":"earth_alice_springs","commodity":"refined_rare","delta_tonnes":-8.0}
```
Steps 4–6 should run within a few ticks: methalox ullage warnings appear on cryo vehicles that wait (pf1 t3771+).

## 7. Unproven until a live flight
1. Whether launch_transit accepts an earth_* / `earth` destination from orbit, and the Δv it charges (read it in the receipt;
   v3 has ~900 m/s at 8 t of cargo). 2. The live entry state: t629 matched the stand default, but the entry_fpa_deg we send
   and a lighter or heavier capsule could change it. The twin passes −2.5…−6.5°. 3. Cargo survives and lands in the pad inventory
   with export provenance, and sells at the export price rather than the 0.5× scrap price. 4. Live wind / dispersion at the
   pad (stand seeds 7 and 11 passed). 5. Capsule reuse. 6. Direct Moon→Earth: reentry is qualified (R4); the capsule's Δv
   from LLO is not sized.
No /v1/catalog, /state or /telemetry calls. Actions: 6 free design batches (11 blueprints) and 5 stand runs only.
