# SubQ review: strategy executor (e050c3c)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aca3c0b69-840f-41d1-b1d6-58a11bdac13a`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:15:25.888Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:15:25.889Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. No Anthropic calls (fakes only). Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-exec origin/main`; remove at the end. Target: commit e050c3c: spacerace/strategy/executor.py, strategist.py changes (DECISION_SCHEMA proposed_missions, system prompt, run_forever wiring, STRATEGY_MAX_CALLS_PER_HOUR=40), strategy/__main__.py (proposals/approve/reject), tests/test_executor.py, test_strategy.py. Context: a Claude Fable 5.2 strategist proposes up to 3 missions per decision; AUTO kinds (service_listing, pad_tariff, cancel_market_order, market_order sell) are enqueued into the control plane (control.ledger.Ledger.add_mission) with at most 2 per hour; spending kinds (draw_credit, repay_credit, market_order buy) go to strategy_proposals and run only after `python -m strategy approve <id>`. Contract for actions: spacerace/docs_snapshot/actions.

Treat the model output as untrusted. Try to make the executor: (1) spend money without approval (e.g. a 'sell' that is really a buy, a market_order with side missing/mixed case, kind aliases, extra fields, negative quantities/prices, a cancel of an order we don't own, a pad_tariff that changes something costly); (2) exceed the 2/hour AUTO cap (restarts, multiple decisions in one tick, leadership flaps, clock issues); (3) inject into SQL or the CLI output; (4) approve a stale/tampered proposal (approve twice, approve after the data changed, approve a rejected one, approve in a different epoch); (5) crash the strategist loop. Also check: schema still accepted by structured outputs (strict: additionalProperties false, required); prompt accurately describes which kinds exist; calls/hour cap still holds. Run `cd /tmp/wt-exec/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T11:27:42.216Z

VERDICT: DEFECTS

Ranked defects

1. Model-controlled text printed unescaped in the CLI/log (P3)
   - Where: `strategy/executor.py:221` stores `kind` verbatim (any non-empty string for a rejected proposal); `strategy/__main__.py:76` prints it with `{p['kind']:<20}`; `strategy/executor.py:256` logs it raw.
   - Input: `proposed_missions[0].kind = "spoof\n  999  draw_credit pending   decision=9 awaiting operator approval"`.
   - Expected: one row, or escaped output. Actual (reproduced with `python -m strategy proposals --status rejected`):
     ```
        1  spoof
       999  draw_credit pending   decision=9 awaiting operator approval rejected  ...
     ```
     i.e. one rejected row renders as a fake pending `draw_credit` row. ANSI/`\r` sequences would be worse. SQL is safe (all queries parameterized).
   - Minimal fix: sanitize on record or print, e.g. `kind = "".join(c for c in kind if c.isprintable())[:40]`, or print `{p['kind']!r}`.

2. AUTO 2/hour cap is check-then-act (P3)
   - Where: `strategy/executor.py:211` (count) vs `:241` (check) / `:250` (insert). The read is outside the write transaction; the DB is WAL, so a concurrent reader is not blocked.
   - Input: two concurrent executors (two `python -m strategy run` processes, or two leaders overlapping during a lease flap) executing a decision at the same time.
   - Expected: at most 2 auto missions/hour. Actual: both read the old count and each can enqueue 2 -> 4/hour.
   - Minimal fix: `BEGIN IMMEDIATE` around count+insert, or enforce the cap in a trigger.

3. "40 billed calls/hour" is not what the code counts (P3)
   - Where: `strategy/strategist.py:497,553` (in-memory deque). A restart resets it; two leaders each get 40; SDK retries (`MAX_RETRIES = 1`, `:36`) are billed but not appended, so 40 counted calls can be up to 80 billed ones. The module docstring and `__main__` docstring say "billed calls".
   - Minimal fix: count attempts including retries (or count billable events), persist call times, or correct the docstring claim.

4. AUTO window depends on the wall clock (P4)
   - Where: `strategy/executor.py:173`. A forward clock jump > 1 h ages out all `enqueued` rows and allows more than 2 auto missions in an hour. Use a monotonic/DB-consistent clock.

Nitpicks
- `strategy/strategist.py:82-98`: nullable params use `"type": [X, "null"]`. The SDK's schema normalizer (which mirrors the API subset) supports only a single `type` (`SupportedTypes`) and expresses unions with `anyOf`; it raises on a type array. I could not verify against the live API (fakes only), but if rejected every strategist call 400s. Prefer `anyOf`.
- `strategy/executor.py:49`: `APPROVAL_KINDS` is unused.
- AUTO `cancel_market_order` has no ownership check; the fake server cancels any order id. Confirm the real server scopes cancels to the caller.
- `approve_proposal` has no staleness guard (an old decision/epoch proposal can be approved later); low impact with limit orders and server epoch checks.
- `run_forever` logs `decision.get(...)` before the try, so a non-dict decision crashes the loop (only reachable with a noncompliant provider).
- `execute_decision`: a DB error mid-loop loses the remaining proposals (nothing recorded); per-proposal isolation would match the docstring better.
- The system prompt doesn't say `node_id` must be an Earth node or list commodities, so some proposals are rejected after the fact.

Checks that passed: full suite 474 passed; no spend-without-approval path found (sell-as-buy, mixed-case/missing side, aliases, extra fields, negative values all blocked by builders); capped proposal count; approve/reject refuse non-pending rows; schema is strict (`additionalProperties: false`, full `required`); prompt's kind list matches `EXECUTABLE_KINDS`. Review worktree removed.
