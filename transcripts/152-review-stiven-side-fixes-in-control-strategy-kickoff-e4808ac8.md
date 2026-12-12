# Review Stiven-side fixes in control/strategy/kickoff

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3Ae4808ac8-cdc7-4415-955b-959aedd3b5fc`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:14:30.001Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:14:30.002Z

Act as the review sub-agent for this task.

Read-only code review. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, branch main. Run `git pull --ff-only origin main` first. Make NO edits, commits or pushes, and NO real network or API calls.

Review these commits, which landed from another team member in areas we own: 11ae984, 77dae2f, 04ab6f8, 0c394f5, 8b8eae0, 174e5f3, 24f35a5, 192c228 (and anything newer on main touching spacerace/control, spacerace/strategy, scripts/kickoff.sh, spacerace/harness/vm_budget*). Use `git show <sha>`.

The invariants these must not break:
- Money safety. Every paid POST uses a fixed idempotency key and is write-ahead. An in_flight marker is set before each POST. A crash or unknown outcome becomes outcome_unknown and is never blindly retried. Only HTTP 400/404/422 count as not charged.
- At most one unresolved batch. Fail closed on unknown or odd data (NaN, inf, negatives, wrong types).
- Kit mass preflight is <= 13.5 t, and unknown mass refuses.
- A kickoff re-run must never re-spend: no second qualify, register, build or launch.
- vm_budget must count real opcodes on Python 3.12 and 3.14 so the 4,000 ops/step limit is enforced. Check that it doesn't undercount (e.g., missed events or nested calls).

Look for correctness bugs only. Run the tests if a Python with pytest is available (try `uv run pytest -q`).

Your FINAL message MUST be plain text: findings ranked HIGH/MED/LOW, each with file:line, a concrete failure scenario and a suggested fix; or the single word CLEAN. Stop after that message.

### Assistant · 2026-12-12T16:14:30.982Z

I'll start by pulling the branch and getting oriented in the repo.

### Assistant · 2026-12-12T16:44:40.510Z

Reviewed the requested commits (11ae984, 77dae2f, 04ab6f8, 0c394f5, 8b8eae0, 174e5f3, 24f35a5, 192c228) plus everything newer touching spacerace/control, spacerace/strategy, scripts/kickoff.sh and harness/vm_budget. Note: origin advanced during the review (the checkout was pulled to 16a14c4); line numbers below are as of 16a14c4.

MED
1. spacerace/strategy/autopilot.py:455 (wiring: :494; weather: :396-406)
   Failure scenario: launch_pad reads pad records from _company(state).get("spaceports"), but the gathered state (supervisor.status.snapshot) has no "spaceports" key - company carries only tick, cash, credit_debt, nev, rank, home_spaceport_id, weather, assemblies - and evaluate() never passes `ports`. Target-port weather is equally absent (only home's clearance is known). So in the live loop the relocation rule can never fire: home pad scrubbed while another Earth port is clear silently costs the hold. Unit tests only pass `ports` explicitly, so they don't catch it.
   Fix: source ports (and per-port weather) from the market/catalog view that is already gathered (executor._known_earth_spaceports does exactly this), pass them into launch_pad from evaluate(), and add a test built from a real snapshot-shaped state.

LOW
2. spacerace/strategy/autopilot.py:496
   Failure scenario: build_next_kit is given node_id=pad["node_id"], where pad is an approval-only proposal. If the relocation is declined but the kit build is auto-approved, the kit is built at a port the launch pad never moved to (first orbit still launches from home). Latent today only because finding 1 makes pad always None.
   Fix: use the pad node only when the relocation is not approval-only, or drop the coupling.

3. spacerace/harness/vm_budget.py:146
   Failure scenario: when sys.monitoring exists but every tool id (PROFILER_ID, 3, 4, 2, 1, 0) is taken by another tool, the counter falls back to settrace. On 3.13+ settrace misses opcode events for newly traced frames (documented at :118-121), so the 4,000 ops/step and 12M ops/flight checks fail open: an over-budget flight program passes. On 3.12 the two counters agree, and on 3.11 settrace is the only option, so only 3.13+ is affected.
   Fix: fail closed (raise VmBudgetError) when monitoring is available but no tool id is free, instead of falling back to a counter known to undercount.

4. spacerace/scripts/kickoff.sh:110
   Failure scenario: wait_mission's terminating case lists `needs_ack`, but that is a status flag, not a mission state - the stored state is `outcome_unknown` (supervisor/status.py:247). A build/register mission that went outcome_unknown therefore keeps waiting two full MISSION_WAIT_S rounds, then offers to fall back and fly a plain first orbit while a send may already have executed.
   Fix: match `outcome_unknown` in the case arm and tell the operator to check `control status` and ack before continuing.

Tests: at 16a14c4 the full suite gave 1046 passed, 2 failed. test_policy::test_tier_usd_budget_ceiling_comes_from_env is from an uncommitted in-progress file (policy.py/tiers.py) in this shared checkout; test_handover::test_seed_db_backup_name... passes in isolation, so it is order-dependent. The focused suites for the reviewed area (test_autopilot, test_autopilot_e2e, test_kickoff, test_vm_budget, test_control) pass on both the default interpreter and 3.12.
