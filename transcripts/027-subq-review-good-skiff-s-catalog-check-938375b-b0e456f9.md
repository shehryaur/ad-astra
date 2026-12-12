# SubQ review: good-skiff's catalog_check (938375b)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ab0e456f9-ee79-4491-87dd-9907c373996a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:21:55.508Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:21:55.509Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull; review commit 938375b: spacerace/tools/catalog_check.py, its tests and tests/fixtures/catalog_docs.json. Purpose: at match kickoff we run `uv run python tools/catalog_check.py runs/catalog.json --home <home_spaceport_id>` against the live GET /v1/catalog and it must flag every value our code assumes that differs from the catalog (Starter Lifter stage props/engines/thrust/eps/max_q/fairing in spacerace/sim/model.py and flight_sw/, fuel buy/load in spacerace/control/missions.py, EARTH_SHELLS in spacerace/astro/catalog.py, home corridor via astro.catalog.plan_earth_launch). Official catalog description (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs.body.txt (GET /v1/catalog section), docs_physics.body.txt, docs_actions.body.txt, quickstart.body.txt.

Check: (1) will it crash or silently PASS on plausible real-catalog shapes (lists vs dicts keyed by id, nested blueprint/stage structures, modules list, unknown key names, missing fields)? It should report MISSING, never crash, never PASS when it could not compare. (2) Does it compare against the actual constants in our code (imported, not copied), so a later code change can't make it stale? (3) Are tolerances sane (exact for ids/counts, small relative tol for floats)? (4) Exit codes and output readable at 10:30 under pressure. (5) Anything important our code assumes that it does not check (e.g. booster_landing/ascent flight_sw constants like target altitude, SECO periapsis, throttle floor 0.32, max_q in flight_sw; DIRECT_ASCENT_DESTS in control/missions.py; propellant split ratios). Run `cd spacerace && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); missing checks; nitpicks. Terse.

### Assistant · 2026-12-12T10:27:58.274Z

VERDICT: DEFECTS
pytest: 259 passed in 5.4s. Files identical at 938375b and current HEAD 3ae54e1.

DEFECTS (ranked)

1. False PASS on fuel when the catalog has nothing to compare. spacerace/tools/catalog_check.py:168-198 (fallbacks at 154, 179; no MISSING branch at 195/197).
   Input: documented real catalog shape (7 keys: bodies, commodities, earth_spaceports, modules, nodes, orbital_elements, recipes; no blueprints/propellants), --home earth_cape_canaveral.
   Expected: fuel.load/buy MISSING for lox/lch4/lh2. Actual: 6/6 PASS (e.g. fuel.load.lox_tonnes ours=414.1 catalog=414.07), because catalog_stages() substitutes our own stage masses and lox_frac() substitutes DOCS_LOX_FRAC.
   Minimal fix: track per-stage provenance; emit MISSING when any mass or lox_frac contributing to a commodity came from a fallback.

2. Exit 0 with critical assumptions unverified. spacerace/tools/catalog_check.py:263 (and 255-258).
   Input: same catalog. Expected: nonzero, since 34 MISSING include every Starter Lifter stage/fairing/max_q (max_q is published as 54,000 Pa in quickstart vs our 52,000) and every propellant. Actual: "10 PASS, 0 DIFF, 34 MISSING", exit 0.
   Fix: exit nonzero on MISSING in a critical set (or strict by default at kickoff); also reject a catalog with none of the documented keys (a cached error body currently gives all-MISSING + exit 0).

3. Crashes on plausible malformed/renamed fields instead of MISSING. spacerace/tools/catalog_check.py:221, 226, 154, 179, 233, 258.
   Input -> actual: spaceport missing/null min_azimuth_deg -> KeyError/TypeError (via astro/catalog.py:70-74); lox_frac as object -> TypeError:154; prop_mass_t "410 t" -> ValueError:179; node semi_major_axis_km object -> TypeError (astro/catalog.py:104 via plan_earth_launch); truncated JSON -> JSONDecodeError traceback:258; top-level list -> AttributeError:233. All exit 1, indistinguishable from DIFF.
   Expected: a MISSING line or a one-line "bad catalog" exit 2.
   Fix: require a Mapping root, catch JSONDecodeError in main, wrap field coercion per check.

