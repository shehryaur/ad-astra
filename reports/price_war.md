# price_war.md — compute price war: who, how long, what we do (data to tick 3,215)

No game actions, no spend, no `/v1/catalog`, no `/v1/company/state`, no messages to anyone. Free reads: leaderboard + macro (8 samples
t2970–3215, sampler stopped), comms, listings, orderbook, rfps, schema once each; Banjo's public pages `GET /`, `/status` ×3, `/v1/datasets`
(nothing posted). Tags: **V** verified, **I** inferred, **A** assumed. Model `runs/swarm/war/model.py`; data `runs/swarm/cache/war/`.

## 0. Answer first
1. **Banjo is not the flooder and has not stalled.** It holds 18 stations (~107 PFLOP) at EML4 and still earns $17.8k/tick. Compute supply
   213 → 428 PFLOP since t2577 came mainly from **Orbital Foundry and UAV** (~160 PFLOP between them), plus us (+22) and Banjo (+18).
2. **New Atlantis is not in compute at all (I): it sells beamed energy**, ~55–60 MWh/tick, earning $19.3k/tick — more than Banjo.
   It passes us for 2nd around **t3,300–3,450** whatever we do in compute.
3. **Flooding is the base case (60 %).** Price $166 now; expect ~$140 in 500 ticks and ~$110 by t5,100. There is no cost floor above ~$90
   while 4,000+ ticks remain: a $320k station breaks even at $78 (upkeep $275) with 7,000 ticks left.
4. **Adding stations is still worth it in every scenario at today's upkeep** (measured ≈ $30 per station-tick, far below the $150–400 planning
   range). It stops paying only if upkeep is ~$400 *and* flooding continues. We cannot catch Banjo with compute (< 3 %).

### Scenario table (world supply includes our 10 stations; demand cap grows 101.9 → ~128 by the end)
| scenario | prob. | supply +500 / +2,000 / end (PFLOP) | price +500 / +2,000 / end | what drives it |
|---|---|---|---|---|
| A attrition | 10 % | 382 / 322 / 322 | $183 / $213 / $235 | a debris cascade at a LEO node or a credit stop removes ~100 PFLOP; nobody refills |
| B stalemate | 30 % | 482 / 492 / 492 | $154 / $158 / $177 | Orbital Foundry and UAV finish what they have bought, then stop |
| C flooding | 60 % | 552 / 792 / 992 | $139 / $109 / $103 | they keep adding ~0.25–0.4 PFLOP/tick; new entrants (p0, Fiberglass); Banjo adds a 4th group |

### Fleet-size table (model t3,110 → 10,080; +2 stations per 100 ticks (A); 4.14 PFLOP, $320k, $141k end value each; revenue and net at +2,000 ticks, upkeep $275)
| scenario | stations | revenue/tick | net/tick | our end NEV ($M) at upkeep 30 / 150 / 275 / 400 | Banjo end NEV | Banjo's loss from our additions |
|---|---|---|---|---|---|---|
| A | 10 | $9.7k | $6.9k | 73 / 65 / 56 / 48 | $199M | — |
| A | 14 | $12.8k | $8.9k | 93 / 82 / 70 / 58 | $194M | −$4.9M |
| A | 20 | $17.1k | $11.6k | 120 / 104 / 87 / 70 | $188M | −$11.6M |
| A | 30 | $23.4k | $15.1k | 157 / 133 / 108 / 84 | $178M | −$20.9M |
| B | 10 | $7.2k | $4.4k | 58 / 49 / 40 / 32 | $162M | — |
| B | 14 | $9.6k | $5.7k | 73 / 61 / 49 / 37 | $159M | −$2.9M |
| B | 20 | $12.9k | $7.4k | 94 / 77 / 60 / 43 | $155M | −$6.8M |
| B | 30 | $18.0k | $9.8k | 123 / 99 / 75 / 50 | $150M | −$12.4M |
| C | 10 | $4.9k | $2.2k | 41 / 33 / 24 / 15 | $124M | — |
| C | 14 | $6.6k | $2.8k | 51 / 40 / 27 / 15 | $122M | −$1.4M |
| C | 20 | $9.1k | $3.6k | 65 / 49 / 32 / 15 | $120M | −$3.2M |
| C | 30 | $12.8k | $4.6k | 85 / 61 / 36 / 12 | $118M | −$5.7M |

Probability-weighted end NEV: at upkeep $150 → 41 / 50 / 63 / 80 ($M for 10 / 14 / 20 / 30 stations); at $275 → 32 / 38 / 46 / 55; at $400 → 23 / 26 / 29 / 30.

