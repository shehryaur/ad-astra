# A — lunar powered descent: result (both vehicles PASS on the server stand, $4,000 spent)

## Stand start state (VERIFIED: stand_pf1_result_1797110545.json, stand_A_1.json, stand_A_2.json)
- `malapert_ridge` powered_descent: 100.00 km circular, v_r 0, v_t 1633.85 m/s (= sqrt(mu/r)), slope 4.0°, hazard 37 %, limit 7.5 m/s,
  hard limit 2400 s. Ground = alt 0 (r = 1737.4 km). Surface speed = hypot(v_r, v_t − 4.62): rot_vel 4.62, not × r/R, not × cos(lat).
- Stand masses are LOWER than the design receipts: moon_pf1 9.332 t = 4.932 + 4.4 prop (receipt dry 6.1);
  moon_lander_l2 35.557 t = 20.157 (5.357 dry + 14.8 payload) + 15.4 prop (receipt dry 9.5). Live flights may use receipt mass: I
  qualified both cases in the twin.
- Stand "throttle" field = throttle × active/N (0.32 × 1/3 = 0.1067); thrust model is exactly the docs': F = N·f1·clamp(thr,.32,1)·k/N.
- Isp 473.2 s (455 × (0.91 + 0.13)); mdot matches to the gram.
- Why v0 failed: a 20 m/s deorbit to a 13 km periapsis needs a half orbit (~3,400 s) before braking: longer than the 2400 s limit.

## Twin (runs/swarm/mining/descent_twin2.py) — VERIFIED bit-exact
- Docs polar RK4, dt 0.5 s, thrust and mass constant within a step, mass decremented after the step; downrange = θ·R with dθ/dt = v_t/r.
- Terms that had to change from descent_twin.py: rotation 4.62 m/s flat (old twin used 4.62·cos86° = 0.32), real stand masses,
  start state, 2400 s limit, throttle-report semantics. Nothing else needed.
- Agreement: v0 trace, 59 samples: 0.000 m alt, 0.0000 m/s speed, 0.000 kg mass error. moon_descent: twin vs stand
  pf1 td 1.066/1.066 m/s, fuel 1.3244/1.3244 t, 1725.0/1725.0 s, Δv 1855.0/1855.0; l2 1.156/1.156, 3.7263/3.7263 t, 1733.0/1733.0 s, Δv 1846.3/1846.3.
- `python3 runs/swarm/mining/descent_twin2.py calib` (v0 replay) / `... disp flight_sw/moon_descent.py` (dispersions).

## Guidance (flight_sw/moon_descent.py, 1 file for both vehicles; lint OK; ≤ 1,205 CPython ops/step, ≈ 1.4 M/flight)
1. Deorbit (mode 0): full thrust retrograde (pitch 180) until the vis-viva periapsis is ≤ −150 km (≈ 60 m/s, ~16 s). A steep ellipse,
   so the vehicle reaches low altitude in ~1,300 s instead of ~3,400 s.
2. Coast (mode 1), engines off. Ignite when the E-guidance's radial-acceleration demand, at time-to-go = v_h / (0.97·a_max), exceeds
   0.45·a_max. That fires at ≈ 20 km, v_r ≈ −112 m/s for both vehicles. It adapts to T/W, and the alt (2.5 km) and time-left
   triggers only back it up. The cliff (no-ignite crash) is at threshold ≈ 0.6, about 2 km altitude, so there is a wide margin.
3. Braking (mode 2): E-guidance (linear-acceleration profile) to a gate at 200 m, v_r −12 m/s, v_h 0. Radial
   a = 6(hG−h)/T² − 2(2v_r+v_rG)/T + g_eff (g_eff averaged over the burn). Horizontal −v_h/T. T is found by a 20-step bisection so
   that |a| = 0.97·a_max. All engines are on and throttle is about 0.97, with vertical priority if the demand saturates.
4. Terminal (mode 3, below 200 m or T < 3 s): vertical speed profile v_ref = −(1.3 + min(√(2·0.9·h), 0.2·h)). Horizontal is
   nulled with a 2.5 s time constant. Engine count is the fewest engines with k·f1/m ≥ max(1.25 g, a_cmd); the lander uses 2 engines,
   pf1 uses 1. Throttle snaps to 0 below 0.2 and to 0.32 between 0.2 and 0.32. divert_cmd_ms stays 0 (slope 4°).
