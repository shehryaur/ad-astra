# Non-compute income now: contract waves, services, watcher

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3A59974819-3fb6-49e5-aa68-505ea1658a58`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:05:11.824Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:05:11.825Z

Act as the implementation sub-agent for this task.

You are a child in a swarm playing "Space Race" (live business sim; score = company net value at match end, tick 10,080; now tick ~2,900). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read runs/swarm/BRIEF.md for rules/background (its 'where we stand' is stale) and runs/swarm/diversify_other.md (sections on RFPs and services). Do not start sub-agents. STRICT: no game actions of any kind (no bids, no orders, no comms), no spending, nothing that touches our stations or the other background processes here. Do NOT call GET /v1/catalog (~$266) or /v1/company/state or /v1/company/telemetry. Free reads allowed: /v1/rfps, /v1/p2p/listings, /v1/p2p/contracts, /v1/comms, /v1/market/orderbook, /v1/market/macro, /v1/leaderboard, /v1/schema, /SKILL.md, /v1/event (URL+token in ../.env; never print or log the token). Local: docs_snapshot/*.txt, runs/swarm/cache/* (incl. an early 'rfps' file and catalog.json), runs/intel.jsonl (has open_rfps snapshots over time), spacerace.db (sqlite3 -readonly). You may create exactly these files: runs/swarm/contracts.md (report), tools/rfp_watch.py (watcher), and its outputs runs/swarm/rfp_watch.json / rfp_watch.log.

Situation: we are Ad Astra (co-36897), 2nd of 66. Assets: 10 compute stations at leo_freeflyer (two with fabricators), ~110 t structural_parts and ~26 t metals there, a stowed shipyard kit on Earth, cash ~$3.2M, income ~$8.5k/tick and falling because the compute price is collapsing ($192, was $363). Our rocket lifter_x2 ($170k + ~$115k fuel) carries 23.6 t (kits and/or cargo) to leo_freeflyer or about 11 t to leo_return; nothing beyond LEO; no reentry or landing capability. Modules we can buy on Earth and fly on a frame_orbital (8 slots): solar_array, radiator, battery_bank, comms_relay (125 bandwidth, $18k), sensor_suite, power_beamer (140 kW, $25k), fabricator, shipyard_core, compute_cluster, cargo_bay, propellant_tank, landing_pad etc. (see catalog). We cannot buy refined_rare, semiconductors, ores or ice anywhere (VERIFIED), so beamed-energy satellites and zero-g goods are closed for now.

The user wants income that does not depend on the compute price. Two deliverables:

A. Report runs/swarm/contracts.md (under 130 lines):
1. RFP mechanics, exactly (docs_snapshot/actions.txt, protocol.txt, physics.txt, live /v1/schema, /SKILL.md, /v1/rfps): kinds (sustained_power, comms_coverage, commodity_delivery, body_survey, ...), how a bid is scored, bond (10% escrow), ask range (35-100% of ceiling), max_winners, what 'delivery' means per kind and how it is verified (e.g. comms_coverage min_bandwidth at target_node — for how many ticks? paid once or per tick?), default penalties, consortium legs and sponsor bounties.
2. History and timing: every RFP seen so far (ids, kinds, payouts, bid/delivery deadlines, target nodes, bid counts, winners) from runs/intel.jsonl and cache; do new waves appear (ids like wave_rfp_*), at what cadence; what is open right now and whether anything is biddable.
3. For each RFP kind that could plausibly recur at a LEO node we reach (leo_return, leo_freeflyer): the exact asset that would win it, cost to pre-position (kit + share of a flight), whether one of our existing stations already qualifies or would with one added module on a future station, and the expected value (payout x win chance - cost - default risk).
4. Services we could list with what we have (publish_service_listing kinds: haulage, power_supply, refining, survey_intel, commodity_supply, launch_rideshare, depot_fuel, software_license; set_utility_tariff for power_beamer/comms_relay/shipyard; selling parts/metals on the orderbook; selling repair to the many rival stations eroding at leo_freeflyer): is there ANY evidence of demand (fills in recent_trades, bids on the book, comms asking for something, rivals' utility_revenue on the leaderboard — Bluehats earned utility revenue: from what?). Give exact listing/tariff/order JSON for anything worth posting, priced so that it cannot hurt our own operations (never sell parts below our replacement cost of ~$5k/t, keep >=60 t).
5. Ranked recommendation: what to post now (if anything), what to pre-position on the next flight, and what to watch for.

B. Watcher tools/rfp_watch.py (stdlib + httpx only; read the env vars SPACERACE_API_URL / SPACERACE_API_TOKEN): every ~50 s poll /v1/rfps (and /v1/market/orderbook, /v1/comms) and write runs/swarm/rfp_watch.json with: tick, every RFP with ticks left to bid, a flag 'reachable' when target_node is null, earth, leo_return or leo_freeflyer and the kind is one we could serve per your analysis, any buy-side orders on the orderbook (someone wanting to buy something), any sell order for refined_rare / zero_g_semiconductors / rare_earths / water_ice anywhere, and new public comms. Append one line to runs/swarm/rfp_watch.log whenever something NEW and actionable appears (new biddable reachable RFP, a rare-material sell order, a buy order we could fill), prefixed 'ALERT'. It must never POST anything. Start it with `set -a; . ../.env; set +a; nohup uv run -q python -m tools.rfp_watch > runs/swarm/rfp_watch.out 2>&1 &`, confirm the first write, leave it running.
Final message = short summary of the report plus the watcher's status.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:07:51.943Z

Orchestrator: a teammate's read of the public leaderboard (tick ~2973) says the leader Banjo Aeronautics (co-36927, ~$38M, gaining ~$20k/tick) shows contracts_completed = 3 and no visible compute revenue (rivals' revenue fields may simply be redacted). Add a section to your report: what public data shows about HOW Banjo and other gaining teams earn — leaderboard fields per team (contracts_completed, contracts_defaulted, rfp_wins, consortium_wins, utility_revenue, milestones), which RFPs closed with winners, any P2P contract terms visible in /v1/p2p/listings or /v1/comms — and whether contracts (RFP, consortium or P2P) could be producing recurring income of that size. Also third place is now New Atlantis (~$4.9M, climbing from the $4.16M baseline): say what they appear to be doing.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:09:30.366Z

Orchestrator: correction and leads from a teammate's /v1/rfps snapshot at tick 2978 (verify with your own read): Banjo's 3 contracts_completed are ~$490 of data sales, so contracts are NOT its income; its lead is 18 compute stations. Awarded RFPs so far: leo_constellation_telemetry_sla (comms_coverage at leo_return, >=120 bandwidth, 'sustain 180', awarded to Bluehats co-36899 at $218k of $225k, bid tick 270, deadline 5780, not yet delivered); metallic_nea_thorium_return (7 t thorium to Earth, co-36912 at $980k); wave_rfp_2400 (10 t refined_rare to Earth, ceiling $789,750, max 2 winners, co-36912 at $631.8k, bid tick 2401, deadline 6000). So a wave did appear at tick 2400 and closed within about a tick of opening for bids — your watcher must poll often enough to catch a short bid window (say every 15-20 s) and the report should say exactly how long the wave_rfp_2400 bid window was and what a ready-to-send bid needs. /v1/rfps also lists public_utilities (Bluehats shipyards at leo_return and llo_depot at $5,500/t, a power beamer at leo_return; deepkang svc1_station at leo_return $3,500/t) — include what those tariffs tell us about real demand for services.

### Assistant · 2026-12-12T21:11:30.060Z

Writing the watcher now (GET-only, self-contained, no imports from the action-capable tooling).

### Assistant · 2026-12-12T21:22:55.745Z

Contracts and services will not replace compute income: the report is at `runs/swarm/contracts.md` (128 lines) and the watcher is running. No RFP is open, nothing is worth pre-positioning, and I took no game actions and spent nothing.

## What the report says

- **RFP mechanics:**
  - **Bid and bond:** the ask must be 35–100% of the ceiling; the bond is 10% of the ask, not of the ceiling.
  - **Scoring:** lowest `effective_score` wins. It equals ask / 0.955 on all three bids seen; I assume the form is ask / (0.7 + 0.3 × reliability). Reliability rises 0.035 per completed contract.
  - **Payment and checks:** winners are paid their own ask. No asset is checked at bid time.
  - **Unknowns:** default penalties are undocumented, and whether SLA payouts are lump-sum or per-tick could not be verified.
- **History:** ten RFPs so far — nine scripted (t180–1200) plus `wave_rfp_2400`. Seven drew no bid, three drew exactly one, none was contested.
- **Two corrections to the teammate's note:**
  - The `wave_rfp_2400` bid window was 150 ticks (2400 → 2550), about 6 min 15 s real time. It did not close after one tick; co-36912 simply bid at t2401.
  - `leo_constellation_telemetry_sla` is delivered: Bluehats is in `winners`, its bond reads 0 and its `rfp_wins` is 1.
- **Reachable kinds:** delivery deadlines are 3,600–8,800 ticks after release, so the order is bid, then build, then fly.
  - **Comms at leo_freeflyer:** one `comms_relay` as the 8th module on a compute kit, about $28k, for a payout up to $225k.
  - **Comms at leo_return:** needs its own $285k flight, about $359k all-in, so it loses money below a ~$450k ceiling.
  - **Buying a relay now:** roughly zero expected value.
- **Service demand:** none. No rival has ever posted a buy order and there are no trades. World `utility_revenue` totals about $62k for the whole match, and it is dish/relay peering fees, not power or berths. Bluehats' figure has been frozen at $15.9k since t1286.
- **Banjo:** its income is compute, not contracts. Its rate tracks the compute market and is now +$18.1k/tick.
- **New Atlantis:** $7.09M and rising, with $5.79M of assets at sso_polar. Its income best fits beamed energy, inferred from timing against world supply steps. It is $0.96M behind us and should pass us in roughly 200–600 ticks.
- **Recommendation:**
  1. Keep the bid JSON ready and send it on a watcher `ALERT`: ask 100% if `bid_count` is below `max_winners` near the close, otherwise 85%.
  2. Post a free 10 t structural_parts ask at $16,000 at leo_freeflyer. That is our full lifted replacement cost, and since Starbound's asks expired at t3243 nobody else offers parts there. It will probably never fill.
  3. Optional: a dish-peering tariff worth about $5–10/tick.

## Watcher

`tools/rfp_watch.py` has been running since t3143, with the first write confirmed and the latest at t3375. It only issues GET requests.

- **Poll interval:** 20 s (8 ticks), per your later instruction rather than the original ~50 s.
- **Output:** it rewrites `runs/swarm/rfp_watch.json` each poll and appends to `runs/swarm/rfp_watch.log`.
- **`ALERT` lines:** a new biddable reachable RFP (and again as `ALERT CLOSING` at 40 ticks or fewer left), a rare-material sell order, any rival buy order, a claimable consortium leg, or comms asking for something.
- **So far:** zero alerts; the log holds only advert comms.
