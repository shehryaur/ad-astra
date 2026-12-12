# diversify_other.md — second income leg besides compute (data to tick ~2720)

**Verdict.** The one alternative worth money is **zero-g biopharma made at our node and returned to Earth in a small
capsule**: about **+$0.83M net per lifter flight** (≈ $8k/tick if flown every 100 ticks), against $696/tick for a new
compute station at today's $270. It needs one **shipyard kit ($106.7k, 9.05 t)**, which also unlocks local fabrication
of compute stations (−32 % per station, 5 per flight instead of 2) and the vacuum-only beam builds. The return leg is
unproven on the server; a **$2,000 reentry stand run** settles it. Holding goods in orbit for NEV is a loss in every
case. Nothing sells P2P; we should be a *buyer* of structural_parts on the node orderbook (4× cheaper than lifting).

State drift vs the task text: tick 2700, compute **$270.6** (supply 198.8 / cap 100.1; it was $253 at t2569), 8 stations
(incl. `station-dense1-1`), cash $2.82M, NEV $3.40M (rank 49/65), revenue $10.0k/tick (t2652–2702).
Disclosure: no game actions, no spend, no `/v1/catalog`, no `/state`. Free reads: `/v1/market/macro` ×2, `/v1/rfps`,
`/v1/leaderboard`, `/v1/p2p/listings`, `/v1/comms`, `/v1/market/orderbook`, `/SKILL.md`, `/v1/schema` (once each).
Local only: reentry twin (`sim/reentry.py` + `flight_sw/reentry.py`). Scratch files in `/tmp/dv/`.

## Ranked options
| # | option | upfront | gain | payback | VERIFIED | ASSUMED | main risk |
|---|---|---|---|---|---|---|---|
| 1 | **Shipyard kit `zerog_yard_v1`** at leo_freeflyer (enabler for 2, 3 and beam) | $106.7k + 9.05 t of a flight (≈ $108k) | none alone; NEV −$13k on the day | via 2/3 | Earth-buildable packed kit, not vacuum-only (live SKILL.md l.187: exact blueprint); catalog mass/cost; Bluehats/deepkang fly them | it counts as the "deployed shipyard_core" the t1937 receipt asked for | none beyond the ride |
| 2 | **Zero-g biopharma → capsule → Earth sale** | capsule est. $50–90k + stand $2–6k | **+$0.83M per flight** ($1.31M gross − $197k inputs − $280k flight) | first flight | recipes, prices, zero world supply (cap 105 t/tick), entry state = stand default, twin lands ≤ 14 t 8/8 | output 0.5 t/tick, provenance granted in orbit, capsule rides as a kit, deorbit ≈ 670 m/s, server chute cap | reentry RUD loses capsule + cargo (≈ $270k cost); a RUD near the node adds debris |
| 3 | **Local fabrication of compute stations** (needs 1) | 0 | $211k vs $307k all-in per station; 4.24 t lifted vs 10.8 t | immediate | BOM per blueprint (snapshot t1966 `fab_*`), $0 cash fee (docs), parts on node book | a fabricator is enough for the build; semis must be home-made | BOM/berth rule differs; free probe below |
| 4 | **Buy structural_parts on the leo_freeflyer orderbook** (cost cut) | $120k (30.1 t @ $3,990) to $378k (90.1 t) | saves ≈ $11.9k/t lift: 90 t ≈ 3.8 resupply flights ≈ $1.07M | immediate | orders ord-38449, ord-38209 live at t2569; physical custody enforced | sellers still hold stock at fill | uniform price: a 90 t bid clears all at $4,200 |
| 5 | RFP watch (zero-g / comms waves) | 0 | $225k–$920k each | — | all 10 RFPs' bid windows are closed (latest t2550) | another `wave_rfp_*` will come | none; just watch |
| 6 | Sell services (repair, parts, power, rideshare) | 0 | ≈ 0 | — | book has only asks, 0 trades in 32 ticks, `/v1/comms` empty | — | time wasted |
| 7 | NEV stockpile (parts, metals, avionics, zero-g goods held in orbit) | any | **−67 % to −84 %** of spend | never | stock = 0.22 × base price, to the cent | zero-g goods use the same factor | — |
| 8 | Rare metals / mining | — | — | — | no reachable deposit | — | — |

