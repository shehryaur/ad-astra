# 10-min fake-server smoke: tiers ON with real keys

- Thread id: `thread:delegated-task:command%3Amcp%3A2e020a4f-4c92-41d9-8006-0c089ea5fbaf%3Adelegate-task%3Acfeaa903-39e7-4210-ac21-a878191105f4`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T18:10:48.711Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:10:48.712Z

Act as the test sub-agent for this task.

URGENT, report by 10:24 PT; hard stop at 10:25 even if incomplete. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. Do not edit code; read-only plus runs. NEVER contact https://space-race.durableintel.com: unset SPACERACE_API_URL / SPACERACE_API_TOKEN, and use only the local fake server.

Goal: the first ever end-to-end run of the tiered stack with REAL model keys, against the FAKE server, to catch crashes before going live at 10:30.
Steps:
1. Read REHEARSAL2.md for the exact fake-server + supervisor commands (look for the most recent rehearsal and the "e2e" or "autonomous" section), and RUNBOOK.md "Autonomous mode".
2. Load the model keys only: `set -a; . ../.env; set +a; unset SPACERACE_API_URL SPACERACE_API_TOKEN`. Then point SPACERACE_API_URL at the local fake you start. Use a temp DB/dir under /tmp, not the repo's runs/.
3. Run with STRATEGY_AUTONOMOUS=1 STRATEGY_AUTOPILOT=1 STRATEGY_TIERS=1 STRATEGY_MAX_USD_PER_HOUR=5 for ~6-8 minutes of wall time (fake at a fast tick rate if supported).
4. Report:
- any exception or traceback in the supervisor log (grep Traceback/Error);
- tier call counts per tier and outcomes (from /status tiers block or the tier_calls table);
- 429 counts; latencies; $ spent;
- whether proposals executed autonomously (build/launch) and whether `python -m strategy halt` then blocks the next spend;
- whether /status stays 200.
Kill all processes you started at the end.
Your FINAL message MUST be plain text: GO or NO-GO for running STRATEGY_TIERS=1 live, plus the evidence (tracebacks verbatim if any). Stop after that.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:15:57.665Z

Important: ae09219 just landed on main. Before it, Tier 2/3 got no Anthropic client in run_tiers_once, so they never ran live (also 64591e6 gatefix, 702095a kitmatch). If your run started on an older commit, `git pull --ff-only origin main` and restart the supervisor. The key GO criterion: rows for tier2 AND tier3 appear in strategy_tier_calls with outcome ok (not just tier0/tier1). Report the counts per tier. Same deadline, 10:25.
