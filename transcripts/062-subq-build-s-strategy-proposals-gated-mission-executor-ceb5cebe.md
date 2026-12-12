# SubQ build S: strategy proposals -> gated mission executor

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aceb5cebe-61e0-4392-8b33-b553a4c5b9c9`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:08:21.254Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:08:21.255Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-s origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope: spacerace/strategy/ (strategist.py, __main__.py, NEW executor.py), spacerace/tests/test_strategy.py + NEW tests/test_executor.py. Read-only use of control/ (another agent is editing control/ now: do NOT edit it; use only its public API: control.ledger.Ledger.add_mission, control.economy data builders like draw_credit_data/market_order_data/service_listing_data/pad_tariff_data, control.missions.STEPPERS). No Anthropic calls (fake clients only).

Goal: close the loop from a Claude Fable 5.2 decision to executed missions, safely. Decided design:
1. Lower the default STRATEGY_MAX_CALLS_PER_HOUR from 60 to 40 (matches the 90 s cadence; worst case ~$185/4.5 h). Update docstrings/README lines.
2. Extend DECISION_SCHEMA (keep it strict: additionalProperties false, all required) with `proposed_missions`: array (max 3 enforced in code, not via maxItems) of objects {kind: enum of executable kinds, params: object with ONLY the fields for that kind (use anyOf per kind or a flat object with nullable fields — choose what structured outputs accepts and validate in code), rationale: string}. Executable kinds now: service_listing, pad_tariff, market_order (sell side only auto), cancel_market_order, draw_credit, repay_credit. Tell the model in the system prompt exactly which kinds exist and that spending kinds need approval.
3. New strategy/executor.py: given a decision row, validate each proposal by building data with control.economy's builders (they enforce field names/ranges); classify: AUTO = service_listing, pad_tariff, cancel_market_order, market_order with side == 'sell'; APPROVAL = draw_credit, repay_credit, market_order buy. AUTO -> Ledger.add_mission(mission_id=f"strat-{decision_id}-{i}", kind, "submit", data, tick) (respect its False return = resource busy; record why). APPROVAL -> insert into a new table strategy_proposals (id, decision_id, kind, data_json, status 'pending', created_at) for an operator. Hard caps: at most 2 AUTO missions per hour and never a second active mission on the same resource (the ledger guard handles that). Record every proposal outcome (enqueued/pending_approval/rejected + reason) in strategy_proposals.
4. CLI: `python -m strategy proposals` lists pending ones; `python -m strategy approve <id>` enqueues one (same builders + ledger), `python -m strategy reject <id>`. Approval is the only path for spending kinds.
5. Wire: run_forever calls the executor after each successful decision (only when leader). Executor errors never stop the loop.
Tests (fake client returning proposals): AUTO kinds enqueue missions with correct data; spending kinds go to pending and are enqueued only after `approve`; invalid params rejected with reason; caps enforced; busy resource recorded not crashing; schema stays strict. `cd /tmp/wt-s/spacerace && uv sync -q && timeout 600 uv run pytest -q` green. Commit "feat(strategy): structured mission proposals; auto-run low-risk economy missions, operator approval for spending" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, the AUTO/APPROVAL lists.

### Assistant · 2026-12-12T11:10:29.955Z

Now I have a good picture. Let me write the executor module.

### Assistant · 2026-12-12T11:11:28.116Z

Now the tests. First extend `test_strategy.py`:

### Assistant · 2026-12-12T11:15:12.492Z

Implemented and pushed to origin/main.

Commit: `e050c3c360fa88e885f3e217312f7d8c052ef32c`
Tests: 471 passed (`uv run pytest -q` after rebasing on latest main)

- AUTO (executes immediately, max 2/hour): `service_listing`, `pad_tariff`, `cancel_market_order`, `market_order` (sell side)
- APPROVAL (pending in `strategy_proposals` until `python -m strategy approve <id>`): `draw_credit`, `repay_credit`, `market_order` (buy side)

Also lowered `STRATEGY_MAX_CALLS_PER_HOUR` default from 60 to 40, kept the decision schema strict (max 3 proposals enforced in code, no `maxItems`), and added the executor, CLI commands, and tests (`test_executor.py` plus strategy schema/wiring tests). Worktree removed.