## 1. Zero-g manufacturing
**Recipes (catalog, all `required_module: shipyard_core`, `vibration_sensitive: true`; set with `set_policy recipe`).**
| recipe id | inputs (t) → output (t) | energy/heat mult | Earth price | input cost / t product | lifted mass / t product | margin / t returned |
|---|---|---|---|---|---|---|
| `fabricate_zero_g_semiconductors` | refined_rare 0.35 + silicon 0.9 → 0.55 | 1.35 / 1.25 | $137.7k | $43.0k | 2.27 t | $67.6k |
| `zblan_optical_fiber` | refined_rare 0.45 + silicon 0.7 → 0.60 | 1.30 / 1.20 | $175.0k | $49.2k | 1.92 t | $103.0k |
| **`zero_g_biopharma`** | refined_rare 0.25 + silicon 0.2 + water_ice 0.8 → 0.45 | 1.40 / 1.15 | **$241.8k** | **$35.8k** | 2.78 t | **$172.9k** |
- Earth asks (mid × 1.07): refined_rare $62.6k/t (plus AMM impact ≈ +0.5 %/t), silicon $1,926, water_ice $112.
  Margin column also charges lift at $11.9k/t ($280k / 23.5 t). Biopharma wins: highest price, least refined_rare.
- Rate: `shipyard_core.fab_rate` 1.0 → ASSUMED one batch per tick × warm-up (0.38, +0.155/tick, cap 1.12) ≈ 0.5 t
  biopharma/tick. Never measured; our fabricator has always been input-limited, so it gives no rate.
- Kit: `frame_orbital + shipyard_core + solar_array + radiator` = 9.05 t, (34+52+15+9)k × 0.97 = **$106,700**.
  Draw 4 + 24 × 1.4 + 1.5 = 39 kW against 78 kW × health from one array (and the node power pool). Heat 32 kW vs 196 kW reject.
- "Undisturbed microgravity": live SKILL.md names a flag `microgravity_disturbed_tick` and nothing else. ASSUMED a
  disturbance (dodge, docking, strike) resets the warm-up streak. Each of our stations dodges about once per 30 ticks
  (165 "conjunction avoided" events, t2003–2674), so the loss would be ≈ 10 %. Read `recipe_streak` and `last_output_note` live.
- Storage: station-fab-1 has reported `storage_full` (t1966). The yard adds 50 t (18 + 32); keep node stock under the cap.
- **Sale.** Only `spot_trade` with negative tonnes at an Earth spaceport pays the export price, for "physically returned
  provenance-backed" goods; proceeds integrate P(Q), so 8 t in one tick costs −2.6 %. Nothing else pays:
  - In orbit they are stock at 0.22 × base: semis $7,480/t, ZBLAN $8,800/t, biopharma $11,440/t (3–5 % of export price).
  - The P2P book has no zero-g orders at any node; no depot or tariff buys them.
  - Provenance: orders carry an `escrowed_provenance` field, so the server tracks off-Earth origin per tonne. ASSUMED
    goods made in orbit get it even from Earth-bought inputs. Worst case is the 0.50× non-export haircut: biopharma
    at $120k/t still clears $35.8k inputs + $33k lift.
- **Return chain.**
  - Facts from our own t629 deorbit (flt-37183): the server put the stage at the entry interface at 110 km, 8,010 m/s,
    −3.5° — exactly the stand default (1.03 × v_circ, −3.5°), so a stand pass is representative. Fuel went 3.40 t →
    1.00 t on a 13.9 t dry stage: deorbit ≈ **670 m/s** (INFERRED). It died at 223 kW/m² with 0 t ablator.
  - The lifter's upper stage is 13.9 t dry, so it cannot land cargo under chutes (cap 14.0 t, docs). Use a capsule:
    `design_parametric_vehicle`, frame_orbital, one small methalox stage (3.2 t for 670 m/s at 14 t), heatshield
    4.8 m / 0.6 t ablator / L/D 0.45 / chutes. Dry mass est. 5.2 t (ASSUMED; the free design receipt prints mass and
    cost) → about 8 t of cargo = $1.88M of biopharma per landing.
  - Twin (local, 8 dispersion seeds, our `flight_sw/reentry.py`): 14 t lands 8/8 at 7.41 m/s (limit 8.0), 7.0 g
    (limit 14.5), 933 kW/m², ablator left 0.53 of 0.6 t. 16 t lands at 7.92; 18 t fails (8.40). The chute model is the
    twin's own guess, so the margin at 14 t is unproven.
  - Chain: capsule built `packed` on Earth → rides in `kits:[…]` → `deploy_kit` → `refuel_assembly` from 3 t LOX/LCH4
    carried as cargo → bind the reentry program → `launch_transit` with `cargo`, `destination_node: earth_alice_springs`,
    `entry_fpa_deg: -3.5`, `tof_hours` ≈ 1 → `spot_trade` sell. ASSUMED at each arrow except deploy/bind.
  - Fallback program: co-36906 lists a reentry GNC (gnc-38216, "chute + retro, 18.7 t capsule, 200/200 sim") for $9,000.
