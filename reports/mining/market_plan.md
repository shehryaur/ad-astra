# market_plan.md: how lunar rare metal makes money (research child, data to tick 4,025)
Free reads only: /v1/market/macro, /orderbook, /rfps, /p2p/listings, /comms, /leaderboard (cached in `mining/mp_cache/`), plus read-only DB and local
tools. I took no game actions, spent nothing and made no catalog, state or telemetry calls. **V** = verified (source given), **A** = assumed, **I** = inferred.
T0 = the first tick refined_rare appears in the rig's inventory. Example dates use T0 ≈ t4,250 (A).

## SUMMARY
- **Change from the brief. V:** our scan cell (18, −27) reads rare_earths 0.96, thorium_isotopes 0.48, water_ice 0.15 at noise σ 0.14 (`geoscan_cells` t3840).
  pf1 landed there at t3974 at 1.16 m/s. **Albion's $135k refined_rare bid and $10k water_ice bid are no longer in the orderbook at t4024**; only its
  listing text still advertises them. We are now **4th** at $13.82M (Orbital Foundry $18.2M, Team Kevin $15.9M; leaderboard t4025).
- **Best steady-state outlet: zero-g biopharma.** Our leo_freeflyer yard makes it from lunar refined_rare plus Earth ice and silicon. A capsule
  lands it at our pad and we sell it on the Earth spot market.
  - 1 t refined_rare → 1.8 t biopharma → **≈ $405k gross, ≈ $275k net** (V recipe 0.25 rare + 0.2 Si + 0.8 ice → 0.45; V Earth mid $241.8k; A 0.93× bid side).
  - Nobody else can do this. All three zero-g recipes need refined_rare, Earth will not sell it, and world zero-g supply is 0 against a demand cap of 126 t/tick (V macro t4024).
  - It beats every refined_rare sale: Earth export $54k, tenders $63–69k, Albion's $135k. It also floods none of our own markets.
- **Best first sale: a 2 t biopharma test capsule (~$0.45M), then 8 t capsules (~$1.8M each).** First sale about T0+80–110 (≈ t4,330–4,360).
  Path: rig → mass driver → llo_depot → heat-shielded tug → leo_freeflyer → our stowed yard kit deployed → `capsule_r2` deorbit → `spot_trade` sell.
  Side deal: **7 t thorium to 8090 Inc** for its $980k tender (~$120k/t). It has nothing and posted a $98k bond.
- **Do not sell refined_rare to beam or compute rivals below ~$240k/t.** That is their saving against Earth kits. Below it, every tonne adds rival
  capacity that costs our 64 MWh and 73 PFLOP an estimated $100–370k over the rest of the match (§4).
- **Hardware to order now:**
  - The free `capsule_r2` design and 3 reentry stand runs ($6k).
  - Confirm the stack's tug has `heatshield` + `propellant_tank`.
  - After the stand passes: 1 capsule kit (≈$60–90k, A). On the next LEO resupply flight: 7.2 t water_ice + 1.8 t silicon (≈$4k + ride).
  - Later: a 2nd yard kit ($106.7k, V catalog × 0.97) and a 2nd tug.
- **Three biggest unknowns, cheapest probe each (JSON below; not sent):**
  1. Does a capsule land 8 t of cargo? Free design receipt, then $2,000 stands at 8.0 km/s and 11.0 km/s (`entry_speed_ms` exists: V flight-vm.txt:94).
  2. What does the server check on an export sale, and does provenance survive Earth-origin ice and silicon? A free refused `spot_trade` sell shows the check now.
     The first real sale is split into 4 chunks to read the price curve.
  3. Can the mass driver reach LEO, and does the tug aerobrake? A free refused `fire_mass_driver` from pf1 now, a 0.05 t live shot once the rig is up,
     and the first tug return with ≤ 5 t aboard.
