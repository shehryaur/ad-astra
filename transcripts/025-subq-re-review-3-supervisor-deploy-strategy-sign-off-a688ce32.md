# SubQ re-review 3: supervisor + deploy + strategy (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aa688ce32-9e2d-474f-a9bf-bbb7f592a627`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:08:04.976Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:08:04.977Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Make NO Azure calls and NO Anthropic API calls. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (e6a1c65 or later): spacerace/supervisor/ (__main__.py, status.py), spacerace/strategy/, spacerace/deploy/azure.sh, spacerace/Dockerfile, tests test_supervisor.py and test_strategy.py. Context: hackathon space-sim ground segment in one process (ingestor + 1 s control loop + optional Claude Fable 5.2 strategist + backup + read-only /status), one Azure Container App replica; live SQLite on local disk, backup copy on an Azure Files share.

Two review rounds ran. Latest fixes: e6a1c65 (leader lease file on the share, 30 s TTL / 5 s renew / O_EXCL create + replace + 1 s confirm; control/strategy/backup only on the leader, dispatch stops on lease loss; fresh-data gate before the control loop ticks after boot; per-process backup tmp + fsync; first backup 5 s after schema; backup_age_s + stale-backup healthz; quick_check restore with corrupt-file move-aside; JSON ingestor logs; schema-wait alert) and eb432cf (deploy: AcrPull + registry every run, wait for newest revision healthy, /healthz probes, merged env/secrets via secret list --show-values into a 0600 temp file, storage set only when needed, optional strategy only with ANTHROPIC_API_KEY; strategy: no immediate decision on boot, unlogged-but-billed decision still marks the event handled, single recent_decisions query).

