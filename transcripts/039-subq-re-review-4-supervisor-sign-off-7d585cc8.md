# SubQ re-review 4: supervisor (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A7d585cc8-4b00-470c-a946-a879e8fa363b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:34:09.307Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:34:09.309Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Work in a clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-sup4 origin/main`; remove it at the end. Make no Azure or Anthropic calls. Target: spacerace/supervisor/ (__main__.py, status.py) + tests/test_supervisor.py at origin/main (851b4b7 or later). Context: one process runs the ingestor, the 1 s control loop, an optional Claude strategist, backup of the local SQLite to an Azure Files share, and read-only HTTP (/status, /healthz liveness, /readyz readiness); one Azure Container App replica, but rollouts can briefly overlap two replicas, so a leader lease file on the share gates control/strategy/backup.

Three review rounds ran. Latest commits c8445b8..851b4b7: lease renew tolerates write errors and single mismatched reads and re-acquires; two-winner guard (mtime rule for unreadable files, double confirm with jitter, greatest expires_at wins); strategist honors the lease; unwritable share alerts after 60 s; /healthz = liveness (ingestor only) vs /readyz = leader + control + schema + fresh backup; HTTP starts before restore/schema wait; telemetry-wait alert after 120 s and SQLITE_BUSY retried; stale *.tmp-* cleanup.

Sign-off with scratch runs (threads, temp dirs, two supervisor-like lease holders, injected share errors): (a) can two replicas both act as leader for more than one renew period? (b) can the only replica stop acting forever while /healthz stays 200 and nothing alerts? (c) can readiness flap or block a healthy rollout (first-backup window, restore time vs a 5-min startup budget, schema wait)? (d) can the strategist bill while not leader? (e) any secret exposure on /status or in logs. Run `cd /tmp/wt-sup4/spacerace && uv sync -q && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); nitpicks. Terse.
