# SubQ re-review: strategy (3742d5d + ec649fb)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A95015ecd-f799-4b98-a7d5-f148df9f8a91`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:00:19.307Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:00:19.307Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-strat-rr3 origin/main` (must include ec649fb); remove at the end.

Focused adversarial review of spacerace/strategy/ (strategist.py, executor.py, __main__.py) covering commits 3742d5d and ec649fb. Design: model claude-fable-5-2, structured outputs, 40 calls/hour cap persisted in strategy_calls, max_retries=0. AUTO kinds (max 2/h, BEGIN IMMEDIATE): service_listing, pad_tariff, cancel_market_order, market_order SELL. APPROVAL kinds via `python -m strategy approve <id>`: draw_credit, repay_credit, market_order BUY.

Top 5 checks only (25 min): (1) the output JSON schema: no `type` arrays, every object additionalProperties:false with full required, and list any keyword unsupported by Claude structured outputs (e.g. minimum/maximum/minLength/pattern/format may be unsupported or limited — check the installed anthropic SDK's schema transform in .venv and report what it strips or rejects); confirm the request parameter names match the installed SDK (read its source; no network). (2) any path to spending without approval. (3) the call cap fails CLOSED when strategy_calls is locked or errors. (4) prompt injection: untrusted text (DMs, other teams' listings, stream text) is delimited and cannot widen AUTO actions; AUTO sells have a price floor vs market (or report missing). (5) credit projection math correct: amount*(1.02*e^(0.00015*remaining)-1), remaining = horizon - current tick, never negative.
Run `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 300 words. Hard stop 30 minutes. No network.

### Assistant · 2026-12-12T12:06:15.783Z

VERDICT DEFECTS

1. spacerace/strategy/executor.py:197 (classify) — HIGH. `market_order` SELL is AUTO with no price floor or market reference: an injected or hallucinated sell at limit_price 0.01 (quantity up to 500t) is enqueued without approval, bounded only by 2/h. Supporting gap: the untrusted state/market JSON (strategist.py:439) is neither delimited nor labeled data-only, so injection can steer exactly these AUTO actions. Minimal fix: for AUTO sells require limit_price >= floor × current market price (else record pending), and wrap inputs in explicit untrusted-data delimiters with an ignore-instructions rule. AUTO kinds cannot otherwise be widened: classification uses validated builder output (side in {buy,sell}); buys, draws and repayments always go pending. No cash-spending path without approval found.

2. spacerace/strategy/strategist.py:318 (calls_in_window) — LOW. Wall-clock steps bypass the 40/h cap: rows with `at > now` are ignored, so a backward step frees budget, and a forward step ages rows out early; the docstring claims the opposite. Minimal fix: count future-dated rows too (fail closed) or clamp `now` to `max(now, max(at))`.

3. spacerace/strategy/strategist.py:184 — LOW. The prompt's “+8% after 500 ticks, +16% after 1,000” does not match its own `1.02*e^(0.00015*t)` formula (+9.9%/+18.5% including origination; +7.8%/+16.2% interest-only), understating credit cost. `credit.py` math is correct: `amount*1.02*e^(0.00015*max(0,horizon-tick))-amount`. Fix the quoted percentages.

Verified clean: schema has no type arrays, every object has additionalProperties:false and full required, and it uses no keyword the installed anthropic 2.20.0 transform drops (that transform moves minimum/maximum/minLength/pattern/unsupported formats/minItems>1 into descriptions and rejects type arrays). Request parameter names match the SDK. The call cap fails closed on a locked store (manual check: zero decide calls). 686 tests pass.
