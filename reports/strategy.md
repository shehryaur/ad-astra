# strategy.md — NEV / game-theory strategist (data to tick ~1460; also covers the failed market.md scope)

**Verdict.** About 8,600 ticks remain, so survival decides everything; price and payback are second-order. A compute
station that holds health to the end is worth +$4–5M even at half today's price. `station-v3b-1` is not holding:
health 1.00 (t1275) → 0.74 (t1460), and the repair I proposed as the deciding test was run at t1432 and **refused**:
"off-Earth repair at 'leo_freeflyer' requires co-located robotic capability (Fabricator, ShipyardCore, or FrameMobile rover)".
Unrepaired, launch 6 returns about $340k on $474k. So the only launch worth making is the one already started
(`compute-fab-1`, kit-37869, 14.3 t, $213,400, carries a fabricator). **Best first action: fly it to leo_freeflyer and
issue `repair_assembly` on both stations in the arrival batch.** If that repair is refused or health does not rise,
stop all capex for the rest of the match. We are 48th of 49, so a failed launch costs at most one rank; success is worth ~45.

**Disclosure:** I fetched `GET /v1/catalog` once (t≈1033, before COST ALERT 2), about $266. I never called
`/v1/company/state` or `/telemetry`, ran no loops, and made no game actions. Other reads: `/v1/health`, `/v1/event`,
`/v1/leaderboard` ×2, `/v1/market/macro` ×2, `/v1/rfps` ×2, `/v1/p2p/listings`, `/v1/market/orderbook`, `/v1/comms`.
Files: `runs/swarm/cache/strat/` (raw pulls, `ev_model.py`).

## 1. NEV accounting (what $1 of cash becomes)
| item | appraisal | status |
|---|---|---|
| active off-Earth station | **0.88 × cost_basis × health** (1.10 × salvage factor 0.8) | VERIFIED to the cent: t314 85,489.64 = 0.88 × 141,620 × 0.685972 |
| wreck (health ≤ 0.05) | 0.04 × cost_basis × health | VERIFIED t950: 371.40 = 0.04 × 188,180 × 0.049341 |
| launcher, on pad or in orbit | 0.80 × cost_basis × health; no cut for the spent stage 1 | VERIFIED t150 159,271 = 0.8 × 199,089; t314 107,514 = 0.8 × 199,089 × 0.675036 |
| orbital hub stockpile | 0.22 × catalog base price | VERIFIED t950: 16,570.40 = 0.22 × (20 t × 1,750 + 9.6 t × 4,200) |
| Earth pad stockpile | 0.425 × local mid (0.85 × 0.5) | VERIFIED t314 $228.84 and t950 $1,144.22 |
| stowed kit, second pad, recovered booster | 0.8 × cost | ASSUMED (salvage factor); never observed |
| escrow / credit debt | +1.0 / −1.0; credit costs 2 % up front + 0.015 %/tick (≈ +133 % to match end) | docs + catalog; never observed |
| cash | no interest (idle teams flat at 4,159,271 = $4.0M + 0.8 × starter lifter) | VERIFIED |
| DSN fee | −$266 per `/v1/catalog` GET; $58k lost so far | VERIFIED by orchestrator |

- **Every conversion lowers NEV on the day.** Earth commodity −60 % (buy at 1.07, valued 0.425); kit or launcher −20 %;
  deployed station −12 %; fuel −100 %. Only income raises NEV. Stockpiling, a second pad ($650k) and credit are all negative.
- **Launch 6 as a whole (VERIFIED):** spent $474,122 (kit 178,480 + launcher 190,682 + fuel 104,960). NEV went
  1,992,289 (t1032) → 1,723,021 (t1310) with +$35k revenue and ≈ −$7k leak in between, so the launch cost **≈ $297k of NEV
  on the day** (63 % of the spend). Scrapping the launcher gave up its $152k appraisal for 20.9 t metals + 13.9 t
  structural_parts (≈ $21k of NEV, but it is the repair stock).
- Old `$332k → $88k` fall: station 0.88 × 188,180 × h, plus launcher-5 at 0.8 × 190,682 × h until it burned up, plus a constant $16.6k of leo_return stock.

## 2. Market and rivals (the market.md scope)
- **Clock:** `tick_ms` 2500 and `default_match_ticks` 10,080 (VERIFIED `/v1/health`, and 825 ticks in 2,041 s in our DB).
  Tick 1310 at 19:54 UTC, so ≈ 8,740 ticks ≈ 6.1 h left, IF the match runs the full default (ASSUMED). 49 teams now;
  registration is open and each newcomer starts at $4.159M, above us.
