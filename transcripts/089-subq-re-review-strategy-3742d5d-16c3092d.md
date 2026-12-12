# SubQ re-review: strategy (3742d5d)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A16c3092d-a996-4b15-b5a0-d667595c3ac5`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:40:02.621Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:40:02.622Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-strat-rr origin/main` (must include 3742d5d); remove at the end.

Adversarial re-review of spacerace/strategy/ (strategist.py, executor.py, __main__.py) after 3742d5d. Design: Claude Fable 5.2 (`claude-fable-5-2`) with structured outputs, effort high, 900 s timeout, 90 s interval, events spaced >= 30 s, hard cap STRATEGY_MAX_CALLS_PER_HOUR=40 now persisted in strategy_calls and max_retries=0. Executor AUTO kinds: service_listing, pad_tariff, cancel_market_order, market_order SELL (max 2/h, BEGIN IMMEDIATE); APPROVAL kinds: draw_credit, repay_credit, market_order BUY via `python -m strategy approve <id>` (epoch/age check, --force).

Verify against the Claude API docs knowledge you have: structured output schema subset (anyOf for nullability, additionalProperties false, required, no unsupported keywords like minimum/maxLength/pattern/format beyond what's supported - list any unsupported keywords in the schema), correct request shape for output format/json schema in the installed anthropic SDK version (read the SDK source in .venv to confirm parameter names; do NOT make network calls), adaptive thinking/effort parameter names valid for the SDK version, fallback/beta header usage. Then hunt: any spend without approval; cap bypass (concurrent processes, DB errors -> fail open?); call cap fail-open when the strategy_calls table is locked; prompt-injection via stream/DM text into the prompt causing AUTO actions (is untrusted text delimited and are AUTO actions bounded in size/price?); sell order price sanity (selling far below market = value loss: is there a floor vs the export price curve P=P_base/(1+0.65Q/Q_cap)?). Run `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`.

FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Finish within 35 minutes. No real network/Anthropic calls.