### Decision rule (apply each time a flight slot or cash is free)
Inputs: `P` = compute price now; `P200` = price 200 ticks ago; `T` = 10,080 − tick; `u` = our measured upkeep per station-tick
(parts used over the last 300 ticks × $15.8k/t ÷ 300 ÷ stations; use $150 as a minimum for planning).
- `P_eff = P × (P / P200)²` (assumes the current trend runs another 400 ticks).
- `P_min = (u + 480,000 / (T − 150)) / 3.8` (a station must return 1.5× its $320k after its own effect on price).
- **Buy the next pair of kits when all four hold:** (1) `P_eff ≥ P_min`; (2) `u < $300` and mean fleet health ≥ 0.90;
  (3) cash after the purchase ≥ reserve; (4) `T > 1,200` (no kit orders after ~t8,900).
- **Reserve:** $1.0M up to 14 stations, $1.5M at 20 or more (one resupply flight $285k + one replacement fabricator flight ~$500k + one lost launch).
- `P_min` table ($ per PFLOP, for u = $150 / $275 / $400): T 7,000 → 58 / 91 / 123; 4,000 → 72 / 105 / 138; 3,000 → 84 / 116 / 149;
  2,000 → 108 / 140 / 173; 1,500 → 133 / 166 / 198; 1,000 → 188 / 220 / 253.
- **Today (t3,178):** P $166, P200 ≈ $177 → P_eff $146; P_min $58–91 for u ≤ $275 → **buy**; at u = $400 (P_min $124) it still passes, narrowly.
- Per station we add: price −$1.20, Banjo −$127/tick, our own other stations −$54/tick (V formula at Q = 428, cap 101.9).
- Before each buy compare beam: compute nets ≈ $2.0/tick per $k; New Atlantis gets ≈ $3.2 per $k of hardware in a market at 0.59
  saturation (compute 4.2). `diversify_beam.md` step E1 is now the higher-value test.

## 1. Who is adding supply
**Method.** Rival leaderboard rows show only NEV, off-Earth asset value and contracts completed (V, live row). Cash slope = NEV slope − asset
slope; compute PFLOP = cash slope ÷ price in windows with no purchase. Banjo's own figure (107) confirms the method to within 1 %.

| company | assets t2569 → t3178 | income now (per tick) | compute PFLOP now | basis |
|---|---|---|---|---|
| Banjo (co-36927) | $3.13M → $3.74M | $17.8k | **~107** | **V**: its status page t3190 "our ~107 units of 418 world supply"; 18 stations (CEO brief t2829) |
| Ad Astra (us) | $1.20M → $1.73M | $7.6–8.0k | **45.4** | **V**: own revenue ÷ price, t2997–3142 |
| Orbital Foundry (co-36918) | $1.25M → $5.86M | est. $15–25k, all re-spent | **120–170** | **I**: residual of world supply, split by asset share; assets +$214k every ~25 ticks since t2756 |
| UAV (co-38275) | $1.45M → $3.72M | est. $8–13k, all re-spent | **50–80** | **I**: same residual; assets +$6–8k/tick, still buying |
| Team Kevin #1 (co-36916) | $1.90M → $2.21M | $4.25k | ~25 | **I**: flat assets, steady slope |
| deepkang, Astro Ridge, plantastic, Dyson, 8090, p0, Fiberglass | $0.2–1.1M each | $0.3–1.7k each | ~30 together | **I**; p0 (+$0.43M) and Fiberglass (+$0.57M) first appeared after t3033 |
| New Atlantis (co-37003) | $0 → $5.26M | $19.3k (t3106–3142) | **0** (beamed energy) | **I**, see §6 |
World 428 PFLOP (V, t3178). Sum of the rows: 107 + 45 + 25 + 30 + (Orbital Foundry + UAV ≈ 220).

- **Banjo's fleet history (I, asset steps; matches the teammate's 12 at t2224, 15 at t2524):** 9 stations after the t1819–1901 cascade, +3 at
  t2191, t2376 and t2650–2781. Each batch: NEV −$1.5M against trend, assets +$0.8M, so **~$2.3M cash per 3 stations** ($770k each with launch).
- **Banjo's ~5.9 PFLOP per station against our 4.5 per cluster (I).** Appraised value is $208k per station, i.e. cost ≈ $240–250k =
  our v3b kit ($178.5k) plus one more cluster ($70k). So: two clusters per station running at about two-thirds duty, probably power- or
  heat-limited. Per-station output rose 4.9 (t1926) → 5.1 → 5.5 → 5.9 as batches were added, so the newer stations are the denser ones.