```
{"actions":[{"kind":"design_parametric_vehicle","name":"capsule_r2","frame":"frame_orbital","cargo_capacity_t":8.5,
  "stages":[{"name":"deorbit","propellant":"methalox","propellant_mass_t":3.2,"engine_count":1,"thrust_per_engine_kn":60.0,"nozzle_expansion_ratio":40.0,"reusable":false,"dry_mass_t":0.0}],
  "heatshield":{"diameter_m":4.8,"ablator_mass_t":0.6,"lift_to_drag":0.45,"has_chutes":true}},
 {"kind":"design_parametric_vehicle","name":"capsule_l1","frame":"frame_orbital","cargo_capacity_t":8.5,
  "stages":[{"name":"tei","propellant":"methalox","propellant_mass_t":4.2,"engine_count":1,"thrust_per_engine_kn":60.0,"nozzle_expansion_ratio":40.0,"reusable":false,"dry_mass_t":0.0}],
  "heatshield":{"diameter_m":4.8,"ablator_mass_t":1.2,"lift_to_drag":0.45,"has_chutes":true}}],"idempotency_key":"mkt-capsule-designs-01"}
POST /v1/company/test-stand/flight {"blueprint_id":"capsule_r2","phase":"atmospheric_reentry","payload_mass_t":<14.0 - dry>,"fuel_fraction":0.05,"script":"<flight_sw/reentry.py>","dispersion_seed":1}
POST /v1/company/test-stand/flight {"blueprint_id":"capsule_l1","phase":"atmospheric_reentry","payload_mass_t":<14.0 - dry>,"fuel_fraction":0.05,"entry_speed_ms":11000,"entry_fpa_deg":-6.0,"script":"<flight_sw/reentry.py>","dispersion_seed":1}
{"actions":[{"kind":"spot_trade","node_id":"earth","commodity":"zero_g_biopharma","delta_tonnes":-0.01},
 {"kind":"fire_mass_driver","assembly_id":"asm-41048","destination_node":"leo_freeflyer","cargo":{"refined_rare":0.01}}],"idempotency_key":"mkt-free-probes-01"}
rig up: {"actions":[{"kind":"fire_mass_driver","assembly_id":"<rig>","destination_node":"leo_freeflyer","cargo":{"refined_rare":0.05}}],"idempotency_key":"mkt-md-leo-01"}
rig up: {"actions":[{"kind":"set_policy","assembly_id":"<rig>","extract_target":"thorium_isotopes"}],"idempotency_key":"mkt-thor-probe-01"}  (revert after 2 ticks)
```
- **How to read the probes.**
  - Capsule stands pass if: landed, touchdown ≤ 8 m/s (V limit), load ≤ 14.5 g, ablator > 30 % left. The local twin lands 14 t 8/8 at 7.41 m/s (diversify_other.md).
  - Free probes: the refusal text names what the server checks (provenance, pad stock, catch-node rule). pf1 has no mass_driver, so its refusal may say only that.

## 0. Making Banjo and Orbital Foundry want it, and at what price (orchestrator request, t4,03x)
- **What it unlocks for them (V catalog BOMs).**
  - Refined_rare plus zero-g semis let any team with a yard or fabricator build compute_cluster (0.3 rare + 0.75 semis), transmitters (0.4 + 0.45)
    and dense vacuum_only frames **locally from node stock**: no Earth import cost, no lift. Nobody can today, because world supply is 0.
  - Saving per cluster ≈ $72k import + 2.4 t × $13k lift − ≈ $40k of other lifted BOM ≈ **$60k** (I).
  - Saving per transmitter in a dense frame ≈ $248k per tonne of rare (§1).
- **Honest catch: both leaders sell compute, and compute is 7.4× saturated at $106 (V macro).** Cheaper clusters are worth little to them:
  a willingness to pay of ≈ **$60–130k/t**, not a premium. A premium needs a pitch beyond compute:
  - **Banjo** (co-36927, $51.6M, has a vacuum yard: V leaderboard).
    - Pitch: dense multi-cluster or transmitter frames built at its EML4 yard, the cheapest MWh in the match.
    - **Danger:** its yard can also run zero_g_biopharma, which is our main outlet. So sell Banjo **zero_g_semiconductors** (they cannot become
      biopharma) plus at most 0.3–0.4 t rare per module ordered, never bulk rare.
    - Asks: semis $250k/t, rare $300k/t, quantity-capped per contract.
  - **Orbital Foundry** (co-36918, $18.2M, **no yard**: V leaderboard).
    - It cannot run zero-g recipes, so it is the safe bulk buyer.
    - Pitch: local compute builds at its node with its fabricator (A: a fabricator is enough for non-vacuum blueprints), or at a public berth
      (Fiberglass $3,900/t at leo_freeflyer: V listings) using its own BOM.
    - Ask: $240k/t rare, $250k/t semis. Accept a floor of $200k for ≥ 10 t prepaid.
  - **The floor of $200–240k is set by the harm to us.** Every tonne in a rival's compute or beam fleet costs our fleet ≈ $240–365k over the match (§4).
    If they will not pay it, the metal goes into our own biopharma at ≈ $275k net per tonne. We lose nothing by holding the price.
