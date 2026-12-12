# stage2_manifest.md — INTERIM (written t4216). Producing rig at (18.0, −27.0). V = verified, A = assumed.

## GO / NO-GO (top)
- [ ] Flights 1–7 below have arrived, and each cargo went **into the lander in its arrival tick** (the node boils off LH2 and LOX: V, orchestrator t3939–52).
- [ ] Lander onboard just before departure: **LOX ≥ 120 t and LH2 ≥ 20.5 t** (min). Target LOX 125, LH2 21.5. Below the minimum: no-go, or fly one more top-up.
- [ ] Rig kit (mine_rig_n1) is stowed at leo_freeflyer, and its kit id is in the `kits` field of BOTH the depart action and the land action.
- [ ] `moon_descent_v1` is bound to the lander (powered_descent) in LEO before departure.
- [ ] Descent stand for the final mass (below) succeeded. **A $2,000 stand run IS required:** the 40 t landed mass, 4×80 kN engines and 0.22 fuel fraction have never been flown.
- [ ] `site_mine_v1` is uploaded (V: done for s1). Before the first night (sunset 4394), check it hibernates for **41** ticks, not 27 (see §5).
**First command:** `uv run -q python -m tools.moon_ops --tag m2 stack-kits lander rig` (packed kits, ≈ $273k). Then `stack-flight 1`.

## 1. Final hardware (receipts t4163, V)
- **Lander: moon_lander_l4 `bp-41821`.** Receipt: dry 17.6 t, tank 176 t hydrolox, cost $65,216 (kit ≈ $63.3k). frame_orbital, 4×80 kN at ε 120, cargo 23.5 t.
  We only fill it to about 146 t; the tank is bigger than needed. moon_lander_l4z `bp-41822` (+1 radiator module, 18.6 t) is the zero-boil-off variant. Not used.
- **Rig: mine_rig_n1 `bp-41819`**: frame_static + extractor + processor + 2 solar_array + 3 battery_bank + radiator + mass_driver.
  22.6 t (A: sum of the catalog modules); list price $216k, kit ≈ $209.5k (A). It fits one x2 flight (23.15 t limit).
  Energy store 2,870 kWh. The 41-tick night needs 1,000–2,350 kWh (A, MLI formula; T_env 95 K; held at 242 K). So it survives the night ×1.2–2.9.
  Output (A: extractor 2.4 t × 0.96 = 2.3 t ore, processor-limited 1.6 → 0.48 t; warm-up 0.38 → 1.12; flux × horizon mask 0.87):
  **≈ 0.47 t refined_rare per lit tick, 19 t per 82-tick cycle = 0.23 t/tick on average.**
  A second processor or extractor would pay, but it does not fit: the kit would weigh 27–30 t, more than one x2 payload. Double the output with a second n1 later.
- **No smaller option (checked):** moon_lander_l2 (70 t) carries at most about 14 t at zero margin over 6.3 km/s. No rig that survives the night fits under 14 t (the 1-battery mobile rig is 13.75 t and has 0 % margin). mine_rig_m has no battery and dies in its first night, as pf2 did.

## 2. Transfer calibration (V: 2 receipts) and windows
- Receipt minus model: node +584/+367; **oberth_both +113/−12**; helio +305/+258. Adopted: server ≈ oberth_both + 50 m/s.
  Upper bound = max(oberth_both + 113, helio + 305). Tool: `uv run -q python -m tools.moon_transfer --tick now --calibrated --max-dv 4.7`.
- Windows (depart / tof h / expected / upper → arrival): 4255 180.680 4626/4689 → 4276 | 4288 197.382 4508/4571 → 4311 | 4293 154.225 4499/4562 → 4311 |
  **4336 131.842 4441/4513 → 4352** | 4331 174.870 4459/4522 → 4352 | 4374 109.424 → 4387. Full lists from t4000 and t4175 are in `stage2_windows_t4*.txt`.
- Light at (18, −27). Sunset 3984 is V (pf2 battery and bus collapsed at t3984–85). The 41/41 split is A (catalog ttlc fits).
  Sunrises 4271, **4353**, 4435; sunsets 4312, 4394, 4476 (±1).
- **Target: depart 4336 (tof 131.842 h) → arrive 4352 → land at 4354 at sunrise**, leaving 40 lit ticks to charge before the night.
  **The last top-up flight must arrive by 4333.** Refuel at 4333–34; post the depart action at 4335.
  Stretch: depart 4255 → land 4277 in daylight. Only possible if flight 7 is in by 4253; at one flight per 10 ticks it is not.
  Fallback: 4374 → arrive 4387. Hold in LLO until sunrise 4435 (the LLO hold costs only ≈ 0.5 t LH2, because the tanks are nearly empty after the transfer burn).

