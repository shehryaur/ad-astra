# Review autonomy: policy, executor, tiers (43a2e2f, fdf9ef8)

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A5e25a787-c2f4-48ac-b8ed-9f1d5959f56f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T17:04:15.339Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T17:04:15.343Z

Act as the review sub-agent for this task.

Read-only code review; make NO edits. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (use `git show` and `git diff 16a14c4..origin/main -- spacerace/strategy`). No network/API calls.

Commits under review: 43a2e2f (strategy/policy.py, executor autonomy, kill switch, staleness gate, params as a JSON string), fdf9ef8 (strategy/tiers.py tiered decision stack), c31388e, plus c71e98e (strategy/markets.py) as context.

This code lets AI models spend game money without a human. Hunt for correctness bugs that could:
(1) spend when STRATEGY_HALT / halt is set: is there a race between the check and the POST? Does the halt re-read sit right before the ledger write AND before the POST?
(2) exceed a policy cap, reserve or max_debt; double-count or under-count spend across connections/processes (sqlite transactions, BEGIN IMMEDIATE);
(3) let a model widen its own limits beyond the code sanity bounds (Tier 2 tuning outside Tier 3 bounds, or policy updates bypassing validation, e.g. a cap set above cash + credit headroom, NaN, strings, nested keys);
(4) execute a stale decision, or a decision whose params JSON has unknown keys, wrong types or huge values;
(5) break the approval-only behaviour when STRATEGY_AUTONOMOUS is unset (the default must equal the old behaviour);
(6) let untrusted game strings reach a prompt unwrapped;
(7) in tiers: act on a low-confidence or errored Snap answer; escalation storms; unbounded calls or cost;
(8) let a one-way door (build, launch, credit, relocate, requalify) act without escalation.
Run the targeted tests: `cd spacerace && uv run pytest -q tests/test_policy.py tests/test_tiers.py tests/test_executor.py tests/test_strategy.py`.

Your FINAL message MUST be plain text: findings ranked HIGH/MED/LOW, each with file:line, a concrete failure scenario and a fix; or CLEAN. Stop after that.
