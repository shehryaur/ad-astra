# URGENT: adapt to the live /v1/catalog schema

- Thread id: `thread:delegated-task:command%3Amcp%3A2e020a4f-4c92-41d9-8006-0c089ea5fbaf%3Adelegate-task%3A0a816c19-02ed-4618-bcfd-4a2c9482fd73`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T18:09:04.256Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:09:04.256Z

Act as the implementation sub-agent for this task.

URGENT, the match starts 10:30 PT. Push the fix by 10:25 at the latest; push partial fixes as soon as each one works. Targeted tests only. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. Pull origin main first. SHARED CHECKOUT: other delegates edit flight_sw/, harness/ and strategy/facts.py. Stage by explicit path. Push: `git pull --rebase --autostash origin main && git push origin HEAD:main`. NO calls to the live server (use the saved file).

The REAL live catalog is saved at /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/catalog_live.json. Copy it into spacerace/tests/fixtures/catalog_live.json; it's public data, OK to commit. Top-level keys: active_shocks, earth_spaceports, economy, macro_economy, meta, modules (a list of 27), nodes (a list of 96; orbital nodes carry orbital_elements {a, e, inc_deg, ...}), processes, recent_impacts, recipes, sim_hours, space_catalog, spot_prices_by_hub, spot_prices_earth, tick. Our code was written against a guessed schema.

Running `bash scripts/kickoff.sh --dry-run --compute-kit` (it reads this catalog) gives "6 PASS, 0 DIFF, 40 MISSING (39 critical) -> exit 3", which STOPS kickoff. Missing: every starter-lifter stage field (no "blueprints" key), propellant isp/tank_mass_frac/lox_frac, fuel loads, all EARTH_SHELLS semi_major_axis_km/inclination_deg (they ARE in nodes[].orbital_elements.a / inc_deg), and "dest.leo_return: no catalog inclination/semi-major axis" in astro.plan_earth_launch.
Fix, in priority order:
1. astro.plan_earth_launch and everything reading node orbits (astro/catalog.py, control/missions.py): read nodes as a LIST, with orbital_elements.a and inc_deg. This must work, or first-orbit can't plan the launch. Verify `control first-orbit` planning code paths parse the fixture (dry, without POSTs).
2. Module masses for the compute kit preflight: modules is a list whose entries have no "id" key. Find the real key (name/module_id/kind) and the mass field, and fix the kit-mass resolution so compute_v1's modules resolve. Check that the kit mass comes out ~11.35 t (<= 13.5) from the live data, and report the exact live number.
3. tools/catalog_check.py: map the shells to nodes; where the live catalog genuinely doesn't publish something (starter lifter stages, propellant isp, lox_frac, fuel loads), classify it as MISSING-NON-CRITICAL (known unpublished, documented in docs/quickstart). That way the check exits 0 when everything that IS published matches. Don't hide a real DIFF: compare every field the live data does publish (e.g. modules' masses, the earth_spaceports corridor, propellant prices if present).
4. Search the catalog for anything that changes our assumptions (Starter Lifter data under another key, macro_economy curve params vs markets.py defaults, economy/credit params). Report the values.
Finally, run `cd spacerace && SPACERACE_CATALOG_FILE=... bash scripts/kickoff.sh --dry-run --compute-kit` if the script can take a file; else run tools/catalog_check.py on the fixture, and show the exit code.
Your FINAL message MUST be plain text: SHAs, the catalog_check summary line, the live kit mass, and the assumption changes found. Stop after that.

### Assistant · 2026-12-12T18:16:29.065Z

Now I'll fix the orbit accessors in `astro/catalog.py` to read the live catalog's list-shaped nodes and `orbital_elements.a`/`inc_deg`.
