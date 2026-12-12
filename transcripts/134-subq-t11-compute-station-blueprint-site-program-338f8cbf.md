# SubQ T11: compute station blueprint + site program

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A338f8cbf-17b5-4109-b163-109d2a9cd3dd`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:09:57.255Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:09:57.257Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t11 origin/main`; commit in small steps; at the end `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/harness/blueprints/, spacerace/harness/ (new compute sim module), spacerace/flight_sw/site_compute.py (new), tests. Do NOT edit control/, supervisor/, strategy/, ingestor/, fakeserver/ or existing flight_sw programs.

Goal: a compute station we can launch as a packed kit and operate for revenue. Docs (spacerace/docs_snapshot/, quote file:line for every value; mark match-day catalog values [CATALOG]): orbital_compute pays $620/PFLOP-tick base, P=P_base/(1+0.65 Q_world/90) (physics.txt:211,214); compute_cluster = 4.5 PFLOPs nominal at 180 kWe continuous, thermal junction factor 1.0 at 218-335 K, linear derate to 385 K, 0 outside; downlink cap min(raw PFLOPs, pass_bandwidth_kbps/1200), LEO pass bandwidth clamp 500,000 kbps (physics.txt:197,202); radiators reject heat via T^4 (physics.txt:187,190; bus nominal 238-345 K, runaway > 395 K); register_blueprint {name, frame, modules} (actions.txt:126), module catalog actions.txt:45-49; site autonomy needed off-Earth (flight-vm.txt:20), upload_site_autonomy/bind_site_autonomy (actions.txt:136-137), set_policy {assembly_id, duty_cycle?, recipe?, enabled?} (actions.txt:172; flight-vm.txt:74); 13.5 t LEO class (quickstart.txt:157).
Deliver:
(a) spacerace/harness/blueprints/compute_v1.json: exact register_blueprint body (only documented fields/module ids) with compute_cluster + solar_array + battery_bank + radiator sized for 180 kWe continuous incl. eclipse at 400 km LEO and the 218-335 K window; packed mass/volume within 13.5 t; document sizing math and [CATALOG] unknowns in a short spacerace/harness/COMPUTE.md.
(b) spacerace/flight_sw/site_compute.py: the site-autonomy VM program per flight-vm.txt (find its phase name, inputs/telemetry keys and documented return/command keys; quote them) that keeps the cluster in its thermal window and the battery above a safe floor by modulating duty_cycle/enabled; must pass tools/lint_vm.py, harness vm_budget, and a return-key contract test (documented keys and ranges only, like tests/test_return_keys.py).
(c) spacerace/harness/compute_sim.py: a simple power/thermal/orbit sim over 1,000 ticks (eclipse fraction for 400 km LEO, pass duty, junction temp) driving site_compute.py, reporting duty fraction, PFLOP-ticks, revenue at Q_world 4.5 and 49.5; tests.
No network. Commit messages end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA(s), test count, blueprint summary (modules, mass), program phase name, sim numbers, list of [CATALOG] unknowns. Under 300 words. Hard stop 60 minutes.

### Assistant · 2026-12-12T13:22:25.600Z

Commits pushed to origin/main:
- fbfac30 compute_v1 blueprint and sizing notes
- 09cf176 site autonomy program
- 286fa10 compute sim and site VM budget

Tests: 859 passed (full suite, after final rebase).

Blueprint: compute_v1, frame_orbital, modules compute_cluster + solar_array + battery_bank + radiator. Packed mass 11.35 t (within the 13.5 t LEO class). 335 kW array, 300 kWh battery, 250 kW radiator.

Program entry point: step_site (edge site autonomy; no FlightPhase applies).

Sim over 1,000 ticks (400 km LEO, beta 0, pass duty 0.10):
- eclipse fraction 0.390
- duty fraction 1.000
- PFLOP-ticks 450.1
- revenue at Q_world 4.5: $270,302
- revenue at Q_world 49.5: $205,589
- bus temperature min 300.0 K, max 318.2 K
- battery minimum 57.2%
- power-limited ticks 0

[CATALOG] unknowns: module dry masses and power/heat specs; the element schema of the modules list; packed volume; station housekeeping draw; ground-station pass duty; solar/radiator/battery performance per module.
