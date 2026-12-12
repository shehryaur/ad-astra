# Anti-crowding market valuation (markets.py)

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A646009ff-bdc9-4f4d-a737-79fe605bfe1a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:57:01.386Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:57:01.387Z

Act as the implementation sub-agent for this task.

SPEED task: targeted smoke tests only, no full-suite runs. Push by 10:05 PT. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. SHARED CHECKOUT with other delegates editing strategy/{autopilot,strategist,executor,tiers,policy}.py, flight_sw/, harness/. You may ONLY create/edit spacerace/strategy/markets.py and spacerace/tests/test_markets.py, plus at most ONE small delimited block in spacerace/strategy/strategist.py gather() that adds a "markets" key (coordinate by keeping it to a few lines). Stage by explicit path. Push: commit, then `git pull --rebase --autostash origin main && git push origin HEAD:main`. No real network calls in tests.

Goal: crowding-aware economics. Every team will pile into orbital_compute, whose price falls as P = P_base/(1+0.65*Q_world/Q_cap). Read spacerace/docs_snapshot/physics.txt sections 5-6 and actions.txt for the exact formulas and the market endpoints (GET /v1/market/macro or similar; check the docs for the real path and fields, and see how strategist's market() callable fetches today).
Build strategy/markets.py (pure functions, defensive parsing, NaN/inf/negative => ignore):
- parse_macro(raw) -> {market: {p_base, q_world, q_cap, price_now}} for beamed_energy, orbital_compute, zero_g_manufacturing, rare_metals. Use the documented defaults only as fallback: beamed_energy $480/MWh Q_cap 115; orbital_compute $620/PFLOP-tick Q_cap 90; zero_g_manufacturing $175k/t Q_cap 62; rare_metals $105k/t Q_cap 135.
- marginal_compute_revenue_per_tick(macro, our_pflops=4.5*0.656): the revenue of ONE more compute station after its own addition to Q_world, plus the revenue our EXISTING stations lose to that dilution. Net marginal = new station revenue - loss on existing stations.
- kit_payback_ticks(net_marginal, kit_total_cost) and a verdict build/hold vs ticks remaining.
- rank_markets(macro): price_now/p_base headroom per market, for Fable's context. Only orbital_compute is buildable by us today (compute_v1 kit), so the others are informational.
- leaderboard crowding hint: count of rival companies (if /v1/leaderboard lists them) as a forward Q_world estimate.
Wire: add the gather() block so the "markets" summary (numbers only; no raw strings from the game) goes into the strategist/tiers context. Also export a function autopilot can call later: should_build_next_kit(macro, cost, ticks_left) -> (bool, net_marginal, payback). Do NOT edit autopilot.py (another agent is editing it); just report the function name.
Smoke tests: the price formula; marginal < average when crowded; hold when payback > ticks_left; malformed input.
Your FINAL message MUST be plain text: pushed SHA, the function names, and one example number (net marginal $/tick at Q_world = 0, 20, 60 PFLOPs). Stop after that.
