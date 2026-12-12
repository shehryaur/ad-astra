# SubQ re-review 2: supervisor + deploy + strategy

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A14d1dd6e-51b6-4d55-b00f-8f8abae2c7e5`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:47:52.133Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:47:52.134Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Make NO real Anthropic API calls and NO Azure calls. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (4b4160f or later): spacerace/supervisor/ (__main__.py, status.py), spacerace/strategy/ (strategist.py, __main__.py), spacerace/Dockerfile, spacerace/deploy/azure.sh, tests test_supervisor.py and test_strategy.py. Context: hackathon space-sim ground segment; one process runs the stream ingestor, a 1 s control loop and a read-only /status; an opt-in Claude Fable 5.2 strategist writes an auditable decision log; deployed as one Azure Container App replica.

Previous reviews found and we fixed: SQLite WAL moved off the Azure Files share (live DB on local disk, SQLite-backup-API copy to /data every 30 s, restore on boot); deploy now single revision mode, AcrPull for the system identity, idempotent volume/env/image via YAML patch with the token passed through a 0600 temp file, share show||create; /status and /healthz always answer, HEAD, liveness vs telemetry_stale; schema waits for control and strategy threads; JSON log lock; lock errno handling; strategist explicit 900 s timeout + max_retries=1, store-error resilience, retried log write, pending events, leaner inputs, 90 s interval.

Sign-off: verify those fixes (run the code paths with fakes/scratch DBs), and look for regressions: backup/restore correctness under concurrent writes (backup while the ingestor writes; restore when the backup is mid-replace; is os.replace atomic on SMB?), whether restore-on-boot could resurrect an old epoch's cursor and how the ingestor/control handle that, deploy script ordering (registry set before AcrPull propagates? revision set-mode on create; YAML update replacing secrets/ingress correctly), Dockerfile HEALTHCHECK vs Container Apps probes, strategist cost/timeout behaviour, any secret exposure. Run `cd spacerace && timeout 120 uv run pytest -q` (one known unrelated lint failure).

FINAL message must be plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; then ranked defects (file:line, scenario, consequence, minimal fix); then nitpicks. Terse.

### Assistant · 2026-12-12T09:59:45.153Z

VERDICT: DEFECTS

Reviewed HEAD 11ed06c (4b4160f is an ancestor; none of the reviewed files changed since). `uv run pytest -q` → 224 passed (the earlier lint failure is now fixed by d492b19).

Ranked defects

1. Rolling updates still run two replicas; the control lock and the backup path can't see each other
   deploy/azure.sh:46-57 (single revision mode), control/__main__.py:_single_instance_lock, supervisor/__main__.py:92
   Scenario: `az containerapp update` starts the new revision and only deactivates the old one once the new is ready. Single-revision mode does not prevent overlap (the script comment claims it does). Each replica has its own local disk, so `flock` on `/var/lib/spacerace/spacerace.db.control.lock` succeeds in both; both run ControlLoop against the same company account, and both backup threads write the same `/data/spacerace.db.tmp`.
   Consequence: two batches in flight breaks receipt attribution (documented in ledger.py), and paid actions can be executed twice if the replicas diverge. I reproduced the backup side: two concurrent writers on one tmp path → one fails "attempt to write a readonly database" and the surviving backup is whichever DB replaced last (a second replica can clobber the current one with older data, later restored on boot).
   Minimal fix: make the tmp name replica-unique and restore only the newest backup; for control, take a lease on the share (Blob lease) or drain the old revision before starting the new one.

2. Registry/AcrPull only configured in the create branch, with no wait for RBAC propagation
   deploy/azure.sh:45-56
   Scenario: the app already exists but the registry config or role assignment was lost (a rerun after a failed create, a recreated identity), or the first image update races the AcrPull propagation (usually minutes).
   Consequence: the new revision cannot pull the image; `az containerapp update` still exits 0 and the script prints "active revisions: 1", so the deploy silently doesn't take effect (the old revision keeps serving).
   Minimal fix: run `az role assignment create` and `az containerapp registry set` unconditionally (both idempotent), then poll the latest revision's healthState/provisioningState and retry (or wait) before declaring success.

3. /healthz is never used as a probe; Docker HEALTHCHECK is ignored by Container Apps
   Dockerfile:26-27, deploy/azure.sh:73-84 (no `probes` in the YAML patch)
   Scenario: ACA does not consume Docker HEALTHCHECK; the template defines no probes, so readiness is just "port listening". The HTTP server starts before restore/schema/control/ingestor (supervisor/__main__.py:266-287).
   Consequence: a new replica is marked ready immediately (widening the overlap in #1), and a wedged process (control thread dead, ingestor hung) is never restarted; the liveness-vs-telemetry_stale design has no consumer in the deployment.
   Minimal fix: add startup/liveness/readiness probes on /healthz (or a dedicated /readyz) to the container in the YAML patch.

4. Restore-on-boot can resurrect control state that the epoch guard no longer protects
   supervisor/__main__.py:275,283,287, control/loop.py:_dispatch
   Scenario: a batch is sent at t, the last backup is from t-5 s, the container restarts, and the match server also restarted in between (epoch bump). The control thread starts before the ingestor, trusts the restored telemetry (received_at can be < 10 s old), recomputes the same step and re-sends an old-epoch idempotency key. `_dispatch`'s "stale epoch" check only fires when the batch row survived the restore.
   Consequence: the server has lost its dedup memory for that key → the action can execute twice (double purchase/launch).
   Minimal fix: start the ingestor first, or make the control loop require a telemetry packet received after process start (or a hello-confirmed epoch) before dispatching.

5. Restore only when the live DB is missing, and the backup is never validated
   supervisor/__main__.py:restore_from_backup
   Scenario: the live DB exists but is corrupt/zero-length, or the backup itself is bad (two-writer collision, non-atomic replace on SMB, historical WAL-mode backup).
   Consequence: the ingestor runs on garbage while a good backup is ignored; or the restore installs corruption. A missing share at boot silently starts an empty DB (control ledger and strategy log lost).
   Minimal fix: open the live DB and run a quick integrity check; if it fails, move it aside and restore. Run `PRAGMA integrity_check` on the source after restoring, and jlog an alert instead of starting empty.

6. Backup failures are invisible to /healthz and `last_error` is never cleared
   supervisor/status.py:91-97, supervisor/__main__.py:run_backup_thread
   Scenario: the share rejects writes (permission/key rotation) for a whole match; /healthz stays 200 because `REQUIRED_COMPONENTS` excludes backup, and `_set` merges so `last_error` persists even after a success.
   Consequence: every restart loses everything since the last good backup, with no signal.
   Minimal fix: clear last_error on success; expose `backup_age_s` in /status and mark unhealthy when it exceeds ~3× the interval.

7. Ingestor log lines are not JSON despite the patch
   supervisor/__main__.py:122-128, ingestor/runner.py:41
   Scenario: `_patch_loggers` replaces the module attribute, but `Ingestor.__init__(log=log_line)` bound the original function at class-definition time (verified: the default is unchanged after the patch).
   Consequence: the ingestor's runtime messages stay plain text, breaking the one-JSON-object-per-line contract for Azure log parsing.
   Minimal fix: construct the Ingestor with an explicit `log=`, or make the default None and resolve `log_line` at call time.

8. Deploy patch rewrites all secrets/env and may fight the mounted share
   deploy/azure.sh:40-42,69,77-82
   Scenario: `env storage set` runs on every deploy while the app mounts the share (Azure often rejects updating a storage that is in use); the YAML patch replaces the entire `secrets` and `env` lists, so a secret added out of band (e.g. ANTHROPIC_API_KEY) is silently dropped; SPACERACE_STRATEGY is never set, so the strategist cannot run in the deployment. The comment claims `show -o yaml` returns secret names without values - re-check on the installed az version (the temp file is 0600 either way).
   Minimal fix: merge instead of replace, set storage only when it differs, and pass the strategy env/secret explicitly if it should be deployed.

Nitpicks
- /status is on external ingress with no auth (deploy/azure.sh:51): cash, missions, batches and strategist output are public to anyone with the FQDN. No token is exposed (test_supervisor asserts it; jlog only logs describe_config).
- status.py `_alive` defaults a missing component to alive, so /healthz is 200 before anything started; deliberate per test_liveness_and_readiness_are_separate, but it makes the endpoint useless as readiness.
- wait_for_schema has no timeout: if the ingestor can never create the schema, control/strategy hang in "waiting" forever while /healthz stays 200.
- run_forever's first decision fires immediately (last=0.0) → a crash loop costs one billed Fable call per boot; set `last = time.monotonic()` at start.
- An event decision whose log write failed stays pending and is re-billed on the next poll; `Decision(-1, ...)` is logged with row_id -1.
- Strategist.gather() calls snapshot() which computes recent_decisions and then pops it (wasted query per decision).
- The backup thread sleeps before its first backup, so a container restarting faster than 30 s never backs up.
- backup_once doesn't fsync the tmp file before os.replace (minor durability on a node crash).

Sign-off evidence
- Backup under concurrent writes: 20/20 backups during 39k live packet writes were consistent (integrity ok, cursor == packet count) and restored correctly.
- Restore during replace: 60/60 restores consistent, never a partial file. os.replace is atomic on POSIX; on Azure Files, SMB2 rename is server-side atomic, so a reader sees old or new. Residual SMB risk is a sharing violation when the target is open: the replace fails, the backup logs the error and retries 30 s later - no corruption. (Not testable here.)
- Restored cursor: the ingestor's hello handling resets on epoch change or seq regression and records a permanent gap when the buffer evicted the missing range (covered by test_epoch_bump_resets_cursor_and_replays_from_zero). The weak spot is the control loop before hello (#4).
- Timeout/cost: `with_options(timeout=900, max_retries=1)` is applied, a timeout may still be retried once (SDK treats APITimeoutError as retryable), so worst case is two 900 s attempts - documented tradeoff; the interval is measured from decision completion, so turns never overlap.