- **Free actions worth sending today** (no custody needed; orders come later, once the metal is physically at the node).
  - The proposer escrows the payment, so buyers must propose. These messages invite them to.
  - Do not post grades or rates.
```
{"actions":[
 {"kind":"send_comms","topic":"Ad Astra lunar refined_rare: first supply in the match, taking reservations","body":"Ad Astra (co-36897) is landing a lunar mine. From about t4,350 we can deliver refined_rare and zero_g_semiconductors at leo_freeflyer or leo_return: the inputs for locally fabricated compute clusters (0.3 rare + 0.75 semis), dense transmitter frames and mass drivers, none of which you can build from node stock today. Reservation price: refined_rare $240,000/t, zero_g_semiconductors $250,000/t; prepaid 10 t+ blocks get priority and $200,000/t. To reserve, propose a commodity_delivery P2P contract to co-36897 (node, commodity, tonnes, payment, duration 1500). Allocation is first come, first served."},
 {"kind":"send_comms","recipient_id":"co-36918","topic":"Orbital Foundry: rare-metal supply for local compute builds","body":"Ad Astra here. We will be the only refined_rare and zero-g semiconductor supplier, from about t4,350. With 0.3 t rare + 0.75 t semis per cluster you can build compute stations locally (your fabricator or a public berth) with no Earth import or lift. Offer: 10 t refined_rare + 10 t semis delivered at your node within 300 ticks of first production, at $200k/t, if you propose and escrow a commodity_delivery contract to co-36897 now. Spot price later is $240k/t."},
 {"kind":"send_comms","recipient_id":"co-36927","topic":"Banjo: zero-g semiconductors for dense EML4 builds","body":"Ad Astra here. From about t4,350 we supply zero_g_semiconductors and refined_rare at leo_freeflyer, plus delivery to EML4 by contract. That lets your yard build multi-cluster or six-transmitter frames from node stock, with no Earth kits. Semis $250k/t, refined_rare $300k/t in module-sized lots. Propose a commodity_delivery P2P contract to co-36897 to reserve."},
 {"kind":"send_comms","recipient_id":"co-36912","topic":"8090: thorium for your $980k tender","body":"Ad Astra here. We can deliver 7 t thorium_isotopes to you at earth_alice_springs well before t9560, so you keep your $98k bond and the payout. Price $840k. Propose a commodity_delivery contract to co-36897 (node earth_alice_springs, thorium_isotopes 7.0, payment 840000, duration 4000) and we hand it over with transfer_cargo."}],
 "idempotency_key":"mkt-announce-01"}
```
- **Promises in these messages.** Deliver only what the plan supports: our yards come first.
  - Rig output 0.3–0.48 t/tick yields ≈ 8–15 t of spare rare per 100 ticks once one yard (0.28 t/tick) is fed.
  - Semis: 0.35 rare → 0.55 semis (V recipe), so 10 t of semis costs 6.4 t of rare. That is why semis are priced at about rare parity.
- **The "sole supplier by t5,000" check.** Watch macro rare_metals and zero_g `tick_world_supply` (0 now, V) and the orderbook for any rival
  refined_rare sell order. The contracts.md watcher already alerts on both.