Sign-off: verify those fixes with scratch runs (threads, temp dirs, fake clients), and hunt regressions: lease races (two processes both believing they lead; clock skew between replicas; lease on SMB where O_EXCL/replace semantics differ; what happens when the share is unavailable — does the only replica refuse to run control forever?), the fresh-data gate deadlocking when the match is paused, probes failing healthy startups (startup probe budget vs schema wait/restore time; /healthz returning 503 on stale backup during the first minutes), secret handling in the deploy temp files, and anything that can double-spend, double-act or silently stop. Run `cd spacerace && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T10:08:05.715Z

I'll start by pulling and inspecting the repo state, then review the specified files.

### Assistant · 2026-12-12T10:21:19.981Z

VERDICT: DEFECTS

Ranked (repo `spacerace/`, HEAD e6a1c65). `uv run pytest -q`: 244 passed, but the tests encode the retry in #1 and cover none of #2, #3, #4, #6.

1. strategy/strategist.py:319 (+192-195) — a refused/errored *event* decision is retried every `poll_s` (2 s), each retry a new billed Fable call.
   Scenario: one mission change, the model refuses (or max_tokens / API error) → `event_handled(False)` keeps `_event_pending` True → `trigger()` returns "event" again 2 s later, forever, unbounded (verified: 5 billed calls in 10 s; default cadence is one per 90 s).
   Consequence: ~45x the planned spend, unbounded, until the process restarts; `MAX_RETRIES=1` doubles each attempt.
   Fix: cap attempts per event with exponential backoff, and treat a refusal as handled (same inputs deterministically re-refuse); keep retrying only transient transport errors.

2. supervisor/__main__.py:554-582, call site :589 — the strategist is started once after `wait_for_leadership` and never consults the lease again (`run_strategy_thread(db_path)` has no `is_leader`; `run_forever` never checks one).
   Scenario: lease lost to the other replica (rollout overlap) → this replica keeps deciding while the new leader also decides (verified in scratch: 3 billed calls after `is_leader` became False).
   Consequence: double spend/divergent `strategy_decisions` in two local DBs; only the ALERT log says anything.
   Fix: pass `is_leader=lease.is_leader` and skip/stop deciding when it is False (same gate as control and backup).

3. supervisor/__main__.py:258, :264 (`renew`) — one transient share error, or one stale read right after the replace, sets `_lost=True` permanently.
   Scenario: SMB sharing violation / remount during `_write`, or a cached `_read` returning the previous owner → `_set_leader(False, lost=True)`; nothing ever retries (verified: after the injected OSError, `renew()` stays False even once the share is healthy).
   Consequence: the only replica stops dispatching forever; `control` stays `alive=True`, so /healthz is 200 and nothing restarts it (silent stop until the backup goes stale).
   Fix: on a write error, keep the last known expiry and retry until it actually expires before declaring lost; treat a single mismatched read as suspicion, re-check after a short delay.

4. supervisor/__main__.py:297-303 (`wait_for_leadership`), :584 — no timeout, no alert, no component state when the share is unwritable at boot.
   Scenario: `/data` unavailable or read-only at boot → `try_acquire` returns False forever (verified: control/strategy/backup never start, `leader` is recorded as not leader, no ALERT, `snapshot(...)["healthy"]` is True → 200).
   Consequence: the only replica ingests but never controls or backs up, and the probes call it healthy.
   Fix: log the acquire error (rate-limited), and after N seconds register `leader` as not alive so /healthz fails (or fall back to self-leadership with an ALERT when a single replica is configured).

5. supervisor/status.py:110-128 (`_alive`) + deploy/azure.sh:141 (liveness on /healthz) — backup staleness is a *liveness* failure.
   Scenario: any persistent backup error (share quota at the 5 GiB share, permission, backup slower than ~45 s, `journal_mode=DELETE` failing on SMB) → `last_ok` stays old → /healthz 503 forever → liveness kills the pod every ~45 s, restart, restore, fail again.
   Consequence: crash loop of the only replica: ingestion repeatedly interrupted and /status unroutable (readiness uses the same endpoint) for the rest of the match. Also the window between `expected_at` (first backup +5 s) and the first successful copy is 503.
   Fix: keep `backup_age_s`/staleness in /status and readiness only; give liveness a much longer budget or a separate endpoint that only checks the process/ingestor.

6. supervisor/__main__.py:211-240 (`try_acquire`) — the 1 s confirm does not exclude two winners. Both replicas read the lease as expired (or unreadable: the O_EXCL create path can leave an empty file after a crash, and `_read()`→None skips the expiry check entirely), both write, both confirm.
   Verified with a slow share (write latency > confirm window): both `is_leader()` True, disk owner = the later writer.
   Consequence: up to `LEASE_RENEW_S` (5 s) of two control loops ticking against two divergent local SQLite stores → double-act/double-send that the per-DB ledger and idempotency keys cannot dedupe.
   Fix: after the confirm read, wait a jittered extra delay and confirm once more, or make the winner the writer with the greatest `expires_at` (reject your own write if the file already has a larger expiry).

7. deploy/azure.sh:139 + supervisor/__main__.py:412, main(): startup budget is 150 s (5 s x 30) while the port is only listening after `restore_from_backup` (a large DB over SMB) and the schema wait can run 120 s+; the first backup window already 503s on /healthz.
   Consequence: a slow restore/first connect marks the new revision failed; the rollout script then exits 1 after 5 min, and in single-revision mode the old revision is already deactivated → outage.
   Fix: bigger startup `failureThreshold`, and set `expected_at` only after the first backup attempt.

8. supervisor/__main__.py:486 (`wait_for_fresh_telemetry`) — waits forever with `control` marked alive and no alert.
   Scenario: match paused at boot, or a stream that updates neither `stream_packets` nor `stream_cursor` → the control loop never ticks; /healthz is 200 the whole time.
   Fix: after a timeout log one ALERT and surface it in the component detail (the gate itself can stay closed).

Nitpicks
- supervisor/__main__.py:279: shutdown never releases the lease, so failover waits up to the 30 s TTL with no control ticks.
- supervisor/__main__.py:~365: a SIGKILL mid-backup leaves `spacerace.db.tmp-<uuid>` on the share forever; with #5's crash loop these accumulate and can fill the 5 GiB quota.
- deploy/azure.sh:173: the YAML round-trip coerces pre-existing env values (`KEEP_ME: yes` → `true`, numbers to ints). Quote/stringify on dump.
- deploy/azure.sh:47: the env storage is only re-set when the share *name* differs; a rotated account key or changed account is silently kept and the mount fails.
- deploy/azure.sh:187: the rollout gate requires `properties.replicas >= 1`; if the field is absent the script reports a failed rollout after 5 min on a healthy app.
- supervisor/status.py:118: a missing component counts as alive, so the startup/readiness probes pass before anything is running.
- supervisor/__main__.py:486 area: `has_fresh_telemetry` returns False on SQLITE_BUSY, so a busy store can also hold the control loop indefinitely.
- Dockerfile: the HEALTHCHECK's `urlopen` raises a traceback on 503 (exit 1 is correct, the noise is not).
