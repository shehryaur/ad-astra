# SubQ fix P: deploy timing + comment nits

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae29e891f-2d19-4fa1-b227-49ecb3b2d660`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:03:23.789Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:03:23.790Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixp origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/deploy/azure.sh. No Azure calls (fake `az` on PATH for checks). Another agent is editing supervisor/ right now; don't touch it.

Fixes (from a review):
1. The startup probe budget (failureThreshold 60 x period 5 s = 300 s) equals the rollout gate deadline (300 s), so a slow boot is reported as a failed rollout right before the startup probe would give up. Make the rollout wait default 480 s (env ROLLOUT_TIMEOUT_S) and keep it strictly greater than the startup budget (assert in the script).
2. Readiness probe: raise failureThreshold to 12 (period 10 s) so a brief lease handover or slow first backup doesn't flap the replica out of traffic.
3. Fix the wrong comment that `az containerapp show` returns secret names without values (current azure-cli can return values); state plainly that the merged spec is written to a 0600 mktemp file removed by an EXIT trap.
4. volumes/scale/probes are replaced wholesale: merge instead (upsert our 'data' volume and our probes by type; keep any other volumes/probes already on the app); scale stays 1/1.
Verify with `bash -n` and by running the embedded Python on a sample spec that already has an extra volume and a custom probe (both preserved). Commit "fix(deploy): rollout wait longer than startup budget, steadier readiness, merge volumes/probes" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash.

### Assistant · 2026-12-12T11:04:38.742Z

fa5823914d6add464b31501a85971e0546e3dd31
