# NEV game theory: what raises net value most

- Thread id: `thread:delegated-task:command%3Amcp%3A6d2e86ed-cf06-4696-9e2b-d6b72f6458af%3Adelegate-task%3A22f50311-f628-48dd-996c-d1c28cc77c15`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:37:24.598Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:37:24.600Z

Act as the research sub-agent for this task.

First read ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace/runs/swarm/BRIEF.md in full and obey its rules. You are the NEV / GAME-THEORY strategist in a swarm. Other children cover station design (runs/swarm/design.md), survival program (survival.md), market data (market.md), action audit (results.md), launch geometry and debris (launch.md) — read whichever exist and build on them; do not redo their data collection.

Your question: given the exact NEV scoring formula and 43 rivals (about 34 idle at $4.159M, a few active and mostly losing, one gaining), which portfolio of actions maximises OUR final NEV and rank, and in what order?

Do:
1. NEV accounting, exactly: from docs_snapshot/physics.txt §6, docs_snapshot/actions.txt, live /docs/physics, /docs/actions, /v1/catalog economy parameters and /v1/schema, pin down how every term is appraised: active off-Earth infrastructure (1.10x of what — build cost? does it scale with health? wreck 0.05x), stowed kits, active fleets, recovered boosters, secondary Earth pads, hub stockpiles ('conservative' = what haircut?), escrow, credit debt and its interest. Verify against our own history in spacerace.db + runs/intel.jsonl (e.g. our NEV vs cash when the kit was stowed, deployed, and as health fell: appraisal fell $332k → $88k). Key test: does converting $1 cash into X raise or lower NEV on the day, for each X (stowed kit on Earth, healthy station in orbit, launcher, stockpiled commodity, second pad)?
2. Per-option expected value over the remaining match (get remaining ticks from market.md or measure it): for each option give upfront cost, immediate NEV change, income per tick, survival probability per tick (from our 5 dead stations and the debris data), and expected final NEV contribution. Options at least: do nothing; compute station(s) at each candidate node; beamed-energy satellite; RFP bids still open; P2P/utility services; booster recovery; commodity stockpiling or spot arbitrage across hubs (spot_prices_by_hub, 7% spread, AMM impact); using the venture credit line as leverage (rate, limit) for anything with payback shorter than the interest.
3. Game theory: (a) Cournot-style: the compute price is P = 620/(1+0.65·Q_world/Q_cap) — compute our best-response number of stations given current supply and likely rival entry, and the marginal revenue of our Nth station including the price drop on our own earlier stations; same for beamed energy. (b) Sealed-bid RFPs: bidding rule (lowest price? payout fixed?), our best bid given bid_count, and the penalty for winning and failing to deliver. (c) Commons: debris at a node is a shared bad — which nodes will rivals crowd/pollute, where should we sit. (d) Rank maths: the idle mass at $4.159M means rank only improves by crossing that line; quantify the NEV path needed and the variance trade-off (when we are far behind, is a higher-variance play rational?). (e) Any cooperative plays: P2P contracts, consortiums, selling services to the gaining rival co-36899.
4. Output a decision: a ranked, sequenced action plan with a cash budget per step, a stop-loss rule for each, and the single best first action. Mark every number VERIFIED or ASSUMED.

No spending, no bids, no game actions. Report file: runs/swarm/strategy.md.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:41:45.228Z

Orchestrator update (keep working on your task): (1) station asm-37139 was shattered at tick 970 — we have zero assets and zero income; cash ≈ $1.975M. (2) The market analyst child FAILED (provider rate limit) and wrote no market.md — you must cover its scope yourself: match end tick / remaining ticks and real tick rate, what each gaining rival earns from, live market prices and trend, beamed-energy satellite costing vs compute, open RFPs. Raw data it cached is in runs/swarm/cache/ (catalog.json, leaderboard.json, market_macro.json, rfps, p2p_listings, openapi.json). (3) runs/swarm/results.md now exists (full action audit: true cost of one delivered station ≈ kit $188k + launcher $191k + fuel ~$110k ≈ $490k). (4) COST ALERT: something charges us $240–315 every few ticks; it matches excess pulls of GET /v1/company/telemetry or /v1/company/state (or hosted-MCP tools returning company state). Do not call those; say so in your report if you did. See the end of runs/swarm/BRIEF.md.

### Assistant · 2026-12-12T19:42:37.029Z

Now pull fresh free endpoints (health, event, leaderboard, macro, rfps, listings, orderbook, comms, catalog) — none metered.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:42:48.990Z

Orchestrator data (tick 1022, VERIFIED from /v1/leaderboard, /v1/market/macro, /v1/catalog; files runs/swarm/cache/leaderboard_now.json, macro_now.json, catalog_now2.json, and runs/intel.jsonl history): 
- Rank 1 is Banjo Aeronautics co-36927: NEV 3.24M (t805) → 4.38M (t915) → 5.92M (t991) → 6.48M (t1014), i.e. +$10–27k/tick, while its off-Earth assets sit at ~$2.2M. Other teams' revenue fields are redacted on the public board, so 'compute_rev 0' means nothing.
- World orbital_compute supply went 29 (t723) → 58 (t833) → 96 (t940) → 144 PFLOP (t1022); price fell from 83% to 50% of base ($311). The jumps line up with Banjo's asset jumps, so Banjo is very likely running ~100 PFLOP of compute (≈ $31k/tick at $311) on ~$2.2M of appraised assets ≈ $20k per PFLOP, versus our ≈ $109k per PFLOP (one 4.5-PFLOP cluster per $490k launch). 
- Beamed energy is still nearly empty: supply 7.5 of 120 MWh cap, price $461. Zero-g and rare metals: zero supply.
- Debris now: sso_polar 100% risk (117 t), leo_equatorial 64%, leo_freeflyer 47%, leo_return 20%, geo_ring 8.4%, meo_ring 2.8%, lunar_gateway 1.2%, eml2_halo 0.28%, eml4_shipyard 0.12%.
The user's hard rule: NO spending on guesses. Every recommended spend must cite verified numbers, a local-sim or test-stand pass, and a stop-loss. Your report must answer explicitly: (1) how Banjo gets ~5x our PFLOP per dollar (clusters per station? orbit? power source?) as far as public data shows; (2) with compute at $311 and falling as Banjo scales, is entering compute still positive, at what PFLOP per launch; (3) is beamed energy the better uncrowded market for us.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:44:02.227Z

Orchestrator: cash-leak cause found. Every GET /v1/catalog bills ~$266 (DSN downlink fee, $6,000/MB; our dsn_downlink_cost is $58k). STOP fetching /v1/catalog; use runs/swarm/cache/catalog.json (tick 1022). Count this fee in your NEV accounting. See 'COST ALERT 2' at the end of runs/swarm/BRIEF.md. Continue your task.
