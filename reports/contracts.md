# contracts.md — income that does not depend on the compute price (data to tick ~3290)

**Verdict.** Contracts and services will not replace compute income. In 3,290 ticks the whole 66-team market has paid
one RFP ($218k), three data sales (~$490) and $62k of dish fees. No RFP is open (all ten are closed) and nothing is worth
pre-positioning. Worth doing: be ready to bid in the ~6-minute window of the next wave; post one free parts sell order.
Disclosure: no game actions, no spend, no metered endpoints; free GETs only. **V** = read from server or logs, **A** = assumed, **I** = inferred.

## 1. RFP mechanics
The docs say only "sealed reverse-auction bid (35%..100% of ceiling), escrows 10% bond"; the rest is from live `/v1/rfps` rows.
- **Kinds seen (V):** `sustained_power` (`min_kw`, `sustain_ticks`), `comms_coverage` (`min_bandwidth`, `sustain_ticks`),
  `commodity_delivery` (`commodity`, `quantity`), `body_survey` (`min_nodes_surveyed`); each has a `target_node`.
- **Bid (V):** `submit_rfp_bid {rfp_id, ask_payout}`, ask 0.35–1.00 × `payout`. Rival bids are hidden while the window
  is open; `bid_count` and `my_bid` are visible. No asset is checked (I: co-36912 bid on 10 t refined_rare with none).
- **Bond (V):** 10% of the *ask* (co-36912: $98,000 on $980,000; $63,180 on $631,800); reads 0 for Bluehats after delivery.
- **Scoring (V/A):** `effective_score` = ask / 0.955 on all three bids, every bidder at reliability 0.85. Fits
  ask / (0.7 + 0.3 × reliability) (A). Lowest score wins; up to `max_winners`, each paid its own ask (V).
