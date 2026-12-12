# SubQ review: supervisor + deploy

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae008690e-719e-4d76-87ef-7a2515b120d6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:33:21.875Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:33:21.876Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (e5b65a7 or later): spacerace/supervisor/ (__main__.py, status.py), spacerace/Dockerfile, spacerace/.dockerignore, spacerace/deploy/azure.sh, spacerace/tests/test_supervisor.py. Context: one process runs the stream ingestor (spacerace/ingestor, asyncio), the 1 s control loop (spacerace/control, its own thread + SQLite connection + flock), and a read-only stdlib HTTP /status for hackathon judges; deployed as ONE Azure Container App replica with SQLite on an Azure Files share. Official guidance (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/resources.body.txt and cb_azure-deployment-runbook.body.txt; the team's Azure procedures are in the repo root 'Proc3 - Recommended Azure Services.md'.

Look for: thread-safety (sqlite connections shared across threads? HTTP handler opening read-only URIs while WAL is active — does mode=ro work with WAL and a -shm file on Azure Files?), SQLite on Azure Files (SMB) locking/WAL correctness risks and safer alternatives within the hour (e.g. journal_mode, nobrl mount option, local disk + periodic backup), what happens when the ingestor crashes/restarts while control runs, secrets leakage (token in logs, /status, image layers, docker history, deploy script echo), Dockerfile correctness (uv sync with --no-install-project and package=false; files copied; runs as root), deploy script correctness against current az CLI (containerapp create flags, --registry-identity system with ACR pull permission, YAML volume patch, storage set), and judge-facing gaps in /status. Run `cd spacerace && uv run pytest -q tests/test_supervisor.py`.

FINAL message must be the report in plain text (not a tool call): start with "VERDICT: CLEAN" or "VERDICT: DEFECTS", then ranked defects (file:line, scenario, consequence, minimal fix), then nitpicks. Terse.

### Assistant · 2026-12-12T09:39:30.728Z

VERDICT: DEFECTS

Scope: HEAD bec934d (e5b65a7 + strategy commit). `cd spacerace && uv run pytest -q tests/test_supervisor.py` -> 3 passed. `az` is not installed here, so deploy/azure.sh is reviewed statically; the image was not rebuilt (`uv sync --frozen --no-dev --no-install-project` was verified separately and works).

1. SQLite WAL on the Azure Files share.
   deploy/azure.sh:26-31 mounts spacerace-data at /data ReadWrite; ingestor/store.py:46 and control/worldview.py:59 force WAL.
   WAL needs the -shm wal-index (shared memory) and POSIX byte-range locks; SMB is a network FS and WAL over it is unsupported/untested. Failure modes: "database is locked", SQLITE_IOERR, corruption, ingestor restart loop, lost cursor. /status's mode=ro connection also still creates/uses -shm (verified locally: it writes -shm when missing and fails if the directory is read-only).
   Minimal fix: keep the live DB on local disk and back it up to /data with sqlite3.Connection.backup() every 30-60 s (restore on boot), or use journal_mode=DELETE + synchronous=FULL on every connection and soak-test a writer on the real share. Do not use nobrl; it disables the locks that prevent corruption.

2. Multiple revisions => duplicate ingestors and control loops.
   deploy/azure.sh:34-53 never sets --revisions-mode single. create makes revision 1 (no volume), update --yaml makes revision 2 (volume); during rollout both run, and with --min-replicas 1 the old revision stays alive at 0% traffic.
   Two ingestors on one token and two control loops (the flock is per filesystem), with WAL shared memory across hosts.
   Minimal fix: create with --revisions-mode single and deactivate old revisions after each update, or scale the old revision to 0 first.

3. System identity has no AcrPull.
   deploy/azure.sh:35 uses --registry-identity system, but nothing grants AcrPull on hackacrf9fd71.
   The new revision fails image pull.
   Minimal fix: after create, `az role assignment create --assignee-object-id <identity.principalId> --assignee-principal-type ServicePrincipal --role AcrPull --scope $(az acr show -n $ACR -g $RG --query id -o tsv)`.

4. /status drops the connection on any DB error.
   supervisor/__main__.py:63-69: connect and snapshot are outside any except. A locked/unavailable/corrupt DB, bad payload_json, or bad strategy decision_json raises; ThreadingHTTPServer prints a traceback (non-JSON log) and the client gets no response.
   Minimal fix: try/except around connect+snapshot, return 503 {"healthy": false, "error": type(exc).__name__}.

5. Volume mount only happens on first create; PyYAML prerequisite.
   deploy/azure.sh:42-51: if the YAML patch fails (python3 has no yaml on this machine) or the app already exists, the else branch at :52-53 only updates the image, so /data is never mounted and SQLite runs on ephemeral disk.
   Minimal fix: make the volume patch idempotent in both branches, fail early if `python3 -c 'import yaml'` fails, and use mktemp + chmod 600.

6. Secrets in argv.
   deploy/azure.sh:38 passes the token and :28-30 the storage account key on the az command line; they are visible in the process list. README:141 also tells users to export the token into shell history.
   Minimal fix: keep them out of history, pass through a 0600 file/env where az supports it, chmod the /tmp YAML, rotate after the event.

7. healthy=false during pauses and on optional components.
   supervisor/status.py:83-85: telemetry older than 10 s (match paused, weather hold, between rounds) or a dead optional strategy makes /healthz 503 and /status unhealthy even though the process and ingestor are fine.
   Minimal fix: separate liveness (components) from readiness (fresh telemetry); keep /healthz on liveness, report telemetry_stale separately.

8. Strategy thread races the ingestor schema and can die silently.
   supervisor/__main__.py:156-167 waits only for the file, then connects and runs Strategist.executescript (strategy/strategist.py:141), racing the ingestor's initial executescript (the race the control thread explicitly avoids at :116-117). Exceptions before the try kill the thread with a raw traceback and no alive=false.
   Minimal fix: reuse the schema wait, set WAL/busy_timeout, wrap the whole target in try/except, close the connection.

9. `share-rm create ... || true` masks failure.
   deploy/azure.sh:27: auth/quota errors continue to env storage set with a confusing error.
   Minimal fix: `az storage share-rm show ... || az storage share-rm create ...`.

10. flock on SMB fails closed with a misleading status.
    control/__main__.py:161-166 returns None on any OSError; supervisor/__main__.py:111-115 then reports "lock held elsewhere" even if flock is unsupported on the mount (ENOLCK), so control silently never runs.
    Minimal fix: log errno and distinguish EAGAIN (held) from unsupported.

Nitpicks:
- Dockerfile: runs as root; `pip install uv` unpinned; no HEALTHCHECK.
- /status: no HEAD (501), query strings 404, no CORS, no Cache-Control; status.py:39 counts gaps across all epochs while the rest is epoch-scoped; no team/version/build info; a new SQLite connection per request is slow over SMB.
- snapshot runs several queries without a read transaction, so fields can mix commits.
- tests: seeded() does not enable WAL, so the read-only test never exercises the production WAL path; no handler-exception or concurrent-writer test; the token assertion is only a substring check.
- supervisor/__main__.py:98 reads COMPONENTS outside _LOCK; jlog has no lock, so JSON lines from threads can interleave.
- deploy: `show -o yaml` may put secret material in a predictable /tmp file; `2>/dev/null` treats an auth failure as "app missing"; run_strategy_thread's api_url is unused.
