# diversify_beam.md — beamed energy as a second leg (research child, data to tick ~2,700)

No game actions, no spending, no `/v1/catalog`, no `/v1/company/state`. Live reads: `/v1/market/macro` ×2, `/v1/leaderboard`,
`/v1/p2p/listings`, `/v1/comms` ×2, `/v1/rfps`, `/SKILL.md`, `/v1/schema` (all $0). Tags: **V** = verified (source given), **A** = assumed.
## 0. The two figures the user asked about
### (1) "About $670k for a shipyard plus the first satellite" — CANNOT CONFIRM YET (the sum is right; two inputs are unproven)
| term | your figure | checked figure | status |
|---|---|---|---|
| Shipyard kit, built on Earth | ~$130k | **$106,700** = (34k frame_orbital + 52k shipyard_core + 15k solar_array + 9k radiator) × 0.97; 9.05 t | **V** build route: live `/SKILL.md` l.187 "bootstrap your first orbital shipyard … `frame_orbital` + `["shipyard_core","solar_array","radiator"]` … shipyard_core NOT vacuum_only … build on Earth `packed:true`, launch in `kits`, `deploy_kit`, bind site autonomy". **V** prices/masses: catalog `modules[].import_cost`, `mass_t`; 0.97 = `home_spaceport.manufacturing_cost_mult`. Never built by us. |
| One launch | ~$300k | **$285k** ($170k lifter_x2 + ~$115k fuel), 23.6 t | your numbers; V receipts t2401/t2511 ($169,778 build) |
| Materials for beam_v1 | ~$240k | **$251.9k** at the ask: 0.9 t zero_g_semiconductors $132.6k + 0.8 t refined_rare $50.1k + 2.13 t avionics $69.2k | **V** BOM: state snapshot t1966 `blueprints.bp-37565`: fab_parts_t 9.0, fab_avionics_t 2.13, fab_rare_t 0.8, fab_semiconductors_t 0.9 (and the t1937 receipt). **V** buys clear at 1.07 × mid (parts t2512: $3,861/t vs mid 3,583). Your $240k used mid prices. **A**: Earth sells these two goods at all. |
| structural_parts 9.0 t | not counted | $0 from node stock, or $34.7k bought and flown | V BOM; see rule below |
| **Total** | **$670k** | **$644k** (parts from stock) to **$678k** (parts flown) | sum **confirmed within 5 %** |

- **One flight carries everything: YES (V arithmetic).** Yard kit 9.05 t + parts 9.0 + avionics 2.13 + rare 0.8 + semis 0.9 = **21.88 t ≤ 23.6 t**.
  Without the parts, a compute_v3b kit (10.8 t) nearly fits beside it: 23.68 t, 0.08 t over.
