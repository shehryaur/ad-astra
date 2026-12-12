# SubQ review: astro physics/math

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A02a419fc-a3b7-4912-8e30-0b213ecedbed`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T08:45:28.420Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 9

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T08:45:28.422Z

Act as the review sub-agent for this task.

Review only; do not edit files. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Target: the astrodynamics package spacerace/astro/ (azimuth.py, kepler.py, lambert.py, transfer.py, catalog.py) and its tests spacerace/tests/test_astro.py. It must match the hackathon simulator's published physics spec, saved as plain text at /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/docs_physics.body.txt and cookbook /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/cb_astrodynamics-workbench.body.txt (read both fully).

Check with math, not vibes: azimuth convention (0=N, 90=E) and corridor handling incl. wrap-around corridors or ones spanning >180 deg; cos(inc)=cos(lat)sin(az) and retrograde/negative cases; Kepler solver convergence at high e and M near ±pi; position/velocity rotation matrix and perifocal velocity formula; mu derived from period; parent-chain summation; Lambert (universal variables): bracketing logic, the y<0 region, near-180-degree and near-0 transfers, long TOF, prograde/retrograde selection for inclined/polar orbits (z-component test may be wrong for high-inclination transfers), units; Oberth/Hohmann formulas; tof clamp [1,200000] h; catalog accessor robustness. Run `cd spacerace && uv run pytest -q tests/test_astro.py` and write small throwaway checks in /tmp if useful (numeric cross-checks against independent formulas).

Report: a ranked list of concrete defects (file:line, failing input, expected vs actual, suggested fix), then missing test cases worth adding. Say explicitly if you find nothing wrong in an area. Be terse.

### Assistant · 2026-12-12T08:47:56.720Z

Now let me run numeric cross-checks. I'll write an independent harness in /tmp.

### Assistant · 2026-12-12T08:48:07.860Z

Kepler/state/parent-chain look sound. Now the Lambert deep-check with an independent RK4 two-body integrator.

### Assistant · 2026-12-12T08:50:19.516Z

The RK4 cross-check is unreliable for large TOF (fixed step count). Let me redo with analytic conic propagation from the returned state.

### Assistant · 2026-12-12T08:52:51.721Z

My independent propagator has an arc-branch bug; let me verify TOF directly on the returned conic instead.

### Assistant · 2026-12-12T08:55:14.507Z

No mpmath available. I'll verify the questionable cases with an adaptive Dormand–Prince integrator instead (fully independent of conic formulas).

### Assistant · 2026-12-12T08:56:49.834Z

Lambert is clean in the practical regime (RK45 confirms ~1e-12 for Earth–Mars); only near-180° geometry loses ~1e-4. Now the remaining areas: azimuth edges, transfer clamps, catalog robustness.

### Assistant · 2026-12-12T09:00:11.164Z

Let me try to confirm the latent `cosh` overflow in the Lambert bracket expansion with a targeted search.

### Assistant · 2026-12-12T09:00:53.185Z

## Review: `spacerace/astro/` vs PHYSICS_SPEC + cookbook

Method: independent checkers in `/tmp/astro_review/` (elementary-orbit propagation, Dormand–Prince RK45 ODE integration, high-e Kepler sweep), full spec/cookbook read, `uv run pytest -q tests/test_astro.py` → **24 passed**. No repo files edited.

### Ranked defects (confirmed unless marked latent)

1. **`astro/transfer.py:84-110` — `evaluate_transfer` accepts TOF outside the server range.**
   Input: `evaluate_transfer(..., tof_hours=0.5, ...)` → returns `TransferOption(tof_hours=0.5)`. Spec: `tof_hours ∈ [1.0, 200000.0]`; the server rejects it. `porkchop` clamps, direct callers don't. Expected: `ValueError` (or clamp). Fix: validate or `clamp_tof_hours` at entry.

2. **`astro/kepler.py:132-134` — unknown node silently returns the origin.**
   Input: `resolve_absolute("typo", 0.0, lambda n: None, lambda n: None)` → `((0,0,0),(0,0,0))`. Expected: `KeyError`. Fix: distinguish a known frame origin from an unknown id (explicit root/origin set, or raise when `elements_of` returns None for a non-root id).

3. **`astro/azimuth.py:113-127` — `evaluate_earth_azimuth` does not validate the corridor.**
   Input: `evaluate_earth_azimuth(28.57, 350.0, 10.0, 51.64)` → `(10.0, 70.93, 3915.96)`: `steps = max(1, round(-340*4)) = 1`, so only the two endpoints are scanned. `choose_azimuth` raises on the same input. Expected: same `ValueError`. Fix: add the `max_az_deg < min_az_deg` guard.

4. **`astro/lambert.py:129-131` — silent TOF loss at very small TOF.**
   Input: `lambert((1e5,0,0),(86602.5,5e4,0),tof_s,398600.4418)` for `tof_s = 1e-5` returns exactly the same `(v1,v2)` as `tof_s = 0.01` (bisection stops at `1e-12*|z|` while `t(z) ∝ sqrt(y)`, i.e. TOF resolution is ~1e-2 s at the `y=0` boundary). Expected: a distinct solution or `LambertError`. Fix: stop on `|tof(z)-tof_s| <= 1e-9*tof_s` and raise if the bracket can't resolve it. Outside the game's `tof ≥ 1 h`, so low severity.

5. **`astro/lambert.py:103-106` — overflow guard placed after the overflow point (latent).**
   `math.cosh` overflows at `sqrt(-z) ≈ 710` (`z ≈ -5e5`), but the guard raises only at `z_lo < -1e7`. If the doubling loop ever reaches that region, `OverflowError` escapes and `porkchop` (which catches only `LambertError`) aborts. 20k targeted random probes did not trigger it, so unconfirmed. Fix: guard at `-5e5`, or convert `OverflowError` to `LambertError` inside `tof_of`.

6. **`astro/transfer.py:26-28` — `clamp_tof_hours(nan) == 200000.0`.**
   `min(200000, nan)` keeps 200000, then `max(1, ...)`. Expected: NaN out or raise. Fix: explicit `math.isfinite` check.

7. **`astro/catalog.py:86-95` — `shell` discards a catalog `a` when `inc` is absent.**
   Input: `Catalog({"nodes":{"leo_return":{"semi_major_axis_km":9999.0}}}).shell("leo_return")` → `(6778.0, 51.64)` (static table), ignoring 9999. Expected: `(9999.0, 51.64)` or `(9999.0, None)`. Fix: fall back per-field, not per-record.

### Limitations (not defects)

- **Near-180° Lambert**: only `|sin Δν| < 1e-12` is rejected; at 180.11° RK45-verified relative position error is `7.3e-5` (arrival-velocity error `2.6e-4 km/s`), both branches. Worth documenting or raising the threshold if that accuracy matters.
- **Wrap-around corridors** (`min > max`, e.g. `[350, 10]`) are unsupported; the spec defines `[min, max]` plainly, so this is a future-catalog risk, not a spec violation.
- `lambert.py:110-117` assumes `y(z)` has a single root when bisecting to the `y=0` boundary; fuzzing found no counterexample.

### Missing test cases

- **Azimuth**: retrograde target (`inc > 90`, e.g. 150°), corridor spanning >180°, `min == max`, southern latitude, exact analytic candidate inside the corridor, `evaluate_earth_azimuth` vs `choose_azimuth` consistency, invalid corridor.
- **Kepler/state**: `e = 0.99/0.999999` with `M` near `±π`, retrograde `inc = 150°`, `resolve_absolute` with `stop_at` and with a parent cycle, unknown node, `period <= 0`.
- **Lambert**: long-way arc (`Δν > 180°`), near-0° and near-180° geometry, hyperbolic (`A < 0`), long TOF (Earth–Mars), explicit boundary-condition check (propagate returned `v1` for `tof` and compare `r2`), `normal=` on a polar plane (covered) plus retrograde flip, `mu` scaling.
- **Transfer**: clamp endpoints `[1, 200000]`, out-of-range `evaluate_transfer`, `porkchop` skipping a `LambertError` pair and honoring `max_dv_ms`, Hohmann equal radii, Oberth at nonzero `v_inf`.
- **Catalog**: dict-shaped containers, nested `orbital_elements`, static-shell fallback, unknown spaceport/shell `KeyError`.

### Clean areas (evidence)

- **Kepler solver**: sweep `e ∈ {0 … 0.999999}` × 1441 values of `M ∈ [−2π, 2π]`: worst residual `4.4e-16`, zero failures. Clean.
- **State propagation** (rotation matrix, perifocal position/velocity, `mu` from period, retrograde): worst `4.9e-11 km`, `2e-14 km/s` vs an independent classical-element propagation for `inc ∈ {0, 20, 55, 90, 97.6, 120, 170}`. Clean.
- **Parent-chain summation**: exact (error 0.0) for Sun→Earth→Moon; cycle detection raises `ValueError`. Clean (`stop_at` is exclusive, matching its docstring).
- **Azimuth formula/convention**: matches spec exactly (`0=N, 90=E`; due-east ⇒ `inc = lat`; retrograde target 150° achieved exactly; >180° corridors fine; cookbook `(45.0, 288.83, 3.95)` reproduced).
- **Hohmann/Oberth**: formulas match spec; LEO→GEO gives 5.291 h, 2398/1457 m/s; Oberth `v_inf=0` gives `(√2−1)v_circ`. Clean.
- **Catalog accessors**: list- and dict-shaped containers, nested elements, shell fallback, `KeyError` on unknown ids all behave. Clean apart from item 7.
- **Lambert, practical regime**: Earth–Mars 6400 h/9500 h verified by independent RK45 to `3.8e-12` relative position; all 6000 fuzzed solves returned finite results with no non-`LambertError` exceptions. Correctness in the game's TOF range is clean; earlier apparent mismatches were artifacts of my own propagator and were retracted.
