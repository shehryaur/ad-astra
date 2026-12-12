# SubQ re-review 4: astro (confirm clean)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae70c8a05-ccce-42d4-88e9-24acf47f31f7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:26:54.985Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:26:54.987Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (d97492a or later): spacerace/astro/ + spacerace/tests/test_astro.py. Spec (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_physics.body.txt and cb_astrodynamics-workbench.body.txt.

Three review rounds already happened; the last one found only input-validation edges, now fixed (non-finite TOF/mu in lambert, case-insensitive stop_at that must exist, null-safe Catalog.shell using the same sources as elements(), finite <=360 deg corridors, Hohmann/Oberth input checks). This is a sign-off round. Verify those fixes with throwaway checks, re-run a broad randomized accuracy check of lambert/state propagation/choose_azimuth against your own independent implementation, and report anything still wrong. Run `cd spacerace && uv run pytest -q tests/test_astro.py`.

FINAL message must be the report, plain text (not a tool call). Start it with exactly one line: "VERDICT: CLEAN" if you found no defect that could affect a real game call, or "VERDICT: DEFECTS" followed by ranked defects (file:line, input, expected vs actual, fix). Then list nitpicks separately. Terse.

### Assistant · 2026-12-12T09:39:45.298Z

VERDICT: CLEAN

Reviewed `spacerace/astro/` + `spacerace/tests/test_astro.py` at d97492a (no repo edits; scratch scripts in /tmp). No defects found.

Verified with an independent reference implementation:
- Round-3 fixes all hold: lambert rejects non-finite TOF/mu; `stop_at` is case-insensitive and must lie on the parent chain; `Catalog.shell` is null-safe per field and reads top-level `orbital_elements`/`bodies`; corridors must be finite, ordered and <= 360 deg; Hohmann/Oberth reject bad inputs.
- State propagation vs an independent true-anomaly element->state + RK4 reference: rel err < 1e-9.
- Kepler solver stress (3000 random cases, e -> 1): residuals converged.
- Lambert vs true orbit (1500 random arcs, Sun/Earth/moons-like scales): 1500/1500 accepted, worst v1 rel err 2.5e-10. Checking each answer's own conic (r2 on the conic + exact Kepler TOF): worst 1.4e-7 rel, only in a near-parabolic case where my check itself loses precision.
- Porkchop on Earth->Mars and LEO->GEO grids: 0 cells rejected by the near-180 guard.
- `choose_azimuth` vs 0.005 deg brute force: always inside the corridor, within 0.07 m/s (effective cost) of the dense optimum.
- `cd spacerace && uv run pytest -q tests/test_astro.py`: 52 passed.

Nitpicks (not defects):
- catalog.py:76-84 vs 86-102: `elements()` searches the top-level `orbital_elements` before the node record; `shell()` searches the node record first. Same node could resolve from different records in the two accessors; align the orders.
- azimuth.py:73-103: the analytic refinement only checks the exact-incidence azimuth, so the result can be ~0.07 m/s above the true optimum on the 0.25 deg grid (effective cost, not server-scored). The docstring slightly oversells "refine analytically".
- azimuth.py:54-70: corridor bounds are validated for finiteness but lat/target_inc/v_orb are not; a NaN there silently yields a NaN `AzimuthChoice` instead of raising. Catalog data is trusted, so minor.
- lambert.py:82: the 180 deg guard kicks in at ~6e-5 deg; just below it v1 is ~3e-5 relative off. Reasonable trade-off, worth documenting the precision cliff.
- kepler.py:37-50: `OrbitalElements` validates a/e/period but not finiteness of the angles; a NaN inclination silently propagates NaN states.

Out of scope: the full suite has 1 failure (`test_lint_vm.py::test_both_flight_programs_lint_clean`) caused by uncommitted working-tree edits to `tools/lint_vm.py`, unrelated to astro.
