# Compute cost-down: more output per station, less upkeep

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A0891541a-e2b8-4759-8723-91c08fe9e569`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:05:11.735Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:05:11.737Z

Act as the research sub-agent for this task.

You are a research child in a swarm playing "Space Race" (live business sim; score = company net value at match end, tick 10,080; now tick ~2,900). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read runs/swarm/BRIEF.md for rules/background (its 'where we stand' is stale), then runs/swarm/survival.md, design.md, solar_rockets.md, diversify_other.md. Do not start sub-agents. STRICT: no game actions, no spending, no test stands, and nothing that touches our live stations or the background processes here (the user has forbidden experiments on earning stations). Do NOT call GET /v1/catalog (~$266; use runs/swarm/cache/catalog.json) or /v1/company/state. Free reads allowed sparingly: /v1/market/macro, /v1/schema, /SKILL.md, /v1/leaderboard (URL+token in ../.env; never print the token). Read-only: spacerace.db (sqlite3 -readonly; stream_packets has every telemetry_pulse, event, action_receipt), runs/hitl_*.json (stand runs with full traces), flight_sw/site_compute_v4.py (the program bound to every station as 'site_compute_v4b'), tools/*.py. Edit nothing except your report.

Situation: we hold 10 compute stations at leo_freeflyer (8 x compute_v3b = frame_orbital + 1 compute_cluster + 4 solar_array + 2 radiator, 10.8 t, $178k; 1 with an extra fabricator; 1 'dense' = 2 clusters + 4 radiators + 2 solar, 13.5 t, $237k, importing power from the others — stations at a node share power, VERIFIED live). Income ~$8.5k/tick. The compute price is collapsing: $363 (t2329) -> $257 (t2687) -> $192 (t2872) as world supply went 108 -> 345 PFLOP; price = 620/(1+0.65*Q/Q_cap), Q_cap ~100. Rocket: lifter_x2, $170k + ~$115k fuel, 23.6 t to leo_freeflyer, scrapped on arrival (+12.8 t structural_parts, +19 t metals). Stations erode from debris and are held at 88-100% health by repair_assembly, which consumes structural_parts at the node (~100 t in stock; the leo_freeflyer orderbook also offers parts at $3,990-4,200/t and metals at $1,850-1,900/t).

Goal from the user: stay the lowest-cost compute producer so that when the price dies we still earn at least what we earn now. Find every lever that raises PFLOP-ticks per dollar or cuts upkeep, quantify it, and rank them. At minimum:
1. duty_cycle above 1.0: set_policy and step_site allow duty_cycle up to 1.5. From docs (docs_snapshot/physics.txt, flight-vm.txt, actions.txt, live /v1/schema and /SKILL.md), our stand traces and our live history (any tick where a station ran above 1.0; the first v3 programs, policies in spacerace.db), determine exactly what duty > 1 does: output scaling (4.5 PFLOP x duty?), power draw, heat, fault_stress / anomaly rates, health wear, the downlink cap min(raw, pass_kbps/1200). If output scales, compute the power and radiator budget for our v3b and dense stations at 1.25 and 1.5 with pooled power, what extra solar/radiator would have to be flown (a 'solar tender' = frame_orbital + 8 solar_array, 9.8 t, ~$154k is one option), and the $/tick gained at prices $190, $150, $110. State what is VERIFIED vs ASSUMED, and design the safest possible confirmation that does NOT use an earning station (e.g. the $750 autonomy stand if it models duty; or a brand-new station deployed for the purpose) — just design it, do not run it.
2. Denser hardware: best blueprint per launch for PFLOP per dollar and per tonne under the 8-slot frame_orbital limit and the pooled-power rule; check frame_static (12 slots, 4 t, $18k) and frame_shipyard rules — can they be deployed at an orbital node (docs/SKILL.md wording)? Give the best 23.6 t launch manifest (kits + tender) and its $ per PFLOP including the flight, versus two v3b ($357k + $285k for 9 PFLOP).
3. Upkeep: measure from spacerace.db the real parts consumption per station-tick and per tonne over the last 400 ticks, how it depends on node debris, health band (we repair at <=0.88 back to ~1.0), and station mass; whether a different repair threshold, lighter stations, or buying parts/metals on the node orderbook (post_market_order buy) instead of flying them is cheaper per tonne delivered; and whether the fabricate_parts recipe on the two fabricator stations costs us compute output.
4. Revenue leaks: pass/link gaps (link_tier not high_gain_pass), thermal derate (bus > 335 K), health-scaled output (does revenue scale with health? then a higher repair threshold pays), any station earning visibly less than its peers.
5. Break-even: the compute price below which adding a station (best design) no longer pays back within the remaining ticks, and the price below which an existing station no longer covers its upkeep.
Report: runs/swarm/compute_costdown.md (under 150 lines): ranked table (lever, $ cost, $/tick gain at $190/$150/$110, VERIFIED/ASSUMED, risk to live income), then the top 3 actions with exact JSON and the check that must pass before each. Final message = short summary.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:08:24.157Z

Orchestrator: a lead to weigh (unverified, from a teammate's read of the leader's public status page): Banjo Aeronautics reportedly earns ~$19.5k/tick from 18 compute stations at a ~$178 price, i.e. ~6 PFLOP per station against our 4.5 per cluster. That fits either duty_cycle around 1.3-1.5 on single-cluster stations or a mix of one- and two-cluster stations. Use it as one more data point in your duty>1 and dense-design sections (it does not replace doc or data evidence).

### Assistant · 2026-12-12T21:25:27.167Z

Report is at `runs/swarm/compute_costdown.md` (149 lines). I took no game actions, spent nothing, and touched no station or background process. Server reads were free ones only: macro twice, schema, SKILL.md and leaderboard once each.

**Current state (t3271):** price $180, world supply 384 PFLOP, income $7.9k/tick. The fleet is 7 v3b + 2 fabricator stations + 1 dense, i.e. 11 clusters and 49.5 PFLOP nameplate (not 8 v3b as briefed).

**Ranked levers** ($/tick gross at $190 / $150 / $110):

| # | Lever | Cost | Gain | Status |
|---|---|---|---|---|
| 1 | Un-pin `asm-38504` | 0.33 t parts | +230 / +182 / +134 | leak verified, cause assumed |
| 2 | Repair at ≤ 0.97 instead of ≤ 0.88 | $0 | +423 / +334 / +245 | verified; no floor on small repairs assumed |
| 3 | Quad kit + 3-array tender flight (18 PFLOP, 22.85 t) | $729k | +3,369 / +2,660 / +1,950 | pool import verified to 235 kW only |
| 3b | Tri kit + 5-array tender (13.5 PFLOP, 23.0 t) | $703k | +2,527 / +1,995 / +1,463 | power-neutral fallback |
| — | Two v3b, for comparison | $642k | +1,684 / +1,330 / +975 | verified |
| 4 | Duty 1.25 on 7 v3b + dense | $750 stand | +1,895 / +1,496 / +1,097 | assumed entirely |
| 5 | Duty 1.5 + one 7-array tender | $264k | +3,790 / +2,993 / +2,195 | assumed entirely |

- **Active leak on `asm-38504`:** its bus has been pinned at 326.0 K for about 610 of the last 680 ticks, and is again now. Fleet revenue is short by 0.26–0.35 cluster whenever it is pinned: about $165k lost so far, $211/tick now. The likely cause is a 120 kW cryocooler command left set by the t2591 `load_probe`, which v4b never clears; that is not confirmed, because the station ran cool for 66 ticks after the t2934 repair.
- **Health:** revenue is exactly 4.5 × health × price per cluster (checked to 0.1 %), and the fleet averages 0.94. Parts used are linear in health restored, so repairing earlier costs nothing extra.
- **Duty above 1.0:** no doc says what it does, we have never run it, and no stand trace has it. A bound program overwrites `set_policy` every tick, so it would need a new program anyway.
- **The Banjo lead does not support overclocking.** Our intel log confirms their income (about 109 PFLOP), but their asset value works out to $39k per PFLOP, the same as a v3b at duty 1.0. Eighteen stations at our dense-kit price fits their assets to 0.2 %, which points to two-cluster frames.
- **Dense hardware:** a station's heat appears to follow the power it generates itself, not what it imports (inferred from the dense station sitting at 281.6 K regardless of health). So pool-fed frames can spend slots on clusters: the quad flight comes to $40.5k per PFLOP all-in against $71.3k for two v3b.
- **The tender as briefed would overheat:** frame + 8 arrays makes 35 kW of heat against 6 kW of rejection. Use 7 arrays + 1 radiator.
- **`frame_static` / `frame_shipyard`:** the docs neither allow nor forbid `frame_static` in orbit and it saves at most $16k per frame, so it is not worth a flight. `frame_shipyard` is blocked: it is vacuum-only and its clusters need inputs Earth does not sell.
- **Upkeep is now about 1 % of revenue:** 0.0073 t of parts per station-tick over the last 400 ticks, 0.0022 over the last 200. It follows node debris, not station mass. One breakup at our node costs about 90 t of parts, which is the whole stock, so buy nothing now. The fabricators cost no compute output.
- **Break-even:**
  - To hold $8.5k/tick we need 57 PFLOP at $150, 77 at $110 and 113 at $75; we deliver 46–49.
  - A quad flight pays back within the match above about $6 today, or $43 for a 1,000-tick payback.
  - An existing v3b covers its upkeep above $2 per PFLOP-tick, or $44 after a breakup with parts bought on the node book.

**Top 3 actions** (exact JSON and checks are in the report):
1. Send `repair_assembly` on `asm-38504` now, and raise `THRESH` in `tools/repair_watch.py` from 0.88 to 0.97. The durable fix for 38504 rebinds an earning station, so it needs the user's OK and a state pull showing `cryocooler_kw_cmd` = 120 first.
2. Run the $750 `kessler_debris` stand with the phased 1.0 / 1.25 / 1.5 program (it passes `lint_vm`), then test duty 1.25 live on the next new station only. No earning station gets duty above 1 until both pass.
3. Register `compute_quad_v1`, `compute_tri_v1` and the two tenders (free). Fly the quad pair only once the fleet's lowest health holds ≥ 0.95, pool surplus is ≥ 500 kW and 38504 is un-pinned; otherwise fly the tri pair.
