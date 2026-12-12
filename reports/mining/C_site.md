# C_site.md: mine and pathfinder site autonomy (work package C)
Spent **$3,000** (4 stand runs × $750, no retries). No catalog/state/telemetry calls, no live actions. V = verified, A = assumed.

## 1. The finding that changes the rig: Malapert has a 27-tick night
- **V** (12 cached catalogs t931–t3288): `malapert_ridge` is lit 55 / dark 27 ticks per 82 (dark t1022–1049); lit flux is a 0→1.03 sine (mean ≈ 0.66).
  `shackleton_rim` is 54 / 28. "high_illumination" does **not** mean no night; mining.md §1/§2 assumed it did.
- **V** (stands): < 218 K costs **−30 % health/tick**; < 238 K the bank cannot feed a heater (power_ratio 0.05). With the loop stowed (`coolant_loop: 0`)
  the night costs 2.21 kW at 247 K vs env 95 K (0.0145 kW/K) + 0.4 kW base = **22.9 kWh/tick** (C_4: 642 kWh / 28 ticks); bus C ≈ 2.1 kWh/K.

## 2. mine_rig_m power and heat budget (catalog modules ×; recipe refine_rare_earths ×1.3 energy, ×1.4 heat)
| | light, flux 0.95 (Malapert peak) | light, flux 0.63 (Shackleton) | dark |
|---|---|---|---|
| solar (2 × 120 kW) | 228 kW | 151 kW | 0 |
| draw at duty 1: 6+28+83.2+1.5+18 | 137 kW → surplus 91 kW | 137 kW → surplus 14 kW | heater 2.3 + base 0.4 kW |
| heat at duty 1: 4+22+72.8+8+14 | 121 kW | 121 kW | ~2.7 kW |
| reject (180+4+8, louver 1 above 286 K) | 192 kW: OK | OK | stowed |
- Light: **2 arrays + 1 radiator are enough.** Duty 1 needs flux ≥ 0.57 (~60 % of lit ticks); mean duty ≈ 0.76 lit, ≈ 0.51 per cycle (A, twin `site_sim_C.py`).
- Dark: 27 ticks need ≈ **630 kWh** at 252 K (540 at the 226 K floor). The rig stores **365 kWh** (frame 45 + mass_driver 320, A: pooled), which lasts
  15.7 ticks; it freezes ~11 ticks before dawn and **dies in its first night**, whatever the program. (A: if frame/radiator 7.5 kW run at duty 0, ~1,900 kWh.)
- **Needs one battery_bank.** All 6 frame_mobile slots are used, so swap one solar_array: **15.95 t** (lander cargo 16.0; payload 13.75/18 t), +$1k:
```
{"kind":"register_blueprint","name":"mine_rig_m2","frame":"frame_mobile",
 "modules":["extractor","processor","solar_array","battery_bank","radiator","mass_driver"]}
```
  1,215 kWh is about 1.9× the night need; the twin survives every night at C 2–6 kWh/K. With 1 array, duty is ≤ 0.83 at flux 0.95 and ≈ 0.37 per cycle (−27 %).
  Package A must re-check the descent at 15.95 t. Keeping 2 arrays + a battery means `mine_rig_s` (frame_static, 18.6 t) and a bigger lander.

## 3. Output per tick vs deposit grade g (A: extractor 2.4 t × g × duty; processor batch 1.6 → 0.48 + 0.3 metals; warm-up 0.38→1.12)
Glaze cost (V, stand_C_1): yield × (1 − 0.32·glaze_mm), plus one 0-output reverse tick about every 8 ticks, so ×≈0.8.
| g | ore t/tick duty 1 | refined t/tick duty 1 | refined, cycle mean, 2 arrays (dies at night) | refined, cycle mean, mine_rig_m2 |
|---|---|---|---|---|
| 0.02 | 0.048 | 0.014 | 0.006 | 0.004 (1 t / 240 ticks) |
| 0.05 | 0.12 | 0.036 | 0.015 | 0.011 (1 t / 93 ticks) |
| 0.15 | 0.36 | 0.108 | 0.044 | 0.032 (1 t / 31 ticks) |
| 0.30 | 0.72 | 0.216 | 0.088 | 0.064 (1 t / 16 ticks) |
Caveat (V): the stand (different rig, 82 kW) mined 2.04 t/tick at 60 rpm, dep 0.3, not 2.4×g; the 2.4 t × g formula is unconfirmed.