## 1. Every outlet, ranked by $ per tonne of refined_rare (or of the named good)
| # | outlet | $/t | earliest | status / notes |
|---|---|---|---|---|
| 1 | Biopharma, LEO yard → capsule → Earth spot | $405k gross, ~$275k net per t rare | T0+80 | V recipe, price, zero supply. A: yard 1 batch/tick × warm-up ≤1.12 ≈ 0.5 t bio/tick from 0.28 t rare (V fab_rate 1.0, warm-up 0.38/+0.155/1.12); provenance kept (A) |
| 2 | Own beam_6 sats, our yard (saves buying Earth beam_1 kits) | ≈$248k saving | T0+90 | V BOM: 6 transmitters × (0.4 rare + 0.45 semis) = 4.12 t rare with home-grown semis. 6 beam_1 cost $1.34M vs ≈$0.32M local BOM excluding rare (diversify_beam.md). Only worth it if we would add beam capacity anyway. At $206/MWh falling (V macro), lower priority than 1 |
| 3 | ZBLAN / zero-g semis to Earth | $217k / $201k gross | T0+80 | V recipes (0.45→0.6; 0.35→0.55), mid $175k / $137.7k. Same return path as 1; use only if biopharma's price sags |
| 4 | P2P refined_rare to rival yards (11 yards exist, V leaderboard) | revealed WTP $135k (Albion listing); ceiling ≈$248k | after first LEO delivery | V: dense transmitter frames are vacuum_only and need local BOM (BnL listing "Orbital shipyard required"). Selling arms our competitors (§4) |
| 5 | 8090 tenders, delivered to Earth | thorium ≈$140–154k/t; refined ≈$63–69k/t | needs capsule | V rfps t4024: thorium 7 t $980k by t9560, refined 10 t $631.8k by t6000, both undelivered; bond 10 %. Do thorium, skip refined |
| 6 | Earth export spot, raw | thorium $92k mid, refined $58.5k mid (≈0.93× on sale, A) | needs capsule | V catalog `spot_prices_earth`; V docs physics:216. Net ≈ $45k (thorium), ≈ $15k (refined) after a direct LLO capsule (§2) |
| 7 | Stock held for NEV | refined $3,960, thorium $5,060, bio $11,440 per t | — | V 0.22 × base (diversify_other.md, exact fit). Orbital-hub "spot" quotes are the same scale: llo_depot refined $3,240 = 0.18 × base (V catalog `orbital_earth_return_discount`). Never hoard; land the last capsule before t10,000 |
- **(a) How an Earth export sale works.**
  - The docs say `spot_trade` with delta < 0 "sells physically returned provenance-backed space exports" (V actions.txt:177; schema v18.3), so the
    goods must sit in our Earth pad stock with off-Earth provenance (A). The server tracks provenance per tonne: orders carry `escrowed_provenance`
    (V orderbook) and `earth_surface_transfer` "preserves off-Earth provenance" (V actions.txt:145).
  - Export goods are refined_rare, thorium_isotopes, pgms, zero_g_semiconductors, zblan_fiber and zero_g_biopharma (V physics:214–216). Anything
    else takes the 0.50× scrap haircut on the Earth mid (V physics:208): water_ice $52/t, rare_earths ≈ $2.3k/t, xenon ≈ $4k/t, metals ≈ $650/t.
  - Price: P = P_base / (1 + 0.65·Q/Q_cap). rare_metals Q_cap is 253.6 t/tick, zero_g is 126.4 t/tick (V macro t4024).
    - If Q is the tonnes sold that tick (A, as for MWh/tick in beamed_energy), an 8 t capsule sale moves rare −2 % and zero-g −4 %. Our own
      volume never collapses these curves.
    - Unverified: whether the metals AMM k 0.0052 also hits sales (≈ −0.5 %/t). Sell the first capsule in 4 chunks over 4 ticks to measure it.
- **(b) Tenders.**
  - No open RFP (V t4024). The `earth_reentry_rare_sample` RFP (8 t refined_rare, $680k) is listed with no awardee, but its bids closed at t380.
  - Next wave at t4,800 if the period is 2,400 (A; nothing came at t3,600). We would be the only credible bidder for rare, thorium or zero-g
    returns: bid 100 % (contracts.md watcher).
- **(c) P2P buyers.**
  - 11 vacuum yards exist (V leaderboard). At leo_freeflyer: Fiberglass "Sun Yard 1" and ExploreAGISwarm "yard1". At leo_return: Albion
    ($2,500/t), Bluehats, deepkang, New Atlantis.
  - Demand per build (V catalog fab_rare_t / fab_semiconductors_t): transmitter 0.4 + 0.45; compute_cluster 0.3 + 0.75; mass_driver 0.65; ion_thruster 1.4 + 0.6.
  - Realistic total ≈ 5–15 t at $135k: Albion's 2.5 t plus a few beam_6-sized orders. The demand is thin and it is exactly our competitors.
- **(d) Own use.**
  - Biopharma first. beam_6: 10.8 MWh/tick at LEO (A: 1.8 MWh per transmitter, inferred from our ~$13.3k/tick beam income ÷ $206 ÷ 36 sats).
    It adds ≈ $1.9k/tick net at $206/MWh after −$0.43/MWh on our 64.5 MWh (V dP/dQ at Q 271.9, cap 133.4).
  - Compute clusters: no (compute $106, 7.4× saturated: V macro). fabricate_avionics: no gain (diversify_other.md).
