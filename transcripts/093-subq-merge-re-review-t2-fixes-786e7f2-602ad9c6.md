# SubQ merge + re-review t2-fixes (786e7f2)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A602ad9c6-028d-4c48-9dea-cbe63f681be7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:46:56.861Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:46:56.862Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t2fix origin/main`; remove at the end.

Step 1 MERGE origin/t2-fixes (786e7f2, gleeful-spruce): flight_sw/reentry.py floors aoa at AOA_TRIM (15 deg); sim/reentry.py drogue becomes a 100 m2 pilot chute with a 14 kPa gate and main opens at 70 m/s. `git merge --no-ff origin/t2-fixes`, resolve conservatively (keep main's other work, incl. any t4-templates merge). Full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo port contention flakes may be rerun), VM lint on flight_sw/*.py, harness vm_budget. Only if green: push to main. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (independent). Author claims: -5.5/-6.0 deg land at 9.65/11.64 g; 11 km/s -6.0 at 8.09 g; 11 t and 14 t land at 6.57/7.41 m/s; standard entries 20/20 (worst 6.84 g, 5.61 m/s). Reproduce with 20 seeds where cheap. KEY QUESTION: sim/reentry.py is OUR twin of the server physics. Read spacerace/docs_snapshot/ carefully for every parachute/reentry rule (who deploys chutes - server automatically or flight software command? deploy limits, max load, touchdown speed limit, heat limits). Is the new chute model justified by the docs or is it fitting the sim to make tests pass (risk: real server lands 11-14 t hard)? If flight_sw must command deployment, confirm it does so within documented limits. Also check the aoa floor doesn't hurt shallow entries (-0.8 to -2 deg skip-out / overshoot?) or heat load / ablator margin. VM limits 4000 ops/step, 12M/flight, 24,576 B, mem 65,536 B.

FINAL message MUST be plain text: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, results table, defects as file:line + scenario + fix, and a one-paragraph verdict on sim fidelity vs docs. Under 400 words. Finish within 40 minutes. No real network.

### Assistant · 2026-12-12T11:55:07.674Z

MERGED: a51d50c (origin/main). Merged origin/t2-fixes 786e7f2 --no-ff onto 77f6493, then origin/main 96a7d60 (no conflicts beyond the three t2 files). Full suite after both merges: 646 passed. flight_sw/*.py VM lint OK. vm_budget: ascent/reentry/booster all PASS (reentry 94 ops/step max, 337 B mem, 3,714 B source).

VERDICT CLEAN

RESULTS (20 seeds each, reproduced independently):
case                      landed  worst load  worst TD  min ablator
stand entry, 8 t          20/20   6.84 g      5.61 m/s  0.557 t
leo_return, 8 t           20/20   6.84 g      5.60 m/s  0.546 t
stand entry, 11 t         20/20   6.88 g      6.57 m/s  0.545 t
stand entry, 14 t         20/20   7.04 g      7.41 m/s  0.534 t
7,900 m/s, -5.5 deg       20/20   9.65 g      5.61 m/s  0.563 t
7,900 m/s, -6.0 deg       20/20  11.64 g      5.61 m/s  0.565 t
11,000 m/s, -6.0 deg      20/20   6.84 g      5.57 m/s  0.461 t
shallow -0.8/-1.5/-2.0     20/20   6.84 g      5.61 m/s  >=0.553 t

DEFECTS / NOTES:
1. sim/reentry.py:76,88 - comments claim 14 t drogue opens at q ~ 13.7 kPa and is ~60 m/s at 8 km; measured q is 5.5-5.8 kPa at 24.8 km and 48 m/s at 8 km. Scenario: anyone reasoning about opening loads from the comment gets 10 g where the sim flies ~4 g. Fix: state measured values.
2. Author claim 11 km/s -6.0 = 8.09 g not reproduced (6.84 g, 20 seeds); not a failure, still well under 14.5.
3. Pre-existing, not from this merge: flight_sw/reentry.py:71,86 returns "chute_deploy", but docs_snapshot/flight-vm.txt:63 lists no chute key for atmospheric_reentry; chutes_deployed/chute_max_mass_t are telemetry, implying the server deploys automatically. If the server strictly enforces unknown keys, the reentry command could be rejected below 25 km. Fix: remove chute_deploy from flight software if the server auto-deploys, and make the twin auto-deploy.

Sim fidelity vs docs: the main area is derived from the documented "parachutes alone land <= 14.0 t" and 7.5 m/s design (physics.txt:158, 8.0 m/s limit), and the old constants hard-landed that documented 14 t case at 98 m/s, so the change is doc-justified, not test-fitting. The 100 m2 drogue, 14 kPa gate and 70 m/s main gate are unconstrained model choices, but physically plausible (10 g opening at 14 t/14 kPa) and contradicted by no doc. The 15 deg aoa floor raises downrange ~20% on shallow entries (3.76 Mm at -0.8 deg) yet causes no skip-out, timeout or heat/ablator regression; it lowers peak load and heat.
