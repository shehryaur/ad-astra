# SubQ fix B: deploy probes/RBAC/merge + strategy nits

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Abfc2992c-a12b-4742-bdb6-bf3b6e70c3f0`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:01:12.923Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:01:12.924Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before you start and right before pushing; push to origin main). Scope: ONLY spacerace/deploy/azure.sh, spacerace/Dockerfile, spacerace/strategy/ (strategist.py, __main__.py), spacerace/tests/test_strategy.py, and the deploy/strategy paragraphs of spacerace/README.md. Do NOT edit supervisor/, control/, ingestor/ (other agents are editing them). Make NO Azure calls and NO Anthropic API calls (both cost money / need credentials); verify the script with `bash -n` and by running its embedded Python YAML patch on a sample spec. Never commit secrets.

deploy/azure.sh fixes (one Azure Container App replica; resources hack-rg, ACR hackacrf9fd71, env hack-env, storage hackst241b5b):
1. Run `az role assignment create ... --role AcrPull` and `az containerapp registry set --identity system` unconditionally (idempotent; tolerate 'already exists'), not only on first create. After `az containerapp update`, poll the latest revision (`az containerapp revision list ... --query` for the newest by createdTime) until its provisioningState is Provisioned and healthState Healthy/running replicas >= 1, up to ~5 min; if it fails print the revision's status and exit nonzero instead of claiming success.
2. Add probes to the container in the YAML patch: startup probe HTTP GET /healthz port 8080 (period 5 s, failureThreshold 30), liveness /healthz (period 15 s, failureThreshold 3), readiness /healthz (period 10 s). Remove the Dockerfile HEALTHCHECK's claim of being used by Container Apps (keep it for local docker, fix the comment).
3. Merge instead of replace: in the YAML patch, upsert only our env vars (SPACERACE_API_URL, SPACERACE_API_TOKEN secretRef, SPACERACE_DB_PATH, SPACERACE_BACKUP_PATH) and only our secret(s), preserving any other env/secrets already on the app (note: az show may return secret names without values; for other existing secrets without values, fetch them with `az containerapp secret list --show-values` into the 0600 temp file, or leave secrets out of the YAML and use `az containerapp secret set` for ours — choose the approach that cannot drop an existing secret, and say which in a comment). Optional strategy: if ANTHROPIC_API_KEY is set in the deployer's environment, also set secret anthropic-key and env ANTHROPIC_API_KEY=secretref + SPACERACE_STRATEGY=1; otherwise leave strategy off. Pass secret values only via env/temp files, never argv where avoidable.
4. Run `az containerapp env storage set` only when the storage `spacerace-data` is missing or points to a different share (check with `az containerapp env storage show`).
5. Fix the misleading comment that single revision mode prevents overlap: say a rollout can still overlap briefly and that the supervisor's leader lease on the share (being added in parallel) is what prevents two active control loops.

strategy/ nits:
6. run_forever: set last = time.monotonic() before the loop so the first interval decision is not immediate on every boot (crash loops would otherwise bill a Fable call per boot); an explicit 'manual'/CLI `once` still decides immediately.
7. If a decision was obtained but its log write failed, still call event_handled(True) (do not re-bill the same event); make Decision for unlogged rows use row_id None and log clearly.
8. Strategist.gather(): avoid computing recent_decisions twice (snapshot() already calls it; reuse or skip).
Add/adjust tests in spacerace/tests/test_strategy.py (fake clients only). Run `cd spacerace && timeout 180 uv run pytest -q` until green. Commit "fix(deploy,strategy): unconditional AcrPull + rollout health wait, probes, merged env/secrets, strategy boot cadence" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message (plain text, not a tool call): commit hash, test count, short summary, anything not done or uncertain about az CLI flags.

### Assistant · 2026-12-12T10:03:09.416Z

Remote is already at local HEAD (`11ed06c`), so there's nothing to rebase; the dirty `control/` files are another agent's work and I won't touch them. Now implementing.

### Assistant · 2026-12-12T10:04:54.076Z

Commit eb432cf (pushed to origin main). 232 tests passed (`uv run pytest -q`).

Summary:
- deploy/azure.sh: identity/AcrPull and registry are ensured on every deploy (tolerating "already exists"); waits up to 5 min for the newest revision to be Provisioned, Healthy, with >=1 replica and prints its status on failure. Adds startup/liveness/readiness probes on /healthz. Merges env vars and secrets instead of replacing them (secret values come from `az containerapp secret list --show-values` into a 0600 temp file, preserving Key Vault refs). Re-sets environment storage only when spacerace-data is missing or points at another share. Optional strategy is enabled only when ANTHROPIC_API_KEY is exported; when it is not, stale strategy env/secret entries are removed so it stays off. Corrected the single-revision overlap comment to point at the supervisor's leader lease.
- Dockerfile: HEALTHCHECK kept for local docker, comment now says Container Apps ignores it.
- strategy/strategist.py: first interval decision waits a full interval after boot; a billed decision whose log write failed still marks the event handled; unlogged Decisions use row_id None; gather reuses snapshot's recent decisions instead of querying twice.
- tests/test_strategy.py: added fake-client tests for gather single query, unlogged-but-billed decision, boot cadence, and event handling.

Verified with `bash -n` and by running the embedded YAML patch against sample specs (full and minimal) plus sample secret lists. No Azure or Anthropic calls were made.

Uncertain: `az` is not installed here, so I could not check the CLI flags/query paths against a real CLI: `az containerapp env storage show --query properties.azureFileShareName`, revision `properties.replicas`, and `az containerapp identity assign --system-assigned`. They should be validated on a first dry run. Also note origin/main advanced during the task (another agent's control commit), but it was already an ancestor of my commit, so no rebase was needed and the push was a fast-forward.
