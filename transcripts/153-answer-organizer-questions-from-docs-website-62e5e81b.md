# Answer organizer questions from docs + website

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A62e5e81b-1476-4d64-b7c7-daf88ca89486`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:16:19.776Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:16:19.777Z

Act as the research sub-agent for this task.

Research task, read-only. Make NO repo edits and NO POSTs to any game API.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Local doc snapshot: spacerace/docs_snapshot/ (physics.txt, actions.txt, protocol.txt, flight-vm etc).

Also fetch the LIVE site with plain HTTP GETs, since it may be newer than our snapshot: https://mntnview-hack.durableintel.com/ , /docs, /docs/physics, /docs/actions, /docs/protocol, /docs/flight-vm, /docs/skill, /cookbooks (and any cookbook, FAQ or changelog pages linked from them). Also try unauthenticated GET /v1/catalog and /v1/leaderboard on that host if the docs name them. Diff the live docs against docs_snapshot and note any changes.

Answer each question with a direct quote and source (URL or file:line). Say "NOT DOCUMENTED" if absent; don't guess.
1. Match horizon: 10,080 ticks vs a ~4.5 h window. Does it restart, pause or run longer? What is the real-time tick rate?
2. Starter Lifter max Q: 52 kPa (FairingSpec default) or 54 kPa (quickstart)?
3. Starter fairing mass?
4. Credit interest rate and compounding (we assume 2% origination + 0.00015/tick)?
5. Starter HeatshieldSpec (any?), and do chutes auto-deploy on reentry when has_chutes?
6. On a real launch, does the server fly our bound booster_landing program for Stage 1 recovery, like the stand's booster_script?
7. Is a Land Anywhere return from LEO exempt from the explicit tof_hours that orbital transfers need?
8. Does an ASDS (drone ship, 20-680 km) booster landing produce a stored RecoveredBoosterCore usable for the -62% Stage-1 build discount (actions.txt:151)? After how many ticks, and at what cost?
Also list any other rule in the live docs that differs from the snapshot or looks relevant to money/NEV (compute pricing, DSN, credit, HITL costs).

Your FINAL message MUST be plain text: the 8 answers (quote + source each), then the diffs. Stop after that.

### Assistant · 2026-12-12T16:16:21.203Z

I'll start by reading the local snapshot and fetching the live docs in parallel.

### Assistant · 2026-12-12T16:23:31.494Z

1. Match horizon vs the ~4.5 h window

Real-time tick rate IS documented: "The match server moves forward one tick every second, or 8.64 simulated hours." and "Clock rate 1 tick per real second (8.64 simulated hours at 1.0x)" (https://mntnview-hack.durableintel.com/sim, "How a Match Runs"). The health example shows "tick_ms": 1000 (https://mntnview-hack.durableintel.com/docs, GET /v1/health), and physics says "Tick duration: sim_hours_per_tick = 8.64 h (0.36 simulated days, 31,104 s/tick)" (docs_snapshot/physics.txt:18).

So 10,080 ticks at 1 tick/s is ~2.8 real hours: "Standard match horizon: 10,080 ticks (~10.0 simulated years)." (docs_snapshot/physics.txt:19).

The 4.5 h figure is the BUILD window, not the match length: "You'll have four and a half hours to build before judges walk the floor at 3:00 PM" (https://mntnview-hack.durableintel.com/, Schedule; same in /resources "Suggested 4.5-hour team split").

Does it restart, pause or run longer? NOT DOCUMENTED. The docs only expose "default_match_ticks, tick_ms, paused flag" on /v1/health; no page states what happens at tick 10,080 or whether the match is paused/extended to cover the afternoon.

2. Starter Lifter max Q

Both numbers are real, they apply to different things. Starter Lifter: "max_q_pa = 54,000 Pa" (https://mntnview-hack.durableintel.com/quickstart, "Inspect Starter Lifter Mk-I stage breakdown and fairing limits"; also the quickstart prompt "(410t methalox S1 + 110t hydrolox S2, 54 kPa max Q)").
FairingSpec default: "FairingSpec: {"diameter_m": f64 (<= 9.5 on Earth), "length_m": f64, "mass_t"?: f64, "max_q_pa"?: f64 (default 52000.0)}" (docs_snapshot/actions.txt:79) and "RUD limits: Q > max_q_limit_pa (default 52,000 Pa; drops to 14,000 Pa if fairing jettisoned in atmosphere)" (docs_snapshot/physics.txt:147).
=> The Starter Lifter's fairing is 54 kPa; 52 kPa is only the schema default for a fairing you design yourself.

3. Starter fairing mass

NOT DOCUMENTED. The quickstart table only gives geometry: "4.8 m × 12.5 m fairing" (https://mntnview-hack.durableintel.com/quickstart). FairingSpec's "mass_t" is optional with no default value stated (docs_snapshot/actions.txt:79).

4. Credit interest and compounding

"draw_credit | amount | Draws working capital ($1.0M base ceiling, $2.5M post-orbit; 2% origination fee + 0.00015/tick interest; debt subtracted from NEV)." (docs_snapshot/actions.txt:180; same live at /docs/actions §4.6). The docs index restates it: "Draw Venture Credit ($1M base, $2.5M post-orbit; 2% origination + 0.015%/tick)." (https://mntnview-hack.durableintel.com/docs, draw_credit). Note 0.00015/tick = 0.015%/tick.
Compounding: NOT DOCUMENTED. No page says whether interest compounds on principal+accrued interest or is simple; only the rate and the origination fee are stated. Your assumption (2% + 0.00015/tick) matches the documented numbers; the compounding part is unconfirmed.

5. Starter HeatshieldSpec and chute auto-deploy

Starter HeatshieldSpec: NOT DOCUMENTED. The quickstart Starter Lifter table has Stage 1, Stage 2 and "Fairing & Bus" rows only; no heatshield. The schema exists ("HeatshieldSpec: {"diameter_m": f64 (0.0 = unshielded), "ablator_mass_t": f64, "lift_to_drag": f64 (0.0..=0.65), "has_chutes": bool}", docs_snapshot/actions.txt:80) but nothing says what the starter has.
Auto-deploy on reentry when has_chutes: NOT DOCUMENTED. The flight VM only exposes the chute state as read-only telemetry inputs: "max_touchdown_speed_ms, chutes_deployed, chute_max_mass_t, ..." (https://mntnview-hack.durableintel.com/docs/flight-vm §2.1). The only other chute mention is a mass limit: "touchdown v_surface_ms <= 8.0 m/s (parachutes alone land <= 14.0 t on Earth/Venus ...)" (docs_snapshot/physics.txt:158). No doc states whether deployment is automatic or commanded.

6. Does a real launch fly our bound booster_landing program?

For the HITL stand, yes, explicitly: "booster_script / booster_program_id | optional | On ascent: Stage-1 recovery program executed after SECO if Stage 1 is reusable with > 0.1 t fuel left." (https://mntnview-hack.durableintel.com/docs/flight-vm §4.1).
For a real launch (launch_transit), NOT DOCUMENTED explicitly. The only relevant statement is the general flight-engine rule: "Booster Recovery (booster_landing): Requires Stage 1 reusable: true, stage_sep with > 0.1 t remaining fuel, and a bound/supplied booster program." (docs_snapshot/physics.txt:149-150). That implies a bound booster_landing program is what flies Stage 1 recovery, but no page says launch_transit runs it, and launch_transit's optional fields list no booster_script (docs_snapshot/actions.txt:167-170).

7. Is a Land Anywhere return from LEO exempt from tof_hours?

NOT DOCUMENTED as an exemption. The rule is blanket: "Explicit tof_hours Requirement: All orbital and inter-body launch_transit actions require caller-computed tof_hours (1.0..=200000.0)." (docs_snapshot/physics.txt:68), and actions repeat "• Orbital & inter-body transfers: require explicit tof_hours computed from J2000 /v1/catalog orbital elements (no server auto-Lambert solver)." The Land Anywhere bullet only says "• Land Anywhere: supply target_body, target_lat_deg (-89.9..89.9), target_lon_deg (-180..180) to create/land at site:<body_id>:<lat>:<lon>." (docs_snapshot/actions.txt:169). No page says Land Anywhere skips tof_hours, so plan on supplying it for a LEO departure.

8. ASDS booster landing -> RecoveredBoosterCore, ticks, cost

ASDS is a valid recovery site: "Limits: ... landing inside RTLS (pad_error_m <= 1,500 m) or ASDS (downrange_m in [20,000 m, 680,000 m])." (docs_snapshot/physics.txt:151).
Whether an ASDS landing stores a usable RecoveredBoosterCore: NOT DOCUMENTED. The discount is documented: "matching stored RecoveredBoosterCore gives -62% strictly on Stage 1's share of build cost" (docs_snapshot/actions.txt:151), quickstart says "Yes (-62% Stage 1 build cost when recovered)", and NEV counts "Recovered Boosters" (docs_snapshot/physics.txt:185). But no page states that an ASDS (vs RTLS) landing produces the stored core, how many ticks recovery takes, or what it costs. Those are all NOT DOCUMENTED (the only related fee is the pad tariff field "pad_fee_per_landing": 4500.0 in the example UtilityTariff, docs_snapshot/actions.txt:90, which is an example tariff, not a recovery fee).

DIFFS: live docs vs docs_snapshot

- No substantive changes. I fetched /, /docs, /docs/physics, /docs/actions, /docs/protocol, /docs/flight-vm, /docs/skill, /cookbooks (+ all 6 cookbooks), /quickstart, /sim, /resources. After normalizing whitespace/table markup, physics, actions, protocol, flight-vm and quickstart are word-for-word identical to the snapshot (the only diffs are HTML table cell separators, "×" vs "x", "≥" vs ">=", arrow glyphs).
- /docs/skill (SKILL.md) has no snapshot file (docs_snapshot has no skill.txt); nothing else is new.
- No FAQ or changelog page is linked from any page I fetched.
- GET /v1/catalog and GET /v1/leaderboard on mntnview-hack.durableintel.com return HTTP 404 "Page Not Found"; they live on the match server (<MATCH_SERVER>), per /docs/protocol §3.1, not on the docs host. I made no POSTs.

Other rules relevant to money/NEV (live docs)

- Economy: "Starting cash $4,000,000 plus a $1.0M credit line ($2.5M after first orbit)" (/sim, Clock rate table); "$1,200 in credits for every team" split Anthropic $500 / Durable $500 / Azure $200 (/resources).
- HITL fees: "POST /v1/company/test-stand/flight | $2,000/run" and "POST /v1/company/test-stand/autonomy | $750/run", Semaphore(2), 16 runs / 10 ticks (/docs/protocol §3.2). A completed run is charged "any outcome, including runtime script_error / vm_error" (/docs/flight-vm §4.3).
- DSN: "2 compact / 16t; 1 full / 32t" free pulls; overage compact "$150–$5,000", full "($2,500–$25,000 (up to 90% off with active comms_relay bandwidth)" (/docs/protocol §3.2).
- Vehicle/ops costs: build_earth_pad "$650,000 pad (12 ticks to operational) + $250,000 optional 150 Mbps ground dish"; earth_surface_transfer "$0.08 / tonne-km"; insured builds "+8% premium, 45% RUD payout" (/docs/actions §4.3–4.4).
- Markets: Earth buys at "1.07x mid" ask with AMM k = 0.00026 chemical / 0.0052 xenon-metals-parts, 0.50x scrap haircut; P2P clearing "50 bps (0.5%) clearing fee"; RFP bids "35%..100% of ceiling" with "10% performance bond" (/docs/physics §6, /docs/actions §4.6).
- Compute: "compute_cluster: 180 kWe continuous draw (4.5 PFLOPs nominal) × thermal junction factor ... × high_gain_pass downlink cap (min(raw_PFLOPs, pass_bandwidth_kbps / 1200.0))" and orbital compute sells at "$620/PFLOP-tick base (Q_cap 90 -> ~128 PFLOP/tick)" (/docs/physics §5–6).

No repo files were modified (working files were written only under /tmp).