4. Home checks are tautologies. spacerace/tools/catalog_check.py:215-228.
   Input: any catalog containing the home spaceport. Expected: verify corridor usability and that dest exists in the catalog. Actual: the corridor line is a constant PASS ("read from catalog"), and the azimuth can never fall outside the corridor because choose_azimuth/round_inside clamp (astro/azimuth.py). Only a missing home can fail.
   Fix: MISSING if dest not in catalog.nodes; drop or repurpose the corridor PASS; report azimuth and plane-change. Related: DIRECT_ASCENT_DESTS (control/missions.py:57) is only checked for the single --dest, never against catalog nodes.

5. Counts use relative float tolerance. spacerace/tools/catalog_check.py:87-94.
   Input: engines 9 vs 9.005; stage_count 2 vs 2.001. Expected DIFF; actual PASS.
   Fix: exact compare when both values are integral; keep relative tolerance for floats only.

6. Fixture does not model the documented catalog. spacerace/tests/fixtures/catalog_docs.json; spacerace/tests/test_catalog_check.py:19-24.
   It invents "blueprints"/"propellants" keys absent from the documented catalog, so no test exercises the real all-MISSING path, the false fuel PASS, or exit-code behavior.
   Fix: add a 7-key fixture test asserting fuel MISSING and the intended exit code.

7. Copied/stale constants and latent KeyError. spacerace/tools/catalog_check.py:31, 38-39, 144-147.
   STARTER_BLUEPRINT_ID is copied instead of STARTER_LIFTER.name; DOCS_LOX_FRAC/FUEL_COMMODITY are copied from docs, not code; a stage propellant outside those dicts (lh2_ntp/xenon_hall are valid PropellantTypes) raises KeyError.
   Fix: use STARTER_LIFTER.name, .get -> MISSING, one shared split table.

8. check_shells ignores catalog.bodies and altitude-only nodes. spacerace/tools/catalog_check.py:201-212 vs astro/catalog.py:94.
   Fix: include bodies in the same source order; optionally derive SMA from altitude + body radius.

MISSING CHECKS
- flight_sw constants: ascent.py:15-28 (APO_TARGET_M, SECO_PERI_M, SECO_ECC, FAIRING_ALT_M, FAIRING_MAX_Q_PA=50.0 which looks like a Pa/kPa units bug vs 52-54 kPa, MAXQ_FRAC/MAXQ_THROTTLE), booster_landing.py:22 THROTTLE_FLOOR, sim/model.py:33-34 THROTTLE_FLOOR/DEEP_THROTTLE_FLOOR. None are checked, even against STARTER_LIFTER.max_q_pa or the documented 0.32 floor.
- DIRECT_ASCENT_DESTS: each id should be verified to exist as an Earth node in the catalog.
- Fuel buy/load consistency: buy is compared to the theoretical need, not to STARTER_FUEL_LOAD_T, so a stale load can DIFF while buy PASSes.
- STARTER_LIFTER.payload_t (sim/model.py:79, 0.0) vs the documented 13.5 t LEO cargo capacity (already present in the fixture as cargo_capacity_t).
- max_q vs the documented 54,000: the real catalog will not publish it, so check the docs value directly (the tool already hardcodes DOCS_LOX_FRAC).
- Propellant split ratios are hardcoded in the tool rather than imported (no code constant exists today, but it will go stale).
- catalog "modules" is never consulted, although it is one of the seven documented keys and the only place hardware specs could live.

NITPICKS
- tools/catalog_check.py:126: `len(stages) or None` reports an explicit empty stages list as MISSING instead of DIFF.
- tools/catalog_check.py:75: list records without "id" are dropped, so find_blueprint's name/blueprint_id fallback (108-113) can never see them.
- fuel.buy item labels embed "(>= load, <= 500 t)"; use a stable id and put the bound in the message.
- PASS count is inflated by non-checks (corridor, self-referential fuel); consider a distinct ASSUMED status.
- MAX_SPOT_TRADE_T upper bound yields DIFF when >500 t is needed, although multiple trades are legal.
- No --json or section grouping; output is readable, but 44 mixed-status lines at 10:30 would be faster grouped.
