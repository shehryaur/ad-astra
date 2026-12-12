# Station survival: why health decays + program v4

- Thread id: `thread:delegated-task:command%3Amcp%3A6d2e86ed-cf06-4696-9e2b-d6b72f6458af%3Adelegate-task%3Ac3754856-3309-40d2-ade6-68bd31a42d57`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:35:46.735Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:35:46.736Z

Act as the research sub-agent for this task.

First read ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace/runs/swarm/BRIEF.md in full and obey its rules. You are the SURVIVAL analyst in a swarm.

Your question: why does our compute station lose health, and what exact step_site program keeps a station alive and earning at full duty?

Do:
1. Read docs_snapshot/flight-vm.txt and docs_snapshot/physics.txt (thermal, bus limits, hazards, debris/Kessler, faults, repair) plus the live docs (/docs/physics, /docs/flight-vm, /v1/schema) for anything the snapshot lacks about: health decay sources, auto_repair/repair_kw mechanics (does it need structural_parts? repair_parts_needed_t?), orbital_debris_t / collision_risk_pct effects, evade_conjunction cost, what 'unautonomous/unpowered' means, duty_cycle > 1.0 effects, how health and duty scale compute revenue.
2. Mine spacerace.db (read-only) for station-v2-1 (asm-37139) and the dead stations: telemetry_pulse health/battery/bus_temp over time, every event and anomaly, and correlate health drops with events, battery=0 ticks, program rebinds (ticks 579, 665, 686, 706, 766, 846).
3. You MAY spend up to $2,250 total on site-autonomy test-stand runs ($750 each; scenarios kessler_debris, orbital_conjunction, high_heat) to see the full step_site telemetry and validate a program. Use `uv run -q python -m control qualify --help` first; never auto-retry a stand request. Log each run and its cost in your report.
4. Write an improved program to flight_sw/site_compute_v4.py (new file; do not touch v3). It must pass `uv run -q python tools/lint_vm.py` rules for step_site (Python subset: no try/lambda/class, `== None` not `is`). Do NOT bind it to any assembly.

Report file: runs/swarm/survival.md. Must answer: (a) the cause(s) of the health decay with evidence, (b) whether the current station asm-37139 can be saved or should be run to death, and how to squeeze it, (c) which orbit nodes are debris-free/safer for a new station, (d) the v4 program and what the stand showed.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:41:45.162Z

Orchestrator update (keep working on your task): (1) station asm-37139 became a wreck at tick ~936 and was shattered at tick 970 — we now have zero assets, so drop the 'save the current station' part and focus on the decay cause and the v4 program for a NEW station. (2) COST ALERT: something charges us $240–315 every few ticks; it matches excess pulls of GET /v1/company/telemetry or /v1/company/state (or hosted-MCP tools returning company state). Do not call those. If you have called them, stop and say so in your report. See the new section at the end of runs/swarm/BRIEF.md.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:44:02.188Z

Orchestrator: cash-leak cause found. Every GET /v1/catalog bills ~$266 (DSN downlink fee). STOP fetching /v1/catalog and kill any polling loop you started; use runs/swarm/cache/catalog.json (tick 1022). See 'COST ALERT 2' at the end of runs/swarm/BRIEF.md. Continue your task.

### Assistant · 2026-12-12T19:44:41.028Z

The report is in `runs/swarm/survival.md` and the new program is `flight_sw/site_compute_v4.py` (lint OK for `step_site`, not bound). One part of the question is only partly answered: the slow health erosion of a running station is not reproduced on the stand, so its cause is an inference.

**Spend and calls**
- Three autonomy-stand runs at $750 each, $2,250 total, no retries.
- I fetched `GET /v1/catalog` once at tick ~1040, before COST ALERT 2, so about $266 of the DSN fee is mine. No polling loop was started and nothing of mine is running.
- I never called `/v1/company/telemetry`, `/v1/company/state` or any state-returning MCP tool.

