# SubQ merge + review t6-return (47a8559)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0662ab4f-af92-4eac-93a0-2245f8696af1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:29:38.525Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:29:38.526Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t6 origin/main`; remove at the end.

Step 1 MERGE origin/t6-return (47a8559, gleeful-spruce): adds spacerace/harness/blueprints/return_v1.json (a design_parametric_vehicle request body), tests/test_return_blueprint.py (6 tests), TEMPLATES.md section. First `git diff origin/main...origin/t6-return --stat`: must not change flight_sw/, sim/ physics constants, control/, supervisor/, strategy/, ingestor/, fakeserver/; if it does, report and do NOT merge. `git merge --no-ff origin/t6-return`; full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once). Only if green: push to main. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (25 min): (a) every field in return_v1.json exists in spacerace/docs_snapshot/actions.txt design_parametric_vehicle schema with the right type/range/units (quote file:line); flag any invented field or out-of-range value (e.g. engine thrust/eps limits, fairing max_q, tank sizes, L/D 0..0.65); check what the docs say about design costs/approval/build time. (b) CONFLICT: our team decision caps return capsules at 10 t until a HITL stand run confirms heavier (TEMPLATES.md); the blueprint uses a 14 t capsule entry mass. Report whether 10 t works with the same vehicle and the payload penalty. (c) Reproduce 10 seeds ascent+booster+return in the twin; check limits (peri >= 145 km, booster Q <= 72 kPa, landing zones, touchdown 3.5 m/s booster / 8.0 m/s capsule, 14.5 g). (d) Consumables cost arithmetic ($659,702 claim).

IMPORTANT: FINAL message MUST be plain text even if out of time: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, results, defects file:line + fix. Under 350 words. Hard stop 40 minutes. No network.

### Assistant · 2026-12-12T12:41:23.018Z

Merged: ee9ab3d on origin/main (t6-return merged with --no-ff; only harness/TEMPLATES.md, harness/blueprints/return_v1.json, tests/test_return_blueprint.py). No flight_sw/, sim/, control/, supervisor/, strategy/, ingestor/ or fakeserver/ changes. Suite green (757 passed at first merge; after integrating concurrent main updates 790 passed twice). Pushed.

VERDICT DEFECTS

(a) Field check: every JSON field is documented - StageSpec fields actions.txt:71-75, FairingSpec :79, HeatshieldSpec :80, design_parametric_vehicle :127. Values in range: S1 410 t in (0.1,650], 9 engines (<=33), 8010 kN (<=26,000); S2 110 t (<=320), 1160 kN (<=12,000); eps 16/78 in 8..120; fairing 4.8 m (<=9.5 Earth); L/D 0.45 in 0..0.65; cargo 14 (<=80, no vacuum_only). max_q 54,000 is the Starter Lifter's documented value (quickstart.txt:155); docs give only the 52,000 default, no upper bound. No invented fields. Docs define no design fee, approval gate or build time for design_parametric_vehicle; blueprints are slot-capped, building is build_assembly (actions.txt:151) with catalog/match-day costs, executed at a tick boundary.

(b) CONFLICT confirmed: TEMPLATES.md:50-52 caps the capsule at 10 t until a HITL stand run; TEMPLATES.md:159,162 and tests/test_return_blueprint.py:41,143 use 14 t. 10 t flies fine with the same vehicle; penalty is 4 t of useful return payload: 6 t -> 2 t (8 t bus).

(c) 10 seeds, Cape az90: at 14 t ascent 10/10, min peri 161.1 km, booster 10/10 in ASDS, Q 52.0 kPa, touchdown 2.42 m/s, capsule 10/10, 7.41 m/s, 7.03 g, ablator 0.507 t. At 10 t: peri 167.3 km, booster Q 52.1 kPa, touchdown 2.75 m/s, capsule 6.26 m/s, 6.87 g, ablator 0.532 t. All limits pass.

(d) Cost arithmetic correct: 414.07x1400 + 15.73x4800 + 4500 = 659,702. But propellant_cost_mult (physics.txt:33) is a documented multiplier omitted from the table/caveat.

Defects and fixes:
1. TEMPLATES.md:50-52 vs :159,:162; test_return_blueprint.py:41,143 - set cargo_capacity_t to 10.0, update "6 t useful" to 2 t, and the test constant until HITL confirms 14 t.
2. TEMPLATES.md:247 - "14 t capsule" exceeds the same stack's documented 13.5 t LEO capacity (quickstart.txt:157); same fix.
3. TEMPLATES.md:226-232 - note propellant_cost_mult (and that $4,500 pad fee may not apply to an ASDS landing).
