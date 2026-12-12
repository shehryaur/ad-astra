# Workflow · crowding-rivals-localhost

- Thread id: `thread:provider:claudeAgent:native-thread:provider-thread%3Aprovider%3AclaudeAgent%3Anative-thread%3Apending%253Arun%253Athread%253A1a7e5c84-7100-4a4a-8c41-9100116de608%253Aordinal%253A1%3Awd192ebhp`
- Relationship: subagent of [170-anthropic-hack-fable-orchestrator-key-c39cbb3a.md](170-anthropic-hack-fable-orchestrator-key-c39cbb3a.md)
- Created: 2026-12-12T19:17:28.695Z
- Provider/model: claudeAgent / claude-opus-5-5
- Messages: 1

---

### Agent-injected message · 2026-12-12T19:17:28.695Z

export const meta = {
  name: 'crowding-rivals-localhost',
  description: 'Read-only: rival strategy profiles, market crowding (least-crowded niches), localhost health; tiered models',
  phases: [{ title: 'Scout', detail: 'parallel read-only watchers' }, { title: 'Plan', detail: 'Fable synthesis', model: 'fable' }],
}
const CTX = `You are on team "Ad Astra" (company co-36897) in a live space-economy match. Cash is falling while a rival climbs; many ticks pass per second. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (CONTEXT.md, STRATEGY.md, HANDOFF.md, RUNBOOK.md). Code: spacerace/ (control/client.py = API client; strategy/; supervisor/; dashboard/). Docs: spacerace/docs_snapshot/. Live server creds: cd ~/Desktop/anthropic-hack/systems-of-intelligence && set -a; . ./.env; set +a  (SPACERACE_API_URL, SPACERACE_API_TOKEN). Local supervisor: http://127.0.0.1:8080 (/status and other routes), dashboard: http://127.0.0.1:8091. Local DB: spacerace/spacerace.db (read only).
Another session is fixing the station heater (asm-36987 site autonomy) and booster landing (missing x_m) - do not work on those.
HARD RULES: READ ONLY. GET requests only. No missions, orders, bids, builds, launches, policy changes; no 'python -m control <cmd>' except --help. No edits, commits, restarts. Never print keys/tokens (pipe through grep -v -E "sk-|sr-[0-9a-f]{8}"). Finish within ~8 minutes. Hard numbers with sources.`
const W = [
  ['rival-strategies', 'sonnet', 'RIVAL STRATEGY PROFILES ONLY: For each other company (top 5-8 by cash/score), build a profile: cash trend, assets and where they are (orbits, sites, bodies), what they launch and how often, which markets they sell into, RFP wins, any visible pattern (e.g. compute-heavy, mining-heavy, trading). Identify the climbing rival and its exact engine. Say what we can copy, undercut, or avoid.'],
  ['crowding', 'sonnet', 'MARKET CROWDING: What is everyone mining/producing/selling the most? For every commodity and service market (compute, ice, regolith, metals, propellant, power, etc.) give price, saturation, number of sellers/volume, and trend. Find the LEAST crowded, highest-margin niches we could enter soonest with our assets (one LEO compute station, Starter Lifter at earth_alice_springs, ~$3.8M). Rank them.'],
  ['localhost', 'haiku', 'LOCALHOST HEALTH: Inspect our local stack: supervisor (127.0.0.1:8080, all routes you can find in spacerace/supervisor), dashboard (127.0.0.1:8091), process list (ps aux | grep -E "supervisor|dashboard|python"), recent logs (find log files under spacerace/ and ~/ modified in last hour, tail them), recent rows in spacerace.db (errors, failed missions, rejected decisions, stuck queue). List everything that is erroring, stuck, retrying, or wasting money, with evidence lines.'],
]
const OUT = { type: 'object', properties: { headline: { type: 'string' }, findings: { type: 'array', items: { type: 'string' } }, recommendations: { type: 'array', items: { type: 'string' } } }, required: ['headline', 'findings', 'recommendations'] }
phase('Scout')
const rs = (await parallel(W.map(([k, m, p]) => () => agent(`${CTX}\n\nYOUR FOCUS - ${p}`, { label: k, phase: 'Scout', model: m, schema: OUT }).then(r => r && { watcher: k, ...r })))).filter(Boolean)
log(`${rs.length}/${W.length} watchers returned`)
phase('Plan')
const plan = await agent(`${CTX}\n\nWatchers reported (JSON below). Spot-check the key numbers read-only. Write a ruthless plan in plain markdown: (1) 3-line situation, us vs the climbing rival; (2) which uncrowded niche to move into and why; (3) localhost problems to fix now, each with the fix; (4) top 6 actions ranked, marking which spend money. Keep it short.\n\n${JSON.stringify(rs)}`, { label: 'master-plan', phase: 'Plan', model: 'fable' })
return { plan, reports: rs }