- **Our fabricators do NOT satisfy the build requirement (INFERRED, strong).** The t1937 receipt names "a deployed shipyard_core";
  our company flag `vacuum_shipyard_deployed` is `false` in the t1966 snapshot and on the t2565 leaderboard with two fabricators
  flying. Bluehats is the only company with the flag `true`. `docs_snapshot/actions.txt:151` ("an operational shipyard/fabricator,
  and local physical BOM ($0 cash fee)") is the general rule for off-Earth builds; a `vacuum_only` blueprint needs the shipyard.
- **beam_v1 is vacuum_only: V** (`blueprints.bp-37565.vacuum_only: true`; compute_v3b with 480 kW solar is `false`). The docs do
  not list the transmitter as vacuum-only, so whether a 1-transmitter design is also blocked is unknown; it does not matter (§1).
- **The two unproven inputs** (each could sink the figure):
  a. That `spot_trade` on Earth sells refined_rare and zero_g_semiconductors. Docs say buys are "terrestrial inputs"; both are
     export goods. Evidence for: 1.27 MWh was on sale at t616, before anyone could have mined or grown them off-Earth (INFERRED).
  b. That Earth-bought stock counts as the receipt's "required off-Earth BOM". If origin matters, we cannot enter at all.
### (2) "About $1,200 a tick per satellite" — REFUTED at today's price: central **≈ $1,090**, range $900–1,220; the mechanism CANNOT be confirmed until one flies
| factor | value | status |
|---|---|---|
| 2 transmitters × 0.42 MW | 840 kW | **V** catalog `power_gen_kw` 420; blueprint `power_gen_solar_kw` 840 |
| × 8.64 h | 7.26 MWh | **V** `meta.sim_hours_per_tick` |
| × 0.62 LEO coupling | 4.50 MWh | **V** docs (`physics.txt:198`, live SKILL l.348) |
| × 0.59 sun | **2.65 MWh/tick** | 0.59 is **V for our solar arrays** (design.md fit). That the transmitter's "live geometric eclipse flux" is the same number is **A**; docs say ~0.66 for LEO (→ 2.97 MWh) |
| × 0.82 `power_beam_efficiency` | not applied in the central case | exists (**V** catalog `processes.physics`). The transmitter has `beam_capacity_kw` 0 and the 140 kW `power_beamer` has 140, so 0.82 most likely belongs to the beamer / `subscribe_power_grid` path (**A**). If it applies: 2.18 MWh |
| × health | ~0.94 average between repairs | **A** by analogy: compute pays 4.5 × price × health (V strategy.md) |
| × price | $417 now; **$412** after our own +2.65 MWh (29.6 → 32.25 of 127) | **V** formula P = 480 / (1 + 0.65 Q/cap) |

- Result: 2.65 × $412 = **$1,092/tick** (× 0.94 health ≈ $1,030). With 0.82: $899. With sun 0.66: $1,222. The old $1,200 used $455.
- **How it is credited (V docs, never observed by us):** the transmitter "beams … into `beamed_energy`", the same wording as
  compute "settles … into `orbital_compute`". Counter `beamed_power_revenue_usd` is in every telemetry pulse and `/whoami` (ours 0.0).
  No receiver, ground station, RFP or tariff appears anywhere in docs, schema v18.3 or SKILL. `power_beam_target_node` /
  `power_beam_target_company` (`set_policy`, `step_site`) and `set_utility_tariff` / `subscribe_power_grid` describe the
  `power_beamer` (selling kW to other craft). Whether a target must still be set for the transmitter is **A: no**.
  Site autonomy must be bound ("mandatory on … power-beaming … assemblies", `flight-vm.txt:20`). No open RFP concerns it (`/v1/rfps`).
- **Who is entering (public data, INFERRED, no proof):** Bluehats co-36899 is the established seller: its NEV slope fell from
  $4.8k to $0.2k/tick exactly when world supply fell 7.6 → 2.1 MWh (t2088–2138) and came back with it. Its earlier fleet
  collapsed at t1741–1819 (supply 43.7 → 9.7 MWh, its assets $3.4M → $1.06M). The rise since t2216 (8 → 29.6 MWh) did not lift
  Bluehats' slope ($3.4–3.9k/tick), so a second seller exists. Best candidate: Starbound co-36931 (assets $261k → $651k
  at t2404–2458 as supply went 14.1 → 19.2; NEV slope $1.8k → $3.3k/tick; lists a "solar satellite controller"). `/v1/comms` holds nothing.
- **Node power pool.** A satellite makes about 496 kW average and draws 29.5 kW, so it is a net donor. Unknown: whether power the
  pool takes from it reduces the MWh it sells. Treat as a confound when reading the test.
## 1. Build chain (cheapest working design)
- In orbit: one `yard_v1` (above). Power 71 kW average vs 29.5 kW draw; heat 29 kW vs 196 kW reject. It never needs the pool.
- Rival route: Bluehats lists a public berth at leo_freeflyer (`asm-37355`, $5,500/t, listing lst-37477 from t999) for
  `commission_shipyard_build` "using your co-located BOM". beam_v1 = 11.6 t → ~$64k per build (A: fee on dry mass; A: still alive).
