# B_transfer.md: LEO ↔ LLO transfer planner (work package B). Server tick 3446 at start, 3760 at the end (1 tick ≈ 2.5 s)
Tool: `uv run -q python -m tools.moon_transfer --tick <T|now> [--from --to --max-dv 4.3 --horizon 400 --descent 2400 --assembly X
--cargo lox=..,lh2=.. --kits a,b]`, `--validate`, `--calibrate receipt.txt|- --depart-tick T --tof H [--vehicle moon_pf1]`. 7 s per scan.
Outputs: `B_out_t3400.txt`, `B_out_t3446.txt`. $0; one read each of /v1/health, /v1/schema, /SKILL.md (`B_cache/`); no catalog/state, no actions.

## 1. Ephemeris check: VERIFIED exact against all 15 cached catalogs (ticks 31, 874, 931–1051, 3288)
- Worst position error over all 15 ticks: Moon centre 2e-8 km, leo_freeflyer 1.4e-8 km, llo_depot 2.2e-8 km, lunar_gateway 1.4e-8 km.
  Velocity error < 0.001 m/s. "Truth" is built only from the catalog's own numbers: Earth centre from `earth_dist_km`, Moon centre from a
  sphere fit through the 7 lunar surface nodes. Server (x, y, z) = our (X, Z, −Y), confirming frames.py. New facts, all VERIFIED: (a) The catalog has no Moon orbit. The `moon` node is a surface point (lat 0, lon 0, facing Earth). That is why the old fit
  (`moon_elements.json`, a = 382,645 km, rms 50 km) is short by 1,737 km. The real orbit is a 384,400 km, e 0.0549, with the gateway's
  angles: inc 5.145, RAAN 125.08, argp 318.15, M0 135.27, T 655.728 h.
  (b) lunar_gateway = 0.849 × the Moon's state (eml2_halo 1.1557 ×); its own a = 326,400 km is unused. (c) Positions use the
  published period but velocities the real body mu (else 2–5 m/s off). (d) Earth's helio orbit is J2000 (1.00000261 AU, e 0.01671123), exact.

## 2. Transfer model: what comes from the docs and what is our assumption
- DOCS: Lambert is evaluated at (depart_sim_hours, our tof_hours); there is an ejection burn and a capture burn; Oberth
  dv = √(v∞² + 2μ/r) − √(μ/r) from a circular orbit; Tsiolkovsky; hydrolox Isp = 455 × 1.04 = 473.2 s at ε 120. Moon parking
  altitude is 100 km, which equals llo_depot's a = 1,837.4 km. `hohmann` is an alias of `lambert`, so the tool sends `"transfer_mode":"lambert"`.
- ASSUMED, primary model "node": Lambert about Earth, from the LEO node's own position (its phase at departure counts) to the
  Moon's centre, prograde. Earth-side burn = |v_lambert − v_node|. Moon-side burn = Oberth at 1,837.4 km. Departure =
  execution tick × 8.64 h, so the action is posted during tick T−1. Arrival tick = ceil(T + tof/8.64).
- Alternatives printed for calibration: "oberth_both" (Earth side also Oberth, +≈480 m/s); "helio" (literal interplanetary patched conic:
  Lambert about the Sun between the nodes, v∞ vs Earth/Moon, Oberth both ends; phase-free, every tick ≈ 4.1–4.4 km/s at 80–200 h).
  The node windows below cost 4.10–4.44 km/s under "helio" (t3510: 4.89), so flying a node window is right under either model.
- Sensitivity under "node": the same tof flown one tick late (or early) costs 10.4–12.7 km/s. Departure ±0.05 h shifts the
  total by −40 to +320 m/s. The 3462 window sits at a 178.7° transfer angle, where Lambert is near-singular: tof +1 h costs 4.92 km/s,
  +2 h costs 11 km/s. 3457 is flatter (±2 h: +35 m/s). Return tof ±0.02 h can add up to +5 km/s (column `robust` = worst case).
- Aerobrake: no doc (docs_snapshot, live docs, SKILL.md, /v1/schema v18.3) defines `atmosphere_aerobrake_max`; only module
  `heatshield.aerobrake_shielding` = 1.0 hints at it. ASSUMED: with a heatshield the leo_freeflyer capture burn is cut by min(0.6, 1.0).
  LH2 boil-off ASSUMED 0.22 %/tick (catalog `lh2_boiloff_per_tick`) of onboard LH2, in transit and while waiting in LLO.

## 3. Windows from tick 3400 (model "node", tof grid 24–200 h, * = 200 h grid edge). Format: depart tick / tof h / eject + capture = total m/s → arrival tick
OUTBOUND leo_freeflyer → llo_depot (≤ 4.3 km/s; 22 in 400 ticks, 10 ≤ 4.0; best in horizon t3655 114.171 h 3,872)
 3419 186.114 3126+845=3971→3441 | 3424 145.145 3344+827=4171→3441 | 3452 200.000* 3336+899=4234→3476 | **3457 163.657 3098+865=3962→3476**
 **3462 120.946 3048+835=3883→3476** | 3467 78.698 3111+877=3988→3477 | 3495 178.674 4286→3516 | 3500 140.561 3190+824=4014→3517
 3505 98.725 3071+842=3913→3517 | 3510 56.941 4267→3517 | 3569 200.000* 4132→3593 | 3607 179.588 3055+877=3932→3628