- **Per flight in steady state** (23.5 t = capsule 5.2 + propellant 3.0 + inputs 15.3): 5.5 t biopharma → $1.31M;
  inputs $197k; flight $280k; **net +$0.83M**. ZBLAN nets +$0.69M, semis +$0.34M on the same flight.

## 2. NEV stockpile — no
- VERIFIED to the cent (snapshot t1966): `depot_inventory_value` 65,418.84 = 0.22 × Σ(tonnes × catalog base price)
  over leo_freeflyer (not a hub) and leo_return. Today's row ($101,612) fits ~55 t parts, ~48 t metals, ~2 t avionics, ~10 t silicon.
  `inventory_value` − `depot_inventory_value` = $707 = Earth pad stock at 0.425 × mid. The 0.85 factor never applies to base price.
- Per tonne held vs cost: structural_parts $924 vs $3,990 on the book (−77 %); metals $385 vs $1,850 (−79 %);
  avionics $5,280 vs $33.5k (−84 %); biopharma $11,440 vs $68.9k of inputs + lift (−83 %).
- `fabricate_avionics` (0.3 metals + 0.35 refined_rare + 0.8 silicon → 0.65 t) costs $33.7k/t in refined_rare alone,
  the same as buying avionics on Earth, and adds lift mass. No gain.
- Anything still in orbit at tick 10,080 is worth 0.22 × base: the last capsule must land and sell before the end.

## 3. Local fabrication of compute stations (needs the yard for the semiconductors)
- `compute_v3b` BOM: structural_parts 8.5 t, avionics 2.24 t, refined_rare 0.3 t, zero_g_semiconductors 0.75 t.
- Cash: avionics $75.0k + refined_rare $18.8k + semis made in the yard from 0.48 t refined_rare + 1.23 t silicon
  $32.3k = **$126k**, plus parts from node stock ($34k if bought at $3,990). Lifted mass 4.24 t (≈ $51k of a flight).
- **All-in ≈ $211k against $307k** for an Earth kit plus its 10.8 t ride. One flight carries material for 5 stations,
  not 2 kits; the limit moves to parts in orbit (8.5 t each; repairs already use 0.2–0.3 t/tick, 128 t over t1966–2672).
- Buying semis on Earth (0.75 t × $147k = $110k, if Earth sells them at all) makes it dearer than the kit.
- Unknown: whether our fabricators satisfy the build or the yard must; cost basis for NEV (docs: "est. value $…").

## 4. Rare metals / mining — no
The x2 upper stage has ≈ 0.8 km/s spare in LEO. The nearest ore needs ≈ 4 km/s to lunar orbit plus 1.9 km/s to land
(NEAs ≥ 4 km/s one way), then an extractor, processor, power and the same reentry capsule. World supply is 0 for a reason.

## 5. RFPs (t2569) — nothing biddable
- All ten bid windows are closed. Seven ended with no bidder, including `zero_g_semiconductor_return` (6 t to Earth,
  $920k = $153k/t, delivery by t8880) and `leo_constellation_telemetry_sla` (leo_return, bandwidth ≥ 120 for 180
  ticks, $225k; Bluehats won at $218k). `wave_rfp_2400` (10 t refined_rare, $789,750) went to co-36912 at $631,800.
- A `comms_relay` gives 125 bandwidth for $18k, 0.9 t, 9 kW, so a comms SLA at a LEO node is a ≈ $75k kit if a new
  wave offers one. Default penalty: 10 % bond (ASSUMED forfeited). Re-read `/v1/rfps` every ~50 ticks for `wave_rfp_*`.

## 6. Utility services and P2P — no demand; buy instead
- leo_freeflyer book: structural_parts asks 30.1 t @ $3,990 (co-36931), 60 t @ $4,200 (co-36916), 22 t @ $9,000;
  metals 18.8 t @ $1,850, 150 t @ $1,900. No bids anywhere, no fills in 32 ticks, no broadcasts.
