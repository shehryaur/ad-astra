# SubQ merge + review t10-rtls (71ae296)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0afcf555-a708-424d-96d7-0d16f3f9f6b2`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:20:33.747Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:20:33.747Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-rtls origin/main`; remove at the end.

Step 1 MERGE origin/t10-rtls (71ae296, gleeful-spruce): adds flight_sw/booster_rtls.py (a separate booster_landing program with boostback to the launch pad; ASDS booster_landing.py stays the default), harness sweep `--recovery asds|rtls|both`, harness/RTLS.md, tests. Check `git diff origin/main...origin/t10-rtls --stat`: if it changes flight_sw/ascent.py, booster_landing.py, reentry.py, sim/ physics constants, control/, supervisor/, strategy/, ingestor/, report exactly what and do NOT merge unless trivially safe. `git merge --no-ff origin/t10-rtls`; full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), VM lint on flight_sw/*.py, vm_budget, return-key contract. Push only if green. Merge commit ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (25 min): author claims RTLS Cape 20/20 (pad <= 4 m, TD 2.42 m/s, Q 51.9 kPa, 11.61 g), Kourou 20/20; within the 13.5 t class both RTLS and ASDS are 20/20; RTLS needs 60 t S1 propellant at separation (59 t -> 34/40) vs ASDS 54-55 t. KEY QUESTION: with the CURRENT ascent program on main (what does it leave at separation? stage_sep_fuel_t / reserve constant), does RTLS actually get >= 60 t at separation for payloads 0/8/13.5 t at Cape and Kourou az90? Run `uv run python -m harness.sweep --seeds 20 --recovery rtls` and report a table (orbit, booster landed, pad error, TD, Q, g, S1 at sep, min S2 at SECO). If the reserve is not met, state what ascent change is needed and its orbit cost. Also check the docs allow choosing the booster program per flight (control uploads flight_sw/booster_landing.py by default; `--booster-program` path flag exists?).

IMPORTANT: FINAL message MUST be plain text even if out of time: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, the RTLS table, recommendation: should RTLS be our default (yes/no + why). Under 300 words. Hard stop 40 minutes. No network.

### Assistant · 2026-12-12T13:20:49.105Z

The branch touches two sensitive files, but both changes are backward-compatible: `flight_sw/ascent.py` keeps `STAGE_SEP_FUEL_T = 55.0` as the default and only reads an optional `mem["stage_sep_fuel_t"]` pre-seed (new `STAGE_SEP_FUEL_RTLS_T = 60.0`); `sim/ascent.py` only adds an optional `initial_mem=None` parameter. No physics constants, control, supervisor, strategy or ingestor changes. That's trivially safe, so I'll merge.

### Assistant · 2026-12-12T13:27:17.165Z

Merged: 8531cb2 (t10-rtls 71ae296 into main 286fa10; pushed to origin/main). Suite: 868 passed. VM lint OK on every flight_sw program (site_compute via step_site), vm_budget PASS, return-key tests pass.

VERDICT DEFECTS

RTLS booster, 20 seeds, az90, current ascent reserve (55 t):

| Site | Payload | Orbit | Landed | Pad m | TD m/s | Q kPa | g | S1@sep t | Min S2 t |
|---|---|---|---|---|---|---|---|---|---|
| Cape | 0 | 20/20 | 0/20 | 9 | 47.65 | 53.5 | 11.61 | 53.9-55.0 | 17.20 |
| Cape | 8 | 20/20 | 3/20 | 5 | 16.87 | 51.9 | 11.61 | 53.9-55.0 | 11.17 |
| Cape | 13.5 | 20/20 | 20/20 | 4 | 2.68 | 51.9 | 11.61 | 53.9-55.0 | 7.07 |
| Kourou | 0 | 20/20 | 0/20 | 16 | 85.98 | 51.9 | 11.61 | 53.9-55.0 | 18.36 |
| Kourou | 8 | 20/20 | 0/20 | 10 | 38.50 | 51.9 | 11.61 | 53.9-55.0 | 12.34 |
| Kourou | 13.5 | 20/20 | 6/20 | 6 | 17.42 | 51.9 | 11.44 | 53.9-55.0 | 8.36 |

With a harness-seeded 60 t reserve all six are 20/20: pad 4-5 m, TD 2.35-2.46, Q 51.9, g <=11.61, S1 58.85-59.84. The author's 60 t claim is correct; the reserve is just not reachable in flight. Ascent stages at <=55 t (actual 53.9-55.0), so RTLS is not flyable as shipped.

Needed ascent change: stage at a 60 t reserve for RTLS (e.g. RTLS ascent constant STAGE_SEP_FUEL_T=60, or a mission-level mem seed; control has none). Orbit cost: no orbit loss at 0/8/13.5 t (all 20/20), but min S2 at SECO drops ~0.5 t (13.5 t Cape 7.07 -> 6.55) and ~1 t at the payload cliff (23 -> 22 t).

Per-flight booster choice: yes, `control first-orbit --booster-program <path> --booster-program-name` (default booster_landing.py). No flag for the ascent reserve; that is the gap.

Recommendation: no, RTLS should not be the default. It needs 5 t more S1 reserve, ~0.5 t less S2 margin, leaves only 0.12 t at Kourou, and its reserve is not wired into the flight path. ASDS stays 20/20 at 13.5 t with more margin.