- Pitch is always commanded explicitly. Peak load is 0.58 g. The flight lasts 1,700–1,770 s, leaving ≥ 630 s of margin on the 2400 s limit.

## Δv and fuel (fuel_fraction 0.22)
| case | Δv used | fuel left | % of loaded | min fuel_fraction (thrust −3 %, ≥ 8 % left) |
|---|---|---|---|---|
| pf1, stand mass (VERIFIED stand) | 1,855 m/s | 1.32 t | 30.1 % | 0.134 (2.7 t) |
| pf1, receipt dry 6.1 t (twin) | 1,877 | 0.91 | 20.6 % | 0.170 (3.4 t) |
| l2 + 14.8 t, stand mass (VERIFIED stand) | 1,846 | 3.73 | 24.2 % | 0.158 (11.0 t) |
| l2 + 14.8 t, receipt 9.5 + 14.8 (twin) | 1,872 | 2.22 | 14.4 % | 0.194 (13.6 t) |
- The plan's 1.87 km/s is right: the real figure is 1.85–1.88 km/s (ideal impulsive is 1.71; gravity and steering losses are
  ~140 m/s). The margins are better than the plan said. At fuel_fraction 0.22 the loaded lander keeps 14–24 % with these limits.
- The lander lands safely (with ≥ 8 % left) at up to ≈ 27 t dry + payload. Rocket equation, receipt mass, full 70 t tank:
  0.22 left means a 4.02 km/s transfer. The worst-case floor of 0.194 allows a transfer of up to 4.23 km/s.

## Dispersion verification (twin, thrust ±3 % hidden from telem, mass ±2 %, start alt ±2 km; half the l2 cases 1.5 t lighter)
- pf1 stand mass 20/20: td 0.90–1.21 m/s, fuel 29.2–30.8 %. pf1 receipt mass 20/20: td 1.09–1.25, 19.3–21.4 %.
- l2 receipt mass 20/20: td 1.12–1.25, fuel 13.3–18.9 %. l2 stand mass 20/20: td 1.10–1.24, 23.0–25.0 %.
- Stress: l2 dry+payload 22.8–28.5 t × thrust 0.90/0.97/1.03 all land at ≤ 1.42 m/s; ≥ 8 % fuel up to 26.5 t.
  pf1 4.5–7.0 t × thrust 0.90/1.00 all land, ≥ 12.9 % fuel.

## Stand runs (2 of the 5 allowed; $2,000 each, no retries; requests and full results saved)
| file | vehicle | outcome | touchdown | fuel left | time | cost |
|---|---|---|---|---|---|---|
| stand_A_1.json | bp-39788 moon_pf1, payload 0, ff 0.22 | success | 1.07 m/s | 1.32 t | 1725 s | $2,000 |
| stand_A_2.json | bp-39789 moon_lander_l2, payload 14.8, ff 0.22 | success | 1.16 m/s | 3.73 t | 1733 s | $2,000 |
Both runs used flight_sw/moon_descent.py unchanged (the sha256 is in each request). Gate G0b passed: touchdown ≤ 5 m/s with ≥ 10 % fuel left.
The poster is runs/swarm/mining/stand_A_post.py (one POST, refuses to overwrite a file).

## Implications for the vehicle designs
- No design change is needed. Both vehicles pass with margin, so there is no revised design_parametric_vehicle JSON.
  The lander is not thrust-limited: T/W is 2.2–2.5 lunar g at ignition, and 2 of its 4 engines hover the landed mass.
- If propellant must be cut, the floor for descent alone is fuel_fraction 0.194 (13.6 t) for the loaded lander at receipt mass.
  Keep 0.22 because the transfer Δv is still unproven.
- Not tested: boulder hazard 37 % had no effect on the stand. Live descent from llo_depot (inc 89.2°) may start in a different
  state. The program is closed-loop on telem (vis-viva periapsis, ignition by demand), so it should cope with a non-circular
  start. Check the first live start state against the stand.

## To bind for live flight (not done; it needs the orchestrator's OK)
{"kind":"upload_flight_software","name":"moon_descent_a1","phase":"powered_descent","source":"<flight_sw/moon_descent.py>"}
{"kind":"bind_flight_software","assembly_id":"<moon_pf1 asm>","phase":"powered_descent","program_id":"moon_descent_a1"}
