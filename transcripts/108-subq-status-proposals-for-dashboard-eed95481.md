# SubQ: /status proposals for dashboard

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aeed95481-61a0-4f76-a025-d3bf8222ea9b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:09:26.393Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:09:26.394Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-statusprop origin/main`; commit there, `git pull --rebase origin main` (other delegates are concurrently editing spacerace/supervisor/__main__.py and spacerace/strategy/; resolve conflicts keeping both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/supervisor/status.py (+ a small hook in strategy/ only if needed to reuse the projected-cost function) + tests. No docs.

Add to the /status JSON (built in supervisor/status.py) a read-only `proposals` list for the dashboard, exact shape agreed with the dashboard owner:
out["proposals"] = up to 8 rows from the strategy_proposals table: all pending first, then most recent others, newest first. Each row: {"id", "kind", "status", "classification", "reason", "rationale", "created_at", "projected_cost_usd"}.
- rationale: from the proposal's data_json if present, else the parent decision's proposed_missions[i].rationale (read the actual schema in strategy/executor.py and strategist.py; columns may differ, map sensibly and document the mapping in a comment).
- projected_cost_usd: draw_credit only, using the SAME function `python -m strategy proposals` uses (import it; horizon from STRATEGY_MATCH_TICKS default 10080; current tick from the store); null otherwise.
- Cap every string at 200 chars, strip non-printables. Never include tokens/keys. If the table doesn't exist (strategist off), return [] (no error). Read defensively: a missing column -> null.
- Bounded queries (LIMIT), no extra cost per /status beyond one or two small queries.
Tests: pending-first ordering, cap 8, string caps, draw_credit cost present/others null, missing table -> [].
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, the exact field mapping. Under 150 words. Hard stop 25 minutes.

### Assistant · 2026-12-12T12:17:14.525Z

Commit: ed54617aef345c21d2a5178e744c525771ce86da
Tests: 725 passed (full suite, rebased on main before push)

Field mapping (strategy_proposals → /status proposals row):
- id, kind, status, classification, reason, created_at ← same columns (missing column → null)
- rationale ← data_json["rationale"] or data_json["action"]["rationale"]; else parent strategy_decisions.decision_json.proposed_missions[i].rationale, where i is the proposal's ordinal among that decision's rows (ordered by rowid, matching execute_decision's insertion order)
- projected_cost_usd ← draw_credit only: strategy.credit.projected_credit_cost(data_json.action.amount, store tick, match_ticks()) rounded to cents; null otherwise

Feed: LIMIT 8, pending first, then newest others (rowid DESC). Strings stripped of non-printables, collapsed, capped at 200. Missing table → []. No tokens/keys included.
