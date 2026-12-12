# SubQ fix Q-docs: PLAN/STRATEGY drift

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A356a6288-be32-4720-a66c-7de6fb85c008`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:03:56.576Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:03:56.576Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-docs origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY PLAN.md and STRATEGY.md at the repo root (docs only, no code).

Fix these (from the rules/plan guardian):
1. STRATEGY.md: write the credit interest exactly as the official docs do: "0.00015/tick (= 0.015% per tick)" wherever it appears (lines ~18 and ~67); keep the arithmetic ($375/tick on $2.5M) consistent.
2. PLAN.md: replace the stale test count (it says 259) with "see `uv run pytest -q`" or the current count from running `cd spacerace && uv sync -q && uv run pytest -q` in the worktree.
3. PLAN.md + STRATEGY.md: state plainly that the strategist currently runs with a LOCAL tracer (decisions in strategy_decisions + JSON logs); the Durable Intelligence tracer is wired at check-in when the Durable endpoint/SDK is handed out.
4. STRATEGY.md: weather_override is NOT sent by the control loop (launches always hold safely on a scrub); note it as a manual/strategy option only.
5. STRATEGY.md: earth_surface_transfer (relocate on a long scrub) and an export spot_trade sell are planned mission kinds, not yet in control/ (they are being added next); and that strategist decisions are recommendations today: auto-execution of low-risk missions (listings, tariffs, export sales of held goods) is planned, spending actions (credit, buy orders) will require operator approval.
6. Add to PLAN.md "Match-day questions for organizers": match horizon (10,080 ticks vs 4.5 h build window) and max_q (52 vs 54 kPa; the catalog decides via tools/catalog_check.py).
Keep everything else unchanged and terse. Commit "docs: PLAN/STRATEGY drift from guardian 3" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash.

### Assistant · 2026-12-12T11:04:58.053Z

0257b71bbfdd04bac7fc84ed1884685fe6630335
