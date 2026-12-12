# SubQ docs: compute station commands

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A22ebf684-8b70-47bc-a585-55fe8c145a0c`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:33:44.934Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:33:44.935Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docscompute origin/main` (must include 231eae1); commit, `git pull --rebase origin main`, `git push origin HEAD:main`, remove worktree. Scope ONLY RUNBOOK.md and CHECKLIST.md (repo root). Doc owner (good-skiff) may be active; keep edits minimal, in their style, and in a NEW section so you do not collide. Verify every flag with `cd spacerace && uv run python -m control <cmd> --help`.
Add a RUNBOOK section "Compute station (main revenue)" and a short CHECKLIST block with this sequence (paths relative to spacerace/):
1. `uv run python -m control blueprint register --file harness/blueprints/compute_v1.json` (prints bp-...)
2. `uv run python -m control build --blueprint bp-... --node <port> --packed [--label compute-1]` (preview; add --yes) -> kit id
3. `uv run python -m control first-orbit --assembly <launcher> --kit <kit-id|label>` (refuses a proven load over 13.5 t; qualify the launcher first)
4. `uv run python -m control deploy-kit --kit <id> --label <name>` -> station assembly asm-...
5. `uv run python -m control qualify --phase site_autonomy --program flight_sw/site_compute.py --assembly asm-... --yes` ($750 stand, once per program hash)
6. `uv run python -m control site-autonomy --file flight_sw/site_compute.py --assembly asm-...`
7. `uv run python -m control policy --assembly asm-... --duty-cycle 1.0 --enabled true`
Then watch orbital_compute_revenue_usd in /status or the dashboard. Note: module masses/power and pass duty are match-day catalog values; check harness/COMPUTE.md.
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA. Under 30 words. Hard stop 15 minutes. No network.

### Assistant · 2026-12-12T13:36:01.676Z

f429a43
