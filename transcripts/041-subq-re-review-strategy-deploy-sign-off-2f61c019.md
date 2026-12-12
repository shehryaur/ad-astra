# SubQ re-review: strategy + deploy (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A2f61c019-19d2-49dc-a89a-38a9ae77012c`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:36:42.119Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:36:42.120Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-sd origin/main`; remove it at the end. Make NO Azure and NO Anthropic calls (verify the deploy script with `bash -n` and by running its embedded Python on sample `az containerapp show -o yaml` specs you construct). Target: spacerace/strategy/ (strategist.py, __main__.py) + tests/test_strategy.py, spacerace/deploy/azure.sh, spacerace/Dockerfile, at origin/main (851b4b7 or later). Context: optional Claude Fable 5.2 strategist (claude-fable-5-2, structured outputs, server-side refusal fallbacks, 900 s timeout, max_retries=1) writing an auditable decision log, gated by the supervisor's leader lease; one Azure Container App replica with probes (startup+liveness /healthz, readiness /readyz).

Previous rounds fixed: unbounded billed event retries (now 3 attempts with 30 s/120 s backoff; refusal/max_tokens = handled), is_leader gate in run_forever, no immediate decision on boot, single recent_decisions query, unlogged-but-billed decisions marked handled; deploy: AcrPull + registry every run, rollout health wait with replicas fallback, merged env/secrets via secret list --show-values into a 0600 temp file, storage set on share/account change or FORCE_STORAGE_SET=1, YAML env values stringified, probes, quiet HEALTHCHECK.

Sign-off: (1) worst-case Fable spend per hour under every failure mode (refusals, timeouts, 5xx, store errors, lease flapping): show the arithmetic; anything unbounded is a defect. (2) Anthropic SDK call validity against the installed anthropic package in the worktree's .venv (inspect signatures; do not call). (3) deploy script: ordering/idempotency of identity, AcrPull, registry, secrets, env, volume, probes, single revision mode; that secrets never hit argv/stdout/logs/git; probes config shape valid for Container Apps YAML; rollout gate correctness. (4) any regression. Run `cd /tmp/wt-sd/spacerace && uv sync -q && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); spend arithmetic; nitpicks. Terse.

### Assistant · 2026-12-12T11:00:47.867Z

VERDICT: DEFECTS

Reviewed at origin/main 851b4b7 in a clean worktree (/tmp/wt-sd, now removed). 324 tests pass. Findings, ranked:

DEFECTS

1. [high] strategy/strategist.py:319-411 (run_forever) with :203 (trigger) - event decisions have no spacing or budget cap. Only the 90 s interval is gated; an event decision can start again as soon as the previous one returns (min cadence = latency + poll_s). Documented worst case ($185 / 4.5 h) counts only 180 interval turns, so the spend claim is a lower bound. Consequence: calls/hour = 3600/(L+2) with no configured ceiling; a fast-failing event (refusal, 4xx, 400 on a changed schema) at L=3 s is 720 calls/h, i.e. ~18x the interval-path call rate, and each call carries the full system+state input. Minimal fix: apply the same `last` gate to events (e.g. min event spacing = interval_s, or a small dedicated event interval), or a per-hour event budget.

2. [med] strategy/strategist.py:367 - regaining leadership resets `event_failures, event_retry_at = 0, 0.0`. Under lease flapping (leader/follower alternating every few seconds) the EVENT_MAX_ATTEMPTS=3 cap is reset before it can bind, so one persistently failing event is retried forever, one billed attempt per re-acquisition (~300-900/h at 5 s lease renewals). Minimal fix: reset the retry state only when the event is cleared (event_handled), not on leader re-acquire.

3. [med] deploy/azure.sh:205 - `read -r REV_NAME PROV HEALTH RUNNING REPLICAS <<<"$REV_LINE"` collapses empty tab-separated fields (IFS whitespace). Verified: `rev-abc\tProvisioned\tHealthy\t\t1` parses as running=1, replicas= (empty). If runningState is empty but replicas is reported, neither accept branch matches and a healthy rollout is declared FAILED after 5 min (and the whole revision YAML is dumped to stderr). Minimal fix: parse with `awk -F'\t'` into variables, or request `-o json` and split with the PyYAML python the script already requires.

4. [low] supervisor/status.py:134-148 + deploy/azure.sh:153-154 - /readyz requires the leader lease, and the readiness probe's failureThreshold (3 x 10 s = 30 s) equals the lease TTL (30 s). During a rollout the new replica can only be ready after the old one stops renewing; if the platform keeps the old replica alive while waiting for the new one to be ready, the gate deadlocks and the deploy times out at 300 s. If the old revision is deactivated promptly this is only ~35 s of not-ready. Minimal fix: drop the leader requirement from /readyz (keep it on the status endpoint), or raise the readiness failureThreshold.

