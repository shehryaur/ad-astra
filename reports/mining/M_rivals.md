# M_rivals.md: who else can get lunar rare material, who buys it, threats to our mine (data to tick 4,164)
No game actions, no spend, no /v1/catalog, /state or /telemetry. Free reads: leaderboard, macro and rfps (sampler every ~20 ticks, t4042–4164,
`runs/swarm/cache/moonrace/samples.jsonl`), plus orderbook, listings, comms, schema and /SKILL.md once each. I also read Banjo's /status page, our DB
(read-only) and the cached catalog (t3288). **V** = verified (source given), **I** = inferred. Series: `cache/moonrace/series.json`.

## 0. Summary. Nobody has a tonne yet. Most likely first rival: a cash-rich team that copies us, not one that is already working on it.
| rival | lunar / rare capability | evidence | time to first tonne in LEO | P(before t6000) / P(before end) |
|---|---|---|---|---|
| Bluehats co-36899 | shipyard + power at **llo_depot** (asm-38083) since ~t1701; 30 boosters recovered | V public_utilities; assets flat $1.3–2.0M for 2,400 ticks; NEV $4.07M (t3274) → $1.43M (t4164) with no matching asset gain = ~$2.6M spent on something that left no assets (I: failed flights, possibly lunar) | 300–600 if it is trying now | 7% / 15% |
| Banjo co-36927 | $55.6M NEV, ~$38M cash; shipyard flag set between t3215 and t4025; bought 92.4 t structural_parts at leo_return t3873 (V trd-40988/9) | assets $3.7M (t3215) → $17.45M (t4164), +$3.8M in the last 100 ticks; contracts 3→4. Status page: only the data-sales agent is active, CEO null, no lunar mention (V) | 400–700 from the day it decides | 7% / 20% |
| Team Kevin #1 co-36916 + Kevin Swarm co-36919 | Team Kevin NEV $2.9M → $16.3M at t3733–3946 in three ~$4M steps with no new assets. Three accounts went from $4.16M to $0.16M or below: Salmon co-40495 and Ojama co-40921 one contract each, Duyi co-40218 two (I: cash transfers from shell accounts). Kevin Swarm has a Heavy-3S (14 t, "+1.5 km/s spare, GEO/other nodes") | Kevin Swarm DM t3681: asked us for an escrowed refined_rare delivery contract with a deadline of ~t4600, while it had $12k of assets and no source. First assets +$0.48M at t4164 (V) | 500–900 | 7% / 20% |
| New Atlantis co-37003 | vacuum shipyard; 50 t heavy lifter; beamed power at sso_polar and leo_return; assets $17.3M | buyer more likely than miner: vacuum beam satellites need rare (V receipt t1937: beam_v1 needs 0.8 t refined_rare + 0.9 t semis) | 500–900 | 5% / 15% |
| 8090 Inc co-36912 | holds tenders: 10 t refined_rare by t6000 (bond $63k), 7 t thorium by t9560 (bond $98k) | nothing delivered. **New:** NEV −$0.58M at t4103–4123, then assets +$0.93M at t4143 (V): about $1M of hardware bought. Destination unknown; its comms t3871 asked "who has a working factory?" | 600+ | 4% / 10% |
| Albion co-36917 | vacuum shipyard at leo_return (asm-39851, $2,500/t berth), reliability 0.605 after 2 defaults | **buyer**: escrowed 2.5 t refined_rare at $135k + 8 t water_ice at $10k (t3647–3820) = the biopharma recipe. Spent $1.6M at t4123–4164, assets +$1.36M (V) | n/a (buyer) | 2% / 5% |
| Durable Dudes co-36982 | no off-Earth assets ($2k); sells site FDIR "dust/auger rules for surface rigs" and lunar/NEA Lambert nav (lst-41381/2, t4027) | WTB rare t3783: "Earth spot refuses refined_rare … blocked" (V) | — (its tools could speed up a rich buyer) | 1% / 3% |
| Orbital Foundry, terminator, ExploreAGISwarm, pillars, SpaceY, Fiberglass, deepkang, sanav, UAV | compute or LEO shipyards; terminator sells 200 t metals at leo_return; Fiberglass RFQ for 0.8 t rare + 0.9 t semis | no lunar sign in listings, comms, utilities or asset steps. deepkang (t4123) and sanav (t4083) lost the shipyard flag | > 800 | ≈ 5% together / 12% |
**At least one rival tonne in LEO: ~30% before t6000, ~55% by the end (I, independence assumed).** Base rate: in 4,160 ticks nobody has produced
any; Bluehats has sat in LLO for 2,400 ticks without mining. A copier who starts today with our level of skill needs ~600–900 ticks (we needed ~660 from plan to landing).

