# Tiers P2-P4: spend brake, 429 fallback, known facts

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A15102eca-d22f-45e2-be1a-af9b06492945`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T17:04:07.927Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T17:04:07.927Z

Act as the implementation sub-agent for this task.

SPEED task, push by 10:05 PT: targeted tests per item, one full-suite run at the end only if time allows. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/ (`cd spacerace && uv run pytest -q <files>`). SHARED CHECKOUT: other delegates are editing flight_sw/, harness/, strategy/autopilot.py, strategy/gonogo.py, strategy/flightrules.py, and a tiny hook in executor.py. You own strategy/tiers.py and strategy/policy.py and their tests. Stage by explicit path. Push each item as soon as it's green: commit, then `git pull --rebase --autostash origin main && git push origin HEAD:main`. No real network calls.

Context: tiers.py (fdf9ef8) and policy.py (43a2e2f) are on main. Read them first. Implement, in priority order:
P2. Spend brake. Track autonomous spend (executed spends from the decision log) vs new policy keys spend_budget_usd_per_hour (default 2,000,000) and spend_budget_usd_match (default 12,000,000), both bounded by sanity checks.
- At 50% and 80% of either budget (once per threshold per hour window): ask Tier 1 Snap "Is this spend pace justified given the state?". Confident yes => warn on /status. No/unsure/error => escalate to Tier 2/3 at the next cycle.
- At 100%: set the same halt flag as `python -m strategy halt`, with reason "spend brake", until the policy budget is raised (a raise clears a brake-set halt, but never an operator halt).
P3. 429/overload handling in tiers. A 429 or 529 from any provider (anthropic SDK RateLimitError/APIStatusError status 429/529, or an HTTP 429 from SubQ/openai_compat) => immediately fall back to the next tier down (Tier 3->2->0 rule/no-op, Tier 2->0, Tier 1->hold), with no backoff wait. Per-provider in-flight cap of 1. Record counts per provider and show them on /status (the tier block).
P4. A code-owned KNOWN_FACTS text constant appended to the Tier 2 and Tier 3 system prompts:
- 1 tick = 1 real second; match 10,080 ticks;
- Starter Lifter max Q 54 kPa;
- kit mass <= 13.5 t; compute_v1 kit 11.35 t;
- a compute station earns $0 until autonomy is bound and policy is enabled; ~$1.8k/tick per station before crowding; the price falls as P = P_base/(1+0.65*Q_world/Q_cap);
- qualification is keyed on program hash + phase + port (+ booster); an edit or port move means requalifying ($2,000 flight / $750 autonomy stand);
- credit: 2% origination + 0.00015/tick; use only as a bridge repaid within 500 ticks;
- fuel ~$196k per launch; a launch consumes its assembly; max 4 launch_transit per company per tick;
- a booster recovered back at the launch site gives -62% on Stage 1's build cost;
- NEV = cash + escrow + 1.10x active off-Earth infrastructure + fleets - debt.
P5 (only if time): the Tier 2 max_tokens is derived from the deadline (8 s x env STRATEGY_TIER2_TOKENS_PER_S default 80, floor 400), and each tier message starts with a "[clock] tick T; state age K ticks" line.

Your FINAL message MUST be plain text, even if incomplete: SHA per item, or what's missing. Stop after that.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T17:05:21.718Z

Add one item right after P2 (before P3): let Fable write flight rules. strategy/flightrules.py landed in d4cd5f7 and is evaluated each tick in run_tiers, but Fable cannot set them. TIER3_SCHEMA's policy_changes only carries numeric {field, value} pairs, and FLIGHT_RULES_GUIDE isn't in the prompt.
Do:
(a) Add an optional-free STRING field "flight_rules_json" to TIER3_SCHEMA, required, "" meaning no change. Keep the whole schema at <= 16 union and <= 12 optional params, like the other schemas.
(b) Append flightrules.FLIGHT_RULES_GUIDE to the Tier 3 system prompt, and tell Fable to write rules ahead of time for the next ~10-20 minutes.
(c) On a non-empty string: json.loads it, validate it with flightrules.validate, and write it with policy.update(author "tier3", rationale) so it goes through the same sanity bounds. On parse or validation failure, keep the old rules and log the rejection.
Targeted test: valid rules are stored and fire; malformed rules are rejected and the old ones kept. Tier 2 must NOT write flight_rules.