**(a) Why stations lost health**
1. **Debris strikes (−14% each) only hit a station that returns `enabled: False`.** The v2 program read `battery_pct` (a 0..1 fraction) as a percentage and disabled itself every tick. That cost asm-37139 three strikes at ticks 629, 648 and 654. After v3 (always enabled) was bound at 665 there were no strikes in 300 ticks.
2. **`in_conjunction` cannot be relied on as a warning.** On the `kessler_debris` stand, sending `evade_conjunction: True` every tick dodged 10 of 10 conjunctions at no battery cost. Gating it on `in_conjunction` took 5 of 5 strikes.
3. **Thermal runaway followed Loop-A coolant leaks.** Stations 2–4 and the launchers died this way; the old programs never changed `coolant_loop`. On the stand the leak stopped once the program isolated onto Loop B.
4. **The slow erosion of asm-37139 (0.58 → 0.05 over ticks 665–936) is not from strikes, faults, duty level, evasion or temperature.** The best fit is about 2–3e-4 × node debris tonnage per tick: the rate fell as our debris decayed, then tripled at tick ~883, and the catalog shows leo_freeflyer debris up from 3.8 t (tick 877) to 11 t (tick 944). The stand shows zero erosion, so this is correlation only.
5. **`auto_repair` consumes co-located `structural_parts`.** On the stand it healed +0.14 to +0.22 per tick with parts in inventory; we had none in orbit, which is why it never helped live.
6. **Power starvation was a symptom of low health.** Supply is roughly 210 kW × health for three arrays against a 188.5 kW draw, and revenue is 4.5 × duty × health × price. A healthy compute_v2 has only about 20 kW of margin at full duty.

**(b) asm-37139** is gone (wreck at 936, shattered at 970), so there is nothing to save or squeeze. It was earning about $80/tick at health 0.2.

**(c) Orbit choice** (catalog at tick 1040, debris tonnes / collision risk %):

| Node | Debris (t) | Risk (%) | Verdict |
|---|---|---|---|
| eml4_shipyard | 0.14 | 0.1 | safest |
| eml2_halo | 0.28 | 0.3 | safe |
| lunar_gateway | 1.07 | 1.1 | safe |
| meo_ring | 1.63 | 2.8 | recommended if reachable |
| geo_ring | 5.23 | 8.3 | acceptable |
| leo_return | 0.60 | 16.8 | usable; was 23 t at tick 877 and clearing fast |
| leo_freeflyer | 12.7 | 42.8 | avoid (our own wreck) |
| leo_equatorial | 19.6 | 62.4 | avoid |
| sso_polar | 115.5 | 100 | avoid |

Use four solar arrays in LEO; three are enough at MEO or GEO. Ship 1–2 t of `structural_parts` to the station's node so `auto_repair` has stock (assumes live reads node inventory like the stand). Never leave our own launcher at the station's node.

**(d) What v4 does**
- Always `enabled: True` with a duty floor of 0.05.
- Evades every tick when `in_conjunction` is set or node `collision_risk_pct` is 5 or more.
- Sets duty from the measured battery delta each tick, holding the bank near 60%, instead of v3's full-then-empty cycling.
- Trims duty above 326 K and heats below 240 K.
- Runs dual coolant loops while both are at least 225 kPa, otherwise isolates onto the healthier loop.
- Requests `auto_repair` only when `structural_parts` are present.
- Handles SEL and SEU with power-cycle and scrub.

**What the stand showed**

| Run | Scenario | Program | Result |
|---|---|---|---|
| 1 | kessler_debris | `runs/swarm/v4_experiment.py` | survived at health 0.44; found the `in_conjunction` and repair behaviour |
| 2 | kessler_debris | `runs/swarm/v4_experiment2.py` | survived at health 1.0; always-evade dodged everything |
| 3 | high_heat | `flight_sw/site_compute_v4.py` as it was at run time | survived 72 ticks at health 1.0, max bus 357.7 K (v2 died at tick 12) |

**Limits of the validation**
- I edited the header comment of v4 after run 3 (code unchanged), so its hash may no longer match the qualification record; binding may need `--unqualified` or a requalify.
- The always-evade rule was only exercised in the phased variant (run 2), not in the shipped file.
- The duty governor never had to throttle on the stand; it is checked only against a simple local battery model.
- `orbital_conjunction` and `cme_storm` were not run.

**Next steps for you**
1. Bind v4 on the deploy tick of the new station: `uv run -q python -m control site-autonomy --program flight_sw/site_compute_v4.py --assembly <asm> --mission-id v4-<label>`.
2. Watch health for the first 30 ticks. If it erodes faster than about 0.0005/tick at a node with under 2 t of debris, the debris explanation is wrong; test coolant-loop and policy variants one at a time.
3. Never set `enabled: False` on an orbital asset from any program or policy.