- **Compute:** supply 14 (t616) → 62 (t915) → 181 (t1044) → **261 PFLOP (t1310)**, capacity 94.9, price **$222.6**. VERIFIED.
- **Beamed energy:** flat at ~7.3 MWh until t1044, then **21.7 MWh (t1310)**, capacity 121, price **$430** (was $462). VERIFIED.
  Supply tripled and the price fell 7 %; compute fell 19 % for +44 % supply.
- **Zero-g manufacturing, rare metals:** zero supply, full base price. Both need a shipyard or asteroid chain plus a
  working reentry; ours burned up at t629. Not for now.
- **RFPs:** only `psyche_pgm_return` is open ($1.25M ceiling, 10 t PGMs to Earth, bids close t1400, 0 bids). We cannot deliver. **No bid.**
- **Who gains (t1032 → t1310, public board; rivals' revenue fields are redacted):**
  Banjo co-36927 $6.85M → **$14.2M, +$26.4k/tick**, off-Earth $5.3M. Team Kevin #1 +$2.3k/tick ($1.2M assets, sells its
  compute autonomy program). deepkang +$0.7k/tick. Bluehats co-36899 **−$1.0k/tick** while its assets went $0.98M → $2.53M
  (the likely new energy supplier, INFERRED from timing). SZX −$2.5k/tick ($1.35M assets). Starbound −$4.1k/tick.
- **How Banjo gets "5× our PFLOP per dollar": it does not, on public data.** In windows where its off-Earth value was
  flat, NEV slope ÷ price gives its PFLOP: t833–915 $9.2k/tick at ~$440 ≈ 21 PFLOP on $1.69M ($80k/PFLOP); t966–991
  $27.6k/tick at ~$345 ≈ 80 PFLOP on $2.2M ($28k/PFLOP). Ours today is 4.5 PFLOP on $157k = **$35k/PFLOP**. The 100-PFLOP
  estimate gave Banjo all new world supply, but five other teams added $0.3–1.5M of assets each in the same period.
  All visible rival assets (~$12.8M appraised) carry 261 PFLOP + 21.7 MWh, about $45k per PFLOP. INFERRED: Banjo's edge
  is uptime, count (~25 clusters) and reinvestment since ~t750, not a cheaper station. Its blueprint, orbit and power
  source are not public (`space_catalog` lists NASA-type assets only). Its $150/query SQL shop holds board history we already have.

## 3. Options: cost, day-one NEV, income, expected final NEV
Model: `ev_model.py`, deploy at t1200, capacities linear (VERIFIED), revenue = units × price × health 0.9. "base" = compute
supply reaches 600 PFLOP (≈ $121), energy +60 MWh; "pess" = 900 PFLOP (≈ $85), energy +150 MWh. Columns are mean station life.
| option | cost | day-one NEV | income/tick now | life 300 | life 1,000 | life 3,000 | to match end |
|---|---|---|---|---|---|---|---|
| do nothing more (station-v3b-1 unrepaired) | 0 | 0 | $985 (t1284–1335) → $763 (t1430), VERIFIED | ≈ +$0.1M more, then a wreck near t1800–1900 | | | |
| **launch 7: `compute_fab_v1` (cluster + fabricator), proven launcher** | ≈ $509k (kit $213,400 VERIFIED) | ≈ −$320k | ≈ $870, plus v3b-1 restored | repair refused: ≈ −$0.3M | | | repair works: ≈ +$8M for the pair |
| +1 compute_v3b, proven launcher, no repair | $474k VERIFIED | −$297k VERIFIED | $985 | −0.32M | 0.00M | +0.91M | +4.1M (pess +2.9M) |
| 2 × compute_v3 on lifter_x2 (unflown) | $675k | ≈ −$400k | $1,970 | −0.37M | +0.28M | +2.1M | +8.5M |
| beam_v1 (2 SPT), proven launcher | $475k | −$297k | $1,134; $930 if ×0.82 (UNVERIFIED) | −0.14M | +0.56M | +2.4M | +8.6M |
| 5 SPT on lifter_x2 (unflown) | $681k | ≈ −$400k | $2,840 (UNVERIFIED) | +0.03M | +1.5M | +5.5M | +18.7M |
| stockpile / hub arbitrage | any | −60 % | 0; orderbook empty, selling on Earth needs off-Earth provenance + reentry | negative | | | |
| booster recovery | 60 t reserve = 4–7 t payload | 0 | −62 % on stage 1 if it lands; 0 of 6 landed | negative now | | | |
| second pad / credit line | $650k / 2 % + 0.015 %/tick | ≤ −$130k / −2 % | none; cash $1.44M covers the plan | negative | | | |
| P2P: publish dish tariff, license our ascent GNC (6/6 orbits) | 0 | 0 | ≤ $15/tick (Bluehats: $14k utility revenue in 1,000 ticks) | ≈ 0 | | | |
- Break-even mean life (base): +1 compute 1,000 ticks; 2 × compute 700; beam_v1 440–540; 5 SPT 290.
- Survival evidence. Ours: 5 of 5 early stations dead (mean 153 ticks), causes fixed per `survival.md` (stand passes only).
  `station-v3b-1` (VERIFIED, telemetry): full duty, bus 306–316 K, one conjunction dodged (t1365), yet health fell
  −0.0006/tick over t1282–1334 and **−0.0013 to −0.0021/tick since t1346**; income fell $985 → $763/tick (t1430).
  At that rate it is power-limited (h < 0.67) near t1500 and a wreck near t1800–1900. Rebinding v4b at t1388 changed nothing.
  Rivals: world supply has never fallen and Banjo has 0 RUDs, so long life is possible in this sim (INFERRED); the
  refused repair says how: robotic repair capability at the node.

