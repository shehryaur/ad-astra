# URGENT: retune ascent to pass the LIVE HITL stand

- Thread id: `thread:delegated-task:command%3Amcp%3A2e020a4f-4c92-41d9-8006-0c089ea5fbaf%3Adelegate-task%3A63604b1c-9637-4c15-8f6c-76f85fdcece1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:02:14.553Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:02:14.554Z

Act as the implementation sub-agent for this task.

URGENT. The live match is running and we can't launch until this passes. Target: pushed within 20 minutes. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/ (uv run). `git pull --ff-only origin main` first (f8a8876: docstrings became comments because the live VM rejects triple-quoted strings. NEVER use triple-quoted strings in flight_sw). Do NOT call the live server; I run the paid stand myself.

FACT, the real LIVE HITL ascent result (ground truth) is in spacerace/runs/hitl_1797102045.json, with telemetry every 15 s. Request: bp_starter_lifter_mk1, phase ascent, earth_alice_springs (lat -23.7, elev 1240 m), launch_azimuth_deg 42.669, script flight_sw/ascent_rtls.py, booster flight_sw/booster_rtls.py, payload 0, live wind_shear 39.4 m/s.
Outcome: orbit_not_achieved, "Ascent timed out at T+1800s without stable orbit (169.6 x 1003.4 km)". Our program DID command SECO (throttle 0 at T+555) with peri 170 km, but apo was 1003 km.
Server insertion rule (docs_snapshot/physics.txt:148 + the Earth row at :169): target_alt = max(target_alt_m, 145 km); Earth parking_alt 220 km; success requires peri >= 145 km, e < 0.22, apo < 4 * target_alt, AND explicit SECO. Treat apo < 4 x 220 = 880 km as the hard limit, and aim for apo <= ~500 km with peri >= 160 km. Also read telem["target_alt_m"] in the program if present, and keep apo < 3.5 x max(target_alt_m, 145 km) as a safety margin.
Live trajectory (t_s, alt km, apo km, peri km, pitch, stage): 75: 11/19 pitch 70.2; 120: 40/84 pitch 70.2; 150: 76/199 66.7 (MECO ~153 s at 80 km, v_r 1510, v_t 992, S1 fuel left 59.5 t); 270: 261/398 pitch 41.4; 360: 395/532 pitch 20.7; 450: 513/635 pitch 2.9; 540: 594/805 pitch -15.9; 555: SECO 601/1003 peri 170. Propellant left at the end 9.6 t; peak Q 21.8 kPa. The ascent is far too LOFTED versus our twin: the pitch program holds ~70 deg for too long, and APO_KP_DEG_PER_KM=0.05 is too weak to stop the apoapsis running away.
Do:
1. Run our RK4 twin for this exact case (Alice Springs, elev 1240, az 42.669, payload 0, the same programs) and compare with the live trace. Find why the twin is less lofted (e.g. the gravity-turn start, pitch-rate limits, thrust/mass, the elevation). Calibrate the twin minimally so it reproduces the live trace roughly (apo at SECO ~1000 km).
2. Retune flight_sw/ascent_rtls.py (and ascent.py the same way): an earlier and stronger pitch-over, and a stronger apoapsis gain (e.g. a larger APO_KP, allow pitch below the flight-path angle) so apo stays near 400-500 km while peri rises to >= 160 km before SECO. Keep the RTLS stage-sep reserve (60 t) and Max-Q < 50 kPa.
3. Validate in the calibrated twin: payload 0 AND the kit (11.35 t) at Alice Springs, az 42.669, 20 dispersion seeds each: apo < 700 km, peri >= 160 km, SECO commanded, booster RTLS still lands. Keep ops/step under the pinned budgets (tests from 6955fd5/7eb678d).
4. Run `uv run python tools/lint_vm.py flight_sw/ascent_rtls.py` and the flight tests. Commit only flight_sw/ (+ sim/harness calibration + tests), then `git pull --rebase origin main && git push origin HEAD:main`.
Your FINAL message MUST be plain text: pushed SHA, before/after twin results (apo/peri at SECO for payload 0 and 11.35 t, 20 seeds), and the twin-vs-live comparison. Stop after that.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:08:45.408Z

CHANGE OF TASK. The ascent is SOLVED live: flight_sw/ascent_live.py (ef7eb87) passed the live stand at 160.3 x 729 km (asymmetric APO gain 0.05 below target, 0.12 above), and first-orbit-1 is flying it now. Do NOT edit ascent_live.py, ascent_rtls.py or ascent.py; discard any WIP edits to them.
NEW TASK (urgent): the booster failed live with "booster script error: line 98: KeyError: 'x_m'" in flight_sw/booster_rtls.py. The live booster telemetry lacks x_m (see the live HITL results runs/hitl_1797102502.json and docs_snapshot/flight-vm.txt section 2.1 for the real key list). Fix booster_rtls.py (and booster_landing.py if it has the same issue) to use only documented keys (e.g. downrange_m / pad_error_m / rel_x_m), with .get fallbacks so a missing key never crashes. Re-validate RTLS in the twin (20 seeds, Alice Springs, az 42.67) and keep ops/step under the budgets. No triple-quoted strings. Commit only flight_sw/booster_*.py + tests, then pull --rebase and push. FINAL message plain text: SHA and the twin results.

### Assistant · 2026-12-12T19:10:51.971Z

SHA a2591c8 (origin/main): "booster_rtls: read downrange_m (live) with rel_x/pad_error fallbacks, not x_m"

Fix: flight_sw/booster_rtls.py no longer reads the twin-only x_m. It now uses
x = telem.get("downrange_m", telem.get("rel_x_m", telem.get("pad_error_m", 0.0)))
so the documented live keys work and a missing key cannot raise. booster_landing.py never used x_m, so it needed no change. Added a regression test covering downrange_m, rel_x_m, pad_error_m and the no-position-key case.

Twin RTLS validation, Alice Springs (lat -23.7, az 42.669, elev 1240 m), 20 dispersion seeds, RTLS reserve 60 t:
landed 20/20
max pad error 3.3 m (limit 1,500 m)
max touchdown speed 1.43 m/s (limit 3.5)
max dynamic pressure 66.8 kPa (limit 72)
max load 11.61 g (limit 14.5)
min booster fuel left 4.93 t
min fuel at stage separation 58.9 t

VM budget over the same 20 seeds: PASS, 489 ops/step (limit 4,000), 308,269 total ops (limit 12,000,000), mem 64 B, source 7,610 B (limit 24,576). lint_vm passes; 37 related tests pass.
