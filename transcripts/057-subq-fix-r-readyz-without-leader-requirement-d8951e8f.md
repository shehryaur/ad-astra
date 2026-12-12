# SubQ fix R: /readyz without leader requirement

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ad8951e8f-cb6d-493e-bec0-8923168081c9`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:05:43.076Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 8

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:05:43.077Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixr origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/supervisor/status.py, spacerace/supervisor/__main__.py (only if needed) and spacerace/tests/test_supervisor.py.

Decided change: GET /readyz must NOT require holding the leader lease. Readiness only gates traffic to the read-only /status, and requiring the lease can deadlock a rollout (the new replica can't become ready while the old one still renews the lease, and the platform may wait for readiness before deactivating the old one). New /readyz = schema present AND control component alive (running OR "waiting for leadership" as a follower) AND backup not failed (keep the current rules on backup freshness/never-succeeded). Keep leader state fully visible in /status (`leader` component with is_leader, owner, expires_in_s) and add `role: "leader"|"follower"` at the top level of /status. A follower whose lease is free for longer than 2x TTL without acquiring it should log an ALERT (it should have become leader). Update tests: follower replica is ready; leader still ready; schema missing -> not ready; backup failed -> not ready. `cd /tmp/wt-fixr/spacerace && uv sync -q && timeout 240 uv run pytest -q` green. Commit "fix(supervisor): readiness no longer requires the leader lease (avoid rollout deadlock); role in /status" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, exact new /readyz rule.

### Assistant · 2026-12-12T11:06:41.227Z

Now I'll implement the change. First `status.py`:

### Assistant · 2026-12-12T11:06:56.538Z

Now `__main__.py`:

### Assistant · 2026-12-12T11:07:12.759Z

Now update the tests:

### Assistant · 2026-12-12T11:07:42.926Z

All 396 tests pass. Let me review the diff before committing:

### Assistant · 2026-12-12T11:07:45.895Z

Tests are green. Now commit, rebase, and push:

### Assistant · 2026-12-12T11:07:50.426Z

Pushed. Re-running tests on the rebased tree before cleanup:

### Assistant · 2026-12-12T11:08:33.974Z

Commit: 48961c65807c9369d775436b7c347fdd2058d837
Tests: 417 passed (uv run pytest -q, after rebasing onto latest origin/main)

Exact new /readyz rule: ready iff the ingestor schema is present AND the control component is alive (running, or a follower with detail "waiting for leadership") AND the backup is not failed (unchanged rules: after a first success, last success within 3 intervals; before any success, not ready only if an attempt errored or the first attempt has been pending longer than 2x the backup timeout; a missing backup component does not block). Holding the leader lease is no longer required. Leader state remains visible in /status under components.leader (is_leader, owner, expires_in_s), with top-level role "leader" | "follower", and a follower that sees the lease free for over 2x TTL without acquiring it logs an ALERT.