RETURN llo_depot → leo_freeflyer, propulsive (aerobrake 0.6 total in brackets)
 3400 198.526 871+3070=3941 [2099] | 3401 142.000 4218 [2192] | 3440 194.113 4056 [2141] | 3441 103.893 4024 [2104]
 3475 196.142 4230 [2214] | 3476 89.955 861+3049=3910 [2080] | 3516 91.880 4007 [2109] | 3517 120.110 4108 [2139]
 3552 194.012 870+3071=3940 [2098] | 3553 87.807 4285 [2232] | 3592 180.000 3985 [2106] | 3593 198.562 4113 [2170]
With aerobraking, 66 of 400 return ticks are ≤ 2.5 km/s. **From t3760 (`B_out_now.txt`):** out 3762 152.699 h 4087 | 3767 113.078 h 4298 |
**3800 172.829 h 3886** | 3805 129.873 h 3933 | 3843 107.533 h 3950. Timing: a tick lasts ≈ 2.5 s, so build the JSON early and POST while the server tick is T−1.

## 4. Propellant (Isp 473.2 s, boil-off on, 2 ticks in LLO before descent, D = 2,400 m/s; t = usable propellant left at the end)
| vehicle | best: out 3462 (3,883) / back 3516 (4,007) | typical: out 3500 (4,014) / back 3552 (3,940) | best, if "helio" is right |
|---|---|---|---|
| moon_pf1 6.1 + 20 t, lands | +0.41 t (+292 m/s) | +0.20 t (+147 m/s) | **−0.03 t** |
| moon_lander_l2 9.5 + 70 t + 14.8 t, lands | **−0.71 t (−133 m/s)** | **−1.44 t (−275 m/s)** | **−2.30 t** |
| moon_tug_t1 9.7 + 64 t, LEO→LLO empty, waits, back with 5 t, propulsive | **−1.43 t** (0.43 t LH2 boils off in a 40-tick wait) | **−1.66 t** | **−3.07 t** |
| same tug, aerobrake 0.6 on return | +6.19 t | +5.59 t | +3.73 t |
| same tug, return only, full tanks at llo_depot | +17.4 t | +16.7 t | +15.2 t |
Lander at D = 1,870 (twin): +2.23 / +1.41 / +0.44 t. With 14.8 t aboard L2 needs D ≤ 2,260 / 2,120 m/s; at 2,400 it carries 13.8 / 12.8 t.

## 5. Open questions the first live receipt answers (run `--calibrate` on it)
1. Which tick's LEO phase is used: T, T−1 or T+1? A one-tick error costs 11 km/s. Make the first transfer moon_pf1's, with the action built by the tool.
2. Which model fits: "node", "oberth_both", "helio" or "phase_free"? Is the capture an Oberth burn at 1,837.4 km? Is tof honoured exactly,
   and is the arrival tick the ceiling of T + tof/8.64?
3. Propellant charged at departure or in full? Ejection/capture split? If dv > propellant aboard: free rejection, or stranded?
4. Boil-off in transit/LLO; fast_burn / low_energy; does aerobrake need a heatshield and/or entry_fpa_deg?
5. Landing: does `launch_transit` from llo_depot to malapert_ridge (or target_body/lat/lon) need a tof_hours? If it is rejected, retry with
   `"tof_hours":1.0`. A powered_descent program must be bound first. Departure and capture are impulsive, so no flight
   program is needed for them (A). Docking needs orbital_docking. The rig needs bind_site_autonomy.

## 6. Where mining.md is contradicted (corrected JSON below; not submitted)
- Confirmed: best outbound ≈ 3.9 km/s (3,872–3,886), the outbound window list, pf1's fuel_fraction 0.22 (0.23).
- Wrong: "8 % Δv margin at 3.9 km/s" is true only at D ≈ 1.87 km/s. At D = 2.4 km/s the loaded lander is short in every window.
- Wrong: "Return below 4.02 km/s only at 3592, 3704, 4235". With tof 24–200 h there are also 3400, 3476, 3516 and 3552.
- Wrong: the 64 t tug closes LLO→LEO with 5 t only if it starts the return with full tanks (+17 t) or aerobrakes. Flying LEO→LLO→LEO
  on its own propellant fails by 1.4–1.7 t, and a propulsive-only version would need about 112 t. So refuel it at llo_depot
  (lander surplus, or catapulted propellant), or prove aerobraking before relying on it.
- moon_pf1 closes by only 0.2–0.4 t, and fails if "helio" is right. Cheap fix: carry `"cargo":{"lox":0.86,"lh2":0.14}` (1 t, within its
  1 t cargo bay) and `refuel_assembly` from llo_depot inventory on arrival. That leaves +0.55 t typical, or +0.29 t under helio (A: cargo
  is drawn from the leo_freeflyer node inventory). Also, A's measured D decides whether pf1 lands in stage 1.
- Corrected lander for D = 2,400 m/s (dry ≈ 11.0 t by the docs' floor; +2.1 t typical, +1.1 t helio; +20 t ≈ one more x2 flight):
```
{"kind":"design_parametric_vehicle","name":"moon_lander_l3","frame":"frame_orbital","cargo_capacity_t":16.0,
 "stages":[{"name":"L3-S1","propellant":"hydrolox","propellant_mass_t":90.0,"engine_count":4,"thrust_per_engine_kn":35.0,
 "nozzle_expansion_ratio":120.0,"reusable":false,"dry_mass_t":0.0}],"solar_area_m2":20.0,"radiator_area_m2":8.0}
```
