# m4 plan — lunar mine via leo_return (written t~4606; V = verified, A = assumed)

## Spent so far on this task (failed attempts)
- m3 (t4500-4549, leo_freeflyer): lander kit $63,260 + 6 lifter_x2 flights (~$290k each incl. fuel+cargo, ≈ $1.75M) + descent stand $2,000
  ≈ **$1.82M**. Lander reached 98.2 t LOX / 16.2 t LH2 but eroded 0.94 → 0.03 health (≈ 3 %/tick, debris storm), scrapped t4549.
  Recovered into leo_freeflyer stock: ~6 launchers' metals/parts (+~110 t metals, +~60 t structural_parts) and ~19 t LOX / 3.8 t LH2 (boiling off).
- m3b (packed approach at leo_freeflyer): aborted before any spend when the orchestrator stopped leo_freeflyer launches.
- Rig kit kit-42070 (≈ $209.5k, m2) is stranded at leo_freeflyer (stowed, not eroding).
- Remaining budget: $6M − ≈ $1.82M (m3) − earlier m2 spend not counted here ≈ **$4.1M** for m4.

## Stand facts
- V descent stand (18.4-era, t4430, `stand_l4_1.json`): bp-41821, payload 22.6 t, ff 0.18 → soft landing 1.20 m/s, Δv 1808, fuel left 11.96 t; ve ≈ 4.64 km/s.
- V stand_HL_1: lifter_x2 + ascent_x4 OK to 28.5° (az 73.691) at 23.6 t on 18.4.
- V stand_HL_2: lifter_x2 + ascent_x4 at az 42.669, 15 t → **fuel exhausted, suborbital (-711 x 2910 km)**: ascent_x4 is not tuned for 51.6°. Waiting for the heavy-lifter agent (HL_lifter.md) for a stand-proven payload/program to leo_return. **No flight before that.**

## Window (tools.moon_transfer --from leo_return --calibrated, t4610; calibration was fitted at leo_freeflyer, A for 51.6°)
| dep | tof h | expected | upper | arrive | sunrise | use |
|---|---|---|---|---|---|---|
| 4667 | 131.249 | 4546 | 4609 | 4683 | 4681 | **primary** (land on arrival, 2 ticks after sunrise) |
| 4662 | 174.476 | 4561 | 4624 | 4683 | 4681 | alt |
| 4746 | 104.537 | 4576 | 4639 | 4759 | 4763 | **fallback** (hold 4 ticks in LLO, land 4763) |
Re-run the planner at T−5 with the lander id before departure.

## Propellant (fixed 6:1; usable = min(LOX/0.857, LH2/0.143); ve 4.64 km/s)
- Lander 17.6 t + rig 22.6 t. Upper transfer 4.61-4.64 km/s + descent 1.84 km/s → need ≈ 123 t usable + 10 % = **≥ 136 t usable**; target LOX 120.5 / LH2 21.3 (141 t).
- Node-inventory boil-off (orchestrator): LH2 ~0.9 %/tick, LOX ~0.45 %/tick → LOX first, LH2 in the last wave, +3 % oversupply.

## Flights (pending the stand-proven payload P to leo_return)
- Kits: new lander kit (17.6 t) and a new mine_rig_n1 kit (22.6 t, ≈ $210k). The rig kit needs a vehicle with P ≥ 22.6 t to 51.6° → heavy lifter if x2 cannot.
- Heavy lifter (80 t class, if qualified): flight H1 = rig kit + ~57 t LOX; H2 = lander kit + ~ 60 t (LOX + all LH2) in the LAST slot; possibly H3 = 25 t LOX. 2-3 flights.
- lifter_x2 only (P ≈ 12-18 t A): ≈ 9-12 flights in parallel waves of 3-4 (pad parallelism UNPROVEN: first wave tests it; the server refusing costs $0).
- Arrival of the lander-kit flight (the last one, ≤ dep−2): one batch deploy_kit → bind site_pathfinder_v1 → set_policy → refuel (ratio-restoring from node stock) → transfer residuals; next tick bind moon_descent_v1 + scrap launchers; depart at dep with `kits:[new rig kit]`.
- Watch lander health every flight; > 1 %/tick decline → stop and report.

## Surface
- Land at (18.0, −27.0) on arrival (4683) like s2_chain (`moon_ops land --kits rig`), then `rig-deploy` (deploy_kit, bind site_mine_v1, policy rare_earths/refine_rare_earths), confirm refined_rare at `site:moon:18.0:-27.0`.
- site_mine_v1 night logic reviewed: the dark setpoint uses telemetry ticks_to_lighting_change and battery_kwh/cap (no 27-tick constant); 41 dark ticks × ~23 kWh = ~940 kWh vs 2,870 kWh bank, BATT_DAY 0.85. Charging at ~100+ kW refills the bank in 2-3 lit ticks. No re-upload needed; autonomy stand skipped.