- **Banjo's node: EML4 (V, status page t3190: "a 4th EML4 compute group")**; debris there 0.07 t, 0.05 % collision risk (V catalog t1808).
  Its 3 completed contracts are data sales, $490 in total (V status page).
- Jumps: t2216–2244 +37 (us +13, Banjo +21); t2511–2540 +59 (Orbital Foundry's first $1.07M); t2728–2834 +160 (Orbital Foundry +$1.5M,
  Banjo +3 stations, UAV +$0.75M, Team Kevin +$0.4M, deepkang +$0.57M); t3069–3178 +33 (Orbital Foundry, UAV, p0, Fiberglass).

## 2. Is it sustainable for them
- **Banjo has not stalled (V, NEV slope in windows without purchases).**
  | window | stations | price | NEV slope/tick | PFLOP |
  |---|---|---|---|---|
  | t1926–2166 | 9 | $440 | $19.5k | 44 |
  | t2216–2347 | 12 | $356 | $21.9k | 61 |
  | t2458–2511 | 15 | $310 | $25–26k (peak) | 83 |
  | t2568–2622 | 15 | $262 | $20.7k | 80 |
  | t2859–2962 | 18 | $185 | $20.0k | 107 |
  | t2970–3178 | 18 | $171 | $18.2k (latest $17.8k) | 106 |
  Income is 31 % below its peak and 9 % below its 9-station level; three batches (~$7M) bought no net income. Its lead over us still grows ~$10k/tick.
- **Banjo does not erode (V).** Asset value falls $60–105/tick on $3.74M (0.002 %/tick), the same before and after its repair watcher was
  stopped at t2899. Output per price: 109 (t2962) → 106 (t3178). As of t3190 the page shows no restart; at EML4 it hardly matters.
- **Banjo may expand again (V).** Its plan had a "$250 compute purchase floor"; at t3190 its CEO agent asked a human to re-check it "before
  ruling out a 4th EML4 compute group" (marginal revenue 0.82 × $167 per unit). Treat +18 PFLOP from Banjo as likely.
- **Orbital Foundry is financed by negative cash (I).** NEV $4.74M against $5.86M of assets, so cash net of debt ≈ −$1.1M; same pattern at
  Team Kevin (−$0.9M) and deepkang (−$1.5M). The catalog credit line was $1.0M at 0.015 %/tick (V t1808). If the line binds, Orbital Foundry's
  build-out stops; its income then shows as +$15–25k/tick of NEV. No sign yet: assets rose $3.6–11.6k/tick in every sample.
- **Rivals whose stations die:** Starbound (leo_freeflyer, V orderbook) fell $1.10M → $0.65M in 136 ticks; its listing says its repaired
  satellites were "all later lost". UAV lost ~2 % per 25 ticks at t2859–2912 before re-buying. 8090 lost half its assets t2675–2756.
- **Debris wear is low right now, for us too (V, repair receipts):** our fleet used 0.30 t parts/tick at t2400–2500, 0.10 at t2600–2800 and
  **0.018 t/tick at t2800–3100** (10 repairs, 5.3 t; mean health steady at 0.944). That is ≈ $280/tick for the whole fleet at lifted cost.
- No debris figures newer than t1808 exist locally. One catalog pull ($266) would show whether a cascade is building at our single node.

## 3. Forecast reasoning
- Price formula holds exactly (V). Industry revenue 620·Q/(1 + 0.65·Q/cap) tends to 954 × cap = $97k/tick (now $71k): a fight over share.
- Break-even price for a new station, (upkeep + $320k/ticks left)/4.14: $78 at 7,000 left, $86 at 4,000, $105 at 2,000, $144 at 1,000
  (upkeep $275); under $30 for a rival at a clean node. Cost does not stop entry before ~t8,000; cash and credit do. ~15 idle teams still hold $4.16M.
- Flooding 60 %: supply rose +0.25 PFLOP/tick since t2728, four companies added assets in the last 150 ticks, Banjo is reconsidering.
  Stalemate 30 %: Orbital Foundry and UAV run out of credit or balk below $150. Attrition 10 %: needs a cascade or mass defaults.