## 3. Flight list (7 × lifter_x2, back to back; payload ≤ 23.15 t; each residual of about 3.6 t hydrolox goes into the lander)
| # | kits | cargo | arrival-tick actions (same tick) |
|---|---|---|---|
| 1 | lander kit 17.6 t | LOX 5.5 | deploy_kit → lander; refuel LOX 5.5 from node; transfer_propellant residual → lander; scrap launcher |
| 2 | rig kit 22.6 t | LOX 0.5 | rig kit **stays stowed**; refuel LOX; residual → lander; scrap |
| 3–6 | — | LOX 23.1 each | refuel LOX 23.1; residual → lander; scrap |
| 7 (LAST, ≤ t4333) | — | **LH2 18.0 + LOX 5.1** | refuel all of it; residual → lander; check the minimums; depart next tick |
Totals into the lander: LOX ≈ 103.5 cargo + ≈ 21.7 residual ≈ 125 t; LH2 18 + ≈ 3.2 residual ≈ 21 t.
Commands (moon_ops patched for stage 2: lander bp-41821, rig bp-41819, cargo per flight built in, `--cargo '{"lh2":..}'` to override):
```
uv run -q python -m tools.moon_ops --tag m2 stack-kits lander rig
uv run -q python -m tools.moon_ops --tag m2 stack-flight 1      # ... then 2, 3, 4, 5, 6, 7 (each runs fly -> arrive -> scrap)
```
If you fly with `resupply_watch.fly(n, 0, 0, kits=[...], extra_cargo={"lox": 23.1})`, send **in the arrival tick**
`{"kind":"refuel_assembly","assembly_id":"<lander asm>","lox_tonnes":X,"lh2_tonnes":Y}` and
`{"kind":"transfer_propellant","from_assembly_id":"<launcher>","to_assembly_id":"<lander asm>","lox_tonnes":3.1,"lh2_tonnes":0.5}`. Do not deploy the rig kit in orbit.
Departure at 4335 (posted at T−1; the kit id goes in both actions):
```
uv run -q python -m tools.moon_transfer --tick 4330 --calibrated --json --assembly <lander asm>  > depart.json  (take the 4336 line)
uv run -q python -m tools.moon_ops --tag m2 depart --who lander --kits rig --action-file depart_4336.json --wait-arrival
uv run -q python -m tools.moon_ops --tag m2 land --who lander --kits rig --lat 18.0 --lon -27.0     # at t>=4353 (sunrise)
uv run -q python -m tools.moon_ops --tag m2 rig-deploy   # deploy_kit + bind site_mine_v1 + set_policy rare_earths / refine_rare_earths
```

## 4. Propellant check (fixed O/F 6:1, usable = min(LOX/0.857, LH2/0.143); LH2 boils 0.22 %/tick; transfer charged at departure: V)
- Load 125/21.5 at 4336 (upper 4,513 m/s) + descent 1,900 m/s: ≈ 5.5 t usable left at touchdown, about **600 m/s spare** (≈ 30 % of the descent). At the minimum load 120/20.5: ≈ 3.7 t, ≈ 420 m/s.
- At 4255 (upper 4,689): minimum load leaves 3.1 t. Each tick the LH2 waits in the lander costs 0.05 t of LH2 (= 0.33 t usable). So LH2 goes up last.
- Cost at today's prices (V t3932: LOX $316/t, LCH4 $388/t, LH2 $648/t, lifter $169,778): about $356k per flight. 7 flights ≈ $2.49M + kits ≈ $0.27M + stand $2k ≈ **$2.77M**.
  Our own buying raises the LOX price; at worst ≈ $3.1M (A).

## 5. Re-qualify before departure
- Stand body (write only; **not run**): `runs/swarm/mining/stand_descent_l4.json`. Phase powered_descent; bp-41821; payload 22.6; fuel_fraction 0.18 (≈ 31.5 t of 176 t at the start of descent); flight_sw/moon_descent.py. Pass: ≤ 5 m/s, fuel left > 0.
- site_mine_v1 was qualified for a 28-tick night on 850 kWh. On the 2,870 kWh bank it should hold 242 K for 41 ticks. Still to check: its hibernate and heater logic must not wake on a ticks_to_lighting_change that assumes 27 ticks, and it must charge to ≥ 95 % before sunset.
  Optional $750 autonomy stand: lunar_night with ticks 49 (a 41-tick night).

## Top risks
1. Kits on the LLO→surface leg: whether the rig kit rides the landing transit has not been proven. Pass the kit id in both actions; if the land action is refused, the refusal costs nothing.
2. Heavy descent: 79 t at ignition is new mass for the guidance. Hence the stand run.
3. Pad and weather: 7 flights × 10 ticks need the pad from ≈ 4225 to 4333, shared with the daemons. A scrub pushes the plan to the 4374 window, which still lands at sunrise 4435.
