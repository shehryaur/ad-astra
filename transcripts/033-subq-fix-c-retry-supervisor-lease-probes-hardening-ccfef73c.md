# SubQ fix C (retry): supervisor lease/probes hardening

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Accfef73c-b0c5-4395-adee-a41078466b7f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:25:29.327Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:25:29.327Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main when green). Scope ONLY: spacerace/supervisor/__main__.py, spacerace/supervisor/status.py, spacerace/tests/test_supervisor.py. Other agents are editing strategy/, deploy/, control/ right now: do not touch them. Never commit secrets or *.db. Work in small steps and commit+push after each numbered item that passes the suite, so progress is never lost.

Implement (decided):
1. Lease renew tolerance: a write error or one mismatched read must not mark the lease lost. Keep the last known expiry; retry each renew period; we stop being leader only when our expires_at passed without a successful renewal, or a re-read ~1 s later still shows another owner with a later expiry. Leadership is not permanently lost: if the lease later is free/expired, re-acquire (control/strategy/backup resume through the is_leader gate). Delete the lease file on clean shutdown if we own it.
2. try_acquire two-winner guard: an unreadable/empty lease file counts as expired only if its mtime is older than the TTL; after writing, confirm after 1 s, then wait a random 0.5-1.5 s and confirm again; the owner with the greatest expires_at wins.
3. Strategist honors the lease: strategy.strategist.run_forever is gaining an optional `is_leader` callable in a parallel change; if the installed version already accepts `is_leader`, pass lease.is_leader; otherwise run a small supervisor-side loop that calls Strategist.trigger()/decide()/event_handled() only while leader (same interval logic). Do not edit strategy/.
4. Boot with an unwritable share: rate-limited log of the acquire error; after 60 s without leadership set component `leader` ready=False with an ALERT detail.
5. Liveness vs readiness: GET /healthz = liveness = process up and ingestor component alive only. New GET /readyz = leader held (or no backup path), control running, schema present, backup fresh (backup_age_s <= 3x interval, only after a first backup attempt completed). /status adds `ready` + `not_ready_reasons`. Missing required components count as not ready.
6. Start the HTTP server BEFORE restore/schema wait.
7. wait_for_fresh_telemetry: after 120 s, one ALERT and control detail "no fresh telemetry (match paused?)"; keep waiting; SQLITE_BUSY means retry, not "no".
8. On boot delete the share's backup temp files `*.tmp-*` older than 10 minutes.
Tests for each (threads + temp dirs, monkeypatched share errors). `cd spacerace && timeout 180 uv run pytest -q` green before each push. Commit messages "fix(supervisor): <item>" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>".

IMPORTANT: your FINAL message must be plain text (not a tool call): commit hashes, test count, and the exact /healthz and /readyz semantics.

### Assistant · 2026-12-12T10:33:52.551Z

All 8 items are implemented and pushed to origin/main (HEAD 851b4b7). Full suite: **324 passed** (`cd spacerace && uv run pytest -q`).

Commit hashes:
1. c8445b8 fix(supervisor): tolerate renew errors and re-reads before losing the lease
2. df4c7ae fix(supervisor): two-winner guard for lease acquisition
3. 20e4d8a fix(supervisor): strategist honors the leader lease
4. 23e6c00 fix(supervisor): alert on an unwritable share after 60s without leadership
5. e061ae2 fix(supervisor): separate liveness (/healthz) from readiness (/readyz)
6. 4f3ba7f fix(supervisor): start the HTTP server before restore and schema wait
7. 9fd4599 fix(supervisor): alert once on a 120s telemetry wait and retry SQLITE_BUSY
8. 851b4b7 (item 8's patch landed inside this concurrent commit; my dedicated commit 0c34a72 was dropped by rebase because the identical patch was already upstream)

Exact endpoint semantics:
- GET /healthz = liveness only. 200 `{"healthy":true}` when the process is up and the `ingestor` component is alive (a missing ingestor component defaults to alive). 503 `{"healthy":false}` when `ingestor.alive` is false. It ignores control, leader, backup freshness, strategist and telemetry freshness.
- GET /readyz = readiness. 200 `{"ready":true,"not_ready_reasons":[]}` only when: the leader component is present and `is_leader` is true (AlwaysLeader when there is no backup path), the control component is present and alive, the store schema is present (`stream_packets` exists), and, when a backup component exists, the backup is fresh (last success within 3× interval once an attempt is due; a pending first attempt before `expected_at` is allowed, a failed attempt is not). Otherwise 503 `{"ready":false,"not_ready_reasons":[...]}`, reasons drawn in order from `leader`, `control`, `schema`, `backup`; missing required components count as not ready. If the status snapshot itself fails, reasons are `[<error> or "status unavailable"]`.
- GET /status additionally includes `ready` and `not_ready_reasons`.
