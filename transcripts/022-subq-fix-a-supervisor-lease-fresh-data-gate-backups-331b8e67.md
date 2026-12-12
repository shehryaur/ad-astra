# SubQ fix A: supervisor lease, fresh-data gate, backups

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A331b8e67-b8f4-44bd-975f-52f03b4e9b21`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:00:58.713Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:00:58.714Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before you start and again right before pushing; push to origin main when green). Scope: ONLY spacerace/supervisor/ (__main__.py, status.py) and spacerace/tests/test_supervisor.py. Do NOT edit spacerace/control/, ingestor/, strategy/, deploy/ (other agents are editing control/loop.py right now). Never commit secrets or *.db.

Context: `python -m supervisor` runs the stream ingestor (asyncio), a 1 s control loop thread (spacerace/control), an optional strategist thread, a backup thread (SQLite backup API copy of the local-disk live DB to SPACERACE_BACKUP_PATH, an Azure Files share, restored on boot) and a read-only HTTP /status + /healthz. It is deployed as one Azure Container App replica, but during a rollout two replicas can overlap, each with its own local disk.

Implement (decided design):
1. Leader lease on the shared share. When SPACERACE_BACKUP_PATH is set, a replica must hold a lease file `<dir of backup>/leader.lease` before starting the control thread, the strategist thread or the backup thread. Lease = JSON {owner: random id per process, host, expires_at: unix time}. Acquire: if file missing create it with os.open(O_CREAT|O_EXCL); if present and expired (expires_at < now) or owned by us, replace it via write-to-unique-tmp + os.replace, then re-read after 1 s and confirm we are the owner (guards a race). TTL 30 s, renew every 5 s from a lease thread; if renewal finds another owner, log an ALERT and stop the control loop thread from dispatching (set a flag the control thread checks: simplest is to run the control loop's tick only while `is_leader()`; wrap ControlLoop.run_forever in a supervisor-side loop that calls loop.tick_once() each second only when leader, rather than editing control/). Without SPACERACE_BACKUP_PATH (local dev) the process is always leader. Show `leader: {owner, is_leader, expires_in_s}` in /status components.
2. Fresh-data gate (prevents re-sending an old-epoch key after restore-on-boot): the control thread must not start ticking until the ingestor has persisted at least one stream packet with received_at at or after this process's start time (SQLite CURRENT_TIMESTAMP is UTC 'YYYY-MM-DD HH:MM:SS'; compare carefully, second resolution), or a stream_cursor update after start. Expose `control.detail = "waiting for fresh telemetry"` while waiting.
3. Backups: tmp name unique per process (`.tmp-<owner>`); fsync the tmp file before os.replace; take the first backup ~5 s after the schema exists instead of after a full interval; clear `last_error` on success and record `last_ok`; /status shows `backup_age_s`; /healthz unhealthy if backup_age_s > 3 x interval once a first backup is expected.
4. Restore: run `PRAGMA quick_check` on the live DB at boot; if it fails or the file is zero-length, move it aside to `<db>.corrupt-<ts>` and restore. After restoring, quick_check the result; on failure log an ALERT and start empty (moving the bad file aside). If SPACERACE_BACKUP_PATH is set but its directory is missing at boot, log an ALERT.
5. JSON ingestor logs: in run_ingestor_forever, construct the Ingestor yourself (see spacerace/ingestor/__main__.py run(): Store.open, HttpxHttp, WebsocketStream, Ingestor(store, http, WebsocketStream(), config, log=...)) passing log=lambda m: jlog("ingestor", m) — check Ingestor.__init__'s actual parameter name in spacerace/ingestor/runner.py.
6. wait_for_schema: after 120 s still waiting, log an ALERT once and mark the component alive=False with detail "no ingestor schema".
Keep existing behavior otherwise (HEAD, query strings, liveness vs telemetry_stale, JSON log lock).

Tests in spacerace/tests/test_supervisor.py: lease acquire/expire/steal/second-owner refused, renewal loss stops ticking, fresh-data gate, corrupt live DB restored, unique tmp names with two concurrent backups, backup_age_s and healthz, JSON ingestor logging. Run `cd spacerace && timeout 180 uv run pytest -q` until fully green. Commit "fix(supervisor): leader lease on the share, fresh-data gate, validated backups, JSON ingestor logs" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message (plain text, not a tool call): commit hash, test count, 5-line summary, anything not done.

### Assistant · 2026-12-12T10:04:22.077Z

Now I have the full picture. Let me implement the supervisor changes.

### Assistant · 2026-12-12T10:06:56.868Z

All 244 tests pass. Let me review the diff and sanity-check the module before committing.

### Assistant · 2026-12-12T10:07:36.694Z

Everything is green. Committing only the supervisor scope files, then syncing and pushing.

### Assistant · 2026-12-12T10:07:52.409Z

Commit `e6a1c65` pushed to origin/main. Full suite: 244 passed (`cd spacerace && uv run pytest -q`).

Summary:
- Added a leader lease on the shared backup directory (30 s TTL, 5 s renewal, 1 s acquire confirm), with control/strategy/backup threads starting only on the leader and dispatch stopping permanently if the lease is lost.
- Added the fresh-data gate: the control thread waits for a packet or cursor update persisted at/after process start (second-resolution safe) and reports "waiting for fresh telemetry".
- Hardened backups: per-process tmp names, fsync before replace, first backup 5 s after schema, last_ok/last_error, backup_age_s in /status and stale-backup healthz failure after 3 intervals.
- Reworked boot restore: quick_check, move corrupt/zero-length DB aside, restore, re-check, ALERT and start empty on failure; missing backup directory alerts.
- Ingestor is now constructed directly with JSON logging; wait_for_schema alerts once after 120 s and marks the component not alive. Added tests for all of the above.

Nothing requested was left undone; `spacerace/control/`, `ingestor/`, `strategy/` and `deploy/` were not touched.
