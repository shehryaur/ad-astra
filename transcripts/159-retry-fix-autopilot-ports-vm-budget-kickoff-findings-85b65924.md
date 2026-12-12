# Retry: fix autopilot ports, vm_budget, kickoff findings

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A85b65924-1f00-4522-93ba-8cbeb6dd5752`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:56:05.934Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:56:05.935Z

Act as the implementation sub-agent for this task.

Retry of a task whose previous run ended without a result or a push. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/ (tests: `cd spacerace && uv run pytest -q`). SHARED CHECKOUT: other delegates have uncommitted edits in flight_sw/, harness/compute_sim.py, strategy/strategist.py, strategy/tiers.py and their tests. Do not touch, stage, stash or reset those. You may ONLY edit spacerace/strategy/autopilot.py, spacerace/harness/vm_budget.py, the kickoff script (scripts/kickoff.sh, wherever it lives), spacerace/tests/test_handover.py, and tests for these files. Stage by explicit path. Push: `git pull --rebase origin main && git push origin HEAD:main` (if the rebase refuses due to others' unstaged changes, use `git stash push -- <only your files>`? No: instead commit yours first, then `git pull --rebase --autostash origin main`). Work in small commits and push each item as soon as it's green. No network/API calls.

Items (line numbers approximate; main is now 43a2e2f):
1. MED autopilot.py launch_pad: reads company["spaceports"], which the live snapshot state lacks, and evaluate() never passes ports, so relocation never fires live. Source ports and per-port weather from the gathered market/catalog view (see executor._known_earth_spaceports) and pass them from evaluate(). If per-port weather isn't available, return None with a logged reason. Test with a snapshot-shaped state.
2. LOW autopilot.py build_next_kit uses pad["node_id"] from an unexecuted relocation proposal. Build at the current home_spaceport_id unless the relocation has completed.
3. LOW harness/vm_budget.py: when sys.monitoring exists but no tool id is free, it falls back to settrace (undercounts on 3.13+). Raise VmBudgetError instead (fail closed). Test by occupying all tool ids.
4. LOW kickoff wait_mission matches `needs_ack`, but the state is `outcome_unknown`. Match outcome_unknown, stop, print: check `control status`, then `control ack <id> --executed|--not-executed`. Never offer the plain-orbit fallback then. Extend the kickoff test.
5. Order-dependent flake: test_handover::test_seed_db_backup_name* fails only in the full suite. Find the shared state and isolate it.

Your FINAL message MUST be plain text, even if incomplete: pushed SHA per item, or why not. Stop after that message.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T17:05:31.200Z

Coordination: three other agents are queued behind you to edit strategy/autopilot.py. Push your autopilot.py items (1 and 2) FIRST and as soon as possible, ahead of the other items. Right after the push lands on origin/main, run this from the repo:
  mur send good-skiff,emphatic-pika 'autopilot.py pushed <sha>'
(substituting the SHA). Then continue with items 3-5.
