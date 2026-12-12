# SURVIVAL report (station health / step_site v4) — written tick ~1045

Spend: 3 autonomy-stand runs x $750 = **$2,250** (budget fully used, no retries).
I did NOT call `/v1/company/telemetry` or `/v1/company/state` or any state-returning MCP tool.
**I did fetch `GET /v1/catalog` exactly once (tick ~1040, before COST ALERT 2), so ~$266 of DSN fee is mine**
(saved as `runs/swarm/cache/catalog_survival_now.json`; table in (c) comes from it). No polling loop was started; nothing of mine is running.
Other calls: `/docs/physics`, `/docs/flight-vm`, `/docs/actions`, `/SKILL.md`, `/v1/schema` once each, and the 3 stand POSTs.
Raw data: `runs/swarm/cache/stand{1,2,3}_*.json`, `asm37139_series.tsv`.

## (a) Why stations lost health — four separate mechanisms

1. **Debris strikes, -14 % each, only while "unautonomous/unpowered" = `enabled: False`.** VERIFIED (DB + stand).
   - asm-37139 was hit at ticks 629/648/654 (1.00 -> 0.58). In that window the bound program
     (`site_compute`, v2) returned `enabled: False` every tick, because it read `battery_pct`
     (a 0..1 fraction; stand probe `battery_pct = 1.0` at full) as "<20 %". Stations 1-4 same (policy `enabled:false`).
   - After v3 (always `enabled: True`) was bound at 665 there was not a single strike in 300 ticks;
     the events log shows "Conjunction avoided" at 714 and 833 (833 with battery at 0 kWh, so an
     empty battery does not make it "unpowered").
   - Stand `kessler_debris`: a conjunction comes every 5 ticks. `evade_conjunction: True` sent every
     tick -> 10/10 "conjunction_avoided", 0 damage, no battery cost. Sent only when
     `telem.in_conjunction` -> 5/5 strikes: **`in_conjunction` was never True on the stand**, so do not gate on it.
2. **Thermal runaway (>395 K, -28 %/tick) after a Loop-A coolant leak.** VERIFIED (DB + stand).
   Stations 2/3/4 and all launchers died this way (events 397-463). The leak only progresses while
   Loop A is in use; old programs never changed `coolant_loop`. Stand `high_heat`: v2 died at tick 12;
   v4 isolates onto Loop B (`coolant_loop: 2`) and Loop A stayed at 218 kPa for 72 ticks, health 1.0.
3. **Slow continuous erosion of an operating station** (asm-37139, 665 -> 936: 0.58 -> 0.05). PARTLY RESOLVED.
   - Measured rate (health/tick): 0.0029 @t670, 0.0017 @t760, 0.0010 @t850, then a jump to 0.0033 from t883.
   - It is NOT: strikes (none), faults (`has_fault` false throughout), duty level (same at 0.2 and at
     1.0/0.1 cycling), always-evade (v3 665-705 vs v3e after: no change), brownouts, or temperature (278-325 K).
   - It did not happen while disabled (629-664 flat between strikes) and the stand shows zero erosion
     in 72 ticks (with or without auto_repair), so the stand does not model it.
   - Best fit, INFERRED (correlation only): rate ~ 2-3e-4 x node `orbital_debris_t`. Our debris at
     leo_freeflyer decayed ~16 t -> 3.8 t over 665-877 and the rate fell in step; catalog shows
     leo_freeflyer back at 11 t by t944 (someone else's breakup, before ours at 970) and the rate tripled at t883.
     Catalog `base_wear_per_tick` is only 5.5e-5, 20-50x too small to explain it alone.
   - `auto_repair` never helped live because it **consumes co-located `structural_parts`**
     (stand probe: `repair_parts_needed_t` 0.34 t per 14 % on the rig, `inv_structural_parts` drawn down;
     health +0.14..0.22/tick with parts). We had none in orbit. VERIFIED on stand, ASSUMED same live.
4. **Power starvation is a consequence of low health, not a design flaw.** INFERRED from battery deltas:
   net supply ~ 210 kW x health for 3 arrays (360 kW x 0.66 sunlit x ~0.9), draw 188.5 kW at full duty.
   Revenue = 4.5 PFLOP x duty x health x price (tick 578: $2,632 at h=1, duty 1; t665: $277 at h=0.58, duty 0.2).
   So income falls with health^2 once solar < draw. At h=1 the compute_v2 blueprint sustains full duty
   with only ~20 kW margin -> add a 4th array for any LEO station.

## (b) asm-37139
Gone (wreck at 936, shattered 970, +9.8 t debris at leo_freeflyer). At h=0.2 it earned ~$80/tick; nothing to save.
Lesson: it lost 42 % in its first 80 ticks purely from the `enabled: False` bug, and the rest to erosion in its own debris.

## (c) Where to put the next station (catalog tick 1040: debris t / collision_risk %)
| node | debris | risk | notes |
|---|---|---|---|
| eml4_shipyard | 0.14 | 0.1 | hub, sunlit 1.00, sink 168 K |
| eml2_halo | 0.28 | 0.3 | hub |
| lunar_gateway | 1.07 | 1.1 | hub, sunlit 1.00 |
| meo_ring | 1.63 | 2.8 | hub, sunlit 0.86, falling |
| geo_ring | 5.23 | 8.3 | hub, sunlit 0.96+ |
| leo_return | 0.60 | 16.8 | hub; was 23 t at t877, cleaning fast (400 km) |
| leo_freeflyer | 12.7 | 42.8 | our own wreck. AVOID |
| leo_equatorial | 19.6 | 62.4 | AVOID (also solar_flux 0.0 in this snapshot) |
| sso_polar | 115.5 | 100 | AVOID |
All are within 0.02 AU, so the downlink floor (25,000 kbps = 20.8 PFLOP) does not limit one cluster. VERIFIED (docs formula).
Recommendation: **meo_ring** if the launcher can reach it (low debris, 0.86 sunlit -> 3 arrays give ~270 kW),
else **leo_return** now that it has cleaned up, with 4 arrays. Re-read the catalog right before launch; debris moves fast.
Never deorbit/abandon our own launcher at the station's node (launcher-5's breakup started all of this).

