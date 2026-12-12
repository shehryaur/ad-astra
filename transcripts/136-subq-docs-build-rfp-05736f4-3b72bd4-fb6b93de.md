# SubQ docs: build + RFP (05736f4, 3b72bd4)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Afb6b93de-5f1a-4e8c-96e0-acad2b04172a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:18:34.092Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:18:34.093Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docsbuild origin/main`; commit, `git pull --rebase origin main`, `git push origin HEAD:main`, remove worktree. Scope ONLY RUNBOOK.md and CHECKLIST.md (repo root). Doc owner paused; minimal edits in their style. Verify flags with `cd spacerace && uv run python -m control build --help` and `first-orbit --help`.
Add a short "Second launch: build a new assembly" block to RUNBOOK and one CHECKLIST line:
`uv run python -m control build --blueprint <id> --node <earth_spaceport> [--label L] [--insured]` previews catalog price x manufacturing multiplier, -62% of Stage 1 when a stored RecoveredBoosterCore matches at that node, +8% if insured; exits 2 without --yes; add --yes to build. Then `control first-orbit --assembly <id>` launches it (port, qualification key and propellant come from that assembly; qualify it first). Strategy: submit_rfp_bid and build_assembly are approval-only proposals; RFP asks must be 35%..100% of ceiling before bid_deadline_tick and escrow a 10% bond; `strategy proposals` shows ceiling, ask %, bond, deadline.
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA. Under 30 words. Hard stop 10 minutes. No network.

### Assistant · 2026-12-12T13:20:05.393Z

c82e68b473e894733390172eb09b7bbe0764948c
