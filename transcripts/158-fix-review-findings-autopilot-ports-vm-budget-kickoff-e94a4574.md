# Fix review findings: autopilot ports, vm_budget, kickoff

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3Ae94a4574-3658-4627-9d18-ba2d1e205661`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:45:08.625Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:45:08.626Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/ (tests: `cd spacerace && uv run pytest -q`). SHARED CHECKOUT: other delegates are editing spacerace/strategy/{strategist,executor,policy,tiers}.py, flight_sw/, harness/compute_sim.py, harness/sweep*, SOAK.md, RUNBOOK.md. You may ONLY edit: spacerace/strategy/autopilot.py, spacerace/harness/vm_budget.py, scripts/kickoff.sh (or spacerace/scripts/kickoff.sh, wherever it lives), spacerace/tests/test_handover.py, and the tests for these files. Stage by explicit path only; never `git add -A`, stash, reset or checkout others' files. Push: `git pull --rebase origin main && git push origin HEAD:main`. Deadline 10:05 PT. No network/API calls.

Fix these review findings (line numbers as of 16a14c4):
1. MED strategy/autopilot.py:455 (wiring :494, weather :396-406): launch_pad reads company["spaceports"], but the live gathered state (supervisor.status.snapshot) has no such key, and evaluate() never passes ports. So the relocation rule can never fire live. Fix: source ports and per-port weather from the gathered market/catalog view (see executor._known_earth_spaceports), pass them from evaluate() into launch_pad, and add a test built from a REAL snapshot-shaped state (use supervisor.status.snapshot against a fake-populated store if practical). If per-port weather genuinely isn't available, make the rule explicitly return None with a logged reason, and test that.
2. LOW autopilot.py:496: build_next_kit uses pad["node_id"] from an approval-only relocation proposal, so the kit could be built at a port we never moved to. Fix: build at the CURRENT home port unless the relocation has actually completed (home_spaceport_id changed). Drop the coupling.
3. LOW harness/vm_budget.py:146: when sys.monitoring exists but no tool id is free, it falls back to settrace, which undercounts on 3.13+ (fail-open). Fix: on 3.12+ with sys.monitoring present but no free id, raise VmBudgetError (fail closed). Test it by occupying all tool ids.
4. LOW kickoff.sh:110: wait_mission's terminal case matches `needs_ack`, but the stored state is `outcome_unknown`. So an outcome_unknown build/register waits two rounds, then offers a plain-orbit fallback while a send may have executed. Fix: match outcome_unknown, stop, and print: check `control status`, then `control ack <id> --executed|--not-executed` before continuing. Never offer the fallback in that case. Add or extend the kickoff test.
5. Flaky: test_handover::test_seed_db_backup_name... fails only in the full suite (order-dependent). Find the shared state (env var, cwd, tmp path, module global) and isolate it.

Your FINAL message MUST be plain text: pushed SHA(s), what changed per item, full-suite result (note any failures in files owned by others separately). Stop after that.