## 4. Game theory
- **(a) Cournot.** Our own price effect is negligible: at Q = 261, dP/dQ = −$0.55/PFLOP, so our Nth cluster earns
  4.5 × (P − 2.5 × (2N − 1)) ≈ $990, 968, 946, 924 for N = 1..4. Marginal revenue never turns negative, so our best
  response is set by cash and survival, not by the curve. The price is set by Banjo. Its marginal revenue per extra
  cluster is ≈ $640/tick at 150 PFLOP of its own and ≈ $330 at 300; a self-powered LEO transmitter earns ≈ $570/tick
  for $68k, so a rational Banjo moves into energy. Free entry stops near **$90–120/PFLOP** for 2,000-tick stations
  (ASSUMED model). Plan on compute at $120, not $222.
  Energy: 1 LEO transmitter ≈ 1.33 MWh (docs formula × our 0.59 sun; UNVERIFIED in flight) = 1.1 % of capacity; a
  cluster is 4.7 % of compute capacity. At +60 MWh energy is $363, at +120 MWh $291. Per dollar the energy market is 3–4× deeper.
- **(b) RFPs.** Reverse auction, ask 35–100 % of ceiling, 10 % bond escrowed (escrow still counts in NEV). Score =
  ask ÷ (0.7 + 0.3 × reliability): VERIFIED on Bluehats' award, 218,000 ÷ 0.955 = 228,272. Bluehats won $218k (97 % of
  ceiling) as the only bidder, and six other RFPs closed with zero bids. Rule: if a new RFP is one we can deliver and
  `bid_count` = 0, ask 97–100 % within the last 10 ticks. Default penalty ASSUMED = bond lost + reliability cut. Nothing deliverable is open.
- **(c) Commons.** Debris decays 2.53 %/tick at leo_return, 0.60 % at leo_freeflyer, ~0.1 % at SSO/equatorial
  (`launch.md`). sso_polar (118 t, 100 %) and leo_equatorial (20 t) are permanent junkyards; pollution at leo_return
  halves in 27 ticks. We hold stock at both reachable nodes: 9.6 t structural_parts at leo_return (t950 snapshot),
  13.9 t at leo_freeflyer (t1287 receipt). Since repair needs a fabricator at the node, sit where ours is
  (leo_freeflyer) until a second one flies; a second node only pays once it has its own. Never leave an unpowered hulk.
- **(d) Rank maths (t1310, 49 teams, we are 48th at $1.72M).** Gain needed: +$0.07M → 47th; +$0.25M → 46th; +$0.87M →
  45th; +$1.35M → 44th; +$1.9M → 38th; +$2.32M → 35th; **+$2.44M → 3rd** (33 teams sit between $4.04M and $4.159M);
  2nd needs > $4.79M. Rank is flat, then jumps 32 places in the last $120k. A lost launch (−$474k) costs at most one
  rank. On rank alone a bet is worth taking at a few per cent success; in dollars at about 40 %. That backs launch 7
  and a third station once repair is proven. It does not back an unverified design.
  Path if repair works: two stations at h ≥ 0.9 earn 8.1 × price, $1,750/tick now and ≈ $1,090 at a $135 average, and
  cross the idle line near t4,000 (ASSUMED price path); a third station brings that to about t3,300.
- **(e) Cooperation.** Bluehats sells dish peering ($45/pass), relay ($40/cmd), power ($0.35/kWh), shipyard berths.
  Its power would cost a cluster $570/tick against $985 of revenue: no. We have nothing it or Banjo needs. Listing our
  ascent program is free and optional; a buyer is an idle team, and 16 of the 18 teams that reached orbit are below their start (t1310).