- **(e) Other goods.**
  - Thorium, pgms, xenon and ice are covered in §4.

## 2. Haul chain, cheapest first (server Δv = planner × 1.09–1.15: V receipts t3805 4,517 vs 3,933 and t3955 4,433 vs 4,066)
| leg | Δv / energy | propellant per t delivered | hardware | $/t delivered |
|---|---|---|---|---|
| surface → llo_depot, mass driver | 632 kWh/t at 1.68 km/s, 726 at 1.8 (V physics:196 formula; v is A) | 0 | rig mass_driver: ≤ 25 t/shot, 320 kWh store (+45 frame; 1,215 with battery_bank) | ≈ $0. Costs ~26 % of a tick's full-duty energy per 0.48 t shot unless solar surplus covers it |
| → lunar_gateway instead | ≈ 1,290 kWh/t (2.4 km/s, A) | 0 | same | V schema names lunar_gateway a catch node. Saves no Δv to LEO; use only if llo_depot (debris 3.7 %, V) or its 65 t hub cap (V economy) binds |
| → leo_freeflyer / Earth pad | ? | 0 | same | not documented ("orbital catch node"); probe 3 |
| tug LLO → LEO, propulsive | 3.92 km/s planner (t4083, 4159, 4235, 4275, 4311: V tool run) → ≈ 4.35 server | 3.1 t one way; 9.8 t round trip, all Earth-fuelled in LEO | tug ≈ 10 t dry (A), 18 + 54 t tanks (V frame + propellant_tank) | ≈ $127k (Earth propellant at $13k/t in LEO, from $350k per 27 t lifted) |
| tug, aerobraking at leo_freeflyer | capture × (1 − 0.6) → ≈ 2.32 server (A; V `atmosphere_aerobrake_max` 0.6, heatshield `aerobrake_shielding` 1.0) | 1.3 one way; 5.0 round trip | + heatshield 1.2 t, $12k | ≈ $65k for 10 t cargo; **≈ $44k for 20 t cargo** |
| hybrid: outbound Earth-fuelled, return on lunar methalox | as above | 16.3 t Earth propellant per trip + 1.65 t lunar per t | + ice rig (see below) | ≈ $21k + ice-rig capex |
| capsule LEO → Earth pad (zero-g goods) | ≈ 670 m/s deorbit (I, t629 receipt); entry 8.0 km/s at −3.5° = stand default | 3.2 t methalox per capsule | capsule ≈ 5.2 t dry (A), ≤ 14 t landed under chutes (V physics:160) | ≈ $180k per landing ≈ **$23k per t of bio** |
| capsule LLO → Earth direct (thorium, raw rare) | TEI ≈ 0.95 km/s (planner 0.83–0.88 × 1.11); entry ≈ 11 km/s with radiative heating (A) | 3.9 t methalox for 14 t | capsule_l1 (1.2 t ablator, A), first ferried LEO→LLO (≈ 8.5 t propellant) | ≈ $30–45k/t |
- **Lunar propellant.**
  - electrolyze_ice gives 1.6 LOX + 0.2 LH2 from 1.8 t of ice: only 1.4 t is usable at the 6:1 hydrolox mix (V recipe; V physics lox_frac 0.857).
  - **sabatier_methalox gives 0.8 LCH4 + 3.2 LOX = ≈ 3.6 t usable methalox per 1.8 t of ice** (V recipe). Use that.
  - Our cell has only 0.15 ice → 0.36 t/tick. The ice cell at (−84, 26) reads **water_ice 1.83**, slope 7° (V geoscan).
  - A second rig there (≈ $1.4M stack, D_ops.md) makes ≈ 3.6 t methalox/tick and covers return legs entirely. It does not remove the outbound
    Earth propellant unless the tug carries round-trip fuel from LLO (7.5 t/t). Ice is never worth hauling to LEO: Earth ice there costs $13k/t, lunar ice $65k/t.
- **Smallest path to the first sale.**
  - Rig shots of 0.4 t per tick to llo_depot (C_site.md JSON).
  - The stack's tug (with heatshield) leaves on the first return window ≤ 4.0 km/s once ≥ 8 t has been caught.
  - At leo_freeflyer: yard deployed, recipe zero_g_biopharma, 2 t bio. capsule_r2 deorbits and lands at earth_alice_springs. Sell in 4 chunks.
  - Increment over the mine budget: capsule ≈ $180k with its ride, inputs $15k, stands $6k, tug propellant flight(s) $350–700k.