5. [low] strategy/__main__.py:57 and supervisor/__main__.py:762 - STRATEGY_INTERVAL_S is passed to float() with no bounds check. A value of 0 or negative turns the interval path into one call per poll (L+2 s), i.e. ~1800 calls/h. Minimal fix: `max(1.0, float(...))` or reject <= 0 at startup.

SPEND ARITHMETIC (per-call worst case $1.028 = the repo's own $185 / 180 turns at the 16K output cap; the repo has no token pricing, so dollars below are implied by that claim)

- interval, normal: cadence L+90 >= 90 -> <= 40 calls/h -> <= $41/h, $185 over 4.5 h (matches README/__main__).
- interval, refusal / max_tokens: fast, still 40/h -> $41/h.
- interval, timeout: REQUEST_TIMEOUT_S=900 x (1+MAX_RETRIES=1) = 1800 s per call -> 0.55 calls/h; if both attempts generated before timing out, $2.06 per 31 min -> ~$4/h. Bounded.
- event, terminal failure (refusal/4xx): 3600/(L+2) calls/h -> $740/h at L=3 s, $1234/h at L=1 s. Not capped. The pathological input-token rate is 720 x ~10k = ~7.2M input tokens/h vs ~0.4M for the interval path.
- event, transient with cap (no flap): attempts at t, t+30, t+150 -> <= 3 attempts / 150 s per event -> <= 72 attempts/h -> <= $74/h.
- lease flapping: retry budget resets each re-acquire -> attempts/h set by flap rate (300-900) -> $300-900/h, no finite per-event bound.
- store errors (trigger or gather): no API call -> $0/h.
- 5xx/429: SDK retries once (2 HTTP attempts), then up to 3 event attempts = 6 attempts/event, generally unbilled; bounded by the event call rate.

SDK VALIDITY (anthropic 2.20.0, inspected, intercepted - no API call): all kwargs accepted; captured request path /v1/messages, header anthropic-beta: server-side-fallback-2026-07-01 (betas is a header, not a body key), body fallbacks="default", output_config.effort="high", output_config.format.type="json_schema", system[0].cache_control={"type":"ephemeral"}. with_options(timeout=900, max_retries=1) applies at client level. DECISION_SCHEMA strictness is tested.

DEPLOY: `bash -n` clean; the embedded merge python replayed on a synthetic `az show` YAML + secrets.json preserves existing secret values and keyVault refs, upserts spacerace-token, adds anthropic-key + SPACERACE_STRATEGY=1 only when ANTHROPIC_API_KEY is set (both removed otherwise), stringifies env scalars ("yes"/"123" kept verbatim via BaseLoader), writes probes Startup /healthz 5/60, Liveness /healthz 15/6, Readiness /readyz 10/3, scale 1/1, volume data:/data. Temp files are mktemp 0600 with an EXIT trap; the token never appears in argv, the storage key does (documented). No az available here, so tsv shape, env-storage flags and revision states were verified statically only.

REGRESSIONS: none found. run_forever's is_leader is optional and appended; `python -m strategy run` keeps the ungated single-process behavior; strategy tests cover the new retry/backoff paths.

NITPICKS
- deploy/azure.sh:102 claims `az containerapp show` returns secret names WITHOUT values; in current azure-cli (custom.py, list_secrets(show_values=True)) it returns values. No leak (0600 temp + trap), but the comment is wrong and shouldn't be the basis for judging exposure.
- deploy/azure.sh:150-151: startup probe budget (60 x 5 s = 300 s) equals the rollout gate deadline (300 s), so a slow boot is reported as a rollout failure just before the startup probe would give up.
- deploy/azure.sh:142,149: volumes/scale/probes are replaced wholesale, silently dropping any pre-existing extra volumes or probe tuning.
- supervisor/__main__.py:713-743 (run_strategy_gated fallback): no event backoff/cap, inconsistent with run_forever (dead code today, since the installed strategist has is_leader).
- strategy/strategist.py:383: event_retry_at is not cleared when the fingerprint changes, so a newly observed event inherits the old backoff.
- strategy/strategist.py:352: the interval clock is not reset on leadership regain, so after a long follower spell an event and an interval decision can fire back to back (two calls).
- Dockerfile:25: HEALTHCHECK still probes only /healthz (liveness), so local docker never reflects readiness; consistent with the comment that Container Apps ignores it.
