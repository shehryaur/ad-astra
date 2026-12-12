# SubQ docs: organizer question 8 (ASDS core)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A5af266c3-0226-41a7-a439-713a8f1ca26a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:03:19.591Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:03:19.592Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-q8 origin/main`; commit, `git pull --rebase origin main`, run `cd spacerace && uv sync -q && timeout 300 uv run pytest -q tests/test_kickoff.py`, `git push origin HEAD:main`, remove worktree. Scope: CHECKLIST.md, RUNBOOK.md (repo root) and the organizer-questions echo text in scripts/kickoff.sh step 10 only (no logic changes). Minimal edits in the existing style (owner paused).
Add organizer question 8 to the numbered organizer-questions box in all three places: "Does an ASDS (drone-ship, 20-680 km) booster landing produce a stored RecoveredBoosterCore usable for the -62% Stage-1 build discount at our spaceport, and if so after how many ticks / at what cost? (Docs only say 'matching stored RecoveredBoosterCore', actions.txt:151.)" If a kickoff test asserts the exact question count/text, update it accordingly. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA. Under 30 words. Hard stop 10 minutes. No network.

### Assistant · 2026-12-12T13:04:14.869Z

2471ea7
