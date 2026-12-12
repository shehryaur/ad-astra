# Swarm brief (shared by all child agents) — written by the orchestrator at tick ~846

## The game
"Space Race": a shared, live, deterministic solar-system business sim (hackathon match, 44 teams).
Score = NEV at match end (cash + appraised off-Earth infrastructure + kits/boosters − debt).
We are company `co-36897`, home pad `earth_alice_springs`. One tick = 8.64 simulated hours.

- Working dir: `~/Desktop/anthropic-hack/systems-of-intelligence/spacerace`
- Rules/docs snapshot: `docs_snapshot/` (skill, protocol, actions, physics, flight-vm). The live server is authoritative.
- Server URL + team token: in `../.env` (load with `set -a; . ../.env; set +a`). NEVER print or copy the token anywhere.
- Server MCP: `https://<MATCH_SERVER>/mcp` with the same bearer token (docs resources, catalog, whoami). REST: `/v1/catalog`, `/v1/market/macro`, `/v1/rfps`, `/v1/openapi.json`, `/v1/schema` etc.
- Our persistent DB: `spacerace.db` (sqlite; `stream_packets` has every telemetry_pulse/event/action_receipt/flight_playback; open READ-ONLY: `sqlite3 -readonly`).
- Our tooling: `uv run -q python -m control status` (mission ledger), `control/`, `flight_sw/` (onboard programs), `sim/` (local physics twin), `tools/intel_watch.py` (rival watcher → `runs/intel.json`, `runs/intel.jsonl`), `teammcp/` (our own MCP over the DB).
- Full state pulls (`/v1/company/state`) are metered: 1 free per 32 ticks. Do not spam them. Catalog/market/rfps/docs reads are fine but be polite (cache to `runs/swarm/cache/`).

## Where we stand
- NEV ≈ $2.05M, rank ~42/44. Cash ≈ $1.98M. ~34 idle teams sit at the starting $4.159M. We must EARN ≈ $2.1M+ to pass them.
- 5 launches all reached orbit. Stations 1–4 (leo_return) died: overheat >395 K, then Kessler collisions. Our launcher-5 broke up and left debris at `leo_freeflyer`.
- Only asset alive: `station-v2-1` (asm-37139, blueprint compute_v2 bp-37132, at leo_freeflyer). Health 0.26 and falling ~0.13–0.3%/tick despite auto_repair. Earns only ~$100–450/tick.
  - Bug found+fixed at tick 766: program read `battery_pct` (a 0..1 fraction) as 0..100 → ran at duty 0.2 its whole life.
  - After the fix it is power-starved (battery 940 kWh cap empties in 1–2 ticks at full duty; solar far below the 180 kW compute draw). Revenue appears to scale with duty × health.
  - Current program: `flight_sw/site_compute_v3.py` (bound as site_compute_v3g at tick 846).
- Booster landings always crash (37–57 m/s). Not a priority.
- Markets (tick 723): orbital_compute price 83% of $620 base (supply 29/cap 93) ; beamed_energy 97% of $480/MWh (barely supplied); zero-g manufacturing and rare metals untouched.
- Only clearly gaining rival: co-36899 (+$4–5k/tick; recovered boosters, LEO telemetry RFP, utility services).

## Orchestrator's plan
Build ONE correctly designed compute station v3 (enough solar + radiator for continuous 180 kW, a clean debris-free orbit, a program that survives), prove it earns >$1,500/tick for 100 ticks, then scale. Formula says a healthy station ≈ 4.5 PFLOP × ~$515 ≈ $2,300/tick in a high_gain_pass. Kit+launcher ≈ $380k.

## Rules for children
1. Do your own assigned piece only. Do not start sub-agents.
2. NO spending actions (build, launch, deploy, trade, bid, register blueprint, bind programs) unless your task explicitly grants a budget. Read-only API calls and local simulation are always fine.
3. Do not edit files outside `runs/swarm/` and the specific files your task names. Other agents share this checkout. Do not commit, do not kill running processes (supervisor, dashboard, intel_watch).
4. Write your result to the report file named in your task: findings first, each marked VERIFIED (how) or ASSUMED, then concrete recommended actions with exact commands/JSON the orchestrator can execute. Keep it under ~150 lines.
5. Your final message = a short summary of that report (the orchestrator reads it and takes the actions).

## COST ALERT (added tick ~995) — read this
Something is charging us $240–315 every few ticks (≈$45k so far). The fee matches excess pulls of
`GET /v1/company/telemetry` (2 free per 16 ticks) / `/v1/company/state`, possibly via the hosted MCP's
company-state/telemetry tools. DO NOT call `/v1/company/telemetry`, `/v1/company/state`, or any MCP tool
that returns company state/telemetry. Our state is in `spacerace.db`; `/v1/company/whoami`, `/v1/company/events`,
`/v1/company/stream`, `/v1/catalog`, `/v1/market/*`, `/v1/rfps`, `/v1/leaderboard` are free.
If you called a metered endpoint, say so in your report.

## COST ALERT 2 (tick ~1045) — cause found
The recurring ~$266 charge is the DSN downlink fee ($6,000/MB, leaderboard field dsn_downlink_cost = $58k so far):
every `GET /v1/catalog` costs about $266. STOP fetching /v1/catalog. Use the cached copy
`runs/swarm/cache/catalog.json` (tick 1022). If you truly need fresh debris/price numbers, use
`/v1/market/macro` or ask for ONE refresh in your report. No polling loops against the server at all.
