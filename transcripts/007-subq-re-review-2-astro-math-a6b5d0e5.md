# SubQ re-review 2: astro math

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aa6b5d0e5-6928-4899-9444-3c01974f95f7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:02:07.330Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:02:07.331Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp is fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence at commit fc4ffe1 or later. Target: spacerace/astro/ (azimuth.py, kepler.py, lambert.py, transfer.py, catalog.py) + spacerace/tests/test_astro.py. Spec (plain text, read fully): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/docs_physics.body.txt and cb_astrodynamics-workbench.body.txt in the same folder.

A previous review found and we fixed: TOF range validation, unknown-node KeyError in resolve_absolute, inverted-corridor guard, Lambert convergence on |tof(z)-tof| with overflow -> LambertError, per-field shell fallback, inward rounding of the azimuth (round_inside), plane-normal-based prograde selection (normal=r x v). Verify each fix is correct and did not introduce regressions (e.g. does the new Lambert stopping rule ever raise on valid game-range inputs, 1 h..200000 h, LEO to Jupiter scales; does round_inside ever change the chosen azimuth's inclination meaningfully; does roots={'sun'} in resolve_absolute break realistic catalog parent names like 'Sun' or 'sol'?). Then independently hunt for anything still wrong, using independent numerical checks (your own propagator / Lambert boundary-value checks) rather than reading alone. Run `cd spacerace && uv run pytest -q tests/test_astro.py`.

Report: ranked concrete defects (file:line, input, expected vs actual, fix), regressions from the fixes, and remaining missing tests. State clean areas explicitly with the evidence. Terse.

### Assistant · 2026-12-12T09:17:02.747Z

# Astro review report

`cd spacerace && uv run pytest -q tests/test_astro.py` → **30 passed**. (Full suite: 156 passed, 1 unrelated failure in `test_lint_vm::test_both_flight_programs_lint_clean`, `flight_sw/ascent.py:62` `d.get` arity — outside this target.)

## Ranked defects

1. **P2 `catalog.py:89-96` — per-field fallback is only half implemented.**
   Input `Catalog({"nodes":{"leo_return":{"semi_major_axis_km":9999,"orbital_elements":{"inclination_deg":10}}}}).shell("leo_return")`
   Expected `(9999.0, 10.0)`, actual `(9999.0, 51.64)` (nested inc ignored, shell-table inc substituted). For a non-shell id (`weird_node`, same record) actual `None`.
   Cause: nested lookup only runs when top-level `a` is None. Fix: read each field independently, e.g. `a = rec.get("semi_major_axis_km", nested.get("semi_major_axis_km"))` (same for `inc`), then fall back per field.

2. **P2 `azimuth.py:131` — `evaluate_earth_azimuth` can return an azimuth outside the corridor.**
   Input `(28.57, 35.0, 80.0006, 28.9)` → actual `80.001` (> max). Input `(28.57, 35.0004, 50.0, 120.0)` → actual `35.0` (< min). The server rejects outside-corridor launches; `choose_azimuth` is safe (uses `round_inside`) but this cookbook-compatible public function is not.
   Fix: apply `round_inside` before returning, and recompute `v_rot_ms`/`dv_plane_ms` at the returned azimuth (currently they correspond to the unrounded angle).

3. **P2 `lambert.py:80` — near-180° geometry silently returns a wrong solution.**
   Guard is `|sin dnu| < 1e-12` (~6e-11 deg from 180), but accuracy dies when `1-cos dnu` hits machine epsilon. Input `r1=(1 AU,0,0)`, `r2` at `179.999999°`, `tof=8760 h` → returned conic misses `r2` by `0.63 · r_jup`; at `tof=200000 h` by `20 · r_jup`. Verified by independent RK45 and stable across `rtol` 1e-9…1e-14 (so not an integrator artifact); at `179.999°` the error is already `2.3e-5` relative.
   Fix: raise `LambertError` when `(1 - cos dnu)` is below ~1e-10 (or `|sin dnu| < 1e-6`), or add a post-solution residual check of the conic time against an independent tof.

4. **P3 `kepler.py:118,136` — default root set is case-sensitive.**
   With `parent_of("earth") == "Sun"` (or `"sol"`, `"Sol"`, `"SOL"`), `resolve_absolute("earth", …)` raises `KeyError: no orbital elements for 'Sun' and it is not a root frame`; `"sun"` works. The spec names frames "Sun, Earth, Moon…", so a catalog-derived parent name in that form breaks the default call.
   Fix: compare `current.casefold()` against a casefolded root set (and optionally accept `sol`/`barycenter` aliases or treat `parent_of(...) is None` as root).

5. **P3 `transfer.py:137` — `porkchop` silently clamps out-of-range TOFs** while `evaluate_transfer` raises. Grid `[0.5, 300000]` → `[1.0, 200000.0]` with no signal. Either raise (consistent with `check_tof_hours`) or make the clamping explicit in the API/doc.

6. **P3 `kepler.py:53,87-91` — no element validation.** `OrbitalElements(..., orbital_period_hours=0.0)` → `ZeroDivisionError` at line 91; negative `a` → negative `mu` → `ValueError` from `sqrt`; `e ≥ 1` is only rejected inside `solve_kepler`. Validate in `from_catalog`/`state_at_hours` with a clear message.

7. **P3 `lambert.py:148` — exact parabolic transfer (`y == 0`) raises "degenerate Lagrange coefficient g"** although a valid solution exists. Measure-zero, but a Barker fallback or a small-`y` reformulation would close it.

8. **P3 `transfer.py:154-158` `linspace`**: `count <= 1` returns `[start]`, so `linspace(0,10,0)` is `[0]`, not `[]`; negative counts silently behave like 1.

9. **P3 `azimuth.py:35-39` `reaches_target`**: `dv_plane_ms < 1.0` heuristic reports `True` for a target that is unreachable but only ~1 m/s away.

## Regressions from the previous fixes

- **TOF range validation** (`transfer.py:26-42,105`): correct at the boundaries. `check_tof_hours` accepts 1.0 and 200000.0; rejects 0.999999, 200000.1, ±inf, NaN. `clamp_tof_hours` rejects NaN/inf. `evaluate_transfer` at 1 h and 200000 h runs (LEO→Jupiter: `v_inf` 2.5e5 km/s at 1 h, 45.9 km/s at 200000 h). No regression; only the `porkchop` inconsistency (#5).
- **`resolve_absolute` unknown-node KeyError** (`kepler.py:133-138`): works and the cycle guard is intact, but the new strictness turns any legitimate non-`"sun"` frame origin into `KeyError` (#4). Behavior change, not a math regression.
- **Inverted-corridor guard** (`azimuth.py:121-122`): both `evaluate_earth_azimuth` and `choose_azimuth` raise `ValueError` for `(350,10)`; `plan_earth_launch` propagates it. No regression.
- **Lambert convergence/overflow** (`lambert.py:100-146`): no spurious raises found. 12 transfer angles × 11 TOFs spanning 1 h…200000 h at LEO→Jupiter scales all solved; every solution checked independently (hyperbolic: 80-digit `Decimal` propagation, 60/60 exact to <1e-6; elliptic/long TOF: RK45, relpos ≤ 1.4e-9). The only remaining bad region is the pre-existing near-180 ill-conditioning (#3), which the stopping-rule change did not introduce.
- **`round_inside`** (`azimuth.py:108-126`): does not change inclination meaningfully. `d(inc)/d(az) ≤ 1` (analytically, max at lat 0), and a brute-force sweep over lat ∈ {-89…89}, all 360°, ±0.0005° rounding gives a worst change of exactly `5.0e-4°`. Corridor containment asserted over 8 lats × 8 targets × 4 corridors; narrow-corridor fallback stays inside.
- **Per-field shell fallback**: fixes the covered case (`a` present, `inc` missing → fallback inc) but is incomplete (#1).

## Clean areas (evidence)

- **Kepler propagation** (`kepler.py:87-108`): independent perifocal-element formulas and an independently written universal-variable propagator agree; worst `|Δr| = 1.3e-7 km`, `|Δv| = 1.7e-13 km/s` over Earth/GEO/Jupiter/high-e cases and full periods.
- **`solve_kepler`** (`kepler.py:58-70`): residual < 3e-18 for e ∈ {0.9, 0.99, 0.999, 0.9999, 0.999999, 0.99999999, 0.9999999999}, m from 1e-15 to π−1e-6.
- **Lambert general branch**: 400 random geometries mu=Sun, 0 bad, worst relative position error 4.1e-8 (verified by independent propagation); 1 h…200000 h sweep at many angles including near-180, no bad solutions outside the near-180 band.
- **`choose_azimuth`/`round_inside` corridor compliance**: always inside over the sweep above.
- **TOF validation and inverted corridor**: as listed under regressions.

## Missing tests

`test_astro.py`: `evaluate_earth_azimuth` output vs corridor (would catch #2); `Catalog.shell` mixed-level fields (#1); `resolve_absolute` root aliases/case and parent-cycle `ValueError`; Lambert near-180 (179.999999°) vs an independent BVP; TOF exactly 1/200000 accepted and 200000.1 rejected; `porkchop` clamping; `state_at_hours` high-e and period-0; `Catalog.elements` list/dict/`bodies` shapes; `earth_shell_tof_hours` unknown shell; retrograde orbit with an explicit `normal`; polar/high-latitude `choose_azimuth`; `linspace` count 0.