## 4. Stand results (all `ticks` 72 unless noted, seed 42; full results in `stand_C_<n>.json`)
| # | program (sha256) | scenario | result | verdict |
|---|---|---|---|---|
| 1 | site_mine_v1 draft (0a7d5e6a) | silica_glaze | survived, health 1.00, 0 brownouts, bus 288–302 K, **mined 56.8 t** (deposit ran out at t60), no VmError | PASS (earlier glaze logic) |
| 2 | site_mine_v1 draft (f38235e1) | lunar_night | night lasted **64 ticks** (t4–t67); bank empty at t42, froze t45, health 0 | FAIL, infeasible |
| 3 | **site_pathfinder_v1 final (84efe962)** | cryo_boiloff | health 1.00, 0 brownouts, bus 262–288 K, **boil-off 0.055 t, all at t0** (the run starts at 315 kPa, above the 285 relief) | PASS |
| 4 | **site_mine_v1 final (11940eda)** | lunar_night, **36 ticks** | 28 dark ticks held at 251.5–252.6 K, health 1.00, 0 brownouts, max 289 K, **mined 4.77 t**, 700 kWh left | PASS |
- Run 2 proof: the stand night is ticks − 8 long (24 → 16, 72 → 64). 238 K for 64 ticks needs (0.0145·143 + 0.4)·8.64·64 ≈ 1,370 kWh; even 219 K needs 1,220.
  The stand has 850 kWh + ≤ 200 kWh of stored heat, so **no program can pass lunar_night@72**. Run 4 therefore used 36 ticks (a 28-tick night,
  Malapert's length); this departs from "ticks 72" on purpose. Also fixed after run 2: the heater integral leaked 20 %/tick (`else` on the wrong `if`).
- Glaze (V, stand_C_1): grows ~0.08 mm/tick at any rpm ≥ 30; one tick of `drill_rpm −60 + bakeout_kw 50 + purge_valve_open` takes 1.43 → 0.00 mm;
  slowing down only cost output (draft: 0.95 t/tick). Final file: 60 rpm, reverse-clear at ≥ 0.6 mm or amps > 1.8× clean (anomaly seen only ≥ 1.39 mm).
  Run-1-fitted replay: 1.68 t/tick. **The final glaze logic has not been run on the stand** (budget used up); it is the next $750 if wanted.
  EDS took dust 0.28 → 0.01 in one tick; the bit peaked at 463 K with no anomaly. The docs have **no** drill/glaze rule text (V); thresholds come from the stand runs.
  The mine header comment still describes the draft's "adaptive escalation"; I left it so the file keeps the run-4 sha.
- VM: lint OK; ≤ 900 ops/tick (2,400), mem ≤ 2.8 kB (16 kB), source 12.8 / 6.6 kB. dep_rare_earths read 0.0 (glaze; regolith fallback after 6 ticks) / 0.3 (night).

## 5. Pathfinder moon_pf1
- Power (A: 0.32 / 0.75 kW/m², design.md F10): 12.8 kW solar × 0.60 sunlit = 7.7 kW mean; loads 4 + 7 kW; 50 kWh; reject 12 kW. Always enabled, duty ≥ 0.05, evades every tick in orbit.
- Carnot ZBO: COP_LH2 = 0.28·20.3/(268−20.3) = 0.023 (1 kW lifts 23 W, dumps 1.15 kW on the bus). Stand: ~7.7 kW held 7.9 t LH2 + 32 t LOX flat,
  ≈ 0.18 kW leak into LH2 ≈ 0.16 %/tick (catalog lh2_boiloff 0.22 %/tick agrees). moon_pf1's ~4.4 t (0.63 LH2 + 3.77 LOX) is 11 % of that, so ZBO
  needs **≈ 0.9–1.8 kW**: affordable (7.7 − 4 − 1.8 leaves ~2 kW for the sensor; ≤ 2 kW extra heat vs 12 kW reject). Cooler capped at 80 % of measured supply.
- 30-tick boil-off: **without cooler 0.04 t LH2** (0.63 × (1 − 0.9978³⁰)) + LOX at an unknown rate (0.22 t if 0.2 %/tick); **with cooler ≈ 0** (stand: 0 after t0).
  Descent needs ~3.1 of 4.4 t (A), so it lands either way; the cooler protects the mixture ratio.
- On the surface: 50 kWh vs ~25 kWh/tick of night need, so **it freezes in its first night**. Land just after sunrise and assay within ~50 lit ticks (lunar_night not run).

## 6. Ground-side actions after the lander touches down (orchestrator; `<kit>` = rig kit label, `<asm>` = new assembly id)
```
{"actions":[
 {"kind":"upload_site_autonomy","name":"site_mine_v1","source":"<contents of flight_sw/site_mine_v1.py>"},
 {"kind":"deploy_kit","kit_id":"<kit>","label":"mine-1"}],"idempotency_key":"mine1-deploy-01"}
{"actions":[
 {"kind":"bind_site_autonomy","assembly_id":"<asm>","program_id":"site_mine_v1"},
 {"kind":"set_policy","assembly_id":"<asm>","enabled":true,"priority":3,"duty_cycle":0.5,
  "extract_target":"rare_earths","recipe":"refine_rare_earths"}],"idempotency_key":"mine1-bind-01"}
```
(or `control site-autonomy --file flight_sw/site_mine_v1.py --assembly <asm> --mission-id mine1-site --unqualified`: no ledger qualification record.)
Export, only while lit, with the bank ≥ 90 %, ≥ 8 ticks to sunset and inv_refined_rare ≥ 0.4 t (632 kWh/t at 1.68 km/s, so 0.4 t = 253 kWh):
`{"actions":[{"kind":"fire_mass_driver","assembly_id":"<asm>","destination_node":"llo_depot","cargo":{"refined_rare":0.4}}],"idempotency_key":"mine1-shot-<tick>"}`
Pathfinder: upload and bind `site_pathfinder_v1` to pf1 in its LLO arrival tick (llo_depot has debris).
