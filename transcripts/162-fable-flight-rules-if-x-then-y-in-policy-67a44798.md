# Fable flight rules: if-X-then-Y in policy

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A67a44798-aa1f-43b3-8fae-bd3a0fb7a86d`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:57:51.823Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:57:51.824Z

Act as the implementation sub-agent for this task.

SPEED task: targeted smoke tests only, no full suite. Push by 10:05 PT. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. SHARED CHECKOUT: other agents are editing strategy/{autopilot,strategist,executor,tiers,gonogo,markets}.py, flight_sw/, harness/. You may create spacerace/strategy/flightrules.py and spacerace/tests/test_flightrules.py. You may also add ONE small delimited hook where tiers.py (or run_forever, if tiers.py isn't on main yet) evaluates rules each tick. Read the code first; if tiers.py isn't on origin/main, leave a clearly named function `evaluate_rules(conn, state) -> list[proposal]` and report that the hook is pending. Stage by explicit path. Push: commit, then `git pull --rebase --autostash origin main && git push origin HEAD:main`. No network calls.

Goal: NASA-style flight rules. Fable (Tier 3) writes rules AHEAD of time into the policy store, and the live loop executes them in milliseconds, so the LLM is never in the live loop.
- Storage: policy key "flight_rules": a list of up to 20 rules. Use strategy.policy (see 43a2e2f): get(conn) and update(...) with its sanity bounds. If policy.update rejects unknown keys, extend its validation minimally to accept flight_rules, validated by flightrules.validate.
- Rule format (NO eval, NO code): {"id": str, "when": [{"field": <whitelisted numeric field>, "op": one of < <= > >= ==, "value": finite number}, ... (all must hold)], "then": {"kind": <proposal kind>, "params": {...}}, "expires_tick": int, "max_fires": int, "reason": str}.
- Whitelisted fields come from the gathered state: tick, cash, credit_debt, nev, station count / revenue per tick, kits_in_flight, weather_ok (0/1), compute price_now / q_world if present. Resolve each with an explicit getter table. An unknown field => the rule is rejected at validate time.
- evaluate_rules: returns proposals for rules whose conditions hold, haven't expired and are under max_fires. Fire counts persist in the store. Each proposal is tagged tier "rule:<id>" and goes through the normal executor (with its caps, go/no-go and kill switch). Never execute directly.
- Fable prompt support: add a short text constant FLIGHT_RULES_GUIDE (format + fields) that tiers.py can append to Fable's prompt. Report its name.
Smoke tests: a valid rule fires once and respects max_fires/expiry; unknown field/op rejected; non-finite value rejected; a rule proposal still goes through the executor's checks (mock it).
Your FINAL message MUST be plain text: pushed SHA, function names, and whether the hook is wired or pending. Stop after that.

### Assistant · 2026-12-12T17:05:07.869Z

Pushed d4cd5f7 (on top of 4b0b228) to origin/main.

Functions:
- flightrules.evaluate_rules(conn, state, market=None) -> list[dict]
- flightrules.validate(rules) -> str | None
- flightrules.ensure_schema(conn)
- flightrules.fire_count(conn, rule_id)
- flightrules.FLIGHT_RULES_GUIDE (text constant for Fable's prompt)

Hook: WIRED. tiers.run_tiers now calls evaluate_rules each tick before the model tiers and passes proposals through tiers.act / the executor as tier "rule" (model "flightrules"). tiers.py landed on origin/main during the task, so the hook was added and pushed.

Policy: "flight_rules" is now a DEFAULTS key, validated minimally by policy.validate via flightrules.validate.

Smoke tests: tests/test_flightrules.py covers firing once, max_fires persistence, expiry, all-conditions, unknown field/op, non-finite values, policy rejection, the executor path (mocked _autonomous_block), and the tiers hook. Targeted runs: test_flightrules + test_tiers 59 passed; test_policy + test_executor 85 passed.