- Rivals' offers show no takers: Bluehats power $0.35/kWh and berths $5,500/t, Starbound rideshare $26k/t (20 t min).
  Our lift costs $11.9k/t, so a listing at $15–18k/t is free to post but expect nothing.
- **We are the natural buyer.** Lifted parts cost $3.9k + $11.9k = $15.8k/t (the t2562 flight was 23.5 t of resupply).
  The book delivers at $3,990–4,200. Metals at $1,850 → parts via our fabricator still need 0.24 t lifted silicon per tonne.

## 7. Trigger rules
- Compute station: net 4.05 × P − $400 per tick = **$696 at $270**, cost $318k (kit + half flight), payback 457 ticks.
- Flight slot, zero-g vs two compute kits: zero-g wins when **P < ($590k / ticks_left + $400) / 4.05**
  → $119 at 7,300 ticks left, $135 at 4,000, $172 at 2,000, $244 at 1,000, $307 at 700.
- So today compute still wins a contested slot, but the two only compete for cash. Use zero-g for (a) every flight
  after the 16-station cap (four flights away), (b) any flight once P is under the line, (c) all flights after ~t9,000.
- Stop buying compute kits when 4.05 × P − 400 < $177k / ticks_left (P < $105 now, < $142 with 1,000 ticks left).
- Local fabrication replaces Earth kits as soon as the yard has made 0.75 t semis per station, if the probe confirms the BOM.

## Best next step: free probes + one $2,000 stand run, then fly the yard
1. Free (design and register cost nothing; the third action should fail and print the exact local BOM — if it
   succeeds we own a station for 8.5 t parts + 2.24 t avionics: bind edge-37939 and set policy at once):
```
{"actions":[
 {"kind":"register_blueprint","name":"zerog_yard_v1","frame":"frame_orbital","modules":["shipyard_core","solar_array","radiator"]},
 {"kind":"design_parametric_vehicle","name":"capsule_r1","frame":"frame_orbital","cargo_capacity_t":8.5,
  "stages":[{"name":"deorbit","propellant":"methalox","propellant_mass_t":3.2,"engine_count":1,"thrust_per_engine_kn":60.0,"nozzle_expansion_ratio":40.0,"reusable":false,"dry_mass_t":0.0}],
  "heatshield":{"diameter_m":4.8,"ablator_mass_t":0.6,"lift_to_drag":0.45,"has_chutes":true}}],
 "idempotency_key":"div-design-01"}
{"actions":[{"kind":"build_assembly","blueprint_id":"bp-37584","node_id":"leo_freeflyer","use_local_fabrication":true,"label":"probe-localfab"}],
 "idempotency_key":"div-localfab-probe-01"}
```
2. $2,000: `POST /v1/company/test-stand/flight` with the dry mass D from the design receipt:
   `{"blueprint_id":"capsule_r1","phase":"atmospheric_reentry","payload_mass_t":<13.5 − D>,"fuel_fraction":0.05,"script":"<flight_sw/reentry.py>","dispersion_seed":1}`
   Pass = landed, touchdown ≤ 8 m/s, ablator left > 0.3 t. Then one more seed at `entry_fpa_deg` −2.5 ($2,000).
   If the design is refused with frame_orbital, retry with `frame_launcher`; if the landing is hard, cut payload by 2 t.
3. If the stand passes, one flight is the whole end-to-end test (≤ 23.0 t; the vehicle RUD'd at 23.6 t on t2403):
   yard kit 9.05 t ($106.7k) + capsule ≈ 5.2 t + 3.0 t LOX/LCH4 + inputs 5.7 t (1.14 t refined_rare $72k, 0.9 t
   silicon, 3.65 t water_ice) → 2.05 t biopharma ≈ **$495k** back on ≈ $540k all-in, with the yard and capsule kept.
   On arrival: `deploy_kit` both, bind edge-37939 to the yard, `set_policy {"recipe":"zero_g_biopharma","duty_cycle":1.0}`.
   Gate after 5 ticks: `inv_zero_g_biopharma` rising ≥ 0.17 t/tick. If the stand fails, fly the yard anyway in place
   of one compute kit (it still buys option 3 and the beam builds) and hold the capsule.
4. Independent of all this: bid for the cheap parts — `{"kind":"post_market_order","node_id":"leo_freeflyer",
   "commodity":"structural_parts","side":"buy","limit_price":3990,"quantity":30.1,"ttl_ticks":50}` (escrows $120k).
