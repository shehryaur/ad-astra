# SubQ fix M: deploy rollout status parsing

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ab8ebc599-a205-44bc-8eae-8adbbfa4166a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:59:11.038Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:59:11.038Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixm origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/deploy/azure.sh. No Azure calls: test by putting a fake `az` executable first on PATH that returns canned outputs.

Real Azure trial result (good-skiff ran it): the rollout wait (~line 241) uses `az containerapp revision ... --query "[name, provisioningState, healthState, runningState, replicas]" -o tsv` and `read -r REV_NAME PROV HEALTH RUNNING REPLICAS`. With -o tsv on a list query az prints ONE VALUE PER LINE (observed bytes: "ground-segment-test--0000001\nProvisioned\nNone\nActivating\n1\n"), so only REV_NAME is filled and the script logged "provisioning= health= running= replicas=absent" for 5 minutes, then exit 1. A healthy rollout would fail the same way.
Fix: query with `-o json` and parse with the PyYAML/JSON python the script already uses (or `--query "join('|', [...])"` with IFS='|'); select the newest revision by properties.createdTime; read properties.provisioningState, properties.healthState, properties.runningState, properties.replicas (may be absent/null). Healthy = Provisioned AND (healthState Healthy OR runningState in Running/RunningAtMaxScale) AND (replicas absent or >= 1). Log the parsed values each poll. Also: when the wait times out, print the last parsed status plus a hint to check `az containerapp logs show` and /readyz reasons. Verify with fake az outputs for: healthy, activating-then-healthy, failed provisioning, replicas absent. `bash -n` clean. Commit "fix(deploy): parse revision status from JSON (tsv list output was one value per line)" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash.

### Assistant · 2026-12-12T11:00:26.670Z

Now I'll implement the fix in the worktree.

### Assistant · 2026-12-12T11:00:56.369Z

`bash -n` and the fake-az harness next:

### Assistant · 2026-12-12T11:01:51.438Z

All four fake-az scenarios pass through the full script. Now review the diff and commit:

### Assistant · 2026-12-12T11:02:11.258Z

608c762409b33d2c8670a8d86ae789e2abaf04fc