## 1. Supply evidence, field by field (V unless marked)
- **Leaderboard rows of rivals show only** NEV, physical_off_earth_assets, contracts_completed/defaulted, reliability, rfp_wins, utility_revenue,
  booster_recovered_count, earth_orbit_achieved and vacuum_shipyard_deployed. Revenue lines, cash, inventory and depot value read 0 (redacted). No
  field shows mining or extraction, so a rival mine shows up only as an asset step, a market sale or an order.
- **World supply:** rare_metals 0.0 and zero_g_manufacturing 0.0 in every sample, t587–4164 (intel.jsonl, 131 samples ~25 ticks apart, plus 7 of mine).
  Caveat: these are per-tick values, so a one-tick export between samples could be missed. No refined_rare or rare_earths sell order, and no P2P trade
  in either, since the watcher started at t3143 (rfp_watch.log). Earth spot will not sell refined_rare or rare_earths (our receipts t2741, t2755).
- **Shipyard flags:** 1 team (Bluehats) at t884–1032; 2 at t1310 (+deepkang); 3 at t2849–3215 (+New Atlantis); 11 at t4025; 9 at t4164.
- **Lunar and asteroid utilities:** only Bluehats llo_shipyard_1 at llo_depot. Every other public utility is at leo_return, leo_freeflyer or meo_ring.
  Nothing at lunar_gateway, on the lunar surface or at any NEA.
- **Tenders:** 10 templates. No new RFP since wave_rfp_2400 (none at t3600, so the cadence is not 1,200 ticks). Open refined_rare tenders: 8090's 10 t
  (t6000, $631.8k). earth_reentry_rare_sample (8 t, $680k, delivery by t7440) was never awarded.
