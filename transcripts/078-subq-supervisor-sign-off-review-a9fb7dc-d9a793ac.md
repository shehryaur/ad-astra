# SubQ supervisor sign-off review (a9fb7dc)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ad9a793ac-e957-41c6-8cc5-686625b4122a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:27:38.405Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:27:38.406Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-sup5 origin/main` (must include a9fb7dc); remove it at the end.

Adversarial sign-off review of spacerace/supervisor/ (__main__.py, status.py) and its tests. Design intent: one process runs ingestor + control thread + optional strategist + backup thread + econ (NEV/rank) poller. Leader lease file on the Azure Files share (30 s TTL, 5 s renew; tolerant, re-acquires, two-winner guard); only the leader runs control/backup/econ. Fresh-data gate before control ticks. SQLite NEVER opened on the share: backup via SQLite backup API to a local temp, then plain copy + rename to the share; restore copies to local first and quick_checks. /healthz = liveness (ingestor); /readyz = schema + control alive (leader or follower) + backup not failed; /status includes role, NEV, rank. Single-instance lock keyed on st_dev/st_ino.

Hunt for: threads that can die silently; lease split-brain (clock skew, slow share, rename races, stale lease after crash, two-winner window); backup races (two processes, temp collisions, partial copy visible, backup overwriting a seeded snapshot); restore edge cases (empty/corrupt live db, corrupt backup, missing dir); readiness lies; token leaks in logs or /status; shutdown hangs; unbounded memory/log growth. Write throwaway tests to prove each defect. Run full suite `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; report counts. No real network/Anthropic/Azure.

Your FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, then defects ranked as file:line, severity (important/nit), concrete scenario, minimal fix. Under 400 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:38:43.209Z

VERDICT DEFECTS
Suite: 509 passed in 50.5s on origin/main (a9fb7dc); 7 throwaway tests reproduced the defects below.

1. spacerace/supervisor/__main__.py:314 (important) - renew() can clobber a newer live lease. If the first read shows another owner with expiry >= now, but the 1s-later confirmation read hits a transient share error (None), renew falls through and writes its own expiry, staying leader while the other replica is also leader. Fix: once a conflicting owner is seen, only write after a successful re-read proves our expiry is greatest; on None, return without writing.

2. __main__.py:272 (important) - clock skew steals a live lease. Expiry is the writer's absolute wall clock; a replica 100s ahead sees a valid 30s lease as expired and acquires it while the holder still reports is_leader until its next renew (up to 5s), so both run control/backup. Fix: before stealing, require the lease file to be unchanged across a window longer than renew_s (or enforce bounded NTP skew), not merely expired by local clock.

3. __main__.py:537 (important) - a timed-out backup worker still replaces the share copy. After a backup exceeds SPACERACE_BACKUP_TIMEOUT_S the worker is abandoned but keeps copying; if leadership moved and the new leader wrote a newer snapshot, the old worker's os.replace overwrites it with stale data, which a later restore then uses. Fix: check leadership (or destination mtime > local snapshot mtime) immediately before os.replace; drop the temp otherwise.

4. __main__.py:587 (important) - a schema-only live DB is treated as non-empty (getsize > 0 plus quick_check), so restore is skipped; the backup thread then copies the empty store over the good share snapshot. Fix: treat a store with no stream_packets/cursor rows as empty and restore, or gate backups on persisted telemetry.

5. __main__.py:969 (important) - the control thread dies silently while /readyz stays green. An exception from StoreReader.open/Ledger/CompanyClient after the "waiting for leadership" state leaves COMPONENTS['control']['alive']=True with no thread running. Fix: wrap setup in try/except and set alive=False, or set alive only after the loop is constructed.

6. __main__.py:406 (nit) - stop_renewal does not join; a renewal mid-write can recreate leader.lease after release(), delaying failover by the 30s TTL. Fix: join the renewal thread before release (or check _stop before writing).

7. status.py:194 (nit) - after losing leadership the backup thread stops updating last_ok, so three intervals later a healthy follower reports /readyz 503 "backup" though no backup failed. Fix: skip backup freshness on followers, or mark the backup paused when not leader.