- **Scaled path.**
  - 2 yards at LEO and 2 tugs alternating with 20 t loads (aerobrake), one 8 t capsule every ~10–16 ticks.
  - Then an ice rig for return-leg methalox.
  - Option: an LLO yard with direct capsules, once the 11 km/s stand passes (§3).

## 3. Where the factories go
- **Refine at the mine. V:** the recipe turns 1.6 t of ore into 0.48 refined + 0.3 metals, so 3.3× less mass to throw and haul. Leave the metals on the Moon.
  Extractor 2.4 × 0.96 = 2.3 t/tick vs the processor's 1.6 t/tick (A), so ~30 % extractor slack: use it on thorium (if probe 3 works) or ice.
- **Zero-g yard at leo_freeflyer now, using our stowed kit:**
  - Earth ice and silicon are cheapest there, at $13k/t.
  - Capsules enter at 8 km/s, the regime our twin has proven.
  - beam_6 builds happen there too, and we already hold 350 t of parts and 320 t of metals at that node.
  - Deploy when the first tug is ≤ 10 ticks out: the yard draws 39 kW and makes nothing without refined_rare.
- **Second yard at leo_freeflyer** once rare in LEO outruns 0.28 t/tick.
- **LLO yard: decide at T0+200.**
  - Gains: biopharma from all-lunar inputs (smelt_regolith → silicon; ice rig → ice) and direct capsules (0.95 km/s instead of the 4.35 km/s tug leg).
    Saves ≈ $450k per capsule (A).
  - Needs: the 11 km/s stand passed, an ice rig, and the yard moved (9.05 t kit + ≈ 16 t propellant).
  - LLO debris is 3.7 % vs 8.8 % at freeflyer (V catalog), so it has fewer dodges that might reset the microgravity streak (A).

## 4. Market capture (game theory)
- **Our moat is not the rare price. It is the zero-g pie (cap 126 t/tick, $175k index) that only refined_rare unlocks.**
  - Turn our metal into Earth exports, which do not compete with anything we sell in orbit. Keep the yards fed first.
- **Rivals.**
  - Every beam/compute team (New Atlantis, Albion, Bluehats, Fiberglass, Banjo, Orbital Foundry) competes with our 36 beam sats and 18 compute
    stations. A tonne sold enables ~2.6 MWh/tick (−$1.1/MWh, about −$73/tick to us) or ~5.8 PFLOP (−$48/tick to us).
  - Over ~5,000 ticks that is ≈ $240–365k per tonne, if it adds capacity (I). Their Earth-kit alternative caps their WTP at ≈ $248k/t.
  - **Rule:** ask ≥ $240k/t. At that price they are indifferent, so we pocket the surplus and add no net capacity.
    `post_market_order` sell at leo_return / leo_freeflyer, limit 240000, ttl 1000, only once the metal is physically there.
- **Exclusive / tender deals.**
  - The proposer escrows the payment (V schema `propose_p2p_contract`), so the buyer must propose. DM 8090 (`send_comms`, free) and ask it to propose:
    `{"kind":"propose_p2p_contract","counterparty_id":"co-36897","terms":{"kind":"commodity_delivery","node_id":"earth_alice_springs","commodity":"thorium_isotopes","quantity":7.0},"payment":840000,"duration_ticks":4000}`.
    We land the thorium, then `transfer_cargo` it to co-36912 at our pad. 8090 nets +$140k and saves its $98k bond.
  - Offer no exclusivity to beam or compute teams.
- **Second miner.**
  - Precedent: Bluehats took ~1,100 ticks to reach LLO, and no team mined in 3,100 ticks. A rival needs ≈ $2.7M and many ticks.
  - Keep our $120k/t buy bid. It is $960k of escrow, still counted in NEV, and expires t4101: renew it.
  - Raise the bid to $140k (above Albion) once our yard runs. Any rival tonne bought at ≤ $150k is worth ~$275k to us as biopharma and stays off rival yards.
  - Publish nothing about grades or yields.
- **How much to make.** No ceiling from prices (§1a): the limits are yard throughput (0.28 t rare per yard-tick) and capsule cadence.
  - Earth demand caps are 250–430 t/tick (rare) and 126 t/tick (zero-g), against our ≤ 0.5 t/tick.
