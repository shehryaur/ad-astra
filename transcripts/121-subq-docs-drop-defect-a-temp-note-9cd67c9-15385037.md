# SubQ docs: drop defect-A temp note (9cd67c9)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A15385037-c9eb-4d64-82d1-893758841c3d`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:40:33.774Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:40:33.775Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docsA origin/main`; commit, `git pull --rebase origin main`, `git push origin HEAD:main`, remove worktree. Scope ONLY RUNBOOK.md, CHECKLIST.md, REHEARSAL2.md (repo root).

Defect A (first spend after a cold start against a server with >16 ticks of history failed on the pre-connection eviction gap) is FIXED in 9cd67c9 (receipt floor = max(max_receipt_seq, ingested cursor seq) at first send; e2e: fake advanced 30 ticks before connect, first orbit done). Remove the temporary RUNBOOK/CHECKLIST note about the first-orbit-2 fallback for defect A (keep the general advice that a failed mission is re-planned with a new mission id, if present elsewhere). In REHEARSAL2.md mark defect A "FIXED in 9cd67c9" (do not delete the history). Keep the "start the fake, wait > 20 ticks" rehearsal recipe. Minimal edits.
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA and lines changed. Under 60 words. Hard stop 10 minutes. No network.

### Assistant · 2026-12-12T12:41:14.684Z

6176418

RUNBOOK.md: 5 lines changed (1 modified, 4 deleted)
REHEARSAL2.md: 4 lines changed (2 modified, 2 replaced)
CHECKLIST.md: 0 (no defect A note present)