- **Reliability (V):** 0.85 + 0.035 per completed contract (Bluehats 1 → 0.885, Banjo 3 → 0.955), ≈ 1.1% score edge each.
- **Delivery (V/A):** `awarded_bidders` = award, `winners` = delivered; leaderboard `rfp_wins` counts deliveries only
  (co-36912: two awards, `rfp_wins` 0). SLA kinds need ≥ `min_bandwidth` / `min_kw` at `target_node` for `sustain_ticks`
  before `deadline_tick` (A: consecutive vs cumulative is undocumented). Bluehats was awarded at t310 and its `rfp_wins`
  went 0 → 1 between t2756 and t2976, after its fleet was wrecked at t1766–1955: the clock runs only while the asset is
  up, and that RFP *is* delivered (correcting the teammate's note). Lump sum vs per-tick pay: **not verifiable**.
- **Default (A):** undocumented; `contracts_defaulted` and `penalties` are 0 for all teams. Assume bond lost, reliability down.
- **Consortiums (V schema):** `propose_consortium {title, legs[], target_rfp_id?, sponsor_bounty? (0), duration_ticks? (1200)}`;
  leg kinds `commodity_delivery | sustained_power | relay_coverage | body_survey`, `share_bps` summing to 10,000;
  partners `claim_consortium_leg`. None has ever existed.

## 2. History and timing (V: `/v1/rfps` t2974 and t3287, `runs/intel.jsonl` t587–3196, cache t874)
| id | requirement | target | ceiling | release → bid close | deliver by | max win | bids | result |
|---|---|---|---|---|---|---|---|---|
| leo_constellation_telemetry_sla | comms ≥120 bw, 180 t | **leo_return** | $225,000 | 180 → 310 | 5780 | 2 | 1 | Bluehats $218,000, delivered |
| crater_night_power_sla | power ≥65 kW, 180 t | shackleton_crater | $285,000 | 200 → 340 | 6200 | 1 | 0 | — |
| earth_reentry_rare_sample | 8 t refined_rare | earth | $680,000 | 240 → 380 | 7440 | 2 | 0 | — |
| farside_comms_sla | comms ≥100 bw, 240 t | farside_relay | $260,000 | 360 → 510 | 6760 | 1 | 0 | — |
| hera_apophis_nea_survey | survey 3 nodes | none | $380,000 | 420 → 580 | 8020 | 2 | 0 | — |
| zero_g_semiconductor_return | 6 t zero-g semis | earth | $920,000 | 480 → 640 | 8880 | 2 | 0 | — |
| mars_jezero_comms_sla | comms ≥115 bw, 220 t | low_mars_orbit | $460,000 | 720 → 900 | 8920 | 1 | 0 | — |
| metallic_nea_thorium_return | 7 t thorium | earth | $980,000 | 960 → 1160 | 9560 | 1 | 1 | co-36912 $980,000, undelivered |
| psyche_pgm_return | 10 t pgms | earth | $1,250,000 | 1200 → 1400 | 10000 | 1 | 0 | — |
| **wave_rfp_2400** | 10 t refined_rare | earth | $789,750 | 2400 → 2550 | 6000 | 2 | 1 | co-36912 $631,800 (80%), undelivered |
- **The wave's bid window was 150 ticks = 6 min 15 s real time** (2.5 s/tick, `/v1/health`). It did not close after one
  tick: co-36912 *bid* at t2401, one tick after release (an automatic bidder). All windows are 130–200 ticks
  (5.4–8.3 min); delivery deadlines are 3,600–8,800 ticks later.
- Cadence: nine scripted releases at t180–1200, then one wave at t2400. Next is t3600 if the period is 1,200, t4800 if
  2,400 (A, one data point). Seven of ten drew no bid, three exactly one; none was contested. **Open now: nothing.**

## 3. Kinds that could recur at a LEO node: what wins, cost, EV
No asset is checked at bid time and deadlines are thousands of ticks out, so **the order is bid → build → fly, not
pre-position**. Lift = $285k / 23.6 t = $12.1k/t to leo_freeflyer; only ~11 t reaches leo_return.
| kind, node | winning asset | cost if we win | do existing stations qualify? | EV |
|---|---|---|---|---|
| comms_coverage, leo_freeflyer | one `comms_relay` (125 bw) | 8th module on the next compute kit: $17.5k + 0.9 t ≈ **$28k**; stand-alone `frame_orbital + comms_relay + solar_array + radiator`: $73.7k + 5.75 t ≈ **$143k** | no; yes with one module on a future station | ask 95% of $225k = $214k → **+$70k to +$185k if it appears**; chance ~0.2 before the end → ≈ +$15–35k, nothing up front |
| comms_coverage, leo_return | same relay, own flight | $73.7k + $285k = **$359k** | no, nothing of ours is there | **negative** below a ~$450k ceiling; Bluehats has relays there |
| sustained_power, LEO node | `frame_orbital + 2 solar_array + power_beamer + radiator` (≈130 kW net) | $95k + 7.5 t ≈ **$186k** | unknown (is station solar "kW at node"? undocumented) | template $285k → ≈ +$85k if it appears; seen only at Shackleton |
| delivery of parts, metals, propellant to a LEO node | leo_freeflyer stock or a lift | $12–16k/t | yes for parts, metals | no such template seen |
| delivery to earth; body_survey | mine or yard + reentry capsule; sensor craft | — | no | closed for us |
- Default risk on a comms SLA: bond $21k × ~0.1 ≈ −$2k. Pre-positioning a relay now: 0.2 × 0.7 × $214k − $28k ≈ +$2k. Do not.

## 4. Services: is there any demand? No.
- **Orderbook (V, t2976, t3210, t3290):** no rival has ever posted a bid; `recent_trades` empty at every read. Starbound's
  asks (parts 30.1 t @ $3,990, metals 18.8 t @ $1,850 at leo_freeflyer) expired unfilled at t3243. Now: only our three
  bids, and New Atlantis selling parts 14.1 t @ $5,200 and metals 23.5 t @ $2,100 at sso_polar. **Nobody offers parts
  at leo_freeflyer any more.**
- **Comms (V):** only Starbound and Banjo adverts. Nobody asks for parts, repair, power or lift.
- **P2P contracts (V):** ours none. World `contracts_completed`: Bluehats 1 (its RFP), Banjo 3, and co-36918, co-36951,
  co-37400 one each (I: Banjo's buyers). 49 listings, three sales; Starbound's rideshare ($26k/t, since t2017) sold none.
- **`utility_revenue`, all teams, whole match (V):** BnL $23.6k, Bluehats $15.9k, deepkang $10.2k, Fiberglass $5.9k,
  Team Kevin $3.9k, ancientscience $2.4k, 8090 $0.5k = **$62k ≈ $20/tick for the world**.
  - **Bluehats' source (I):** its listings sell "dish peering $45/pass" and "$40/cmd relay"; its total moved in steps of
    $180/$540/$720, later $40/$80, and is frozen at $15,900 since t1286. Every other earner moves in multiples of its
    own per-pass fee (Kevin $39, BnL $35, Fiberglass $30/$29, deepkang $25). So it is **automatic dish/relay peering
    fees**, not power or berths. Not price-driven: over t2976–3210 Kevin ($39) took +$1,572, deepkang ($25) $0.
- **`public_utilities` tariffs (V):** Bluehats shipyards at leo_return and llo_depot $5,500/t, power $0.35/kWh, relay
  $40/cmd; deepkang `svc1_station` at leo_return $3,500/t. Berths were undercut 36% with no visible taker; power at
  $0.35/kWh costs a cluster $544/tick against ~$750 revenue; Bluehats' revenue has not moved in 2,000 ticks.
  **No paying demand for orbital power, berths or relay.**
- **Repair for rivals:** no action repairs another company's assembly; it can only mean selling parts at the node.

**Worth posting (free, cannot hurt us):** a parts ask at our full lifted replacement cost. We are now the only possible
seller at leo_freeflyer. It locks 10 t of 110 t; a fill pays $159k and is replaced by lift at the same price.
```
{"actions":[{"kind":"post_market_order","node_id":"leo_freeflyer","commodity":"structural_parts","side":"sell",
 "limit_price":16000,"quantity":10,"ttl_ticks":1000}],"idempotency_key":"svc-parts-ask-01"}
```
Optional, ≈ $5–10/tick: open our dish to peering with the pad priced out (A: sharing does not cut our own link):
`{"kind":"set_earth_pad_tariff","spaceport_id":"earth_alice_springs","public_access":true,"launch_fee_usd":250000,"dish_peering_fee_usd":30}`
Not worth it: power/relay tariffs (we own neither module), listings, rideshare, selling metals, licensing our program.

## 5. How the gainers earn (V: leaderboard t2976 → t3210; rivals' compute and beam revenue are redacted to 0)
| team | NEV | gain/tick | off-Earth assets | contracts / rfp wins / utility |
|---|---|---|---|---|
| Banjo co-36927 | $42.45M | +$18.1k | $3.74M, flat | 3 / 0 / $0 |
| Ad Astra (us) | $8.05M | +$7.7k | $1.73M | 0 / 0 / $0 |
| New Atlantis co-37003 | $7.09M | +$9.3k net of capex; +$12.2k when not building | $5.79M ($0 at t1982, $3.27M at t2884) | 0 / 0 / $0, shipyard |
| UAV co-38275 | $4.33M | +$5.6k | $3.72M | 0 / 0 / $0 |
| Orbital Foundry co-36918 | $4.78M | +$5.5k | $6.13M | 1 / 0 / $0 |
- **Contracts cannot be the source for anyone.** An RFP pays once; a P2P contract only moves cash between teams. Banjo
  has `rfp_wins` 0, `consortium_wins` 0, `utility_revenue` 0; its three contracts are ~$490 of data sales (orchestrator).
- Banjo's rate tracks the compute market: ~$35k/tick at t1183–1553 ($5.3M assets, price ~$220); ~$19k at t1926–2166
  ($1.84M, ~$440) after losing $3.8M of assets at t1819–1901; $18.1k now ($3.74M, $167). It is falling like ours.
- **New Atlantis (I):** spent ~$4M from the idle baseline, deployed a vacuum shipyard, and added assets in steps at
  t2756, t2806, t2884 and since. It sells parts and metals at sso_polar, so that is its node. World beamed-energy supply
  stepped at the same ticks (9.7 → 36 → 53 → 61–72 MWh, 77 now) and its income held at $12.1–12.5k/tick over
  t2912–3040 while the compute price fell 9%. Best fit: **mostly beamed energy** (~34 MWh × ~$360), possibly some
  compute. It is $0.96M behind us and closing at $1.6–4.5k/tick: it passes us in roughly 200–600 ticks.
- World revenue now: compute 424.8 PFLOP × $167.3 = $71k/tick; beamed energy 77 MWh × $346 = $26.6k/tick (the real alternative).

## 6. Ranked recommendation
1. **Bid readiness (free; the only real upside here).** On `ALERT ... NEW BIDDABLE REACHABLE RFP` in
   `runs/swarm/rfp_watch.log`, send ≥ 5 ticks before `bid_deadline_tick`:
```
{"actions":[{"kind":"submit_rfp_bid","rfp_id":"<id from the alert>","ask_payout":<ask>}],"idempotency_key":"rfp-<id>-01"}
```
   - A ready bid needs only the `rfp_id`, an ask within 0.35–1.00 × ceiling, and free cash of 10% of the ask. Ask 100%
     if `bid_count` < `max_winners` at the `ALERT CLOSING` line (≤ 40 ticks left), else 85%. Revising a bid is untested.
   - Bid on: comms at leo_freeflyer (ceiling ≥ $160k), power at a LEO node (≥ $230k), delivery of parts, metals or
     propellant to a LEO node. Skip leo_return comms below $450k. After an award, register `compute_cluster,
     4 × solar_array, 2 × radiator, comms_relay` (8 slots) and fly it on the next scheduled flight.
2. **Post the 10 t parts ask at $16,000** (free; probably never fills). Optional: the dish tariff; one $20 data purchase.
   **Next flight: pre-position nothing for contracts.**
3. **Watch for** (all in the watcher): `wave_rfp_*`; a sell order for refined_rare, rare_earths, zero_g_semiconductors
   or water_ice; any rival buy order; a consortium leg; comms asking for something.

## 7. Watcher
`tools/rfp_watch.py` (httpx, GET only) polls `/v1/rfps`, `/v1/market/orderbook`, `/v1/comms` every 20 s = 8 ticks and
rewrites `runs/swarm/rfp_watch.json`. `rfp_watch.log` gets `ALERT` for a new biddable reachable RFP (again as `ALERT
CLOSING` at ≤ 40 ticks), a rare-material sell order, any rival buy order, a claimable consortium leg and comms asking
for something; `INFO` for the rest. Running since t3143; first write confirmed.
