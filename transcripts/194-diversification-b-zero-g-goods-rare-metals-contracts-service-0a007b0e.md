# Diversification B: zero-g goods, rare metals, contracts, services

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A0a007b0e-c2d5-475b-aeb9-85ed5a1f32af`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T20:45:38.434Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T20:45:38.435Z

Act as the research sub-agent for this task.

You are a research child in a swarm playing "Space Race" (live business sim; score = company net value (NEV) at match end, tick 10,080; now tick ~2,350). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read runs/swarm/BRIEF.md for rules and background (its 'where we stand' is out of date; current state below). Do not start sub-agents. NO game actions, NO spending, no bids, no test stands. Do NOT call GET /v1/catalog (~$266 each; use runs/swarm/cache/catalog.json) or /v1/company/state. Free and allowed, sparingly: /v1/market/macro, /v1/market/orderbook, /v1/rfps, /v1/leaderboard, /v1/p2p/listings, /v1/schema, /v1/comms, /SKILL.md (token and URL in ../.env; never print the token). Also read docs_snapshot/*.txt, runs/swarm/cache/live_v1_schema_t2008.json (current server v18.3 schema), runs/swarm/*.md, spacerace.db (sqlite3 -readonly). Edit nothing except your report. Another child covers beamed energy (runs/swarm/diversify_beam.md) — do not redo it.

Current state: 7 compute stations at leo_freeflyer (two carry a fabricator), earning ~$10k/tick at a compute price of ~$360/PFLOP-tick (base $620; world supply ~110 PFLOP vs demand cap ~99; price = base/(1+0.65*Q/cap)). Debris at the node erodes health ~1%/tick; repair_assembly with structural_parts keeps them alive. In orbit at leo_freeflyer we hold ~55 t structural_parts, ~48 t metals, ~2 t avionics. Our rocket: lifter_x2 (bp-38376), $170k + ~$110k fuel, 23.6 t to leo_freeflyer only (the upper stage has ~0.8 km/s spare; meo/geo/moon are out of reach with it), kits and cargo allowed, scrapped on arrival (+12.8 t parts, +19 t metals). We have NO reentry capability (our one deorbit attempt burned up: no heatshield, unqualified program) and booster landings have failed 0/5. Cash ~$1.2M, income reinvested automatically into more compute stations (cap 16). Leader Banjo Aeronautics: $26.8M, gaining ~$23k/tick. All other ~60 teams are at or below the $4.16M starting value.

Your question: if the compute price crashes (or as a second leg now), which OTHER income source makes sense for us, how exactly, and at what trigger? Cover, with real numbers:
1. Zero-g manufacturing (zero_g_semiconductors $137.7k/t, zblan_fiber $175k/t, zero_g_biopharma $241.8k/t; market untouched, Q_cap ~78 t/tick): exact recipes (catalog recipes, e.g. fabricate_zero_g_semiconductors needs shipyard_core, inputs refined_rare 0.35 + silicon 0.9 -> 0.55; find zblan and biopharma), required modules/frames, whether a shipyard_core kit can be built on Earth and flown on lifter_x2, input costs on Earth, output per tick (fab_rate/process_rate), 'vibration_sensitive' and 'undisturbed microgravity' rules, and above all how the product gets SOLD: the docs say export settlement needs 'physical reentry return to Earth'. Spell out the full return chain (capsule/heatshield vehicle design, atmospheric_reentry program, stand cost) and whether instead the product can be sold in orbit (P2P orderbook at the node, depot, NEV 'conservative hub stockpile' appraisal at inventory_liquidation_factor 0.85 — does simply HOLDING zero-g goods in orbit count toward NEV at 0.85 x price? That could be a pure NEV play: compute margin per tonne of inputs vs appraised value, VERIFY from docs and from our own leaderboard row fields inventory_value/depot_inventory_value against our known inventories and prices).
2. The same NEV-stockpile question for things we can already make or hold: structural_parts, metals, avionics (fabricate_avionics recipe on our fabricators), zero-g semiconductors as an input to local station builds.
3. Local fabrication of compute stations in orbit (build_assembly use_local_fabrication=true with a fabricator/shipyard: BOM per module in catalog fab_* fields; local_fab_cash_overhead 0): cost per station from shipped materials vs the $178k Earth kit, and whether it removes the kit-mass limit per launch.
4. Rare metals / mining: is anything reachable with our rocket? (Probably not — confirm in two lines with the delta-v facts.)
5. Open RFPs right now (/v1/rfps): any we can deliver from leo_freeflyer or leo_return with compute/comms/power/fabrication assets (e.g. leo_constellation_telemetry_sla needs min_bandwidth 120 at leo_return — what module gives bandwidth, cost, payout, deadline, penalty for default).
6. Utility services and P2P: could we sell repair service, structural_parts, power, or launch capacity (rideshare) to other teams; is there any demand (listings/comms)?
7. Trigger rules: at what compute price or marginal $/tick per new station each alternative beats adding a compute station (kit $178k + half a $280k flight; upkeep ~$400/tick), and the cheapest experiment to verify the top alternative.
Report: runs/swarm/diversify_other.md (under 150 lines): a ranked table (option, upfront $, $/tick or NEV gain, payback, what is VERIFIED vs ASSUMED, main risk), then the single best next step with exact action JSON. Final message = short summary.

### Assistant · 2026-12-12T20:56:38.831Z

Report written: `runs/swarm/diversify_other.md` (141 lines). No game actions, no spending, and no `/v1/catalog` or `/v1/company/state` calls; only the free reads you listed.

**Your state figures are stale.** At tick 2700 compute is $270.6 (it was $253 at t2569), we have 8 stations, cash is $2.82M, NEV is $3.40M (rank 49 of 65), and revenue is $10.0k/tick.

**Best alternative: zero-g biopharma returned to Earth in a small capsule.**
- **Recipe:** `zero_g_biopharma` takes 0.25 refined_rare + 0.2 silicon + 0.8 water_ice and gives 0.45 t at $241.8k/t. It beats ZBLAN and semiconductors on price and on refined_rare used.
- **Per flight:** about +$0.83M net in steady state ($1.31M gross, $197k inputs, $280k flight). A new compute station nets about $696/tick at $270.
- **Shipyard kit:** `frame_orbital + shipyard_core + solar_array + radiator`, $106.7k, 9.05 t. The live SKILL.md confirms it is Earth-buildable as a packed kit.
- **Return leg is unproven on the server.**
  - The lifter upper stage is 13.9 t dry, so it cannot land cargo under the 14 t chute cap; a separate capsule of about 5.2 t dry would carry about 8 t.
  - Our own t629 deorbit entered at exactly the stand's default state, so a stand pass is representative.
  - Deorbit costs about 670 m/s, inferred from that flight's fuel use.
  - Our local twin lands a 14 t capsule 8/8 at 7.41 m/s with `flight_sw/reentry.py`, but its chute model is a guess.
- **Not verified:** output rate (assumed 0.5 t/tick), what `microgravity_disturbed_tick` costs us, whether goods made from Earth-bought inputs count as provenance-backed, and whether a parametric capsule rides as a kit.

**The other questions:**
- **NEV stockpile: no.** Orbital stock is appraised at 0.22 × base price, verified to the cent from the t1966 snapshot, and today's leaderboard row fits. Zero-g goods held in orbit are worth 3–5% of their export price; parts, metals and avionics lose 77–84% of what they cost.
- **Local fabrication of compute stations:** about $211k all-in against $307k for an Earth kit plus its ride, and one flight carries material for 5 stations instead of 2 kits. It needs the shipyard to make the 0.75 t of semiconductors per station.
- **Mining: no.** The upper stage has about 0.8 km/s spare; the nearest ore needs about 4 km/s plus a landing.
- **RFPs: none biddable.** All ten bid windows are closed. Watch for the next `wave_rfp_*`; a `comms_relay` (125 bandwidth, $18k) would cover a LEO comms SLA.
- **Selling services: no demand.** The orderbook has only asks, no fills in 32 ticks, and no broadcasts.
- **Buy parts instead of lifting them.** The leo_freeflyer book offers structural_parts at $3,990 (30.1 t) and $4,200 (60 t), against about $15.8k/t lifted.

**Trigger:** a flight slot is better spent on zero-g than on two compute kits when the compute price is below ($590k / ticks_left + $400) / 4.05. That is $119 now, $172 with 2,000 ticks left, and $244 with 1,000 left. Until then they compete only for cash, so zero-g should take every flight after the 16-station cap.

**Next step** (exact JSON is in the report):
1. Free: register `zerog_yard_v1`, design `capsule_r1`, and send a local-fabrication probe for `compute_v3b`. The probe should fail and print the exact BOM; if it succeeds it builds a station from our stock, which then needs autonomy bound at once.
2. $2,000: one `atmospheric_reentry` stand run on the capsule.
3. If it passes, one flight of at most 23.0 t carries yard, capsule, propellant and 5.7 t of inputs. That returns about $495k on about $540k all-in and keeps the yard and capsule.
4. If the stand fails, fly the yard anyway in place of one compute kit, since it still unlocks local fabrication and the beam builds.
