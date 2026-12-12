# Diversification A: beamed energy via our own orbital shipyard

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A5c456f4a-852e-428b-8d45-da8fbedda8ce`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T20:45:38.387Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T20:45:38.388Z

Act as the research sub-agent for this task.

You are a research child in a swarm playing "Space Race" (live business sim; score = company net value (NEV) at match end, tick 10,080; now tick ~2,350). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read runs/swarm/BRIEF.md for rules and background (its 'where we stand' is out of date; current state below). Do not start sub-agents. NO game actions, NO spending, no test stands. Do NOT call GET /v1/catalog (~$266 each; use runs/swarm/cache/catalog.json) or /v1/company/state. Free and allowed, sparingly: /v1/market/macro, /v1/rfps, /v1/leaderboard, /v1/p2p/listings, /v1/schema, /v1/comms, /SKILL.md (token and URL in ../.env; never print the token). Also read docs_snapshot/*.txt, runs/swarm/cache/live_v1_schema_t2008.json (current server v18.3 schema), runs/swarm/*.md, spacerace.db (sqlite3 -readonly). Edit nothing except your report.

Current state: 7 compute stations at leo_freeflyer (compute_v3b: frame_orbital + compute_cluster + 4 solar_array + 2 radiator; two of them also carry a fabricator), earning ~$10k/tick at a compute price of ~$360/PFLOP-tick (base $620; world supply ~110 PFLOP vs demand cap ~99; price = base/(1+0.65*Q/cap)). Debris at the node erodes health ~1%/tick; repair_assembly using structural_parts (made from scrap metals + silicon by the fabricators) keeps them alive. Our rocket: lifter_x2 (bp-38376), $170k + ~$110k fuel, 23.6 t to leo_freeflyer, cargo and kits both allowed, scrapped on arrival (+12.8 t parts, +19 t metals). Cash ~$1.2M, income reinvested automatically into more compute stations (cap 16). Leader Banjo Aeronautics is at $26.8M gaining ~$23k/tick, also mostly compute.

Known facts from our own attempt (tick 1937): building blueprint beam_v1 (frame_orbital + 2 solar_power_transmitter + 1 radiator) on Earth was REJECTED: "requires Vacuum Orbital Shipyard assembly (use_local_fabrication=true at an orbital node with a deployed shipyard_core and required off-Earth BOM: 0.00t thorium, 0.80t refined_rare, 0.00t pgms, 0.90t zero_g_semiconductors)". Catalog module BOM fields are fab_parts_t, fab_avionics_t, fab_rare_t, fab_semiconductors_t; Earth spot prices: avionics ~$31.3k/t, refined_rare $58.5k/t, zero_g_semiconductors $137.7k/t, structural_parts ~$3.6k/t; economy.local_fab_cash_overhead = 0. Beamed-energy market: ~$463/MWh, world supply ~7 of ~125 MWh/tick demand cap (almost empty).

Your question: if compute crashes (or simply as a second leg), is BEAMED ENERGY worth entering, exactly how, and at what trigger?
Answer rigorously:
1. The exact build chain: what must be in orbit (shipyard_core module on which frame? can a shipyard_core kit be built on Earth and launched on lifter_x2? does our existing fabricator count, per the docs line 'Off-Earth builds require use_local_fabrication: true, an operational shipyard/fabricator ...' in docs_snapshot/actions.txt:151 — read the whole line), the full BOM for a transmitter satellite and for the shipyard, what can be bought on Earth and shipped as cargo, masses, and total dollars for satellite #1 and for each additional satellite.
2. How revenue is credited: power_beam_target_node / target company, orbital coupling (geo 1.00, meo/sso 0.88, LEO 0.62), eclipse factor, any efficiency, whether a ground receiver or RFP/utility tariff is needed. Look for every mention in docs, schema, SKILL.md, and for rivals actually earning it (leaderboard beamed_power_revenue fields are redacted for others, but world supply 7 MWh/tick means someone is doing it — /v1/comms, p2p listings, tariffs may show how).
3. Expected $/tick per satellite at leo_freeflyer (the only orbit our rocket reaches) at today's price and as supply grows (same demand curve formula, base $480), upkeep under 1%/tick debris erosion, payback ticks; compare to adding one more compute station (kit $178k + half a $280k flight, earns ~4.5 PFLOP x price) at compute prices $360, $250, $180, $120.
4. The trigger rule: at what compute price (or marginal revenue per station) should we switch new investment to beamed energy; and the cheapest experiment that would verify the unknowns before committing (e.g. one free action, or the smallest purchase).
Report: runs/swarm/diversify_beam.md (under 130 lines), every number marked VERIFIED (cite doc line / catalog field / DB row) or ASSUMED, ending with a clear recommendation and the exact action JSON sequence for the experiment. Final message = short summary.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T20:52:53.907Z

Orchestrator: the user wants two specific figures confirmed or refuted, so put them at the top of your report with a clear CONFIRMED / REFUTED / CANNOT CONFIRM for each and the evidence:
(1) "About $670k to get a shipyard plus the first beamed-energy satellite up" — my rough build-up was: shipyard station kit ~$130k, one launch ~$300k (now a lifter_x2 is $170k + ~$115k fuel and carries 23.6 t), satellite materials beyond structural_parts ~$240k (0.9 t zero_g_semiconductors $124k, 0.8 t refined_rare $47k, ~2.1 t avionics $67k). Check every term: can the shipyard kit be built on Earth, exact BOM from catalog fab_* fields for beam_v1 (frame_orbital + 2 solar_power_transmitter + 1 radiator) and for the shipyard, whether those inputs can be bought on Earth and flown as cargo, whether one flight carries everything, and whether our existing fabricators already satisfy the build requirement.
(2) "About $1,200 a tick per satellite" (2 transmitters x 0.42 MW x 8.64 h x 0.62 LEO coupling x 0.59 sun = 2.65 MWh/tick x ~$455). Check each factor, whether the 0.82 beam efficiency or anything else applies, how and to whom the revenue is credited (target node, receiver, tariff), and redo it at today's price: beamed_energy is now $417/MWh with world supply 29.6 of 127 MWh/tick (it was 7 MWh at tick 2158 — someone is entering; say who if public data shows it).
New facts since your brief: stations at leo_freeflyer share power (a 168 kW import test passed), so a transmitter satellite's power budget may interact with the fleet; current state is 8 stations, cash $2.7M, income ~$10.3k/tick, compute at $257. Rule from the user: no experiments on live earning stations — your proposed first experiment must not touch them.

### Assistant · 2026-12-12T20:57:06.207Z

Report is at `runs/swarm/diversify_beam.md` (128 lines). Nothing here has been flown: the cost and revenue figures are arithmetic from the catalog, docs and our receipts.

## The two figures

**(1) "About $670k for a shipyard plus the first satellite" — CANNOT CONFIRM YET.** The sum is right; two inputs are unproven.

| Term | Your figure | Checked |
|---|---|---|
| Shipyard kit, built on Earth | ~$130k | $106.7k, 9.05 t |
| One launch | ~$300k | $285k |
| Materials beyond structural_parts | ~$240k | $251.9k (buys clear at 1.07 × the mid price you used) |
| structural_parts, 9.0 t | not counted | $0 from node stock, or $34.7k bought and flown |
| **Total** | **$670k** | **$644k–$678k** |

- **Shipyard kit on Earth:** yes, per the live SKILL.md, which gives the exact recipe (`frame_orbital` + `shipyard_core` + `solar_array` + `radiator`, built packed, launched as a kit). We have never built one.
- **beam_v1 materials:** 9.0 t structural_parts, 2.13 t avionics, 0.8 t refined_rare, 0.9 t zero_g_semiconductors, from our own blueprint record and the tick-1937 rejection.
- **One flight carries everything:** yes, 21.88 t against 23.6 t, parts included.
- **Existing fabricators:** almost certainly do not count. The rejection names a deployed `shipyard_core`, and our `vacuum_shipyard_deployed` flag is still false with two fabricators flying.
- **Unproven:** that Earth's spot market sells refined_rare and zero_g_semiconductors at all, and that Earth-bought stock satisfies the "off-Earth BOM" wording. If either fails, we cannot enter.

**(2) "About $1,200 a tick per satellite" — REFUTED at today's price; the mechanism cannot be confirmed until one flies.**

- **Central estimate:** about $1,090/tick (2.65 MWh × $412 after our own supply is added), or about $1,030 if revenue scales with health as compute does. The range is $900–$1,220.
- **Factors that check out:** two transmitters, 0.42 MW each, 8.64 h per tick, 0.62 LEO coupling.
- **Sun factor:** 0.59 is measured on our solar arrays; that the transmitter uses the same number is assumed. The docs' ~0.66 would give 2.97 MWh.
- **0.82 beam efficiency:** probably belongs to the separate `power_beamer` module, not the transmitter. If it does apply, revenue is about $900.
- **Crediting:** the docs say the transmitter settles straight into the `beamed_energy` market, as compute does. No receiver, target node, tariff or RFP is mentioned anywhere; whether a target must still be set is unknown.
- **Who is entering:** Bluehats is the established seller; its income fell to near zero exactly when world supply dropped to 2 MWh. The rise since tick ~2216 did not lift Bluehats' income, so there is a second seller; Starbound is the best candidate. Neither is proven.
- **Power sharing:** a transmitter satellite is a net donor of about 465 kW. Whether power the fleet takes from it reduces what it sells is unknown.

## Economics and trigger

Satellite #1 with the shipyard pays back in about 590–620 ticks, so it is a test, not an investment. The case rests on later satellites built in orbit with six transmitters per frame:

| Option | Cost | $/tick | Payback (ticks) |
|---|---|---|---|
| Six-transmitter satellite, semiconductors grown in our shipyard | $735k | ~$3,200 | ~229 |
| Six-transmitter satellite, semiconductors bought on Earth | $976k | ~$3,200 | ~305 |
| One more compute station at $257 | $318.5k | ~$1,040 | ~307 |

Compute station payback at other prices: 219 ticks at $360, 315 at $250, 438 at $180, 657 at $120.

Upkeep scales with mass for both, at 0.0039 t of parts per health point per tonne. Erosion measured over ticks 2544–2672 is 0.3–0.4 %/tick, not 1 %.

Switch new investment to beamed energy only after a flown satellite is credited at least 1.1 MWh per transmitter per tick:
- **Shipyard can grow the semiconductors:** switch while compute is below about $340.
- **Semiconductors must be bought on Earth:** switch only below about $255. Today's $257 sits on that line.
- **If the 0.82 factor applies:** the thresholds drop to about $280 and $210.

## Recommended experiment

Neither step touches a live station. Exact action JSON for both is in the report.

1. **Now, Earth only, at most $2.2k:** register the shipyard blueprint and buy 0.01 t each of refined_rare and zero_g_semiconductors. If either buy is refused, stop; beamed energy is closed to us.
2. **Only if step 1 passes, about $680k:** one dedicated flight with the shipyard kit and the full beam_v1 materials, parts included so the fleet's repair stock is untouched. Deploy the shipyard, build beam_v1 in orbit, and read `beamed_power_revenue_usd` for 20 ticks.

Two free probes would tell us whether a fabricator is enough and whether Bluehats' public berth at our node is alive, which would save the $107k shipyard. I left them out of step 1 because they run at the fleet's node; they need the user's OK.

All live reads were free endpoints; I did not call the catalog or company state and sent no actions.
