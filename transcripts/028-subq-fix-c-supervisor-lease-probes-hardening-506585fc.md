# SubQ fix C: supervisor lease/probes hardening

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A506585fc-0d18-44f2-a0e3-ead31bb62ae1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:22:21.423Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:22:21.424Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main when green). Scope ONLY: spacerace/supervisor/__main__.py, spacerace/supervisor/status.py, spacerace/tests/test_supervisor.py. Do not edit strategy/, deploy/, control/, ingestor/ (others are editing strategy/ and deploy/ now). Never commit secrets or *.db.

A reviewer found these in the supervisor (HEAD e6a1c65). Implement the decided fixes:
1. Lease loss tolerance (renew): a write error or one mismatched read must NOT mark the lease lost. Keep the last known expiry; retry each renew period; only when our expires_at has passed without a successful renewal, or a re-read ~1 s later still shows another owner with a later expiry, are we not leader. Leadership is NOT permanent-lost: if the lease later becomes free/expired, re-acquire (control/strategy/backup resume via the is_leader gate). Release the lease on clean shutdown (delete the file if we own it).
2. Two-winner race in try_acquire: an unreadable/empty lease file must be treated as expired only if its mtime is older than the TTL; after writing, confirm after 1 s, then wait a random 0.5-1.5 s and confirm again; the owner with the greatest expires_at wins (if the file shows a larger expiry than ours from another owner, we lose).
3. Strategist must honor the lease: run_strategy_thread takes is_leader and the loop skips deciding while not leader (pass a callable into strategy.strategist.run_forever ONLY if it already accepts one; if not, wrap: call strategist.decide only when leader by running your own small loop in the supervisor around Strategist.trigger()/decide()/event_handled(), with the same interval logic; do not edit strategy/).
4. Boot with an unwritable share: log the acquire error (rate-limited); after 60 s without leadership record component `leader` with alive=True but ready=False and an ALERT detail.
5. Split liveness from readiness: GET /healthz = liveness = process up and ingestor component alive only. New GET /readyz = ready: leader held (or no backup path configured), control running (not waiting > its timeout), schema present, backup fresh (backup_age_s <= 3x interval once a first backup ATTEMPT has completed; before the first attempt don't fail). /status keeps everything and adds `ready` + reasons. A missing required component should count as not-ready (but liveness only cares about the ingestor).
6. HTTP server must listen BEFORE restore/schema wait so probes can answer during a slow restore.
7. wait_for_fresh_telemetry: after 120 s log one ALERT and set control detail "no fresh telemetry (match paused?)"; keep waiting. has_fresh_telemetry must treat SQLITE_BUSY as "retry", not "no".
8. On boot, delete this share's stale backup temp files `*.tmp-*` older than 10 minutes.
Tests for each (threads + temp dirs; inject share errors with monkeypatch). `cd spacerace && timeout 180 uv run pytest -q` must be green. Commit "fix(supervisor): tolerant lease renew/re-acquire, two-winner guard, strategist lease gate, liveness vs readiness, early HTTP" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, summary, and the exact /healthz and /readyz semantics so the deploy probes can be set.
