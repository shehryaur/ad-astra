# SubQ fix T: deploy env-storage repoint + revision count

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A3d3fb43c-660b-451c-b8e5-ccd551154b0d`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:09:44.597Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:09:44.598Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixt origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/deploy/azure.sh. No Azure calls (fake `az` on PATH returning canned JSON for checks).

Real Azure trial findings (good-skiff ran it; everything else passed):
1. `az containerapp env storage set` cannot repoint an existing env storage to a different share or account: it prints "WARNING: Only AzureFile account keys can be updated. In order to change the AzureFile share name or account name, please delete this storage and create a new one." and exits 0, so a real deploy could silently keep mounting an old/test/deleted share. Also the current-share query path is wrong: the share name lives at `properties.azureFile.shareName` (and account at `properties.azureFile.accountName`) in the current CLI, not `properties.azureFileShareName`, so the comparison was always empty. Fix: read current share/account from `properties.azureFile.*` via `-o json`; if the storage exists and share or account differ, check whether any app in the environment mounts it (list apps in $RG with template.volumes[].storageName == spacerace-data); if one does (other than $APP being redeployed), stop with a clear message telling the operator what to remove; otherwise `az containerapp env storage remove -g $RG -n $ENV_NAME --storage-name spacerace-data --yes` then `set`. If only the key changed (FORCE_STORAGE_SET=1), `set` is enough. After set, re-read and verify shareName/accountName match; fail loudly if not.
2. After rollout the script printed "active revisions: 2 (expect 1)" because the placeholder revision was still deactivating. Poll up to 60 s for exactly one active revision before reporting; report a warning (not failure) if it stays 2.
Verify with `bash -n` and fake-az scenarios: fresh (no storage), same share, different share with no app mounting, different share with another app mounting (must stop), key-only change. Commit "fix(deploy): repoint env storage via remove+set (set can't change share), correct azureFile query, wait for single active revision" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash.

### Assistant · 2026-12-12T11:14:07.895Z

759bb15ceedb600f6399b2383e690d7f0acb3476
