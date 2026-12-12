# SubQ merge + review t4-templates (b793084)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A6d7a0879-2c05-4162-9274-35c9a6c60bac`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:39:41.645Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:39:41.645Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t4 origin/main`; remove at the end.

Step 1 MERGE origin/t4-templates (b793084, gleeful-spruce): harness/TEMPLATES.md + mission template parameter sets (leo_delivery at 0/2/8/13.5 t, leo_return) and tests. WARNING: the branch also changed flight_sw pitch floor / apoapsis bias, which overlaps the already-merged t1-polar fix (main has PITCH_MIN_DEG -40, bias clamp floor -60, verified 20/20 at Cape lat 28.5 az 90, Kourou lat 5.2 az 90, Vandenberg lat 34.7 az 180 and az 170) and T2 reentry (ed7a2e8). Before merging, diff flight_sw/ between main and the branch. Merge with `git merge --no-ff origin/t4-templates`; for flight_sw/ascent.py conflicts or semantic changes: keep main's values unless the branch's values are proven at least as good on ALL of: the 4 sites x 20 seeds orbit+booster landing, payload 0-8 t, plus the template cases. Run the full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; leo_return template tests should now run since T2 is on main), VM lint (tools/lint_vm.py on flight_sw/*.py), harness vm_budget. Only if all green and no ascent regression: `git pull --rebase origin main` if needed, push to main. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW: independently reproduce TEMPLATES.md margins for a sample (each template at Cape and Kourou, 10 seeds); verify the stated limits: Vandenberg polar cannot orbit 8 t/13.5 t and booster lands in the RTLS(<=1.5 km)/ASDS(20-680 km) dead zone (~3 km) -> no recovery. Suggest the cheapest fix for the dead zone (e.g. shift separation/boostback to land <=1.5 km RTLS or >=20 km ASDS) with numbers if you can find one quickly. Check templates are consumable by control/ (do any control missions read them? if not, say so).

FINAL message MUST be plain text: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, results table, defects as file:line + scenario + fix. Under 400 words. Finish within 45 minutes. No real network.

### Assistant · 2026-12-12T11:53:57.758Z

Merged SHA: T4 merge 140fd5b, pushed as main 77f6493 (both now ancestors of origin/main 96a7d60; later agent pushes moved the tip). Conflict resolution: ascent.py kept main's version (branch diff was comment-only, values -40/-60 already on main), PLAN.md unioned.

VERDICT CLEAN

Results
| Check | Result |
|---|---|
| Full suite (spacerace, uv run pytest -q) | 631 passed, on the pushed tree |
| VM lint flight_sw/*.py | ascent, booster_landing, reentry OK (one file per invocation) |
| harness.vm_budget | PASS: ascent 249, reentry 94, booster 406 ops/step |
| Ascent regression | None: merged ascent.py is byte-identical to origin/main; no need for the 4-site sweep |
| Sample reproduction (each template, Cape+Kourou, 10 seeds) | Matches TEMPLATES.md: orbit/booster 10/10, min peri 160.1-163.7 km, S2 7.1-18.4 t; leo_return 10/10, td 5.4 m/s, 9.8 g, 0.54 t |
| Vandenberg limits | Confirmed: 0t/2t 20/20 orbit but 0/20 booster, pad error 2.88-3.85 km -> "none"; 8t/13.5t 0/20 orbit |
| control/ consumability | No. No control/ or strategy/ code imports harness.templates; control's "leo_return" is a destination node, not the template |

Dead-zone fix (cheapest, tested): add a near-pad position term to booster_landing, e.g. thrust_x = clamp(-K_X*v_x - (0.01*x if abs(x) < 5000 else 0.0), ...). Vandenberg 0t/2t go 0/10 -> 10/10 RTLS, pad error <=0.1 km, touchdown <=3.0 m/s, fuel left 5.7-5.9 t (cost ~0.6 t of 6.5 t); Cape/Kourou stay 10/10 ASDS at 55-73 km because the gate never triggers. Pushing to ASDS instead needs ~+17 km (~57 m/s average, ~0.4 t+) and the guidance has no downrange target, so RTLS is cheaper.

Minor doc notes (non-blocking)
- spacerace/README.md:111 says the control plane "loads" the templates; nothing does today. Fix: say "holds", or wire control to import them.
- spacerace/harness/TEMPLATES.md touchdown column is stale: 0t Cape 2.5 vs reproduced 2.8 m/s, 8t Cape 2.7 vs 2.9, 0t Vandenberg 2.7 vs 2.8. Fix: regenerate with `python -m harness.templates` and paste the table.

Worktree /private/tmp/wt-t4 removed.
