# SubQ re-review: catalog_check (35e52f9)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ab1faf965-7a3f-4014-9aac-2ed18f78e230`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:31:21.267Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:31:21.268Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; review origin/main at 35e52f9 or later in a clean worktree (`git fetch && git worktree add /tmp/wt-cc origin/main`, then work there; the main checkout has other agents' WIP). Target: spacerace/tools/catalog_check.py, its tests and fixtures (incl. tests/fixtures/catalog_documented_keys.json), and its use in spacerace/scripts/kickoff.sh. It runs at match kickoff against the live GET /v1/catalog and must never report PASS for something it could not actually compare.

A prior review found: false PASS on fuel via fallbacks to our own values; exit 0 with critical MISSING; crashes on malformed fields; tautological home checks; float tolerance on integers; unrealistic fixture; copied constants; shells ignoring bodies. The author reports all fixed (exit codes 0 pass / 1 DIFF / 2 unusable file / 3 critical MISSING; --allow-missing; INFO for docs-only 52/54 kPa and 13.5 t; --json). Verify each fix with throwaway catalogs (documented 7-key shape, malformed values, partial blueprints, lists vs dicts, a catalog where our values genuinely differ) and confirm kickoff.sh stops correctly on 1/2/3. Look for any remaining false PASS, crash, or wrong exit code. Official catalog description (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs.body.txt (GET /v1/catalog), docs_physics.body.txt, quickstart.body.txt. Run `cd /tmp/wt-cc/spacerace && uv sync -q && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); nitpicks. Then remove the worktree (`git worktree remove /tmp/wt-cc --force`).

### Assistant · 2026-12-12T10:36:52.847Z

All review checks are done. Cleaning up the worktree before reporting.

### Assistant · 2026-12-12T10:37:04.062Z

VERDICT: DEFECTS

Verified fixed: the fuel/vehicle checks no longer fall back to our own constants (documented-keys-only catalog gives MISSING, exit 3), exit codes 0/1/2/3 behave as specified, --allow-missing only clears exit 3, integer counts compare exactly, home/dest checks are no longer tautological, shells read bodies, and the fixture values match the official docs (shells, propellant table, 410/110 t stages, 54 kPa, 13.5 t, Cape Canaveral corridor). `uv run pytest -q` in the clean worktree: 306 passed. kickoff.sh stops on 1/2/3 (exit 2 always, 1/3 unless --accept-diff). Remaining problems:

1. False PASS on non-finite catalog numbers — spacerace/tools/catalog_check.py:123 (with number() at :111-114)
   Input: catalog with `"prop_mass_t": 1e400` (valid JSON, parses to inf), `"semi_major_axis_km": 1e400`, `"isp_vac_s": Infinity`, `"inclination_deg": Infinity`.
   Expected: MISSING (malformed). Actual: `PASS starter.stage1.prop_mass_t: ours=410.0 catalog=inf`, `PASS shell.leo_return.semi_major_axis_km`, etc., because `abs(a-b) <= REL_TOL*max(...)` evaluates `inf <= inf` → True. This is exactly "PASS for something it could not actually compare".
   Minimal fix: in number(), after float conversion `if not math.isfinite(v): raise Malformed(f"{name} is not finite")` (or check finiteness of a/b in same()).

2. Crashes on malformed values (the "never crashes" fix is incomplete) — spacerace/tools/catalog_check.py:289 and :140
   Inputs: a node `"semi_major_axis_km": 0` → ZeroDivisionError at :289; `"engines": 10**400` (or any huge JSON int) → OverflowError in number() at :114; corridor `min_azimuth_deg == max_azimuth_deg == 1e308` → OverflowError in round_inside.
   Expected: MISSING check, exit 3. Actual: traceback, process exit 1. Because kickoff cannot distinguish a crash from DIFF, `kickoff.sh --dry-run --accept-diff` printed the ZeroDivisionError traceback and then "DIFF/MISSING accepted" and exited 0.
   Minimal fix: add ZeroDivisionError and OverflowError to guarded()'s except tuple (:140), and/or reject non-positive semi-major axis with Malformed before :289; wrapping float() in number() keeps the per-check MISSING message.

3. String-typed malformed numbers are reported DIFF instead of MISSING — spacerace/tools/catalog_check.py:118-119
   Input: `"prop_mass_t": "410 t"`, `"lox_frac": "0.78"`.
   Expected: MISSING (module docstring: "the catalog does not publish it (or it is malformed)"). Actual: `DIFF starter.stage1.prop_mass_t: ours=410.0 catalog='410 t'`, which tells the operator to "fix the constant named". (Dict/list values do become MISSING, so only the string branch is wrong.)
   Minimal fix: `if isinstance(ours, str) != isinstance(theirs, str): raise Malformed(...)`; keep equality only when both sides are strings.

Nitpicks:
- same(True, 1) → PASS for `reusable`; a numeric 1 for a bool field is a type mismatch.
- load_catalog catches only JSONDecodeError/UnicodeDecodeError: passing a directory, or a deeply nested JSON file, gives a traceback exit 1 instead of exit 2.
- --json can emit `Infinity`/`NaN` (not strict JSON) on the inputs above, since json.dumps allows them.
- kickoff.sh --accept-diff help says "continue past catalog_check DIFFs", but it also accepts exit 3 MISSING (and, per defect 2, an exit-1 crash).
- tests/test_kickoff.py only exercises exit 1; no test drives kickoff with exit 2 or 3. tests/test_catalog_check.py's malformed test asserts only `any(MISSING)`, so defect 3 passes the suite; there is no test for a=0 or non-finite values.
- REL_TOL=1e-3 on shells allows ±6.8 km on LEO semi-major axis; exact catalog constants could use a much tighter tolerance.
- find_blueprint's name fallback cannot see list-shaped records without an "id" (records() drops them), so it only works for dict-shaped containers; conservative, but dead in the common shape.
