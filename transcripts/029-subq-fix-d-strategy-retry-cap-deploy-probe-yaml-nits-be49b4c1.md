# SubQ fix D: strategy retry cap + deploy probe/YAML nits

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Abe49b4c1-9a9c-478f-aeb7-8ee69cd3f14f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:22:30.342Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:22:30.342Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main). Scope ONLY: spacerace/strategy/ (strategist.py, __main__.py), spacerace/tests/test_strategy.py, spacerace/deploy/azure.sh, spacerace/Dockerfile. Do not edit supervisor/ (another agent is changing it now). Make NO Azure and NO Anthropic calls; verify the script with `bash -n` and by running its embedded Python on sample specs. Never commit secrets.

Fixes (decided):
1. strategy/strategist.py event retries are unbounded and billed: a refused/errored event decision is currently retried every poll (2 s). Change: a refusal (stop_reason refusal) or max_tokens counts as handled (same inputs would re-refuse). Transient failures (API connection/timeout/5xx/rate limit) retry at most 3 times per event with backoff 30 s, then 120 s, then give up (handled) with a logged ALERT. Add an optional `is_leader: Callable[[], bool] | None = None` parameter to run_forever: when it returns False, skip triggers and decisions (no billing) and log once per transition. Tests with fake clients: refusal not retried, transient retried with backoff and capped, is_leader False makes zero calls.
2. deploy/azure.sh probes (the supervisor is gaining separate endpoints): liveness GET /healthz (period 15 s, failureThreshold 6), readiness GET /readyz (period 10 s, failureThreshold 3), startup GET /healthz (period 5 s, failureThreshold 60 = 5 min budget). Rollout gate: accept a healthy revision when `properties.replicas` is absent by falling back to runningState/healthState; don't require replicas >= 1 if the field is missing.
3. YAML round-trip: stringify all env values on dump (so pre-existing values like 'yes' or '123' stay strings).
4. env storage: re-run `az containerapp env storage set` when the share name OR account name differs, and always when FORCE_STORAGE_SET=1 (document: use after a storage key rotation).
5. Dockerfile HEALTHCHECK: exit 1 quietly on non-200 (catch the HTTPError; no traceback).
`cd spacerace && timeout 180 uv run pytest -q` green. Commit "fix(strategy,deploy): capped event retries, leader gate hook, liveness/readiness probes, YAML string env" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, short summary.

### Assistant · 2026-12-12T10:26:50.345Z

Now I'll implement the strategist changes.

### Assistant · 2026-12-12T10:36:09.798Z

Commit 851b4b7 on origin/main (concurrent agent activity added supervisor files to that commit; my scope's four files are in it).

Tests: 324 passed (`cd spacerace && uv run pytest -q`).

Summary: strategy event retries are now capped (3 attempts, 30s/120s backoff, ALERT then handled), refusals/max_tokens are handled immediately, and `run_forever` accepts an `is_leader` gate that skips all triggers/decisions and logs transitions. Deploy probes are now startup/liveness on `/healthz` and readiness on `/readyz`, the rollout gate falls back to runningState/healthState when replicas is absent, env values round-trip as strings, storage is re-set on share/account change or `FORCE_STORAGE_SET=1`, and the Dockerfile HEALTHCHECK exits 1 quietly on non-200. Verified azure.sh with `bash -n` and its embedded Python on sample specs; no Azure or Anthropic calls were made.