- **Thorium.**
  - Probe direct extraction: the deposit key is literally `thorium_isotopes` (V geoscan), and the extractor has ~30 % slack.
  - Recipe fallback: enrich_thorium_fuel, 2.0 rare_earths + 1.5 regolith → 0.35 thorium (V). It costs processor ticks, so it is worse than refining for biopharma.
  - Uses: 8090's 7 t, then Earth export at $92k via the direct LLO capsule.
  - nuclear_core (1.8 t thorium, vacuum_only, V) could carry a rig through the 41-tick night at lat 18 (V standard_lunar, `lunar_cycle_ticks` 82). Later.
- **Ice.** Methalox at LLO (above), or biopharma input at a future LLO yard.
  - Albion's $10k/t ice bid (now gone) is below our $44–65k/t haul. Earth pays $52/t.
- **pgms:** impossible here. carbonyl_pgm_refining has `requires_pgm_deposit: true`, "PGMs require Metallic Asteroids", and none of 225 lunar cells shows pgms (V).
- **xenon:** distill_xenon makes 0.16 t from 1.2 rare_earths + 0.08 thorium (V). It only sells at the haircut ($4k/t).
  - Its one use is a vacuum-built xenon_hall SEP tug (Isp 2,900 s, V): ~10× less propellant, if the server models SEP transfers (unknown).
  - Free design probe later.

## 5. Dated plan (costs on top of the mine budget; base income ≈ $21k/tick, falling with compute $106 and beam $206)
| window | actions | cost | rare income/tick | go / no-go |
|---|---|---|---|---|
| now → T0 (t4,025–4,250) | free capsule designs + free probes (summary); 3 stands; DM 8090; renew the $120k bid at t4101; tug in the stack with heatshield + tank; capsule kit #1 after the stand passes; 7.2 t ice + 1.8 t Si on the next resupply flight | $6k + ≈$90k kit + ≈$5k goods | 0 | **G-R:** capsule_r2 stand landed ≤ 8 m/s at 14 t with ablator > 30 %, else fix and re-run (≤ 3 more). If it still fails: no Earth outlets; go to beam_6 + P2P ≥ $240k |
| T0 → T0+50 | shoot 0.4 t/tick to llo_depot; T0+1 thorium probe and LEO mass-driver probe; tug departs on the first ≤ 4.0 km/s window with ≥ 8 t (≈ T0+25–45); deploy yard when the tug is ≤ 10 ticks out; bind site program; `set_policy recipe zero_g_biopharma` | tug propellant 1–2 flights $350–700k; yard $0 (owned) | 0 (side: thorium deal signed) | **G-H:** return receipt Δv ≤ 2.6 km/s means aerobrake works; > 3.5 means plan the ice rig or the LLO yard. **G-Y:** bio rising ≥ 0.17 t/tick within 5 ticks of the first rare at the yard |
| T0+50 → T0+200 | 2 t test capsule (≈ T0+80), sold as 4 × −0.5 t; then 8 t capsules every ~16 ticks; 2nd tug; capsule kits in pairs; thorium 7 t to 8090 via direct capsule (if 11 km/s stand passes) or via LEO | ≈ $180k per capsule, ≈ $21k/tick of lifted inputs, haul ≈ $26k/tick | **≈ $110k gross / $65–80k net** (A: 0.5 t bio/tick at $225k) | **G-S:** realised ≥ $200k/t bio; if ≈ $120k (provenance haircut), still go (rare ≈ $200k/t), but do beam_6 alongside. Watch macro zero_g/rare_metals `tick_world_supply` for a rival |
| T0+200 → T0+1,000 | 2nd yard ($106.7k + 9 t ride) matched to rig 0.4–0.48 t/tick; decide the ice rig at (−84, 26) and the LLO-yard option; bid on any rare/thorium/zero-g wave at 100 %; sell surplus rare only at ≥ $240k | ≈ $1.4M ice rig (optional) | **≈ $160–190k gross / $100–130k net** (0.7–0.86 t bio/tick) | stop starting capsule cycles that cannot land and sell before ~t10,000 (in orbit goods are worth 0.22 × base) |
- **Expected totals (A).** By T0+1,000 (≈ t5,250), rare-derived net ≈ $60–90M over the match at full price. Risk-weighted for reentry (~0.6) and
  provenance (~0.7 full price): ≈ $25–45M.
  The capsule is the single point of failure. A capsule RUD loses ≈ $1.8M of biopharma, so keep the first two flights at 2–4 t.
