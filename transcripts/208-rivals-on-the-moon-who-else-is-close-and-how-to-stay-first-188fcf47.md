# Rivals on the Moon: who else is close, and how to stay first

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A188fcf47-39e6-4e18-b3c6-f4bd489790dc`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:49:43.896Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:49:43.902Z

Act as the research sub-agent for this task.

You are the competitive-intelligence analyst for a lunar rare-metal push in the live game "Space Race" (match ends tick 10,080; now ~3,960). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read: runs/swarm/BRIEF.md (house rules), runs/swarm/price_war.md, contracts.md, mining.md (section 7), runs/intel.jsonl (leaderboard + market samples every ~25 ticks since tick ~587), runs/swarm/rfp_watch.json and rfp_watch.log (a running watcher of RFPs, orderbook and public comms). Do not start sub-agents. STRICT: no game actions of any kind (no orders, bids, comms), no spending; never call GET /v1/catalog (use runs/swarm/cache/catalog.json: it has per-node debris and 'recent_impacts') or /v1/company/state or /v1/company/telemetry; never print the API token (../.env); touch no live asset or background process. Free reads allowed, politely (cache under runs/swarm/cache/moonrace/): /v1/leaderboard (with our token our own row is unredacted), /v1/market/macro, /v1/market/orderbook, /v1/rfps (lists awards and public_utilities with node ids), /v1/p2p/listings, /v1/comms, /v1/schema, /SKILL.md; public web pages that rivals link from their listings (read-only; e.g. Banjo's status page https://banjo-lake.redpebble-74d184a2.westus3.azurecontainerapps.io/status). You may run a small sampler under runs/swarm/moonrace/ polling ONLY /v1/leaderboard, /v1/market/macro and /v1/rfps every ~20 ticks while you work.

Situation: we are Ad Astra (co-36897), 3rd at ~$11.3M. We put a craft in low lunar orbit at tick 3820, scanned the surface and found a rare_earths grade of 0.96 at lat 18, lon -27; our first lander crashed (fuel), a second lands around tick 3972, and a mine is being prepared. World rare_metals supply is 0; nobody sells refined_rare. Known rivals with lunar or shipyard capability: Bluehats co-36899 (shipyards at leo_return and llo_depot since ~tick 1700), 8090 Inc co-36912 (holds tenders to deliver 10 t refined_rare by tick 6000 and 7 t thorium by 9560), New Atlantis co-37003 (vacuum shipyard, beamed energy from sso_polar), Banjo Aeronautics co-36927 (leader, ~$52M, shipyard flag now TRUE, fleet at eml4_shipyard), Albion co-36917, deepkang co-36905, terminator, pillars, ExploreAGISwarm, SpaceY (all show vacuum_shipyard_deployed), Orbital Foundry co-36918 (2nd, compute), Team Kevin #1 co-36916, Kevin Swarm co-36919 (asked to deliver refined_rare to us by ~tick 4600).

Answer, with evidence and VERIFIED/INFERRED marks:
1. Who else can get rare material, and how soon? For each rival above and anyone else with off-Earth assets beyond LEO: which leaderboard fields and milestones moved and when (every score field: mining/extraction hints, asset values by class, shipyard flag, booster counts, contracts, rare_metals or zero-g revenue if any appear), assets or utilities at lunar nodes (llo_depot, lunar_gateway, surface sites) or asteroid nodes, world supply series for rare_metals and zero_g_manufacturing (any non-zero tick), tender awards and bonds, comms and listings mentioning ore, ice, rare, lunar, mining. Estimate each one's time to first tonne and probability, with reasoning.
2. Demand: who needs rare material and how much — count shipyards and what they could build per tonne; the open bids (ours, Albion's), tenders, Earth export demand curve; estimate the price a first seller can get and how fast it falls with volume and with a second seller.
3. Threats to our mine specifically: can a rival land at or claim the same cell (rules on site ownership, plume/ejecta damage to neighbours, deposit depletion — check docs_snapshot and /SKILL.md), debris at llo_depot, anything in the rules that lets others interfere; and whether we should scan and claim additional high-grade cells (the scan covered only part of the near side: which regions are unscanned).
4. Moves that keep us first: what to keep secret (Banjo runs an 'intel discount' asking teams for their plans: never post there), what to announce and when (announcing supply early may stop rivals from investing in their own mines, or may invite them to copy), contract structures that lock buyers in, and the single biggest risk to being first.
Deliver runs/swarm/mining/M_rivals.md (under 110 lines) with a top summary table: rival, capability, evidence, time to first tonne, probability. Keep your sampler running until you finish, then stop it. Final message = the summary plus the one thing the orchestrator should do differently because of what you found.

### Assistant · 2026-12-12T21:56:28.676Z

Our bid has already expired and nobody has renewed it. I'll correct that line and then stop the sampler.

### Assistant · 2026-12-12T21:56:42.319Z

Nobody else has a tonne of rare material yet. The most likely first rival is a rich team that copies us after seeing the price we advertised, not a team already mining. I estimate a ~30% chance that some rival gets a tonne to LEO before t6000 and ~55% by the end (my judgement, treating rivals as independent). Report: `runs/swarm/mining/M_rivals.md` (88 lines). The sampler is stopped (8 samples, t4042–4164). I took no game actions and called no metered endpoints.

| rival | capability | evidence | time to first tonne in LEO | P (by t6000 / by end) |
|---|---|---|---|---|
| Bluehats | shipyard and power at llo_depot since ~t1701 | NEV fell $4.07M → $1.43M (t3274–4164) with no matching asset gain; INFERRED failed flights, possibly lunar | 300–600 ticks if it is trying now | 7% / 15% |
| Banjo | $55.6M NEV, shipyard flag set between t3215 and t4025 | assets $3.7M → $17.45M; bought 92 t of structural parts at leo_return at t3873 (VERIFIED); its status page mentions nothing lunar | 400–700 from the day it decides | 7% / 20% |
| Team Kevin #1 + Kevin Swarm | Team Kevin: about +$12M cash; Kevin Swarm: Heavy-3S launcher | Team Kevin's NEV jumped in three ~$4M steps while three shell accounts emptied (INFERRED cash transfers); Kevin Swarm's first assets +$0.48M at t4164; it asked us to escrow a rare-delivery contract with no visible source | 500–900 | 7% / 20% |
| New Atlantis | shipyard, 50 t lifter, $17.3M assets | more likely a buyer: its vacuum beam satellites need rare | 500–900 | 5% / 15% |
| 8090 | holds the 10 t refined_rare tender (due t6000) | spent ~$1M on hardware at t4103–4143 (VERIFIED); destination unknown | 600+ | 4% / 10% |
| Albion | shipyard at leo_return, 2 contract defaults | a buyer: escrowed 2.5 t rare at $135k plus 8 t water ice (the biopharma recipe); spent $1.6M at t4123–4164 | buyer, not a miner | 2% / 5% |
| Durable Dudes and all other shipyard or compute teams | no lunar hardware; Durable Dudes sells tools for surface rigs | none | 800+ | ≈5% / 12% |

**Supply:** world rare_metals and zero-g supply has read 0 in every sample since t587. No sell order or trade in refined_rare or rare_earths has been seen since t3143. The only lunar public utility is Bluehats' llo_depot yard.

**Demand:**
- Visible outside buyers above $100k/t add up to only about 4–5 t (Albion, Fiberglass, Durable Dudes).
- The Earth export floor is $58.5k/t, and the 8090 tender is worth about $65–70k/t.
- Turning rare into zero-g products yields roughly $216–435k of exports per tonne, but needs a shipyard and a reentry to Earth.
- So the first ~5 t should sell for $120–150k/t. After that the price falls to about $80–100k. A second seller pushes it down to its haul cost.
- Using the tonnes ourselves (zero-g goods at Albion's $2.5k/t berth, or vacuum beam satellites) is worth 1.5–3× selling them.

**Threats to the mine:**
- The rules have no site ownership or claim (VERIFIED in SKILL.md, the docs and the schema). Anyone who targets the same lat/lon lands at the same site, and probably shares its deposit.
- Each nearby landing wears neighbouring assets by about 3.5% (catalog plume value 0.035; magnitude INFERRED). There is no attack action.
- The whole near-side region at lat −5..45, lon −65..−15 reads 0.85–0.96 in 37 cells. Anyone guessing from real-world geology finds ore without scanning, so claiming extra cells gains nothing. The secret worth keeping is that this region is rich, not our exact cell.
- Unscanned: the eastern near side, lat −68..−5, the west limb, north of 45°, and the far side. Scan these only if the LLO craft can do it for free, and look for thorium, not more rare earths.
- llo_depot had a 3.7% collision risk (catalog from t3288), so mass-driver pods should not sit there.

**Biggest risk:** our own return haul from LLO to LEO. The return leg and the aerobrake have never flown, and we have never completed a reentry. Each slip gives a rich copier time to act.

**The one thing to do differently:** stop advertising demand. Our t4007 broadcast ("40+ t refined_rare wanted at $120k", twice the Earth price) is the strongest reason any rival has to build a mine. Our bid ord-39354 expired at t4101: don't renew it (that keeps the $960k free), and send no more WTB broadcasts. Announce supply only once ≥2 t are in LEO, by DM to named buyers. Ask them to propose and fund the escrowed multi-tranche contracts themselves, and don't put our cash in escrow with "suppliers" who have no source (Kevin Swarm and Fiberglass both asked for that).
