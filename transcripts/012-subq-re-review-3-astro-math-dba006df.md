# SubQ re-review 3: astro math

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Adba006df-8e56-4b25-aa5d-06ef33c1719d`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:18:32.988Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:18:32.989Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp is fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (b250ca2 or later). Target: spacerace/astro/ + spacerace/tests/test_astro.py. Spec (plain text, read fully): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_physics.body.txt and cb_astrodynamics-workbench.body.txt.

Two prior rounds fixed: TOF range checks (evaluate_transfer and porkchop raise outside [1, 200000] h), unknown-node KeyError with case-insensitive roots (sun/sol/barycenter/ssb), inverted-corridor guards, Lambert convergence on |tof(z)-tof| + overflow->LambertError + rejection within ~6e-5 deg of 0/180, plane-normal prograde choice, round_inside for azimuths in both choose_azimuth and evaluate_earth_azimuth, per-field catalog shell fallback incl. nested orbital_elements, OrbitalElements validation, linspace count 0.

Job: verify each fix with independent numerical checks (your own propagator / boundary-value checks), look for regressions (e.g. does the 1e-6 sin(dnu) guard now reject legitimate game transfers such as Hohmann-like ~180 deg Earth->Mars or LEO->GEO windows that a porkchop needs? quantify how much of a typical grid is lost; does OrbitalElements validation break any catalog body with e=0 or circular orbits?), then hunt for anything still wrong. Run `cd spacerace && uv run pytest -q tests/test_astro.py`.

FINAL message must be the report (not a tool call): ranked concrete defects (file:line, input, expected vs actual, fix), regressions, clean areas with evidence, missing tests. Terse.

### Assistant · 2026-12-12T09:25:56.001Z

## Review report — HEAD b250ca2 (`spacerace/astro/`)

Prior-round fixes: all five verified holding (details under "clean"). No regression from the 180° guard or the OrbitalElements validation. Remaining issues are edge-case robustness, none affecting normal game flows.

### Ranked defects

1. **`lambert` accepts non-finite TOF and returns a bogus conic** — `astro/lambert.py:66`
   - Input: `lambert((7000,0,0), (0,20000,0), float('inf'), 398600.4418)`
   - Expected: `LambertError`. Actual: solved `v1=(8.042, 5.678, 0)`. Cause: every `t_mid < inf` comparison is true, so bisection collapses to `z_lo`; final residual check `abs(tof(z)-inf) > 1e-6*inf` is `inf > inf` → False, so it passes. Same for `tof=nan` in some geometries (it happened to raise via the `g` check in my cases, but that is luck).
   - Fix: `if not (math.isfinite(tof_s) and tof_s > 0): raise LambertError(...)`, and make the final residual check `not math.isfinite(...) or ...`.
   - Reachability: `evaluate_transfer`/`porkchop` validate TOF, so only direct `lambert` callers are exposed. Silent-wrong-answer class, hence ranked first.

2. **`resolve_absolute` `stop_at` is case-sensitive and silently ignored if not in the chain** — `astro/kepler.py:138`
   - Input: `resolve_absolute("earth", 0, elems={earth,sun}, parents={earth:"sun", sun:"barycenter"}, stop_at="Sun")`
   - Expected: heliocentric x = 149597870.7. Actual: 149598870.7 (walked through `sun` to `barycenter`). `stop_at="sun"` gives the expected value.
   - Fix: compare `current.casefold() != stop_at.casefold()`, and raise `KeyError` if `stop_at` was never reached (same typo-safety rationale as the root fix).

3. **`lambert` with `mu <= 0` escapes `LambertError`** — `astro/lambert.py:100,147`
   - Input: `lambert((7000,0,0),(0,7000,0),3600,0.0)` → `ZeroDivisionError`; `mu=-398600` → `ValueError: math domain error`.
   - `porkchop` only catches `LambertError`, so a bad `mu_central` aborts the sweep with an unrelated exception.
   - Fix: `if not (math.isfinite(mu) and mu > 0): raise LambertError(...)` at entry.

4. **`Catalog.shell` treats an explicit `None` as a value, defeating the fallback** — `astro/catalog.py:94`
   - Input: `Catalog({"nodes": {"leo_return": {"semi_major_axis_km": None}}}).shell("leo_return")`
   - Expected: `(6778.0, 51.64)` (table fallback). Actual: `None`. `.get(key, default)` returns `None` when the key exists with a null value.
   - Fix: resolve each field with an explicit `is None` chain: `rec.get(k) if rec.get(k) is not None else nested.get(k) if ... else fallback`.

5. **`Catalog.shell` ignores top-level `orbital_elements` and `bodies`, unlike `elements()`** — `astro/catalog.py:86-98`
   - `Catalog({"orbital_elements": {"leo_return": {...}}}).shell("leo_return")` returns the table value (or `None` for a non-table node), while `elements("leo_return")` finds the record.
   - Low impact (Earth shells are nodes in the real catalog), but the two accessors disagree on where elements may live. Fix: reuse the same source list as `elements()`.

6. **Unbounded corridor width can exhaust memory** — `astro/azimuth.py:79,123`
   - Input: `choose_azimuth(28.57, 0.0, 1e9, 51.64)` → allocates a 4e9-element candidate list (hang/OOM). `evaluate_earth_azimuth` same.
   - Only `max < min` is validated. Fix: reject `max - min > 360` (or generate candidates lazily and cap `steps`).

7. **`hohmann_*`/`oberth_burn_ms` do not validate radii** — `astro/transfer.py:41,47,57`
   - `hohmann_tof_hours(-1, 7000)` → `ValueError: math domain error`; `oberth_burn_ms(1, mu, 0)` → `ZeroDivisionError`.
   - Caller-bug inputs; a `ValueError` with a message (or `r > 0` guard) would match the module's style.

### Regressions: none found

- **180° guard**: not over-rejecting. Over a 160×81 Earth→Mars porkchop (150–350 d, full departure orbit) **0/12960** cells were lost to the guard; over 160×61 LEO→GEO (2–8 h) **0/9760**. Exactly-180° Hohmann transfers *are* rejected (`Earth→Mars` 6212.8 h, `LEO→GEO` 5.291 h), but that is correct: at exactly 180° `r2 - f·r1` is collinear with `r1`, so the returned `v1` would be radial instead of tangential. The best accepted Earth→Mars grid point sits at Δν=178.9° with `v_inf=2.945 km/s` vs the analytic Hohmann 2.945 km/s. Just outside the guard band (Δν=179.99976°) the relative velocity error is 9e-6; inside it would be ≥1e-5 and growing — the 1e-6 threshold is well calibrated.
- **OrbitalElements validation**: `e=0.0`, `e=1e-12`, missing `eccentricity` (defaults 0), and `e=0.999999` are all accepted; circular catalog bodies propagate fine. Only `e=1`, `e<0`, `e=nan`, `a<=0`, `period<=0` raise. Note `Catalog.elements` would now raise on a catalog body with `e>=1` (hyperbolic) or period 0 instead of returning it/None, but the propagator is elliptic-only anyway; no game body is expected to hit this.

### Clean areas (evidence)

- **Lambert accuracy**: 5000 random Kepler arcs (a 2e3–2e5 km, e 0–0.999, inc 0–180°, 0.1–90 % of period), checked by independent two-body propagation: 0 wrong answers, 0 non-`LambertError` exceptions, worst relative position error **3.6e-7**.
- **TOF range**: `check_tof_hours` accepts exactly 1.0 and 200000.0, rejects 0.999999, 200000.0001, ±inf, nan, negatives; `evaluate_transfer` and `porkchop` raise for 0.5, 200000.1, nan, inf grids.
- **Roots**: `Sun/SUN/sol/Sol/barycenter/SSB` all resolve; `"mars"` with no elements raises `KeyError`; a parent cycle raises `ValueError`.
- **`round_inside`**: 200000 random corridors/azimuths (widths 1e-6…1e2°, bounds ±360°) → 0 corridor violations; 3000 random `choose_azimuth`/`evaluate_earth_azimuth` calls → 0 violations/exceptions.
- **`solve_kepler`**: 200000 random (e, m), e up to 0.9999 → worst residual 8.9e-16.
- **Azimuth cookbook output**: `evaluate_earth_azimuth(28.57, 35, 120, 51.64) == (45.0, 288.83, 3.95)` exactly.
- **Shell per-field fallback**: record a + nested inc → `(9999, 10)`; nested a only → `(7000, 51.64)`; nested inc only → `(6778, 10)`.
- **Tests**: `uv run pytest -q tests/test_astro.py` → **40 passed**. Full suite: 175 passed, 1 failed (`test_lint_vm::test_both_flight_programs_lint_clean`) — from the uncommitted working-tree edits in `tools/lint_vm.py`/`tests/test_lint_vm.py`, unrelated to astro.

### Missing tests

- `Catalog.elements()` has no direct test at all (nested vs top-level source, partial records).
- `stop_at` case-insensitivity / not-found behavior.
- `lambert` with `tof=inf`/`nan` and `mu<=0`.
- `Catalog.shell` with an explicit `None` field, and with top-level `orbital_elements`.
- `choose_azimuth` inverted corridor (only `evaluate_earth_azimuth` is covered).
- `evaluate_transfer` upper TOF bound (only 0.5 h is tested); `porkchop` nan/inf grids.
- A near-180° accuracy test just outside the guard (e.g., a 179.9° Kepler arc must reproduce `v1`).
