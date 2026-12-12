# SubQ docs: B + C behaviour (8e08c66)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A419c9770-a16b-4ef8-87a8-30ddb3ce87ff`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:58:23.775Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:58:23.776Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docsbc origin/main`; commit, `git pull --rebase origin main`, `git push origin HEAD:main`, remove worktree. Scope ONLY RUNBOOK.md, CHECKLIST.md, REHEARSAL2.md (repo root). Doc owner paused; minimal edits in their style. Verify flags with `cd spacerace && uv run python -m control relocate --help`.
Add: "Re-planning a first-orbit after a failure reuses propellant already in the tanks: it buys and loads only the shortfall, and skips both when full." and "`control relocate` refuses when the assembly is not at `--from` (or is in orbit / in transit); an unknown distance/fee needs `--allow-unknown-fee` with --yes." In REHEARSAL2.md mark defects B and C "FIXED in 8e08c66". Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA. Under 30 words. Hard stop 10 minutes. No network.

### Assistant · 2026-12-12T12:59:46.761Z

5b3774698fc18717958752e8ce934aeca1a07163
