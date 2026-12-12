# SubQ review: compute station T11

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0d277282-79a3-406a-9cb9-6ec6d75683c7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:33:23.538Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:33:23.539Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t11rr origin/main`; remove at the end. Read-only review (you may write throwaway tests).

Adversarial review of the compute station: spacerace/harness/COMPUTE.md, spacerace/harness/blueprints/compute_v1.json, spacerace/flight_sw/site_compute.py, spacerace/harness/compute_sim.py (commits fbfac30, 09cf176, 286fa10). Claims: register_blueprint body with frame_orbital + compute_cluster + solar_array (335 kW) + battery_bank (300 kWh) + radiator (250 kW), packed 11.35 t; site program entry step_site keeps junction 218-335 K and battery safe; sim (400 km LEO, beta 0, pass duty 0.10): eclipse 0.39, duty 1.0, 450 PFLOP-ticks / 1,000 ticks, $270k at Q_world 4.5.
Check against spacerace/docs_snapshot/ (quote file:line): (1) every blueprint field/module id and the modules element schema exactly as documented (frame names, module ids, counts/sizes fields); anything invented? (2) site-autonomy VM contract: the entry point name, inputs/telemetry keys and documented return/command keys for site autonomy (flight-vm.txt); does step_site match? lint_vm + vm_budget; (3) the revenue model: is PFLOP-ticks per tick = 4.5 x thermal factor x min(1, pass cap) x pass duty correct per physics.txt:197,202,211,214? Is "pass duty 0.10" documented or assumed? What determines downlink pass duty (ground dishes, relays, with_ground_dish on build_earth_pad)? (4) power/thermal sizing sanity: 180 kWe continuous with 39% eclipse needs ~295 kW array + battery 180 kW x eclipse duration; radiator vs heat load; (5) 11.35 t packed mass basis ([CATALOG]?).

IMPORTANT: FINAL message MUST be plain text even if out of time: `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line + fix, and the single biggest revenue uncertainty with what to check at 10:30. Under 300 words. Hard stop 35 minutes. No network.

### Assistant · 2026-12-12T13:40:16.222Z

VERDICT DEFECTS

Clean: blueprint name/frame/modules (actions.txt:126) and all five ids (actions.txt:45-49) are documented, no invented fields. step_site matches flight-vm.txt:20; telem keys are in :70-71, return keys in :74; lint OK; vm_budget 161/2400 ops, 329/16,384 B mem, 3,679/24,576 B source. Sizing arithmetic checks (295 kW array, 108 kWh/eclipse, 188 kW radiator at 330 K/265 K); 11.35 t is [CATALOG]-labeled.

Defects:
1. COMPUTE.md:72-75 - revenue omits the 10% pass duty behind $270k: 4.5 PFLOPs x 1000 ticks = 4500 PFLOP-ticks ($2.7M) per physics.txt:197. Fix: state pass duty 0.1 and its dish/relay dependency.
2. site_compute.py:97-99 - smoothing follows the safety cutoffs: with mem duty 1.0 and battery 10% it returns duty_cycle 0.6 while enabled=False. Fix: return 0 when disabling.
3. site_compute.py:66-73 - 72-84 kW heater at a 218-222 K cold start runs a full 8.64 h tick; compute_sim shows battery 0% and 2 power-limited ticks. Below 218 K it returns heater 150 with enabled=False (gating undocumented). Fix: cap heater by battery/solar.
4. compute_v1.json:3-8 - bare module strings encode no 335 kW/300 kWh/250 kW. Fix: check catalog ratings, use {"kind":..., "count":...}.
5. compute_sim.py:43-47 - thermal mass 20,000 kJ/K, 250 K env, m_proxy 13 t are unlabeled inventions (m_proxy should be 11.35). Fix: label and justify.

Biggest revenue uncertainty: pass duty/downlink. At 10:30 check whether an Earth pad has with_ground_dish (actions.txt:143, default false) or a relay, the real 400 km LEO pass schedule, and whether output buffers between passes or only counts during high_gain_pass.
