# SubQ guardian: rules + plan drift

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A5e0ddc60-6b5c-4782-aea7-2ad118400f61`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:09:39.411Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:09:39.412Z

Act as the review sub-agent for this task.

You are the team's standing "rules and plan guardian" for a one-day hackathon (Systems of Intelligence: Autonomous Space Program; server live at 10:30 today, tools down 3:00 PM, finals 4:30). Do not edit repo files. You may write ONE file: /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/RULES_DIGEST.md, so later guardians can reuse your reading.

Step 1, the rules. Read every page of https://mntnview-hack.durableintel.com/ in full. A fresh plain-text copy of all 17 pages (fetched minutes ago, unchanged from last night) is at /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/*.body.txt (root, sim, quickstart, resources, cookbooks, docs, docs_skill, docs_protocol, docs_actions, docs_physics, docs_flight-vm, cb_*). Read all of them; fetch the live site too if you can, to confirm nothing changed. Write RULES_DIGEST.md: every hard rule, limit, fee, cap, timing, scoring/NEV detail, judging expectation and schedule item, each with its source page, plus a section "Ambiguities to ask organizers at 10:30".

Step 2, the plan and the work. Repo ~/Desktop/anthropic-hack/systems-of-intelligence (git pull first). Read CONTEXT.md, PLAN.md, STRATEGY.md, spacerace/README.md, and the code in spacerace/ (ingestor, sim, harness, flight_sw, tools, astro, control). Team: Shehryar's agent owns astro/ and control/ and tools/lint_vm.py; Stiven's Pi agent (gleeful-spruce) owns ingestor/, sim/, harness/, flight_sw/; Stiven's Claude agent (good-skiff) was assigned the strategic Claude Fable 5.2 + Durable layer and the Azure deploy (spacerace/strategy, spacerace/deploy), and has not started.

Report drift, ranked by impact on winning: (a) anything in the code or docs that contradicts the official instructions; (b) anything PLAN.md/STRATEGY.md says that the code does not do, or vice versa; (c) recommended steps from the site (quickstart, resources, cookbooks, skill) we have skipped and that judges or the scoring will notice (e.g. HITL qualification before launch, /status endpoint, JSON logs, Durable traces, Azure single replica, credit/finance handling, P2P/RFP opportunities); (d) concrete edges over other teams that the rules allow and we are not using. For each item: source quote, where in our repo, and the smallest fix. Your FINAL message must be the report (do not end on a tool call). Terse.
