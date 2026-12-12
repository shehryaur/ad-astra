# SubQ: heatshield/has_chutes in control blueprints

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A7798665c-b74b-4f72-a128-b1cf840bd262`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:48:50.126Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:48:50.127Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-chutes origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ + tests (and spacerace/fakeserver/ only if needed to model the field; avoid otherwise). Do NOT edit RUNBOOK.md/CHECKLIST.md or flight_sw/ (put proposals in your final message).

Problem (potential mission loss): the public ICDs define HeatshieldSpec { "diameter_m": f64 (0.0 = unshielded), "ablator_mass_t": f64, "lift_to_drag": f64 (0.0..=0.65), "has_chutes": bool } and physics limits "touchdown v_surface_ms <= 8.0 m/s (parachutes alone land <= 14.0 t on Earth...)". No flight-software chute command is documented. Our twin (sim/reentry.py:90) defaults has_chutes False; flight_sw/reentry.py emits {"chute_deploy": True} (undocumented, may be a no-op). control/missions.py never mentions heatshield/has_chutes/ablator.

Step 1 INVESTIGATE (read spacerace/docs_snapshot/ thoroughly + control/ + fakeserver/ + catalog cache/tests fixtures): Where is HeatshieldSpec supplied on the real server: blueprint/assembly design request, catalog starter assembly (asm_starter_lifter_1), a component purchase, or flight upload? What is the default if omitted? Which of our missions return to Earth (first-orbit --dest leo_return? export_sale? others) and what vehicle/heatshield do they use? Is chute deployment automatic given has_chutes, or does the VM output need a documented key? Quote doc lines with file:line.
Step 2 FIX: wherever our control plane creates/uploads a design or flight that reenters Earth, ensure a HeatshieldSpec with has_chutes=true, a nonzero diameter and ablator consistent with the catalog/twin (4.8 m, 0.6 t, L/D 0.45 unless docs/catalog say otherwise) is set; if the starter assembly already includes it per catalog, add a preflight check that refuses a return mission when the assembly's heatshield is missing/has_chutes false/diameter 0, with a clear message. Tests for both. If no code change is warranted (docs show it's server-provided), add the preflight check anyway and explain.
No real network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

FINAL message MUST be plain text: doc findings with quotes, commit SHA, test count, what changed, and any flight_sw/doc proposals. Under 350 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:48:50.695Z

I'll start by setting up the worktree and investigating the docs.

### Assistant · 2026-12-12T11:59:09.301Z

INVESTIGATE

HeatshieldSpec is a design-time field only, not an assembly or flight-upload field. actions.txt:80: "HeatshieldSpec: {"diameter_m": f64 (0.0 = unshielded), "ablator_mass_t": f64, "lift_to_drag": f64 (0.0..=0.65), "has_chutes": bool}". actions.txt:127 lists it only under design_parametric_vehicle: "... fairing?, heatshield?, modules? ...". The starter assembly is server-provided: quickstart.txt:115 "a dry Starter Lifter Mk-I (asm_starter_lifter_1)"; quickstart.txt:125 "Blueprint bp_starter_lifter_mk1 (13.5 t LEO class) with dry tanks and an empty VM." No heatshield appears in the starter table or tests/fixtures/catalog_docs.json. The default when omitted is not documented anywhere in docs_snapshot.

No control mission returns to Earth. leo_return is a 400 km Earth shell (physics.txt:53 "leo_return4006,77851.64yes"). Return is the launch_transit "Land Anywhere" form (actions.txt:165: "supply target_body, target_lat_deg, target_lon_deg", optional "entry_fpa_deg?"), which control did not use. export_sale is an Earth spot_trade (actions.txt:177); zero-g goods need a return (physics.txt:199).

Chutes: physics.txt:158 "touchdown v_surface_ms <= 8.0 m/s (parachutes alone land <= 14.0 t on Earth/Venus ...)". The atmospheric_reentry command dictionary (flight-vm.txt:63) is only aoa_cmd_deg, bank_deg, optional throttle/active_engines, while telemetry exposes chutes_deployed (flight-vm.txt:56). So deployment is either automatic from has_chutes or undocumented; the VM cannot command it.

FIX

Commit 005c9dc (origin/main). Full suite after rebase: 673 passed. Added require_return_heatshield (refuses missing spec, has_chutes false, diameter 0, no ablator, L/D outside 0..0.65), a return_transit mission that binds atmospheric_reentry then launch_transit to Earth with entry_fpa_deg, and `control return`, which reads the spec from telemetry or the cached catalog blueprint and refuses before queueing.

Proposals

flight_sw/reentry.py emits "chute_deploy", which is not in the public command dictionary; drop or gate it once the server behavior is known.

Docs: state the default HeatshieldSpec for the starter assembly and whether has_chutes auto-sequences chutes; add that to RUNBOOK/CHECKLIST return checks.