## (d) v4 program: `flight_sw/site_compute_v4.py` (lint OK for step_site, 6.3 kB, NOT bound)
- Always `enabled: True`, duty floor 0.05 (never "unpowered").
- `evade_conjunction: True` every tick when `in_conjunction` or node `collision_risk_pct >= 5`.
- Energy governor: measures the real surplus from the battery delta each tick and commands the
  sustainable duty, holding the bank at 60 %; no dependence on `battery_pct` scale or on trusting `solar_gen_kw`.
  Local check: converges to full duty when supply allows, to a steady 0.23 at 50 kW supply, no brownouts.
- Thermal: integral duty trim above 326 K (junction derate starts 335 K), 0.2 cap above 345 K, 0 above 365 K; heater below 240 K.
- Coolant: dual loops while both >= 225 kPa, else isolate onto the healthier loop.
- `auto_repair` + `repair_kw 20` only when `inv_structural_parts > 0.01` and health < 0.97 (or a fault).
- SEL -> `avionics_power_cycle` + `edac_scrub`; SEU count > 0 -> `edac_scrub`.

Stand log (all 72 ticks, seed 42, generic stand rig, not our blueprint):
| # | scenario | program | result | cost |
|---|---|---|---|---|
| 1 | kessler_debris | `runs/swarm/v4_experiment.py` (phased repair test, evade on in_conjunction only) | survived, health 0.44; every conjunction struck; repair phases healed to 1.0 | $750 |
| 2 | kessler_debris | `runs/swarm/v4_experiment2.py` (v4 + phases + scalar probes) | survived, health 1.0; 10/10 dodged while always-evading, 5/5 struck when gated on in_conjunction (each healed next tick by auto_repair) | $750 |
| 3 | high_heat | `flight_sw/site_compute_v4.py` exactly as shipped | survived, health 1.0, max bus 357.7 K (env 385 K), Loop A isolated; `overheat_ticks` 72 because the rig sits above 345 K even at duty 0.05 | $750 |
Not tested: `orbital_conjunction`, `cme_storm`; v4's always-evade rule as shipped was only run in the
phased variant (run 2, ticks 0-47), not as the exact shipped file. The governor never had to throttle
on the stand (rig supply exceeded its 36 kW draw), so it is validated only by the local model.
VM facts learned: list values written to `mem`, or `mem` writes inside a helper function, do not persist
(only scalars written in `step_site` came back in `final_mem`).

## Recommended actions
1. New blueprint: 4x solar_array (LEO) or 3x (MEO/GEO), 1 battery, 3 radiators, 1 compute_cluster; ship
   1-2 t `structural_parts` to the same node so `auto_repair` has stock (ASSUMED the live server reads node inventory like the stand).
2. Bind v4 before or on the deploy tick (tick 578 shows a new station runs at duty 1 until a program is bound):
   `uv run -q python -m control site-autonomy --program flight_sw/site_compute_v4.py --assembly <asm> --mission-id v4-<label>`
   (it will ask for a qualification record or `--unqualified`; run 3 qualified this exact file on high_heat —
   the file has not changed since, check `--help` for the exact flags).
3. First 30 ticks after deploy, watch health at 2-decimal resolution. If it erodes faster than ~0.0005/tick at a
   <2 t-debris node, the debris hypothesis in (a)3 is wrong; then test `set_policy`/program variants one at a time
   (dual vs single coolant loop first) since nothing else in our data separates them.
4. Do not set `enabled: False` from any tool or policy, ever, on an orbital asset.
