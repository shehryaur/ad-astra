# SubQ merge + review t1-polar2 (061c642)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A50a4b42b-c042-4380-beb7-1565a027ffb3`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:01:00.980Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:01:00.981Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-polar2 origin/main`; remove at the end.

Step 1 MERGE origin/t1-polar2 (061c642, gleeful-spruce): flight_sw ascent energy-based best-effort cutoff for hopeless polar cases; earlier throttle bucket (worst booster max Q 69.8 -> 63.4 kPa) and booster descent cap 44 -> 38 kPa; harness run_leo_delivery fix (booster downrange used 465*cos(lat) instead of including sin(az)); TEMPLATES.md corrected (claims the Vandenberg booster "dead zone" was a harness artifact). `git merge --no-ff origin/t1-polar2`, resolve conservatively (main has t2-nochute/t2-fixes/T4 work; keep both). Full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo port flakes may be rerun once), VM lint on flight_sw/*.py, harness vm_budget, tests/test_return_keys.py. Only if green: push to main. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (independent, do not trust author numbers): full regression sweep, 20 seeds each: Cape lat 28.5 az 90, Kourou lat 5.2 az 90, Vandenberg lat 34.7 az 180 and 170, Cape az 45 and 135; payload 0/2/5/8 t at Cape; polar 2.5 t and 3 t. Report orbit, booster landed, landing zone (RTLS <= 1.5 km / ASDS 20-680 km), max Q (ascent and booster, limit 72 kPa, also note vs 52/54 kPa vehicle max_q in the catalog), max g (14.5), touchdown (3.5 m/s), min S2 prop at SECO. Verify the downrange fix physically: is booster downrange velocity from Earth rotation = 465*cos(lat)*sin(az) m/s (east component projected on the launch azimuth)? Confirm the energy cutoff never fires on a case that would have reached orbit (compare against main before merge on the same seeds). VM limits 4000 ops/step, 12M/flight, 24,576 B.

FINAL message MUST be plain text even if out of time: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, results table, defects file:line + fix. Under 400 words. Hard stop 45 minutes. No network.

### Assistant · 2026-12-12T12:06:03.697Z

Review sub-agent report.

MERGED: cdb93c5 (merge of origin/t1-polar2 061c642 into main 7d08b5c), pushed to origin/main. No conflicts. Full suite 689 passed, VM lint on flight_sw/*.py OK, harness.vm_budget PASS (ascent 360 ops/step, 328k/flight; booster 406; reentry 94), tests/test_vm_budget.py+test_lint_vm.py 61 passed. tests/test_return_keys.py does not exist in this tree (only on another branch, c2d52c7); nothing to run.

VERDICT CLEAN

Independent sweep, 20 seeds each (flight_sw ascent + booster, corrected rotation):

case                 orb bst zone  Qasc Qbst   g   TD  minS2(t)
cape 28.5 az90 0t     20  20 ASDS  25.7 53.3 11.6 2.84 17.20
kourou 5.2 az90 0t    20  20 ASDS  25.7 52.1 11.6 2.40 18.36
vdb 34.7 az180 0t     20  20 RTLS  26.3 55.3 11.6 2.68  2.66
vdb 34.7 az170 0t     20  20 RTLS  26.3 55.2 11.6 2.28  3.17
cape 28.5 az45 0t     20  20 ASDS  26.0 63.7 11.6 2.81 12.73
cape 28.5 az135 0t    20  20 ASDS  26.0 63.7 11.6 2.81 12.73
cape az90 0/2/5/8 t   20 each, 20 ASDS each, Qbst 52-53, TD<=2.84, minS2 17.20/15.67/13.36/11.17
vdb az180 2.5 t       20  20 RTLS  26.1 55.0 11.6 2.43  0.27
vdb az180 3 t         10  20 RTLS  26.0 54.9 11.6 2.71  0.00
vdb az170 2.5/3 t     20  20 RTLS  26.1 54.9 11.6 2.82  0.90/0.39

Landing zone: RTLS pad error 0.01-0.81 km (limit 1.5); ASDS 34.1-72.9 km (20-680). No gap landings. Touchdown max 2.84 (limit 3.5), load max 11.61 g (limit 14.5), ascent Q max 26.3 kPa. Booster Q 63.7 kPa is under the 72 kPa booster limit but above the 52 kPa vehicle / 54 kPa catalog figures - those apply to the ascent vehicle, not booster recovery (physics spec: booster Q <= 72,000).

Downrange rotation: correct. Surface velocity is ΩR cos(lat) eastward; projecting on launch azimuth (unit vector sin az east, cos az north) gives 465.1 cos(lat) sin(az): Cape az90 408.7, az45/135 289.0, Kourou 463.2, Vandenberg az180 0.0, az170 66.4 m/s. Using the old 465 cos(lat) at Vandenberg az180 (382.4 m/s) reproduces the ~3.0 km pad error/hard landing; the corrected value lands at 0.06-0.24 km. The "dead zone" was indeed a harness artifact.

Energy cutoff vs pre-merge main (same 280 seeds): cutoff fired on 20 seeds. In every one, pre-merge ended with identical periapsis, or timed out; zero cases where pre-merge reached an orbit that post did not. One seed (vdb 3 t az180) improved timeout -> orbit at peri 149.1 km (above the 145 km safe floor). No regression.

Defects: none.