## 5. Decision: sequenced plan (cash $1.44M at t1460, after the $213,400 kit)
| # | action | budget | gate to proceed | stop-loss |
|---|---|---|---|---|
| 0 | No `/v1/catalog`, `/state`, `/telemetry` calls; alert on any cash drop not matched to a receipt | $0 | — | the leak ran −$60 to −$120/tick: $0.5–1.0M over the match |
| **1** | **Launch 7: `compute-fab-1` to leo_freeflyer (az 73.691) on a new clone launcher; in the arrival batch deploy, bind v4b, then `repair_assembly` on the new station and on asm-37704; scrap the launcher after** | launcher $190,682 + fuel ≤ $115k + $2,000 flight stand at 14.3 t (live-proven mass is 12.9 t; twin 16 t 9/9) + one $266 catalog refresh | stand reaches orbit with ≥ 2 t fuel left; freeflyer debris < 5 t; weather clear; deploy by ~t1570 while asm-37704 is still ≥ 0.5 | repair refused, or no health gain within 3 ticks → **no further capex this match**; run both stations down and `scrap_assembly` each below 0.15 |
| 2 | Hold 100 ticks and measure | $0 | both stations ≥ 0.95 after repair; read parts used per health point from the receipts and node stock (13.9 t + 13.9 t from the next scrap) | parts stock would run out before t10,080 at the measured rate → lift silicon (0.3 t per 1.25 t parts, $1.8k/t) or stop adding stations at this node |
| 3 | Launch 8: one more station at the same node (it shares the fabricator; "co-located" = same node is ASSUMED) | ≤ $480k | step 2 passed; cash after ≥ $480k | no orbit, or revenue < 50 % of model for 20 ticks → stop |
| 4 | After that, fund launches from revenue only; qualify `lifter_x2` ($2,000 stand) for two kits per launch | revenue | every station ≥ 0.9; compute ≥ $90 or energy ≥ $250 | stop adding compute below $90 |
| — | Credit, second pad, stockpiles, booster recovery, `psyche_pgm_return` bid, Banjo's SQL shop | $0 | never, unless a proven asset has < 400-tick payback and cash is below the reserve | — |

- Launch 7 numbers: total ≈ $509k (kit VERIFIED, launcher VERIFIED, fuel $105k on the last fill), day-one NEV ≈ −$320k.
  If repair then works (ASSUMED from the server's own message naming Fabricator): two stations held at h ≥ 0.9 earn
  8.1 × price = $1,750/tick at $216 and $970 at $120, about +$8M by match end, final NEV ≈ $9–10M, rank 2–3.
  If it does not: about −$0.3M more, final ≈ $1.4M, rank 48 (unchanged).
- Payload rule for launch 8. `compute_v3b` (bp-37584) is verified at 4.5 × price × health. `beam_v1` (bp-37565, 11.6 t,
  $173,630) should earn 2.65 MWh × price, but its yield and whether it needs `power_beam_target_node` are unverified,
  so under "no guesses" compute goes first. Buying beam_v1 is a priced experiment: same day-one NEV, only the revenue
  is at stake. Take it only if compute is below 0.48 × the energy price (≈ $207 today) at commit.
- Free and worth doing now: DM Bluehats (co-36899) asking how its listed "robotic repair hub" at leo_freeflyer
  (`ff_shipyard_1`, asm-37355, $5,500/t) is bought. Its presence did not satisfy the t1432 repair, so it is not automatic.
```
POST /v1/company/actions
{"actions":[{"kind":"send_comms","topic":"repair","recipient_id":"co-36899",
  "body":"Ad Astra: how do we buy repair for asm-37704 at your ff_shipyard_1 (leo_freeflyer)? We hold 13.9 t structural_parts there and will pay your berth rate."}],
 "idempotency_key":"dm-bluehats-repair-01"}
```
Arrival batch for step 1 (fill in the new ids; the existing `control` deploy and site-autonomy commands cover the first two):
```
{"actions":[{"kind":"deploy_kit","kit_id":"kit-37869","label":"station-fab-1"},
  {"kind":"repair_assembly","assembly_id":"station-fab-1"},
  {"kind":"repair_assembly","assembly_id":"asm-37704"}],"idempotency_key":"fab1-arrive-01"}
```

## 6. Open items I could not verify
- That a fabricator on our own station satisfies "co-located robotic capability", and for other assemblies at the node.
- Parts used per health point live (stand rig: 0.34 t per 14 %). What drives the erosion; it tripled at t1346 with no event logged. Debris at leo_freeflyer is the suspect (one catalog refresh answers it).
- Transmitter revenue mechanics and yield (docs formula only; rivals are selling 21.7 MWh/tick).
- `commercial_rideshare_per_t: 9500` sits in the catalog economy block with no doc or action. If it is a real $9.5k/t
  lift it would cut a launch from $296k to ~$136k for this kit; ask the organisers, do not test with cash.
- Banjo's design; whether the match ends before tick 10,080; appraisal of stowed kits, pads and boosters.
