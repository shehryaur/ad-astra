# SubQ review: G8 dashboard + demo (dc68070)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A6db04707-c854-42b2-80f4-3734d76eb383`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:12:16.776Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:12:16.777Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-g8 origin/main`; remove at the end. Target: commit dc68070: spacerace/dashboard/, spacerace/scripts/demo.sh, tests/test_dashboard.py, tests/test_demo.py, RUNBOOK.md judge-kit section. Purpose: at the 3:00 PM floor walk the dashboard shows judges our live state (read-only), and demo.sh replays a full first orbit against the fake server for a screen recording.

Check: (1) XSS/escaping: every value from /status (strategy text written by an LLM, mission notes, receipts summaries from the game server) must be escaped; try hostile strings; no secrets ever rendered (token, API keys); (2) robustness: /status down, slow, huge, malformed JSON, missing fields -> page still renders with alerts, never crashes, poller never dies; (3) the dashboard is read-only (POST 405, no proxying of arbitrary URLs, --status-url can't be changed via query); binding to 0.0.0.0 is opt-in; (4) demo.sh: never touches the real runs/catalog.json, real DB or real token; cleans up all child processes on exit/Ctrl-C/failure; ports configurable and free-port fallback; runs reliably (run it 3 times, report timings); (5) tests meaningful. Run `cd /tmp/wt-g8/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T11:24:57.968Z

VERDICT: DEFECTS

Reviewed dc68070 in a clean worktree. `uv sync -q && timeout 600 uv run pytest -q` → 432 passed in 51 s. demo.sh run 3× directly: rc=0 each, 11.45 / 11.44 / 11.43 s, and no repo `runs/` created.
Confirmed clean: every rendered value (strategy text, mission notes, receipt summaries, component details, source URL) is HTML-escaped (30 hostile probes, zero raw tags); no token/API key is ever read or rendered; POST → 405, PUT/DELETE → 501, no proxy route, `?status-url=` ignored, `--host` defaults to 127.0.0.1 (0.0.0.0 opt-in); demo never touches the real catalog/DB/token (control CLI's PROJECT_ROOT/CATALOG_CACHE are repointed at the demo folder, verified no `runs/` appears in the repo); uv forwards SIGTERM so no server orphans.

Defects (ranked):
1. scripts/demo.sh:51 (trap), :132-141 — Ctrl-C/SIGTERM doesn't stop the demo. Input: SIGTERM 9 s into a run. Expected: immediate exit after cleanup. Actual: cleanup kills the servers, then the script resumes the mission wait loop and ran 173 s more before failing "mission not finished after 180s". Minimal fix: `trap 'cleanup; exit 130' INT TERM` (keep a separate EXIT trap).
2. dashboard/__main__.py:39-40 and :84-85 — the poller thread dies permanently on `http.client.HTTPException`, and /healthz lies. Input: upstream answering `GARBAGE STATUS LINE` or a truncated body (Content-Length 1000, 19 bytes). Expected: poller survives and records the error; healthz 503 when poller is dead. Actual: `BadStatusLine` / `IncompleteRead` escape the `except (URLError, OSError, ValueError)`, thread exits with a traceback, no error is recorded, and `/healthz` still returns `{"ok": true}`. Minimal fix: add `http.client.HTTPException` (or `Exception`) to the except tuple; have healthz check poller liveness / last-fetch age.
3. dashboard/render.py:101 (also :67, :83, :88, and the mission/batch/flight/assembly loops) — valid JSON with unexpected field types crashes the page. Input: `{"stream": {"telemetry_age_s": "oops"}}` (also `components: [1]`, `missions: [null]`, `strategy: {"tick": 1}`, `not_ready_reasons: 5`). Expected: page renders with an alert. Actual: TypeError/AttributeError in the handler; client gets `RemoteDisconnected`, no page. Minimal fix: coerce at entry (`_dict`, `_list`, `_num` helpers) and guard `age > STALE_AFTER_S` with an isinstance check.
4. scripts/demo.sh:53-55, :24-26 — no free-port fallback despite the requirement. Input: any of 18765/18080/18090 already bound. Expected: pick a free port. Actual: hard failure "port ... already in use". Minimal fix: on conflict, allocate an ephemeral port (e.g. `python -c 'import socket;...'`) and update the variable.
5. dashboard/__main__.py:39 — unbounded `response.read()`. Input: 50 MB /status. Actual: accepted, ~292 MB peak RSS (a 1 GB one can OOM the dashboard). Minimal fix: cap the read (e.g. 8 MB) and treat oversize as a fetch error.

Nitpicks:
- PUT/DELETE/PATCH get 501 with an HTML error page instead of 405 JSON (`__main__.py:89` covers POST only); still read-only.
- `--status-url https://user:pass@host` is escaped but displayed as the page "source"; a URL already ending in `/status` polls `/status/status`.
- `--port 0` prints ":0" instead of the bound port (`__main__.py:110`).
- test_dashboard doesn't cover POST 405, /healthz, poller death, or malformed field types; test_demo's `not runs/demo` assertion is nearly tautological.
- RUNBOOK lists `runs/hitl_*.json` as saved traces without noting the demo copy lives under `runs/demo-<time>/runs/`.
- demo.sh depends on curl and bash `/dev/tcp`; cleanup's plain `wait` can hang if a child ignores SIGTERM.
