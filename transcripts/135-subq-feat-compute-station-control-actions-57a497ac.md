# SubQ feat: compute station control actions

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A57a497ac-33bc-45e9-8587-46c5960bdfd6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:18:28.961Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:18:28.962Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-compute-ctl origin/main` (must include 05736f4, 3b72bd4); commit in small steps; at the end `git pull --rebase origin main` (a parallel delegate is adding spacerace/harness/blueprints/compute_v1.json + flight_sw/site_compute.py; do not create those files), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/, spacerace/fakeserver/ (minimal support; owner paused), tests. No docs (proposed doc text in final message).

Goal: control-plane support to get a compute station operating, following EXACTLY the existing mission/ledger patterns (fixed idempotency keys, write-ahead, one unresolved batch, receipt floor, fail closed, outcome_unknown + ack, per-resource guards, --yes for spending with a preview otherwise). Docs (spacerace/docs_snapshot/; quote file:line in code comments): register_blueprint {name, frame, modules} (actions.txt:126; modules actions.txt:45-49); build_assembly packed:true -> PayloadKit, label = kit_id (actions.txt:151); launch_transit with kits:[...] cargo (actions.txt:165-168); deploy_kit {kit_id; label?} (actions.txt:152); upload_site_autonomy {name, source} / bind_site_autonomy {assembly_id, program_id} (actions.txt:136-137; flight-vm.txt:20); set_policy {assembly_id, duty_cycle?, recipe?, enabled?} (actions.txt:172; flight-vm.txt:74).
Add CLI commands (each a mission with tests):
1. `control blueprint register --file <json>` (validate keys against the documented schema; store returned blueprint_id).
2. `control build ... --packed` (extend the existing build command; records kit_id/label).
3. `control first-orbit ... --kit <kit_id>` (repeatable): launch with kits as cargo; preflight mass check vs the vehicle's LEO class (13.5 t starter) using catalog/kit mass when known, refuse if over.
4. `control deploy-kit --kit <kit_id> [--label L]` (after arrival; records the deployed assembly_id).
5. `control site-autonomy --file <path.py> --assembly <id>`: upload (lint with tools/lint_vm.py first; refuse if lint fails) then bind; hash-pinned like flight_sw (refuse if the file changed since enqueue). Is HITL qualification needed for site autonomy ($750 autonomy stand, quickstart.txt:110)? If documented, gate it like qualify (idempotent per hash).
6. `control policy --assembly <id> [--duty-cycle F] [--recipe R] [--enabled true|false]`.
Fakeserver: support these minimally so an e2e test can: register blueprint -> build packed kit -> first-orbit with kit -> deploy kit in LEO -> upload+bind a trivial site program -> set_policy -> see orbital_compute_revenue_usd increase in whoami/state if the fake can model it simply (else assert the policy is stored).
Also add these kinds to strategy as APPROVAL kinds only if trivial; otherwise skip and say so.
No network. Commit messages end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA(s), test count, what works e2e, proposed doc text (<= 8 lines). Under 300 words. Hard stop 75 minutes.
