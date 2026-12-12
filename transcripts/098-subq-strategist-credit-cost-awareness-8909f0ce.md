# SubQ: strategist credit-cost awareness

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A8909f0ce-fe29-47c1-a8f7-3c0aeb35d394`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:49:39.633Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:49:39.634Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-credit origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/strategy/ + tests, and STRATEGY.md (repo root) only. Do NOT edit RUNBOOK.md/CHECKLIST.md.

Context: credit costs 2% origination + 0.00015 per tick interest. If it compounds per tick (as our fake does), debt grows e^(0.00015*t): +8% after 500 ticks, +16% after 1,000, ~4.5x over a full 10,080-tick match. A soak run turned 9 x $50k draws into $1.01M debt and NEV fell $4.0M -> $3.24M. NEV = cash + escrow + 1.10x active off-Earth infrastructure + fleets - debt. Decision: credit is a last resort for short bridges only.

Do:
1. Strategist system prompt: state the credit cost precisely (origination + per-tick compounding, with the 500/1000/full-match multipliers above and the remaining-ticks-dependent cost), and the rule: propose draw_credit only with a concrete repayment plan within N ticks and when the expected NEV gain of the funded action exceeds the total credit cost; propose repay_credit whenever cash comfortably exceeds near-term needs (repay is approval-gated but cheap to approve). If the structured output schema has a free-text reason/rationale field for proposals, require draw_credit reasons to state payback tick and expected return; if adding a field is needed, keep the schema compatible (anyOf nullability, additionalProperties false, full required) and update the schema test.
2. Executor/approve UX: when listing or approving a draw_credit proposal, print the projected cost to end of match (amount * (1.02 * e^(0.00015*remaining_ticks) - 1)) using the current tick and the 10,080-tick horizon (make horizon configurable via env STRATEGY_MATCH_TICKS, default 10080), so the operator sees the price before approving.
3. STRATEGY.md: add a short "Credit" paragraph with these numbers and the last-resort rule; note it must be confirmed with organizers (rate and whether it compounds).
Tests: prompt contains the credit rule; approve/list output shows projected cost; schema test still passes.
No real network/Anthropic. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, one line per item. Under 150 words. Hard stop 25 minutes.

### Assistant · 2026-12-12T11:59:50.106Z

Committed and pushed to origin/main.

Commit: ec649fb95f282efae200a2e671d75f8675e000e0
Tests: 671 passed

1. Strategist prompt now states 2% origination plus compounding 0.00015/tick interest (+8% at 500 ticks, +16% at 1,000, ~4.5x over 10,080), the remaining-ticks cost formula, and the last-resort rule: draw only with a repayment plan and NEV return above total cost; repay when cash comfortably exceeds near-term needs. draw_credit rationales must give payback tick and expected return.
2. `strategy proposals` and `approve` print the projected cost to end of match; STRATEGY_MATCH_TICKS (default 10080) sets the horizon.
3. STRATEGY.md adds the Credit paragraph with the soak numbers, last-resort rule, and a note to confirm rate and compounding with organizers.

New tests cover the prompt rule, projection math, env horizon, proposal listing, and approval output; schema tests unchanged.
