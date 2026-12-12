# SubQ continue: compute station control actions

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aafffb5a9-6206-4132-bc00-ff56b8b510ee`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:24:11.813Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:24:11.814Z

Act as the implementation sub-agent for this task.

Continue unfinished work. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit the main checkout. A previous agent left UNCOMMITTED partial work in worktree /private/tmp/wt-compute-ctl (detached at 3b72bd4; modified control/__main__.py, economy.py, missions.py; new control/compute.py). Work there: `git -C /private/tmp/wt-compute-ctl diff` + read compute.py first; COMMIT working pieces as soon as each passes its tests (small commits), then `git pull --rebase origin main` (main now also has harness/blueprints/compute_v1.json + flight_sw/site_compute.py from fbfac30/09cf176; a parallel delegate is editing control/loop.py, ledger.py, missions.py for an in-flight marker; keep both on conflict), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, then `git -C ~/Desktop/anthropic-hack/systems-of-intelligence worktree remove --force /private/tmp/wt-compute-ctl`.

Task (follow existing mission/ledger patterns exactly: fixed idempotency keys, write-ahead, receipt floor, fail closed, outcome_unknown + ack, per-resource guards, preview + --yes for spending). Docs in spacerace/docs_snapshot/ (cite file:line in comments): register_blueprint (actions.txt:126; modules :45-49), build_assembly packed:true -> PayloadKit (label = kit_id) (:151), launch_transit kits:[...] (:165-168), deploy_kit {kit_id; label?} (:152), upload_site_autonomy/bind_site_autonomy (:136-137; flight-vm.txt:20), set_policy {assembly_id, duty_cycle?, recipe?, enabled?} (:172; flight-vm.txt:74).
CLI: (1) `control blueprint register --file <json>` (use spacerace/harness/blueprints/compute_v1.json in tests); (2) `control build ... --packed` -> kit_id; (3) `control first-orbit ... --kit <kit_id>` (repeatable; preflight mass vs 13.5 t LEO class, refuse if over); (4) `control deploy-kit --kit <id> [--label L]`; (5) `control site-autonomy --file spacerace/flight_sw/site_compute.py --assembly <id>` (lint first; hash-pinned; gate on documented HITL autonomy qualification if docs require it, idempotent per hash); (6) `control policy --assembly <id> [--duty-cycle F] [--recipe R] [--enabled true|false]`. Fakeserver minimal support + an e2e test (register -> packed build -> first-orbit with kit -> deploy -> site-autonomy -> policy). If time is short, prioritise 1, 2, 3, 4 and push those; report the rest as not done.
Commit messages end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: your FINAL message MUST be plain text (not a tool call), even if out of time: commit SHA(s), test count, which of 1-6 work e2e, proposed doc text (<= 8 lines). Under 250 words. Hard stop 60 minutes.

### Assistant · 2026-12-12T13:33:12.974Z

Done. Worktree `/private/tmp/wt-compute-ctl` removed after pushing.

Commits (rebased onto origin/main, pushed as `231eae1`):
- `e0e1673` feat(control): compute-station missions (blueprint, kit, policy, site autonomy)
- `f84d9ac` test(fakeserver): compute-station actions, packed kits and autonomy stand
- `231eae1` feat(control): compute CLI commands and end-to-end compute station test

Tests: full suite `892 passed` (114.8s). All six deliverables work end to end in `test_compute_station_end_to_end`: (1) `blueprint register --file`, (2) `build --packed` → kit_id, (3) `first-orbit --kit` with 13.5 t LEO preflight, (4) `deploy-kit`, (5) `site-autonomy --file --assembly` with lint, hash-pinned HITL gate and per-hash idempotency, (6) `policy --assembly --duty-cycle --enabled`.

Proposed doc text:
```
Compute stations
- `control blueprint register --file harness/blueprints/compute_v1.json` registers a modular blueprint (bp-*).
- `control build --blueprint bp-... --node <port> --packed` builds a kit; `--label` names it.
- `control first-orbit --kit <kit-id|label> [--kit ...]` carries kits and refuses a proven load over the Starter's 13.5 t LEO class.
- `control deploy-kit --kit <id> --label <name>` turns a kit at a node into an assembly.
- `control qualify --phase site_autonomy --program flight_sw/site_compute.py --assembly asm-... --yes` pays the $750 stand.
- `control site-autonomy --file <script> --assembly asm-...` uploads and binds a step_site program; linted, hash-pinned, idempotent per hash.
- `control policy --assembly asm-... [--duty-cycle 0.5] [--enabled true]` sets station policy.
```
