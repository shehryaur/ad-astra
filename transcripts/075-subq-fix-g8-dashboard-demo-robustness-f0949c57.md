# SubQ fix G8: dashboard + demo robustness

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Af0949c57-5bf0-4779-bac3-586393893543`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:25:28.532Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:25:28.533Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-g8fix origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 600 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/dashboard/, scripts/demo.sh (find it with git ls-files), their tests, and a RUNBOOK one-liner if needed.

Fix review findings on dc68070, each with a test where practical:
1. demo.sh trap: Ctrl-C/SIGTERM runs cleanup then the script keeps waiting (~173 s). Use `trap 'cleanup; exit 130' INT TERM` plus a separate EXIT trap; make cleanup's wait bounded (kill -9 after a few seconds).
2. dashboard/__main__.py ~39-40, ~84-85: poller thread dies on http.client.HTTPException (BadStatusLine, IncompleteRead); catch it (and a final `except Exception`) so it records the error and keeps running; /healthz must return 503 when the poller thread is dead or the last successful fetch is older than a threshold.
3. dashboard/render.py ~67-101 and mission/batch/flight/assembly loops: valid JSON with wrong types (`{"stream":{"telemetry_age_s":"oops"}}`, `components:[1]`, `missions:[null]`, `strategy:{"tick":1}`, `not_ready_reasons:5`) crashes the handler. Coerce at entry with _dict/_list/_num helpers; page must render with an alert. Keep all HTML escaping.
4. demo.sh ~24-26, ~53-55: no free-port fallback; if 18765/18080/18090 are taken, pick an ephemeral free port and use it everywhere.
5. dashboard/__main__.py ~39: cap response.read() (8 MB); oversize = fetch error.
Nits: PUT/DELETE/PATCH -> 405 JSON; strip userinfo from the displayed source URL; don't double-append /status; print the actual bound port for --port 0; tests for POST 405, /healthz, poller survival, malformed types.

Run demo.sh once at the end and confirm rc=0, and that SIGTERM mid-run exits within ~5 s. No real network/Anthropic/Azure; never read or print tokens. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, demo timings, one line per item. Under 200 words. Finish within 30 minutes.

### Assistant · 2026-12-12T11:27:43.162Z

Now implementing the fixes in the worktree. Starting with `dashboard/__main__.py`:

### Assistant · 2026-12-12T11:29:05.720Z

Now the tests. Rewriting `test_dashboard.py` with the existing cases plus new coverage:

### Assistant · 2026-12-12T11:33:56.521Z

All fixes are in and green. Committing in the worktree:

### Assistant · 2026-12-12T11:38:29.124Z

Commit f4b322b66ac99f8be37c905da0f6f156ba621073, pushed to origin/main. 583 tests passed on final HEAD. Demo: rc=0 end-to-end; SIGTERM mid-run exited in 0.08 s (rc=130).

1. demo.sh trap: INT/TERM run cleanup then exit 130, separate EXIT trap; cleanup kills all children (including ones started before PIDS tracking), waits at most 3 s, then SIGKILL.
2. Poller catches http.client.HTTPException (BadStatusLine, IncompleteRead) plus a final Exception; /healthz now 503 when the thread is dead or the last good fetch is over 15 s old.
3. render.py coerces with _dict/_list/_num/_dicts and shows "malformed /status field" alerts; all escaping kept.
4. demo.sh picks a free ephemeral port when 18765/18080/18090 are taken, and uses it everywhere.
5. /status body capped at 8 MB; oversize is a fetch error.

Nits: PUT/DELETE/PATCH return 405 JSON; source URL userinfo stripped; /status no longer double-appended; --port 0 prints the actual bound port. Tests cover malformed types, 405s, /healthz, poller survival, oversize bodies, userinfo, port 0, port fallback, and SIGTERM timing.
