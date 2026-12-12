# SubQ re-review: booster T1 fixes (ff44482)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Adc43a8b6-31df-4037-841a-5c529ca5aa96`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:09:24.840Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:09:24.840Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-t1r origin/main`; remove at the end. Target: the t1-fixes changes merged at ff44482: spacerace/flight_sw/ascent.py (booster fuel reserve: Stage 1 separates with ~55 t left), spacerace/flight_sw/booster_landing.py, spacerace/sim/booster.py (downrange rate v_x - rot, pad elevation in atmosphere, reject out-of-range throttle/pitch, post-step max-Q), spacerace/sim/ascent.py, harness/, and the new end-to-end test (ascent -> actual separation state -> booster landing). Rules (plain text): spacerace/docs_snapshot/physics (orbit insertion: peri >= 145 km, e < 0.22, apo < 4x target, explicit SECO; booster: Q <= 72 kPa, load <= 14.5 g, touchdown <= 3.5 m/s, RTLS <= 1.5 km or ASDS 20-680 km) and flight-vm.

Claim to verify: from the real separation state, 20 seeds: 20/20 booster landed (max 2.47 m/s, max Q 61.3 kPa) AND 20/20 orbit (min periapsis 160.5 km, >= 17 t left in Stage 2, max Q 25.7 kPa). Re-run it yourself, then stress: 52 vs 54 kPa max_q, thrust/atm/wind corners, live synoptic wind shear, a few launch latitudes/azimuths (Cape 28.57, Kourou 5.2, Vandenberg-like 34.7 polar), payload 0 vs a few tonnes. Check both programs lint clean (`uv run python tools/lint_vm.py flight_sw/<f> step`) and stay within VM budgets (`uv run python -m harness.vm_budget`). Run `cd /tmp/wt-t1r/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, expected vs actual, minimal fix); robustness table (orbit x/20, landed x/20 per case); nitpicks. Terse.

### Assistant · 2026-12-12T11:17:57.793Z

VERDICT: DEFECTS

Change-set claim re-run at ff44482 (Cape 28.57, az 90, 20 seeds): reproduced exactly.
- Ascender 20/20 orbit: min periapsis 160.5 km, min Stage-2 propellant 17.08 t, ascent max Q 25.7 kPa.
  (17.08 t leaves only 0.08 t over the stated ">= 17 t".)
- Booster 20/20 landed: max touchdown 2.47 m/s, max Q 61.35 kPa, max load 11.6 g, ASDS pad error 60.8-64.1 km (zone 20-680 km).
- `tools/lint_vm.py ... step`: ascent OK, booster_landing OK.
- `python -m harness.vm_budget`: both PASS (ascent 249 ops/step, 241,360/flight; booster 406 ops/step, 127,987/flight; mem 332 B / 64 B).
- `uv run pytest -q`: 428 passed in 38.6 s.

DEFECTS (ranked)
1. flight_sw/ascent.py:18,86 - polar/low-rotation launch never inserts.
   Scenario: lat 34.7, az 180 (also 170), 20 seeds.
   Expected: orbit, as at Cape/Kourou. Actual: 0/20 orbit; 900 s timeout, apo up to 22,050 km, final periapsis -767 km. The apo-hold law pitches straight up while v_t ~ 0 (no rotation assist), then over-rotates in vacuum; SECO never fires because apo > 4x target.
   Minimal fix: widen PITCH_MIN_DEG to -40 and the bias clamp floor to -60. Verified locally: 20/20 at Cape, Kourou, Vandenberg 180 and 170 (min periapsis 157.1 km). Pre-existing, not introduced by ff44482 (same failure with STAGE_SEP_FUEL_T=2).
2. harness/search.py:35 - search space caps stage_sep_fuel_t at 30 t while DEFAULT_PARAMS/flight_sw ship 55 t.
   Scenario: any re-tune with harness/search.py.
   Expected: candidates preserve the booster-recovery reserve. Actual: every sampled candidate stages at <= 30 t; measured from real separation states, 50 t -> 1/20 landed, <= 48 t -> 0/20. flight_score (line 52) also rewards Stage-2 fuel only, so even a wider range would prefer early staging.
   Minimal fix: range (45, 70) and add a booster-landing term/constraint to flight_score.

Robustness (20 seeds unless noted; orbit, landed)
  Cape 28.57 az90 (claim)          20/20  20/20
  max_q 52 kPa                    20/20  20/20
  max_q 54 kPa                    20/20  20/20   (identical: actual Q 25.7 is far below both)
  corner atm1.015 thr.99 wind+1    20/20  20/20
  corner atm.985 thr1.01 wind-1    20/20  20/20
  corner atm1.015 thr.99 wind-1    20/20  20/20
  corner atm.985 thr1.01 wind+1    20/20  20/20
  live shear 20 m/s               20/20  20/20
  live shear 40 m/s               20/20  20/20
  live shear 52 m/s               20/20  20/20   (ascQ 26.0, landQ 61.5, td 2.82)
  Kourou 5.2 az90                 20/20  20/20   (minPeri 160.3, landQ 60.7, pad 69-73 km)
  Vandenberg 34.7 az180            0/20  20/20*  (ascent timeout; booster RTLS pad 0-0.4 km)
  Vandenberg 34.7 az170            0/20  20/20*
  payload 2 t                     20/20  20/20   (min Stage-2 15.5 t)
  payload 5 t                     20/20  20/20   (min Stage-2 13.4 t)
  payload 8 t                     20/20  20/20   (min Stage-2 11.1 t)
  200 random seeds               200/200 200/200 (tdmax 2.84, landQ 61.4)
  wide disp 60 seeds (atm .97-1.03, thr .98-1.02) 60/60 60/60 (tdmax 2.93)
  * landed is a degenerate RTLS after the failed ascent (separation downrange ~0); it is not a successful mission.

NITPICKS
- tests/test_ascent.py:156 asserts landed >= 18, weaker than the claim/PLAN 20/20, and never asserts the ">= 17 t Stage 2" claim (margin is only 0.08 t at payload 0).
- sim/booster.py: flat Cartesian booster model - no +v_t^2/r or Coriolis terms and no curvature, unlike the polar ascent engine (physics 4.1); v_rot is not scaled by r/R, so the handoff is off by ~5 m/s vs the ascent's dtheta = v_t/r - v_rot/R.
- sim/booster.py:49 applies synoptic wind to booster recovery drag; physics 4.2 says "zero synoptic wind term" for booster recovery drag (wording is ambiguous, worth confirming).
- flight_sw/ascent.py:28 the 55 t reserve has ~3 t margin: 52 t -> 20/20, 50 t -> 1/20; booster fuel at touchdown 1.7-2.7 t.
- sim/ascent.py still silently clamps out-of-range throttle/pitch (0.1 -> 0.32, pitch 100 -> 90) while sim/booster.py now raises ValueError - asymmetric VM fidelity.
- sim/ascent.py wind_speed_ms implements only the unseeded wind branch; the live synoptic-shear branch had to be emulated for the stress above.
- tests/test_ascent.py:138 v_rot = 465.1*cos(lat) ignores sin(az) - correct only for az=90.
