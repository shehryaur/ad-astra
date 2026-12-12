# SubQ fix: launch from relocated port + relocate --yes

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0b1e58f7-210e-40cb-87bf-55936ce5c648`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:37:31.077Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:37:31.077Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-relport origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ (+ tests, + RUNBOOK/CHECKLIST lines that show `control relocate` usage if any).

Fix review findings:
1. IMPORTANT control/__main__.py ~63 with control/missions.py ~127-128 and worldview.py ~36: after `control relocate` moves the starter assembly (asm_starter_lifter_1) to another spaceport, `control first-orbit` still plans with who["home_spaceport_id"] (azimuth for the wrong corridor) and the weather gate reads the HOME port's clearance. Server validates the corridor of the pad the rocket is actually on, so the launch is rejected after ~520 t of propellant is bought/loaded. Fix: resolve the launch port from the assembly's current node_id (view.assembly(...)["node_id"]), falling back to home_spaceport_id only if unknown; refuse to plan if the assembly is in transit; use that port for plan_earth_launch and store it in mission data; weather/clearance checks must use that port (extend worldview to keep per-port weather from stream packets, or read the spaceport record; fail closed with a clear wait reason if that port's weather is unknown). Also the propellant purchase/load must happen at that port. Tests: relocated-to-Kourou plans Kourou's azimuth and waits on Kourou weather; home scrub + Kourou clear launches; in-transit refuses.
2. nit control/__main__.py ~139: cmd_relocate enqueues a paid transfer ($0.08/t-km) unattended. Require --yes (like qualify); without it print from/to, assembly, mass and estimated fee (distance from catalog if available) and exit nonzero. Test both paths.
No real network/Anthropic/Azure. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, one line per item. Under 200 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:44:52.977Z

130dbc5

604 tests passed (full suite after rebase).

- Launch-port resolution: `first-orbit` now uses the assembly's current `node_id` (home only when unknown) and refuses to plan while it is in transit.
- Weather: `WorldView` keeps per-port weather from stream packets; clearance checks use the launch port and fail closed with an explicit wait reason when that port's weather is unknown.
- Propellant: purchase uses the launch port, and the port is stored in mission data.
- Relocate: without `--yes` it prints from/to, assembly, mass, distance and estimated fee and exits 2; `--yes` enqueues as before.
- Tests cover relocated-to-Kourou azimuth and weather, home-scrub/Kourou-clear launch, unknown weather, in-transit refusal, per-port reader parsing, and both relocate paths.
