# SubQ merge t6-10t + T6 doc fixes

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A67744fb3-99b4-4803-ad5a-5362a2701596`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:41:55.394Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:41:55.395Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t610 origin/main`; remove at the end.

1) Merge origin/t6-10t (4dfd79a, gleeful-spruce): adds harness/blueprints/return_v1_10t.json (same vehicle as return_v1, cargo_capacity_t 10.0) as the default flown first; return_v1 (14 t) kept as "after HITL stand confirms". Check `git diff origin/main...origin/t6-10t --stat`: harness/, tests/, docs only; else report and do not merge. `git merge --no-ff origin/t6-10t`, resolve conservatively against ee9ab3d (t6-return already on main).
2) Apply review findings in spacerace/harness/TEMPLATES.md (+ tests if needed): (a) make sure TEMPLATES.md and tests/test_return_blueprint.py treat the 10 t variant as default (8 t bus + 2 t useful return) and the 14 t variant explicitly as "not flown until a HITL stand run confirms heavier capsules"; (b) at TEMPLATES.md ~247 note that 14 t exceeds the starter stack's documented 13.5 t LEO class (quickstart.txt:157) and state the return vehicle's own LEO capacity from the twin; (c) cost table ~226-232: mention physics.txt:33 propellant_cost_mult (prices are multiplied at match time) and that the $4,500 landing fee may not apply to an ASDS (drone ship) landing (check docs and state which).
Full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once). Push only if green. Commit messages end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: merged SHA, test count, doc lines changed. Under 100 words. Hard stop 25 minutes. No network.

### Assistant · 2026-12-12T12:47:26.647Z

Merge commit e42b8fa (pushed tip e526645 to origin/t6-10t). Full suite: 811 passed. Docs: spacerace/harness/TEMPLATES.md +27/-7 (10 t default, 14 t not flown, 13.5 t class/23 t twin note, propellant_cost_mult and ASDS pad-fee caveat); tests +6/-4. Worktree removed.