- Satellites are built in orbit from BOM, so launch mass per satellite is only the BOM. Put many transmitters on one frame
  (8 slots, V `slot_capacity`): **beam_6** = frame_orbital + 6 transmitters + 2 radiators, 27.8 t, heat 411 vs reject 582 kW
  → ~322 K by the docs' T⁴ formula. BOM: parts 21.1 t, avionics 4.81 t, refined_rare 2.4 t, semis 2.7 t (catalog fab_* sums).
- The yard can grow the semis itself: recipe `fabricate_zero_g_semiconductors` (V catalog: 0.35 refined_rare + 0.9 silicon → 0.55,
  `required_module: shipyard_core`). That is ~$43k/t instead of $147k/t. Throughput, warm-up and the "undisturbed microgravity" rule are **A**.

| per satellite (A: Earth sells the inputs; lift $11.9k/t; parts $7.3k/t replaced) | cash | with parts | MWh | $/tick at +own supply | payback |
|---|---|---|---|---|---|
| #1: yard + flight + beam_v1 | $644k | $678k | 2.65 | $1,092 | **590–620 ticks** |
| next beam_v1, Earth semis | $297k | $363k | 2.65 | $1,092 | 332 |
| beam_6, Earth semis | $822k | $976k | 7.96 | $3,205 (price $403) | 305 |
| beam_6, semis grown in the yard | $581k | $735k | 7.96 | $3,205 | **229** |
## 2. Upkeep and comparison with one more compute station
- Repair cost is proportional to dry mass: **0.0039 t parts per health-point per tonne** (V: 101 repair receipts t2300–2600,
  0.51 t for +12 % on 10.8 t). Keep repairs under ~13 %: deeper ones also eat avionics (V t1979).
- Erosion measured t2544–2672: 12 % per 29–41 ticks = **0.3–0.4 %/tick** (V), 0.61 %/tick over t2300–2600. At your 1 %/tick case:
  compute station 0.042 t/tick ≈ $307; beam_v1 0.045 t ≈ $330; beam_6 0.108 t ≈ $791 (24 % of its revenue); yard 0.035 t ≈ $258.
- Compute station: kit $178.5k + half a flight $140k = $318.5k, earns 4.04 PFLOP × price (V: 7 stations made $7.1–7.5k at ~$255).
  Each added station also lowers the price on our other eight by about 0.37 × price in total ("marginal" column).