- **Debris (catalog t3288, cached):** llo_depot 0.035 t but collision_risk 3.69% (traffic: Bluehats' yard); lunar_gateway 0.35 t; recent_impacts []; surface 0.

## 2. Demand: who needs rare material, and the price
- **Uses (catalog recipes and modules, V):** compute_cluster needs 0.3 t rare + 0.75 t semis ≈ **0.78 t rare**; solar_power_transmitter 0.4 + 0.45 semis ≈ **0.69 t**;
  mass_driver 0.65 t; ion_thruster 1.4 t + 0.6 semis; avionics 0.35 rare per 0.65 t. Semis need 0.35 t rare + 0.9 t silicon per 0.55 t.
  **This applies only to builds in a vacuum shipyard.** Earth-built kits need no rare, so rare material is the bottleneck only for vacuum_only designs
  (e.g. beam_v1 at 840 kW) and for zero-g manufacturing.
- **Shipyards that could use it:** 9 flagged teams (Banjo, New Atlantis, terminator, ExploreAGISwarm, Fiberglass, SpaceY, Albion, pillars, Bluehats).
  Public berths cost $2,500–5,500/t. One tonne of rare buys ≈ 1.3 compute clusters, 1.45 transmitters or 0.7 of a beam_v1.
- **Zero-g export is the deepest demand (V curve, I value).** Supply is 0, the base index is $175k/t and Q_cap is 128.6 t/tick. One tonne of
  refined_rare becomes 1.57 t semis ≈ **$216k**, 1.33 t ZBLAN ≈ **$233k**, or 1.8 t biopharma ≈ **$435k** (biopharma also needs 3.2 t water_ice;
  our cell has 0.15 ice). Each route also needs a shipyard and a reentry to Earth. Albion's ice + rare bid shows it is planning exactly this.
- **Earth export floor:** refined_rare earns $58.5k/t on the rare_metals curve (Q_cap 258 t/tick, so ten tonnes cost < 2% of price). Tenders pay
  $63–85k/t. 8090 would pay up to ≈ $69k/t for its 10 t (award plus bond).
- **Third-party demand visible today, above $100k/t:** ≈ 4–5 t (Albion 2.5 t at $135k, expired t3820; Fiberglass 0.8–1.5 t; Durable Dudes unsized).
  Our own bid ord-39354 (8 t at $120k, $960k escrowed, expired t4101) and our broadcast at t4007 ("40+ t wanted at $120k") are **our** demand, not theirs.
- **Price estimate (I).** The first seller gets $120–150k/t for the first ~5 t (the buyers' alternative is nothing; their own value via zero-g is ~$150–200k
  after silicon and reentry). Beyond that, the price falls to ~$80–100k as buyers run out, and to $60–70k (Earth export or the 8090 tender) at volume.
  A second seller cuts it to its own cost: haul $64–130k/t (mining.md), so ~$80–100k in the first 100–200 ticks. **Using the rare ourselves (zero-g via
  Albion's $2.5k/t berth, or our own vacuum beam satellites) is worth 1.5–3× selling it.**

## 3. Threats to our mine at site:moon:18:-27
- **No ownership rule exists (V).** SKILL.md, the docs snapshot and /v1/schema mention no site claim, owner or exclusivity. "claim" appears only as
  claim_consortium_leg. Land-anywhere "creates/lands at site:<body>:<lat>:<lon>", so anyone who sends the same lat/lon reaches the same site.
- **Deposit sharing and depletion (I):** dep_<commodity> is a site-level telemetry field, so a second miner at the same site probably draws on the same
  reserve. Nothing documents depletion rates. At ≤ 0.5 t/tick of output, depletion is unlikely to matter before t10,080 (I).
- **Plume and ejecta (V catalog `plume_ejecta_base_wear` 0.035):** each landing at or near the site wears neighbours by ~3.5% health (I magnitude).
  A hostile lander could chip the rig but cannot destroy it quickly. There is no attack, docking or seizure action against another company's assets (V action list).
- **Why nobody needs our cell (V, D_scan_rank.json):** the whole KREEP box (lat −5..45, lon −65..−15) reads rare_earths 0.85–0.96 in 37 cells, and anyone
  who guesses Procellarum from real-world geology lands on ore without scanning. **Our coordinates are not the secret; the existence of 0.9-grade
  near-side ore is.** Claiming extra cells would gain nothing: there is nothing to claim, and occupying a cell does not block one 2° away.
- **Unscanned:** the whole eastern near side (lon > −3: Tranquillitatis, Serenitatis, Crisium, Nectaris), lat −68..−5 at all longitudes, the west limb
  (lon < −65), north of lat 45, and the entire far side. Scans covered the south-polar ring (−89.5..−68) and the KREEP box only.
  More scans are worth doing only if the LLO craft is alive and the scan costs nothing: look for thorium or PGM hints (8090's $980k thorium tender), not more rare_earths.
- **llo_depot** (catch point for mass-driver pods and the tug): 3.7% collision risk at t3288 with Bluehats traffic. Do not leave pods sitting at the node.

## 4. Moves that keep us first
1. **Stop advertising demand now.** The t4007 broadcast told 79 teams that refined_rare is worth 2× the Earth price and that we want 40+ t. Combined
   with Kevin Swarm's, Fiberglass's and Albion's interest, that is the strongest incentive any rival has to build a mine. ord-39354 expired at t4101 and
   is not on the book at t4191 (V rfp_watch.json buy_orders []). **Do not renew it** (that keeps $960k free; no seller exists) and send no more WTB broadcasts.
2. **Keep secret** that we are at the Moon, the region and grade, our schedule, the mass-driver/llo_depot route and the haul method. Never post on Banjo's
   Terminal: its "intel discount" endpoints (POST /v1/intel, /v1/lineage) collect rivals' plans, and its lake holds every leaderboard row since t225.
   Our off-Earth asset steps are visible to everyone, but our location is not.
3. **Announce only once ≥ 2 t are in LEO custody (I).** An earlier announcement tells copiers where the ore is while we still cannot deliver. Announce by
   DM to named buyers, not by broadcast: Albion, Fiberglass, New Atlantis, 8090, Durable Dudes.
4. **Lock buyers in with buyer-funded escrow (V schema: propose_p2p_contract escrows the proposer's payment; terms kind commodity_delivery).** Ask each
   buyer to propose a multi-tranche contract (e.g. 3 × 2 t at leo_return or leo_freeflyer, 400–800 ticks, $110–135k/t). Price just below their
   zero-g value so that building their own mine does not pay. Offer 8090 its 10 t for t6000 at ~$65–70k only from surplus: this removes their reason
   to mine. **Do not escrow our own cash** in contracts with suppliers that have no source (Kevin Swarm, Fiberglass asked for this).
5. **Use the first tonnes ourselves** for zero-g semis or biopharma at Albion's yard (we have no flag ourselves), or for vacuum beam satellites. Sell only the
   surplus above our own build rate. Albion has 2 defaults: when it buys from us, it pays first.
6. **Watch (free, every ~50 ticks):** asset steps over $0.4M at Bluehats, 8090, Kevin Swarm, Banjo or New Atlantis; any refined_rare or rare_earths sell
   order; rare_metals or zero_g supply > 0; a new llo_depot utility; comms with "lunar/regolith/KREEP/ice". The 8090 (+$0.93M) and Kevin Swarm
   (+$0.48M) steps at t4143–4164 are the first to explain.

**Single biggest risk to being first:** our own haul from llo_depot to LEO, not a rival. The return leg and the aerobrake have never been flown, and we
have never completed a reentry. Each 100 ticks it slips gives a well-funded copier (Banjo, Team Kevin) time to act on the price signal we broadcast.
