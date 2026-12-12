# SubQ review: G12 dashboard + demo script

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A97030a4b-58a4-46e0-bd51-41adb591b7e0`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:14:56.551Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:14:56.553Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-g12 origin/main`; remove at the end.

Review good-skiff's G12 (find commits with `git log --oneline -15 -- DEMO_SCRIPT.md spacerace/dashboard scripts/demo.sh JUDGES.md`): dashboard hero row (last flight / HITL fallback, "Waiting for your approval" card with approve command + projected cost, strategist quote: situation/priority/market/operator alert), rank KPI, proposals table; demo.sh now runs one real Strategist.decide with a replay client (no API call) + executor; DEMO_SCRIPT.md (~1:45 talk with a facts table).

Check (30 min): (1) XSS/escaping: every new field from /status (strategist text, proposal kind/reason/rationale, approve command) is HTML-escaped; try hostile strings incl. quotes in attributes, javascript: URLs, unicode bidi; approve command rendered as text, not a link/button that executes anything; dashboard stays read-only (no POST routes). (2) Degradation: missing/odd-typed fields render alerts, not crashes. (3) The demo's replay client truly never calls the Anthropic API (no network, no key read) — verify by running demo.sh with network blocked or ANTHROPIC_API_KEY unset and a socket guard. (4) DEMO_SCRIPT.md facts: verify each number against its cited source (tests count via pytest, soak via SOAK.md, sweeps as reviewer reports on merges cdb93c5/a51d50c/d310b1d which you can re-run quickly with the harness if a command exists); flag any overclaim. Run full suite + demo.sh twice.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 300 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T12:19:51.356Z

VERDICT DEFECTS

1. spacerace/supervisor/status.py:184 (with spacerace/dashboard/render.py:198-202, DEMO_SCRIPT.md:21) — MEDIUM. /status never includes a "proposals" key, so in both the live and fallback dashboards the "Waiting for your approval" hero always shows "proposals not in /status yet" and the proposals table stays empty: the approve command and projected cost never appear outside seeded tests. The card also expects `rationale` and numeric `projected_cost_usd`, which no backend function produces (`list_proposals` has neither; `proposal_credit_note` returns text). Minimal fix: add pending proposals to `snapshot()` with those fields, or drop the card and the script's claim until then.

2. spacerace/dashboard/render.py:40 + __main__.py:121 — LOW. A lone surrogate in any /status string (valid JSON, e.g. "\ud800") survives `esc()` and makes `page.encode("utf-8")` raise UnicodeEncodeError, so GET / fails (poller and /status.json keep working). Minimal fix: sanitize surrogates in `esc()` or encode with `errors="replace"`.

3. spacerace/dashboard/render.py:40 — LOW (hardening). `html.escape` leaves bidi controls (U+202E etc.), so strategist/proposal text can visually spoof the page. Not XSS: no href/src is built from status, and hostile quotes/tags/`javascript:` strings all render escaped. Minimal fix: strip or replace bidi/C0 controls in `esc()`.

Verified: full suite 717 passed; demo.sh twice (12.11 s, 11.06 s, rc 0) with ANTHROPIC_API_KEY unset and a non-loopback socket/DNS guard installed and proven active — zero blocked attempts; hostile/odd-type render fuzz found no XSS or crash except item 2; orbit 206.3 x 1106.2 km, Max-Q 25.1 kPa, 268 spoken words and SOAK.md figures all match. Sweep numbers rest on reviewer reports (commits exist; TEMPLATES.md supports Vandenberg 3 t 10/20); booster max Q is 63.7 in the docs vs 63.4 in cdb93c5's message — reconcile.
