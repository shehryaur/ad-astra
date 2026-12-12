# SubQ fix N: strategist spend caps

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A4466d796-89c2-4572-9e97-fbc11930c4fa`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:01:44.813Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:01:44.814Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixn origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/strategy/ (strategist.py, __main__.py) and spacerace/tests/test_strategy.py. No Anthropic calls (fake clients only). Other agents are editing supervisor/ and deploy/ right now; do not touch them.

Reviewer-verified spend risks in run_forever (billed Claude Fable 5.2 calls; documented budget ~$185 worst case over 4.5 h):
1. Event decisions have no spacing: after one returns, the next event attempt can start after poll_s, so a fast-failing event is ~720 calls/h. Fix (decided): minimum spacing between ANY two decisions of EVENT_MIN_SPACING_S (default 30 s, env STRATEGY_EVENT_MIN_SPACING_S), and a hard rolling budget of STRATEGY_MAX_CALLS_PER_HOUR (default 60) across interval + event calls; when the budget is exhausted, skip (no call), log one ALERT per hour, and keep pending events pending.
2. Regaining leadership resets the event retry state (event_failures, event_retry_at), so lease flapping defeats the 3-attempt cap. Fix: reset retry state only when an event is handled/cleared (and when a genuinely new event fingerprint appears: then also clear event_retry_at, which currently leaks across events).
3. STRATEGY_INTERVAL_S <= 0 (or non-numeric) -> one call per poll. Fix: validate at startup in both entry points that read it (strategy/__main__.py; also expose a helper `interval_from_env()` in strategist.py that supervisor can adopt later): clamp to >= 30 s with a warning; invalid -> default 90.
4. After a long follower spell, an event and an interval decision can fire back to back: reset the interval clock when leadership is regained.
Update the module/README docstrings with the new worst case: calls/h <= STRATEGY_MAX_CALLS_PER_HOUR regardless of failure mode; show the arithmetic.
Tests (fake client + fake clock): fast-failing event produces at most 1 call per EVENT_MIN_SPACING_S and never exceeds the hourly budget; lease flapping does not reset the 3-attempt cap; interval <= 0 clamped; leadership regain doesn't double-fire. `cd /tmp/wt-fixn/spacerace && uv sync -q && timeout 240 uv run pytest -q` green. Commit "fix(strategy): event spacing, hourly call budget, retry cap survives lease flaps, interval validation" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, the new worst-case calls/h and $/h.

### Assistant · 2026-12-12T11:08:02.614Z

Commit: 7d8fb15
Tests: 394 passed (24 in tests/test_strategy.py)
Worst case: 60 calls/h (hard rolling budget), about $62/h (~$278 over 4.5 h) using the documented ~$1.03 per capped call ($185 / 180 calls), versus ~720 calls/h (~$740/h) for an unspaced fast-failing event.
