# Control sign-off re-review 4573209

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aafd1a9f7-2aad-4c02-b1f2-2b3ea838f4e6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:19:45.499Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:19:45.500Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/). Do NOT modify this checkout. Make your own clean worktree: `git -C ~/Desktop/anthropic-hack/systems-of-intelligence fetch -q && git -C ~/Desktop/anthropic-hack/systems-of-intelligence worktree add --detach /private/tmp/rr-control-4573209 origin/main` and work there; remove it at the end (`git worktree remove --force`).

Goal: final sign-off review of spacerace/control/ after commit 4573209 "fix(control): fuel load within documented tanks; export_sale and relocate missions". Read `git show 4573209` plus control/missions.py, __main__.py, economy.py, loop.py, ledger.py.

Check:
1. Fuel loads never exceed documented tanks: S1 319.8 t lox + 90.2 t lch4, S2 94.27 t lox + 15.73 t lh2. Units consistent (t vs kg).
2. export_sale and relocate missions: correct request shapes; per-resource mission guard (data['resource']/assembly); spending keys never rotate; fail closed on timeout/epoch change/overlapping gap; queued receipts not final; at most one unresolved batch company-wide.
3. CLI relocate: explicit confirmation for paid actions; never prints the token.
4. Run `cd spacerace && uv run pytest -q` and the VM linter (spacerace/tools/lint_vm.py) if applicable. Report counts.
No real network, Anthropic or Azure calls. Do not push. Throwaway tests in your worktree are fine.

FINAL message must be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, then each defect as file:line, severity (important/nit), concrete failure scenario, suggested fix. Under 400 words. Finish within 25 minutes.

### Assistant · 2026-12-12T11:19:46.459Z

I'll start by creating a clean worktree and inspecting the commit.

### Assistant · 2026-12-12T11:20:34.785Z

Now let me run the test suite and the VM linter.

### Assistant · 2026-12-12T11:37:08.248Z

VERDICT DEFECTS

control/__main__.py:63 (with control/missions.py:127-128) -- important
After an assembly relocation, first-orbit still plans and waits on the company's home spaceport. cmd_first_orbit always calls plan_earth_launch(catalog, who["home_spaceport_id"], ...), and step_first_orbit's weather gate reads WorldView.clearance, which is the home port's weather (worldview.py:36). Nothing reads the relocated assembly's node_id, although relocate_data's docstring (economy.py:184) promises "a later first-orbit may launch from the new spaceport".
Failure: `control relocate --from earth_cape_canaveral --to earth_kourou --assembly asm_starter_lifter_1`, wait for the transfer, then `control first-orbit --dest leo_return`. The azimuth is computed for Cape's corridor (44.96 deg with the docs catalog), not Kourou's, and the server validates the corridor of the pad the rocket actually launches from, so the launch is rejected after the loop has bought and loaded ~520 t of propellant. Conversely, if home is scrub but Kourou is clear, the mission holds for 600 ticks and fails on the wrong port's weather.
Fix: resolve the launch port from the assembly's node_id (view.assembly(STARTER_ASSEMBLY)["node_id"], falling back to home_spaceport_id), use it for plan_earth_launch, carry it in the mission data, and check that port's clearance (store per-port weather or read the assembly/spaceport record) in the weather/launch steps.

control/__main__.py:139 -- nit
cmd_relocate enqueues a paid transfer ($0.08/t-km; tens of thousands of dollars for a 520 t rocket over a few hundred km) with no confirmation, while qualify requires --yes for a $2,000 run.
Failure: a swapped --from/--to or a wrong --assembly typo enqueues a costly transfer that the loop then executes unattended.
Fix: require --yes (like qualify) or echo the endpoints, assembly and estimated fee before inserting.

Tests: `cd spacerace && uv run pytest -q` -> 495 passed in ~51 s. `tools/lint_vm.py` on flight_sw/ascent.py and flight_sw/booster_landing.py (step) -> OK, exit 0. The fuel-load fix itself checks out: 414.0/90.2/15.7 t fit the documented 414.07/90.2/15.73 t tanks, and the new mission plumbing (shapes, per-resource guard, fixed idempotency keys, fail-closed status, queued-receipt filtering, one unresolved batch) is correct.
