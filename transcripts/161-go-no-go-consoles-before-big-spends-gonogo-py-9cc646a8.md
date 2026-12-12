# Go/no-go consoles before big spends (gonogo.py)

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A9cc646a8-aa22-4624-a633-7f47962998e0`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:57:09.827Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:57:09.828Z

Act as the implementation sub-agent for this task.

SPEED task: targeted smoke tests only, no full-suite runs. Push by 10:05 PT. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. SHARED CHECKOUT: other delegates are editing strategy/{autopilot,strategist,tiers}.py, flight_sw/, harness/. You may create spacerace/strategy/gonogo.py and spacerace/tests/test_gonogo.py, and add ONE small delimited call in spacerace/strategy/executor.py at the point just before an autonomous spend executes (right next to the existing kill-switch/staleness checks from 43a2e2f). Stage by explicit path. Push: commit, then `git pull --rebase --autostash origin main && git push origin HEAD:main`. No network calls.

Goal: a NASA-style go/no-go poll. Before any ONE-WAY spend (build_assembly, launch/first_orbit, draw_credit, relocate, requalify, buy orders over policy cap "gonogo_min_usd", default 100000), run plain-code "consoles". Each returns GO or NO-GO with a reason:
- TREASURY: cash after the spend >= policy cash_reserve; debt within max_debt.
- WEATHER: the home pad isn't scrubbed / weather OK (for launch kinds only; unknown weather = NO-GO).
- PAYLOAD: kit ready / assembly exists (for launch kinds).
- QUALIFICATION: a matching qualification exists (for launch kinds). Reuse the existing control guard functions if they exist; don't duplicate logic.
- LEDGER: no outcome_unknown, failed-unacked or in-flight mission/batch on the same resource.
- DATA: state age <= policy/env max (reuse the staleness gate).
All GO => proceed. Any NO-GO => refuse, logging every console's verdict, and expose the last poll on /status (reuse whatever decision log 43a2e2f added).
Read policy via strategy.policy.get(conn). Consoles must be pure/fast (ms) and fail closed on missing data.
Smoke tests: all GO executes; each console's NO-GO blocks; missing data => NO-GO; reversible kinds (sell, small listing) skip the poll.
Your FINAL message MUST be plain text: pushed SHA, the consoles implemented, where it's called. Stop after that.