| compute price | $/tick | payback | marginal $/tick (8 stations) | marginal payback | net of 1 %/tick upkeep |
|---|---|---|---|---|---|
| $360 | 1,454 | 219 | 1,321 | 241 | 278 |
| $257 (now) | 1,038 | 307 | 943 | 338 | 436 |
| $250 | 1,010 | 315 | 918 | 347 | 453 |
| $180 | 727 | 438 | 661 | 482 | 758 |
| $120 | 485 | 657 | 440 | 723 | 1,791 |
Same 1 %/tick upkeep basis for energy: beam_6 with yard-grown semis 304 ticks; with Earth semis 404; beam_v1 with Earth semis 476.
Energy price as supply grows (cap 127): 29.6 MWh $417; +8 $403; +16 $389; +24 $377; +40 $354; +80 $308. The market is deep.
## 3. Trigger rule
Only after a flown satellite is credited ≥ 1.1 MWh per transmitter per tick (parity = equal gross payback):
- Semis recipe works in our yard → put all new capex into beam_6 while compute is **below ~$340** (new-station revenue < $1,390/tick).
- Semis must be bought on Earth → switch only **below ~$255** (< $1,040/tick). Today's $257 is on that line.
- If the 0.82 factor applies, the two thresholds are **$280** and **$210**.
- Never switch if step E1 fails. Satellite #1 on its own (590+ ticks) is a test, not an investment; the case is satellites 2+.
## 4. Recommendation and experiment (touches no live station)
Enter in stages. Compute is already at the weaker trigger, so run E1 now; it is Earth-only and costs ≤ $2.2k.
**E1 — now, Earth only. Settles unproven input (a) and the real ask price.** A rejected action costs $0.
```
{"actions":[{"kind":"register_blueprint","name":"yard_v1","frame":"frame_orbital","modules":["shipyard_core","solar_array","radiator"]}],"idempotency_key":"beam-e1-yardbp"}
{"actions":[{"kind":"spot_trade","node_id":"earth","commodity":"refined_rare","delta_tonnes":0.01}],"idempotency_key":"beam-e1-rare"}
{"actions":[{"kind":"spot_trade","node_id":"earth","commodity":"zero_g_semiconductors","delta_tonnes":0.01}],"idempotency_key":"beam-e1-semi"}
```
Pass: both buys succeed near $62.6k/t and $147.3k/t. Fail (either refused, or > 1.3 × those prices): stop, beamed energy is closed to us.
**E2 — only if E1 passes. One dedicated flight, about $680k, new assemblies only.** Fly the parts too, so the fleet's repair
stock is not used. Fill in the ids from the receipts; azimuth 73.691 as on earlier freeflyer flights.
```
{"actions":[{"kind":"build_assembly","blueprint_id":"yard_v1","node_id":"earth","packed":true,"label":"yard-1"},
 {"kind":"spot_trade","node_id":"earth","commodity":"zero_g_semiconductors","delta_tonnes":0.89},
 {"kind":"spot_trade","node_id":"earth","commodity":"refined_rare","delta_tonnes":0.79},
 {"kind":"spot_trade","node_id":"earth","commodity":"avionics","delta_tonnes":2.13},
 {"kind":"spot_trade","node_id":"earth","commodity":"structural_parts","delta_tonnes":9.0}],"idempotency_key":"beam-e2-buy"}
{"actions":[{"kind":"launch_transit","assembly_id":"<new lifter_x2>","destination_node":"leo_freeflyer","launch_azimuth_deg":73.691,
  "kits":["yard-1"],"cargo":{"zero_g_semiconductors":0.9,"refined_rare":0.8,"avionics":2.13,"structural_parts":9.0}}],"idempotency_key":"beam-e2-launch"}
{"actions":[{"kind":"deploy_kit","kit_id":"yard-1","label":"yard-1"},
 {"kind":"bind_site_autonomy","assembly_id":"yard-1","program_id":"<current station program>"},
 {"kind":"build_assembly","blueprint_id":"bp-37565","node_id":"leo_freeflyer","use_local_fabrication":true,"label":"beam-1"},
 {"kind":"bind_site_autonomy","assembly_id":"beam-1","program_id":"<current station program>"}],"idempotency_key":"beam-e2-arrive"}
```
Read for 20 ticks: `beamed_power_revenue_usd` in the telemetry pulse. Expect ~$1,090/tick. Zero → send
`{"kind":"set_policy","assembly_id":"beam-1","power_beam_target_node":"earth"}` once. ~$900 → the 0.82 factor applies.
The `build_assembly` receipt settles input (b) and prints the "est. value" the satellite is appraised at.
**Then:** buy 0.35 t refined_rare extra on the next flight and set the yard's recipe to `fabricate_zero_g_semiconductors`
(silicon is already at the node). If it yields, apply the $340 rule with beam_6; if not, the $255 rule.

**Optional $0 probes, left out of E1 on purpose** (they name no station and cannot succeed, since the node holds no refined_rare
or semis, but they run at the fleet's node, so they need the user's OK):
`{"kind":"build_assembly","blueprint_id":"bp-37565","node_id":"leo_freeflyer","use_local_fabrication":true}` (is a fabricator enough?) and
`{"kind":"commission_shipyard_build","shipyard_assembly_id":"asm-37355","blueprint_id":"bp-37565","max_fee_per_t":5500}` (is Bluehats' berth alive? It would save the $107k yard).
## 5. Still unknown
Earth sale and origin rule for the two inputs; transmitter yield (sun 0.59 vs 0.66, the 0.82, health, pass gating); pool drain;
whether 6 transmitters on one frame are accepted (2 are: V registration t1114); yard recipe throughput; appraisal of a locally
built satellite. A single-transmitter Earth-built kit is not worth testing: 7.8 t each, ~360-tick payback, worse than compute.
