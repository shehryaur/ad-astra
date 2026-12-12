# SubQ merge + review t2-reentry (ca5158e)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A562f6768-0798-4d34-8c33-1b9b7f10b782`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:27:55.307Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:27:55.308Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t2 origin/main`; remove it at the end.

Step 1 MERGE: branch origin/t2-reentry (ca5158e, by gleeful-spruce) adds flight_sw/reentry.py (capsule reentry guidance) and related sim/harness/tests. Another delegate may be merging origin/t1-polar into main concurrently; fetch right before merging. `git merge --no-ff origin/t2-reentry`; resolve conflicts conservatively (keep both t1-polar's ascent changes and main's other work). Run the full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), the VM linter (tools/lint_vm.py on flight_sw/*.py) and harness vm_budget. Only if all green: `git pull --rebase origin main` (re-run tests if anything new came in), `git push origin HEAD:main`. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (adversarial, independent; do not trust the author's numbers). Author claims: stand default entry (7902.8 m/s, -3.5 deg) and leo_return deorbit (7900.8 m/s, -1.14 deg) 20/20 seeds, max touchdown 5.41 m/s, max 9.80 g, zero burn-through, min ablator 0.538 t; steep 11 km/s -8 deg correctly fails. First read the documented reentry limits in spacerace/docs_snapshot/ (and scratchpad rules if referenced): touchdown speed limit, g limit, heat flux/ablator, parachute/landing rules, HITL stand entry conditions. Check the claims meet them with margin. Then probe: flight-path angle -0.8 to -6 deg, speed 7.5-8.2 km/s, mass/ablator variations, wind, lunar-return speeds (~11 km/s at -5.5 to -6.5 deg) if the docs mention them, sensor noise/dropout, and that the VM limits hold (4000 ops/step, 12M/flight, 24,576 B, mem 65,536 B, allowed builtins only, d.get only). Report a results table.

FINAL message MUST be plain text: merged SHA on main (or why not merged), review first line `VERDICT CLEAN` or `VERDICT DEFECTS`, results table, defects as file:line + scenario + fix. Under 400 words. Finish within 45 minutes. No real network/Anthropic/Azure.

### Assistant · 2026-12-12T11:38:11.876Z

VERDICT DEFECTS

Merged ed7a2e8 to origin/main (t2-reentry merged with t1-polar and G10 work; full suite 562 passed, VM lint OK, vm_budget PASS).

Results (nominal unless noted)
| probe | result |
|---|---|
| stand entry 7902.8 m/s, -3.50 deg | confirmed; 20/20 seeds |
| leo_return 7900.8 m/s, -1.14 deg | confirmed; 20/20 seeds |
| claimed maxima (20 seeds each) | TD 5.41 m/s, 9.80 g, 0 burn-through, min ablator 0.538 t - all confirmed |
| fpa -0.8 to -5.0 deg | landed, 9.7-13.3 g |
| fpa -5.5 / -6.0 deg | RUD load 14.82 / 15.21 g |
| speed 7.5-8.2 km/s at -3.5 | landed, max 9.73 g, min ablator 0.521 t |
| mass 5/8/10.5 t | landed 4.2/5.4/6.2 m/s |
| mass 11/12/14 t | hard landing 86.6/90.6/98.3 m/s |
| ablator 0.05-1.0 t | landed; min remaining 0.005 t |
| wind +/-1, atm 0.985/1.015 | landed, max 9.80 g |
| 11 km/s -5.5 | landed 9.93 g |
| 11 km/s -6.0 / -6.5, 0.6 t | RUD load 14.56 / 15.11 g |
| 11 km/s -8, 0.03 t shield | burn-through (expected) |
| sensor noise (alt 200 m, g 0.5, heat 5%, abl 1%) x5 | 5/5 landed |
| 5% telemetry dropout x5 | 5/5 landed |
| VM limits | lint OK; 94/4000 ops/step, 188,918/12M ops/flight, 337/65,536 B mem, 3,446/24,576 B source; only mem.get |

Defects
1. flight_sw/reentry.py:37,70 - AOA_MIN_DEG=0 lets the load law drive aoa to 0 while measured g<8 in thin air. At 7.9 km/s and fpa -5.5/-6 deg aoa saturates at 30 too late and the vehicle RUDs at 14.8-15.2 g. Constant aoa 15 lands at 9.06 g; flooring aoa at 15 lands -6.0 at 11.64 g. Fix: floor aoa at AOA_TRIM (or gate the g term on dynamic pressure) and add steep-entry regression tests.
2. sim/reentry.py:77,467 - DROGUE_MAX_Q_PA=4500 is below the no-chute sea-level q (~5 kPa) for 11 t and up, so the drogue never deploys and 11-14 t hard-lands at 86-98 m/s despite the documented "parachutes alone land <= 14.0 t". Raising the gate alone causes chute-opening load RUD (14.7-16.3 g). Fix: reefed/smaller drogue with load-limited deployment, plus a 14 t regression test.
