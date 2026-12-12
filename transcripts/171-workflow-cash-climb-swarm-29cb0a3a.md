# Workflow · cash-climb-swarm

- Thread id: `thread:provider:claudeAgent:native-thread:provider-thread%3Aprovider%3AclaudeAgent%3Anative-thread%3Apending%253Arun%253Athread%253A1a7e5c84-7100-4a4a-8c41-9100116de608%253Aordinal%253A1%3Aw1zuwv6je`
- Relationship: subagent of [170-anthropic-hack-fable-orchestrator-key-c39cbb3a.md](170-anthropic-hack-fable-orchestrator-key-c39cbb3a.md)
- Created: 2026-12-12T19:16:04.697Z
- Provider/model: claudeAgent / claude-opus-5-5
- Messages: 1

---

### Agent-injected message · 2026-12-12T19:16:04.697Z

export const meta = {
  name: 'cash-climb-swarm',
  description: 'Read-only swarm: rivals, market, our burn, strategy config and economics, then a ranked action plan to climb cash',
  phases: [{ title: 'Scout', detail: '6 parallel read-only analysts' }, { title: 'Plan', detail: 'ranked action list' }],
}
const CTX = `You are on team "Ad Astra" (company co-36897) in a live space-economy match (Systems of Intelligence hackathon). The sim runs many ticks per second of wall clock and our cash is falling while a rival climbs. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (read CONTEXT.md, STRATEGY.md, HANDOFF.md, RUNBOOK.md as needed). Code is in spacerace/ (control/ = CLI + API client control/client.py, strategy/ = Fable strategist, tiers, autopilot, flightrules, supervisor/). Server docs snapshot: spacerace/docs_snapshot/ (actions, physics, markets). Live server: env SPACERACE_API_URL + SPACERACE_API_TOKEN; load them with: cd ~/Desktop/anthropic-hack/systems-of-intelligence && set -a; . ./.env; set +a; (token also in spacerace/.spacerace_token). Our local supervisor status: curl -s http://127.0.0.1:8080/status . Local DB: spacerace/spacerace.db (sqlite, read only).
Current state: one compute station asm-36987 (kit kit-36981) just deployed in LEO; its site-autonomy program failed the stand (heater never on, bus froze) and ANOTHER session is fixing that right now - do not work on it. Booster landing program crashes on missing x_m field - also being handled elsewhere. Autonomy is un-halted; Fable (claude-fable-5-2) + autopilot are running in the supervisor.
HARD RULES: READ ONLY. Only GET requests / read-only client methods. Do NOT submit missions, orders, bids, builds, launches, policy changes, or run any 'python -m control <cmd>' other than --help. Do not edit, commit, or restart anything. Never print API keys or tokens (filter output with grep -v -E "sk-|sr-[0-9a-f]{8}"). Be fast: aim to finish in under 10 minutes. Give hard numbers (cash, $/tick, ticks) and cite the endpoint/file you got them from.`
const LENSES = [
  ['rivals', 'COMPETITORS: Pull the leaderboard and whatever public data exists on other companies (assets, stations, orbits, market activity, RFP wins). Who is climbing fastest in cash, and exactly how are they earning (which market, which assets, what cadence)? What can we copy or block within the next few hundred ticks?'],
  ['market', 'MARKETS & RFPs: Survey every market price, saturation, order book and open RFP. Rank the revenue sources by $/tick we could capture soonest given what we own (cash ~$3.8M, one LEO compute station, a Starter Lifter at earth_alice_springs). Include anything we can sell/bid on right now with little capex.'],
  ['burn', 'OUR CASH BURN: Reconstruct our cash trajectory and every cost line (fees, upkeep, fuel, stand runs, interest, holding costs, idle penalties, Fable/API spend). Why is cash falling, how fast ($/tick), and which costs can be cut immediately? Check the local DB and /status as well as the server ledger.'],
  ['strategy', 'OUR STRATEGY CONFIG: Audit the strategist/tiers/autopilot/flightrules and the live policy (version 4, authored by tier3), budgets, in-flight cap, which spending missions queue for human approval and are sitting unapproved. Find misconfigurations that make us slow or passive (e.g. approvals stuck, caps too low, wrong market pick, rules that block launches). List the stuck queue items.'],
  ['economics', 'LAUNCH ECONOMICS: Cost and time to build+launch a second (and third) compute kit, payback tick per station at current compute price/saturation, booster reuse savings, credit line terms. What is the fastest cash-positive expansion path, and is a credit draw worth it?'],
  ['actions', 'UNUSED LEVERS: Read the full actions reference in docs_snapshot and the control CLI. List every action/money-making lever we are NOT using (power beaming, selling, contracts, RFP bids, market orders, relocate, etc.) and estimate value and effort of each for the next 1000 ticks.'],
]
const FIND = { type: 'object', properties: {
  headline: { type: 'string' },
  facts: { type: 'array', items: { type: 'string' } },
  actions: { type: 'array', items: { type: 'object', properties: {
    action: { type: 'string' }, how: { type: 'string' }, est_value_usd_per_tick: { type: 'string' }, spends_money: { type: 'boolean' }, urgency: { type: 'string' } },
    required: ['action', 'how', 'spends_money', 'urgency'] } } },
  required: ['headline', 'facts', 'actions'] }
phase('Scout')
const res = await parallel(LENSES.map(([k, p]) => () =>
  agent(`${CTX}\n\nYOUR FOCUS - ${p}`, { label: k, phase: 'Scout', schema: FIND }).then(r => r && { lens: k, ...r })))
const ok = res.filter(Boolean)
log(`${ok.length}/${LENSES.length} analysts returned`)
phase('Plan')
const plan = await agent(`${CTX}\n\nSix analysts reported (JSON below). Cross-check contradictions (spot-check key numbers yourself with read-only calls). Produce a RUTHLESS ranked plan to climb cash fastest: top 8 actions max, each with exact command or API call, expected $/tick or $ impact, cost, whether it spends money, and what blocks it. Separate: (A) do now, no spend; (B) spend - needs approval; (C) stop doing. Also a 3-line situation summary with rival vs us numbers. Plain markdown.\n\n${JSON.stringify(ok)}`, { label: 'synthesis', phase: 'Plan' })
return { plan, reports: ok }
