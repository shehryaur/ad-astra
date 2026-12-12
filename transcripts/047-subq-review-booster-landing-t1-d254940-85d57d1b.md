# SubQ review: booster landing T1 (d254940)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A85d57d1b-59cb-465c-be44-a640f0a64266`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:50:44.749Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:50:44.750Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-t1 origin/main`; remove at the end. Target: commit d254940: spacerace/flight_sw/booster_landing.py, spacerace/sim/booster.py and related tests. Claim: from the documented HITL stand booster_landing start (62 km alt, 95 km downrange, v_r=+380 m/s, v_t=v_rot+1550) it lands 20/20 dispersion seeds at <=2.81 m/s, Max-Q 60.7 kPa, 7.4 g, ASDS ~203 km downrange; from 15 km 20/20 RTLS.

Official rules (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_physics.body.txt (booster recovery: Q <= 72,000 Pa, load <= 14.5 g, touchdown <= 3.5 m/s, RTLS pad_error <= 1,500 m or ASDS downrange 20-680 km; recovery drag Cd 1.15, A_ref = clamp(6.5 + 0.045*m_prop_s1, 7, 28); nozzle backpressure; throttle 0 or 0.32..1; pitch -180..180 with +90 radial up default) and docs_flight-vm.body.txt (VM grammar/builtins, 4,000 ops/step, booster_landing command keys, stand start state).
Check: (1) the twin implements those equations faithfully (drag area, backpressure, throttle floor, landing success criteria, ASDS vs RTLS); (2) the VM program uses only documented builtins/keys and real telem keys (v_surface_ms, alt_m, downrange_m, pad_error_m, etc.), returns legal commands every step, never a throttle in (0, 0.32), explicit retrograde pitch, estimated ops/step well under 4,000; (3) robustness: does it still land if live fuel at separation differs (5-60 t), with wind dispersion, and if the stand's v_t uses the real spaceport latitude (v_rot = 465.1 cos(lat) sin(az)) for a few latitudes; (4) lints clean with `uv run python tools/lint_vm.py flight_sw/booster_landing.py step`. Run the suite: `cd /tmp/wt-t1/spacerace && uv sync -q && timeout 240 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, expected vs actual, minimal fix); robustness table (seeds landed per case); nitpicks. Terse.

### Assistant · 2026-12-12T10:59:51.619Z

VERDICT: DEFECTS

Target: d254940. Suite at HEAD: 381 passed. Lint: `OK: flight_sw/booster_landing.py passes Space Race Python-subset VM checks`.
Headline claim at the documented stand start does reproduce: 20/20 seeds, v_td max 2.81 m/s, Max-Q 60.7 kPa, 7.4 g; 15 km start 20/20 RTLS (pad <= 24.9 m).

Ranked defects

1. flight_sw/booster_landing.py:126 (early tangential brake, K_X at :38) - propellant robustness.
   Scenario: stand start (62 km, 95 km, v_r=+380, v_t=rot+1550, rot=408.5) with fuel at separation 5-38 t.
   Expected: lands (review criterion 3, 5-60 t). Actual: 0 landed below 39 t. 5-20 t -> rud_max_q (Max-Q 75-83 kPa > 72); 30-38 t -> hard_landing with fuel 0 and v_td ~200 m/s (fuel exhausted). Threshold is 39 t (0/10 at 38 t, 10/10 at 39 t).
   Cause: nulling 1550 m/s of tangential velocity at 62-69 km burns propellant proportional to stack mass (~22 t of 30 t by T+35 s), leaving no landing budget. The twin's default 45 t hides it (only 2.5 t margin). The repo's own nominal ascent stages at STAGE_SEP_FUEL_T=2.0 t, far below the threshold.
   Minimal fix: gate/scale the lateral brake on remaining propellant (keep a vertical-landing reserve, e.g. stop driving v_rel to 0 once fuel falls under the reserve) or time the lateral brake with the sqrt profile instead of full-throttle K_X nulling.

2. sim/booster.py:56 (also :106-107, :170) - downrange/pad_error integrate inertial velocity.
   Scenario: any rot_vel_ms != 0; spec says d(theta)/dt = v_t/r - v_rot/R_body, downrange_m = theta*R_body, so position rate is v_t - v_rot. The twin integrates x' = v_x.
   Expected vs actual: stand start touchdown downrange 122 km (polar twin following the doc equations) vs 203 km reported; a co-rotating RTLS landing at the pad (15 km start, rot=408.5) reports pad_error 23,689 m (would fail RTLS) vs 4.3 m at rot=0. Touchdown speed is correct because it subtracts rot.
   Minimal fix: return (v_up, v_x - rot_ms, a_up, a_x) from booster_derivative (x becomes surface-relative, matching start_x_m, pad_error_m and the landing-speed frame).

Robustness table (seeds landed)
- stand 62 km, rot 408.5, 45 t: 20/20 (twin), 20/20 (polar twin; downrange 122 km)
- 15 km RTLS start: 20/20 (v_td max 2.83, pad max 24.9 m)
- fuel 5 t 0/5; 10 t 0/5; 20 t 0/5; 30 t 0/5; 38 t 0/10; 39 t 10/10; 45 t 5/5; 60 t 5/5
- 15 km RTLS fuel: 5 t 0/5; 10/20/30/45/60 t 5/5 each
- latitude 0 / 28.57 / 45 / 60 / 80 deg (rot = 465.1 cos lat): 5/5 each
- azimuth factor sin(45) = 0.707 at 28.57 deg: 5/5
- corner dispersions (atm/thrust/wind extremes) at 45 t: 4/4
- live synoptic wind shear 26 m/s (doc formula), 20 seeds: 20/20
- VM budget: max 67-68 executed lines/step (4,000 limit); all telem keys (alt_m, v_radial_ms, v_rel_tangential_ms, v_air_ms, dyn_pressure_pa, atm_pressure_pa, nozzle_eps, mass_t, stage_fuel_t, body_mu_m3_s2, body_radius_m) documented; commands only throttle / pitch_deg / active_engines, never throttle in (0, 0.32).

Nitpicks
- sim/booster.py is flat-Cartesian: omits v_t^2/r, v_r*v_t/r and the r/R_body factor on v_rot. Polar cross-check: <1% on v_td/Max-Q, ~1 km downrange. Document the approximation.
- sim/booster.py:47 uses earth_atmosphere(alt) with no spaceport elevation_m (spec: h_asl = alt + elevation).
- Twin always uses the zero-live-shear wind formula; the stand defaults to the spaceport's live synoptic wind shear. Live-shear variant still lands 20/20.
- Twin clamps pitch/active_engines and accepts throttle > 1.0, so it cannot catch an out-of-contract program (server rejects those).
- load_g = hypot(thrust, drag)/mg0 vs ascent's (thrust+drag)/mg0; spec does not define "load".
- Max-Q RUD check uses the pre-step q (one step late).
- tests/test_ascent.py checks ASDS via pad_error_m rather than downrange_m, and does not assert the 3.5 m/s touchdown limit directly.
- Commit message claims 100/100; the task claim is 20/20.