- **Branch: Banjo's fleet erodes with repairs off** (on scenario B). At the measured 0.002 %/tick: Banjo −1 PFLOP per 500 ticks, price +$0.3,
  our income +$15/tick; Banjo ends $155M. At 0.03 %/tick (not observed): Banjo 91 PFLOP at +500, 58 at +2,000; price $158 / $170; our
  10 stations earn $7.2k / $7.8k; Banjo ends $91–94M, we end $46M (10 stations) or $69M (20). At 0.15 %/tick (LEO-like, unrepaired,
  never replaced): Banjo ends $52M and we pass it with 20 stations ($75M), not with 10 ($49M).

## 4. Fleet policy notes
- Going 10 → 20 adds $8–30M of end NEV at upkeep ≤ $275 and nothing at $400 under flooding. Watch **measured upkeep**, not price.
- Cheapest extra PFLOP is a second cluster on a new kit (+$70k, +2.4 t), as Banjo appears to fly. Our fleet output (45.4 PFLOP from ten
  stations at health 0.944) suggests `station-dense1-1` already delivers about 1.7 clusters' worth (I); confirm from its own telemetry.
- Hurting Banjo: 10 more stations cost it $1.2k/tick now ($3–12M by the end) and do nothing to New Atlantis.

## 5. Relative position to tick 10,080
- **Banjo:** $41.9M now; ends $118–199M (C–A), ~$155M central. **Us:** $7.8M now; ends $24–56M at 10 stations, $32–87M at 20.
- **Passing Banjo** needs our income to beat its by $4.8k/tick on average from now (≥ $23k/tick against our $7.6k), or its fleet to die
  and stay dead before ~t4,800. It has ~$38M cash, a clean node and a human on call. Probability < 3 %.
- **Losing 2nd: New Atlantis.** $7.11M at t3215 against our $8.08M; +$19.3k/tick at t3106–3142, +$6–12k at t3142–3215 while it bought
  another $0.44M, against our +$7.3–8.4k. It passes us at about t3,300 at full slope, t3,450 if it keeps spending. At 55–60 MWh and
  ~$340 it ends $100–150M. Holding 2nd needs ≥ $19k/tick: about 30 compute stations at $150, or beamed energy.
- **Next threats for 3rd:** Orbital Foundry ($4.74M, +$2–12k/tick while still building; +$15–25k when it stops) and UAV ($4.0M, +$2–6k now,
  +$8–13k when it stops). Team Kevin (+$4.25k, $1.3M) and plantastic (+$0.7k, $4.5M) are not threats.

## 6. Beamed energy and other markets
- **New Atlantis is the new beam seller (I, medium-high).** Its income matches beam supply × price net of the older sellers in two windows:
  t2997–3033 63.5 MWh − ~29 (Bluehats 8, Starbound 21) = 34.5 × $363 = $12.5k vs $12.2k observed; t3106–3142 67 − ~12 = 55 × $359 = $19.7k vs
  $19.3k. Each of its asset batches coincides with a beam step: t2756 +11.5 MWh, t2806 +12, t2884–2912 +10–15, t3106 +17–22 (a $2.0M batch).
  The model then predicted the next one: +$0.44M of assets at t3178–3215 → +4.7 MWh expected, +7.2 observed (69 → 76 MWh, price $347).
  About 11.5 MWh per $1.09M of appraised assets. Its purchases barely dent its NEV, so its launch cost per dollar of hardware is low.
- Starbound was the second beam seller and is dying: income $7.9k → $1.4k/tick as assets fell; beam supply dipped 61 → 45 MWh at t3069 (V).
  Bluehats is steady at ~$2.9k/tick. Beam now: 76 MWh, $347, cap 129.7 (V t3215). One more MWh lowers the price by $1.3.
- Comms: one broadcast, Banjo advertising its data service ($40 per query). **Its site offers discounts for rivals' plans: never post there.**
- Listings (49): nothing new on beam; Starbound relisted its designs and autopilots at t3025. Orderbook: only Starbound's asks (30.1 t parts
  @ $3,990 at leo_freeflyer, expire t3243) and our refined_rare bid; no trades in 32 ticks. No RFP open. Zero-g and rare metals: supply 0 (V).

## 7. Open points and watch list
- Unknown: the Orbital Foundry / UAV split and their true income (only the sum is pinned); whether credit limits bind; New Atlantis's node
  and design. Model assumptions: 2 stations per 100 ticks, no loss of our fleet to a cascade.
- Free watch every ~50 ticks (leaderboard + macro): Orbital Foundry and UAV asset slope (> $3k/tick = flooding continues); Banjo assets
  > $3.9M (4th group bought); beam supply and New Atlantis's slope; our parts use per tick.
