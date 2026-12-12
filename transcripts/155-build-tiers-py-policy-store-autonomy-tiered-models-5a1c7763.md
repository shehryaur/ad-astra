# Build tiers.py: policy store, autonomy, tiered models

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A5a1c7763-aba6-40e4-a1bd-4f98556b5aaa`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:24:46.308Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 14

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:24:46.309Z

Act as the implementation sub-agent for this task.

Implement an autonomous tiered decision stack. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, python package in spacerace/ (tests: `cd spacerace && uv run pytest -q`).

SHARED CHECKOUT WARNING: another delegate is working in this same checkout right now, fixing strategist.py DECISION_SCHEMA (params become optional instead of nullable) plus executor.py readers. Rules for you:
(a) Never `git add -A` or `git add .`, and never `git stash`, `git reset` or `git checkout --` on files you didn't write. Stage only your own files, by explicit path.
(b) Start with your NEW files (strategy/policy.py, strategy/tiers.py, new tests).
(c) Before editing executor.py or strategist.py, wait until `git log origin/main` shows the schema fix commit (message mentions schema/union/optional), and the working tree has no uncommitted changes in those files. Check every few minutes while you work on new files.
Main moves fast: `git pull --rebase origin main` before each push, and push with `git push origin HEAD:main`.
Other owners:
- brave-clownfish edits control/loop.py, supervisor/, and run_forever's executor pickup. Keep your run_forever edit to a small, clearly delimited hook.
- geometric-bream owns strategy/autopilot.py (landed in 003f668).
Resolve conflicts keeping their code. NO real network/API calls: mock all HTTP and SDK clients in tests.
HARD DEADLINE: everything pushed to origin main by 10:05 PT, in two green pushes, A then B.

Read first: spacerace/strategy/{strategist.py, executor.py, autopilot.py, credit.py, __main__.py}, the supervisor /status proposals feed, STRATEGY.md, and RUNBOOK.md "Economy autopilot".

The team decision is that the system runs autonomously, with NO human approvals. Fable sets the risk limits at runtime.

PUSH A: policy store + autonomy + kill switch (strategy/policy.py, executor changes).
- Policy store: a SQLite table in the existing store (versioned rows: version, ts, author tier, json, rationale, old->new diff). It holds per-kind money caps (build_assembly, launch, draw_credit, repay_credit, relocate, requalify, buy order, sell order, rfp bid, service_listing, pad_tariff), cash_reserve, max_debt, credit_bridge_repay_ticks (default 500), max_kits_in_flight (default 1), sell_floor_ratio (0.9), sell_max_tonnes (100), auto_actions_per_hour (today's 2), and per-tier budgets (calls/h and $/h for tier1/tier2/tier3; tier3 calls/h default 40).
- Defaults equal today's values/behaviour.
- policy.get() reads live on every decision.
- policy.update(new, author, rationale) validates against FIXED code sanity bounds: finite, non-negative, reserve >= 0, each money cap <= current cash + credit headroom, sell_floor_ratio in [0.5, 1.5], bridge ticks in [1, 2000], max kits in [0, 4], each tier $/h <= env STRATEGY_MAX_USD_PER_HOUR (default 100). On rejection keep the previous policy and log the rejection.
- Executor: when env STRATEGY_AUTONOMOUS=1, spend kinds execute WITHOUT human approval if within the live policy caps, the reserve and the credit rules. Over a limit: refuse and log (don't queue for a human). When unset, behaviour must be exactly today's approval-only behaviour (test this). Unchanged either way: per-resource locks, idempotency keys, receipt floor, write-ahead, outcome_unknown handling, untrusted-data validation.
- Kill switch: env STRATEGY_HALT=1 OR a store flag set by `python -m strategy halt` / `python -m strategy resume`. It is checked immediately before every autonomous POST and takes effect without restart.
- /status and the proposals view show, per decision: tier, kind, params, executed/refused + reason, policy version. Policy changes show who, when, old->new and why.

PUSH B: strategy/tiers.py behind STRATEGY_TIERS=1 (off by default).
- Tier 0: autopilot's rule functions. If there's no no-match/low-confidence signal, wrap it in tiers.py; don't rewrite autopilot.py.
- Tier 1 (each tick, only when Tier 0 has no rule): the SubQ Snap HTTP client. POST {SUBQ_BASE_URL default https://api.subq.ai}/v1/systemone, header "Authorization: Bearer <env SUBQ_API_KEY>", JSON body {"model": env SUBQ_SNAP_MODEL default "subq-snap-1.3", "state": compact numeric state text, "questions": {name: {"type": "noul" (yes/no -> P(yes)) or a choice type, "instructions": "..."}}}. The response format is UNVERIFIED, so parse defensively. Act only if p >= env SUBQ_THRESHOLD (default 0.8), else escalate to Tier 2 or hold. Any error/timeout (default 2 s) escalates or holds and never acts. Cache by state hash. Respect the tier budget.
- Tier 2 (every env STRATEGY_TIER2_INTERVAL_S, default 15): short-term plan; it may tune policy only inside Tier 3's bounds. Configurable: STRATEGY_TIER2_PROVIDER (anthropic|openai_compat), STRATEGY_TIER2_MODEL (default claude-sonnet-5-5), STRATEGY_TIER2_BASE_URL, STRATEGY_TIER2_API_KEY_ENV (name of the env var holding the key). Use the official anthropic SDK for anthropic, and plain HTTP POST /chat/completions for openai_compat.
- Tier 3 (every env STRATEGY_TIER3_INTERVAL_S, default 60): Fable (claude-fable-5-2) via the existing Strategist machinery. It writes the policy each cycle with a rationale, plus proposed missions as today.
- Any Claude structured-output schema: the WHOLE schema must have <= 16 union-typed (anyOf/oneOf/type-list) params and <= 24 optional params. Prefer optional plain-typed fields over nullable. Add a test counting them for each schema you add (the API returns 400 otherwise; we hit this live).
- Untrusted game data stays wrapped in <untrusted_game_data>. All tiers only produce proposals through the same executor. Persist per-tier call/$ accounting in the store.

Tests: policy bounds/rejection/live reload; kill switch blocks the next POST mid-run; autonomy unset = unchanged; a fake-server e2e where mocked Tier 0/1/3 drive a build+launch with no human approve and the kill switch stops the next spend; Tier 1 timeout escalates and never acts; schema-limit counts. Append a short "Autonomous mode" section to RUNBOOK.md (env vars, kill switch).

Your FINAL message MUST be plain text: SHA for push A, SHA for push B, test count, env vars added, and anything unfinished. Stop after that.

### Assistant · 2026-12-12T16:24:46.932Z

I'll start by reading the key files to understand the codebase.

### Assistant · 2026-12-12T16:30:15.350Z

Now I'll write the new policy module (PUSH A's core), starting with new files as instructed.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:31:40.132Z

Interface contract agreed with geometric-bream (who owns autopilot.py). Please match it exactly:
1. strategy/policy.py exposes get(conn) -> dict. It never raises, and returns defaults when the store is empty or the table is missing. Flat keys: cash_reserve, max_debt, credit_bridge_repay_ticks, max_kits_in_flight, sell_floor_ratio, sell_max_tonnes, auto_actions_per_hour, caps: {kind: usd} with kinds build_assembly, launch, draw_credit, repay_credit, relocate, requalify, buy_order, sell_order, rfp_bid, service_listing, pad_tariff. The per-tier budgets can live under a "tiers" key. Table: strategy_policy (versioned rows: version, ts, author, json, rationale). Only policy.py writes it.
2. geometric-bream adds autopilot.tier0_decision(state, market, pending) -> {status: "decided"|"no_rule"|"low_confidence", confidence: float, proposals: list, state: numeric summary}. In tiers.py, call it if present (getattr); otherwise fall back to your own wrapper. Escalate to Tier 1 on no_rule / low_confidence.
3. The autopilot never reads autonomy or the kill switch; only the executor decides execution.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:33:21.156Z

FYI: zippy-ostrich already pushed a RUNBOOK "Autonomous mode" section (under "Economy autopilot") and a CHECKLIST block (a77235c and neighbours). Don't add a second section. After rebasing, edit that existing section minimally so its env var names and kill-switch command match what you actually implemented. Deploy forwards STRATEGY_*, SUBQ_*, TIER*, TRUSTEDROUTER_* env vars, with ANTHROPIC_API_KEY / SUBQ_API_KEY / TRUSTEDROUTER_API_KEY as secrets, so prefix any new env var accordingly.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:34:47.044Z

Model lineup decided after a benchmark. Update the defaults (all still env-overridable):
- Tier 1: SubQ Snap model "subq-snap-1.3". It is confirmed working (HTTP 200, ~1.1 s). A "noul" question returned a probability (e.g. 0.117 for "build kit now?"). Keep the defensive parsing, and accept the probability either as a bare number or under common keys (probability/p/yes/value).
- Tier 2 default: claude-haiku-5-5 (STRATEGY_TIER2_MODEL default), provider anthropic. TrustedRouter via openai_compat stays possible through env.
- High-stakes escalation: when a Tier 2 proposal's spend >= policy key "high_stakes_usd" (default 250000), re-ask claude-sonnet-5-5 (env STRATEGY_TIER2_HIGH_STAKES_MODEL) and use its answer instead.
- Tier 3: Fable claude-fable-5-2, default interval 90 s (STRATEGY_TIER3_INTERVAL_S=90).
- Never use subq-savant or deepseek at runtime.
Tier 2 output must still pass the executor's validation. A cheap model can propose nonsense (e.g. a launch with no kit, or unneeded credit), so the executor's guards are the backstop. Add one test where Tier 2 proposes a launch with no kit and it's refused.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:35:09.273Z

Two final inputs; fold them in.

1. REAL Snap response shape (pin it in a test). Request: POST https://api.subq.ai/v1/systemone {"model":"subq-snap-1.3","state":"<prose>","questions":{"build_now":{"type":"noul","instructions":"Should ...?"}}}
Response: {"model":"subq-snap-1.3","answers":{"build_now":{"type":"noul","noul":0.11694268882274628}},"usage":{"input_tokens":239,"output_tokens":0}}
So p = answers[name]["noul"] = P(yes). Rules:
- p >= SUBQ_YES_THRESHOLD (0.8) => confident YES.
- p <= SUBQ_NO_THRESHOLD (0.2) => confident NO (hold, don't escalate).
- In between => escalate.
- Missing, non-finite or out-of-[0,1] => error => escalate/hold, never act.
There are no rate-limit headers; keep the state-hash cache and the tier budget.

2. Safety requirements (each needs a small test):
- The executor's checks + the kill switch, immediately before each POST, are the ONLY spend path for every tier.
- Every decision carries the state version/tick it was computed from. The executor rejects it if the state is older than STRATEGY_MAX_STATE_AGE_TICKS (default 5) at execution time.
- Precedence: slower tiers (2/3) may change policy/plan only and never cancel or override an in-flight fast-tier action. Log the disagreements.
- Escalation-storm guard: at most 1 concurrent call per tier 2/3, a bounded queue (drop oldest), and on timeout fall back to the Tier 0 result or a no-op. Never accept a low-confidence answer.
- LLM outputs are validated mechanically (schema + policy bounds) before acting, and Fable's policy writes go through the same sanity bounds.
- Log per decision: tier, p, latency_ms, outcome, model. Expose these on /status.
Keep the 10:05 PT deadline. If time is short, land push A + the Tier 1/0 path first, and say clearly what's left.

### Assistant · 2026-12-12T16:36:55.650Z

Now the tiers module (PUSH B). Writing it in chunks.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:42:59.830Z

URGENT, top priority, include in push A (you already own strategist.py/executor.py now; the schema delegate finished at 16a14c4).
A LIVE API test of 16a14c4 still fails: "400 Schema is too complex". 24 optional params is at the limit, and the API rejects it. I verified live that this works: make proposed_missions[].params a single STRING field
  "params": {"type": "string", "description": "JSON object with only the params this kind needs, e.g. {\"amount\": 500000}."}
Fable returned valid output with it.
Do:
1. DECISION_SCHEMA: params -> string as above. The schema then has 0 union and 0 optional params.
2. Executor (and the approve path / autopilot interop): accept params as either a JSON string (parse it) or a dict (internal callers like autopilot/tiers). Strict validation after parsing: it must be an object, <= 2 KB, keys only from the per-kind allowed set (the same 24 names as now; unknown key => refuse), types checked, finite/non-negative numbers. Parse failure => refuse and log, never execute.
3. The schema-limit test must assert union params <= 16 AND optional params <= 12 (well below 24, since the API's complexity limit is stricter than the count), for DECISION_SCHEMA and every schema in tiers.py. Use the same string-params pattern for Tier 2/3 schemas.
4. Tests: string params parse+execute; malformed JSON refused; unknown key refused; dict params still work.
Tell me the SHA as soon as this part is pushed; I'll re-verify live.

### Assistant · 2026-12-12T16:44:29.200Z

Now the executor's strict parsing:

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:44:31.888Z

Extra asks, in priority order. Do them only after the params-string fix and push A core. Keep each small; no over-engineering.
P1. CLI to steer the live system without restart: `python -m strategy policy show`, `python -m strategy policy set key=value [...] --reason "..."` (author "operator"; goes through the same sanity bounds), plus `halt` / `resume`.
P2. Spend brake: track autonomous spend vs the policy budget per hour (policy keys spend_budget_usd_per_hour, spend_budget_usd_match).
- At 50% and 80%: ask Tier 1 Snap "is this spend pace justified given state?". Confident yes => log a warning on /status. No/unsure/error => escalate to Tier 2/3.
- At 100%: auto-halt (same flag as `halt`) until the policy budget is raised.
P3. 429 handling: on 429 from any tier provider, fall back immediately to the next tier down (or the Tier 0 rule / no-op) with no backoff wait. Per-provider in-flight cap of 1. Show 429 counts per provider on /status.
P4. Code-owned "known facts" block appended to the Tier 2/3 system prompts (static text, so it caches):
- 1 tick = 1 real second;
- max Q 54 kPa;
- kit mass <= 13.5 t;
- a compute station earns $0 until autonomy is bound and policy is enabled;
- qualification is keyed on program hash + phase + port (+ booster), so an edit or port move means requalifying ($2,000 flight / $750 autonomy);
- credit costs 2% + 0.00015/tick; bridge only;
- fuel is about $196k per launch;
- a launch consumes its assembly;
- max 4 launch_transit per tick.
P5. Per-call hard deadline: Tier 3 = env STRATEGY_TIER3_DEADLINE_S (default 60), Tier 2 = 8 s. Put the deadline and seconds remaining in the user message. On timeout, cut off and fall back. (We can't inject messages into a running generation, so skip mid-stream reminders.)
If time runs out, land what's done and list the rest.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:48:49.901Z

Refinement to P5 (deadlines), same low priority:
- Single-shot calls (Tier 2, and Tier 3 as long as it has no tool loop): time = tokens. Set max_tokens from the deadline and the model's measured speed (env STRATEGY_TIER2_TOKENS_PER_S, default 80; Tier 3 default 40) and say it in the prompt: "answer in <= N tokens". Use effort "low" for Tier 2.
- Every tier's user message starts with a clock line: "[clock] tick T (1 tick = 1 s); ticks until: next downlink pass, weather change, earliest RFP close, the in-flight mission's next step" (whatever's available from state; omit unknowns), plus "state age: K ticks".
- If you add any multi-turn/tool loop: stamp every tool result with "[clock] elapsed Xs of Ys, Zs left", and at >= 90% inject "wrap up now: give your final decision".
- The hard timeout + Tier-0 fallback stays as the backstop.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:57:14.476Z

New approved item for tiers.py, higher priority than P2-P5: route by REVERSIBILITY x $, not $ alone.
- Two-way doors (sell orders within the floor, small RFP bids, service_listing, pad_tariff, cancel orders, wait/hold): Tier 0 rules / Tier 1 Snap only, and act at p >= 0.7 (env SUBQ_YES_THRESHOLD_REVERSIBLE).
- One-way doors (build_assembly, launch, draw_credit, relocate, requalify, big buys): always escalate to Tier 2. Sonnet when >= high_stakes_usd, and Fable's latest plan must not contradict it.
Make it a small table in tiers.py. Also note that two parallel delegates are adding: strategy/gonogo.py (a go/no-go poll called from executor.py just before one-way spends) and strategy/markets.py (+ a small "markets" block in strategist.gather()). Don't edit those; rebase over them. Speed over polish: targeted tests only, push what works by 10:05 and list the rest.

### Assistant · 2026-12-12T17:03:14.324Z

PUSH A: 43a2e2f
PUSH B: fdf9ef8
Docs (RUNBOOK/CHECKLIST correction): d758cb8

Tests: 1163 passed (full suite, `cd spacerace && uv run pytest -q`).

What landed
- A: `strategy/policy.py` (versioned policy store with author/rationale/diff, bounds, rejection log, kill switch, autonomy switch), executor autonomy (caps, reserve, debt limit, kits, per-hour count, stale-decision gate, kill-switch re-read just before each ledger write), `params` as one JSON string in `DECISION_SCHEMA` with strict parse/validation in the executor, CLI `policy show|set`, `halt`, `resume`, and a `policy` block in `/status`.
- B: `strategy/tiers.py` behind `STRATEGY_TIERS=1` (Tier 0 rules -> Tier 1 SubQ Snap -> Tier 2 Haiku/Sonnet -> Tier 3 Fable), reversibility x dollars routing (two-way doors act at p >= 0.7, one-way doors always escalate to Tier 2, Fable's `do_not` list blocks contradicting proposals), escalation-storm guards, budgets, state-hash cache, and tests.

Env vars added/used: `STRATEGY_AUTONOMOUS`, `STRATEGY_HALT`, `STRATEGY_MAX_USD_PER_HOUR`, `STRATEGY_TIERS`, `SUBQ_BASE_URL`, `SUBQ_API_KEY`, `SUBQ_SNAP_MODEL`, `SUBQ_THRESHOLD`, `SUBQ_YES_THRESHOLD_REVERSIBLE`, `SUBQ_TIMEOUT_S`, `STRATEGY_TIER2_INTERVAL_S`, `STRATEGY_TIER2_PROVIDER`, `STRATEGY_TIER2_MODEL`, `STRATEGY_TIER2_HIGH_STAKES_MODEL`, `STRATEGY_TIER2_BASE_URL`, `STRATEGY_TIER2_API_KEY_ENV`, `STRATEGY_TIER3_INTERVAL_S`, `STRATEGY_MAX_STATE_AGE_TICKS`.

Unfinished: P2 spend brake (50/80/100% escalation and auto-halt), P3 429 fallback/in-flight cap/status count, P4 known-facts prompt block, P5 per-call deadlines with clock lines and deadline-derived max_tokens.
