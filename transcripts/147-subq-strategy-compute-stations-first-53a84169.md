# SubQ: strategy = compute stations first

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A53a84169-a079-4dcd-af65-ae5a4eb63805`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:48:11.763Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:48:11.764Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-stratcompute origin/main` (must include cd2de97); commit, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove worktree. Scope: spacerace/strategy/ (prompt, kinds, tests), STRATEGY.md (repo root). No other files.

Team DECISION (from spacerace/harness/COMPUTE.md + FLIGHT_ECONOMICS.md): our main revenue is orbital compute stations. One compute_v1 station (packed kit 11.35 t, fits the 13.5 t LEO class) earns ~ $1,814-1,841/tick at pass duty 0.656 with our home pad's built-in 150 Mbps dish (no extra dish/relay needed), i.e. ~$16M over ~9,000 ticks, vs ~$0.75M per launch plus kit build cost ([CATALOG]). Price P = 620/(1+0.65 Q_world/90) per PFLOP-tick: each station adds 4.5 PFLOPs, so several stations remain strongly positive (10 stations world-wide -> 0.75x price). Plan: (A) the FIRST orbit should carry a packed compute kit if register_blueprint + packed build succeed before launch; (B) then repeat: build launcher (+62% stage-1 discount when a recovered core is stored) + packed compute kit, launch, deploy, site-autonomy, policy, as fast as cash allows, keeping a cash buffer; (C) RFP bids/listings/tariffs are secondary; credit only as a < 500-tick bridge when it accelerates a station (each station pays back its launch in ~400-600 ticks).
Do: (1) STRATEGY.md: add a short "Primary plan: compute stations" section at the top with these numbers, the payback math, and the 10:30 checks (module ratings/masses in /v1/catalog, kit build cost, dish present at home pad, pass duty). (2) Strategist system prompt: state this plan as the priority, with the numbers, and instruct it to propose build_assembly (launcher and packed compute kit) as approval proposals with rationale incl. payback tick, and to monitor orbital_compute_revenue_usd. Keep schema rules (anyOf, additionalProperties false, full required); schema test green. Add a prompt test asserting the compute priority text.
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA, test count. Under 60 words. Hard stop 25 minutes. No network.

### Assistant · 2026-12-12T13:51:19.665Z

1dc7bf7ede94bbd00e945e31a94235c3d4f81bde
901 passed (full suite; pushed to origin/main)
