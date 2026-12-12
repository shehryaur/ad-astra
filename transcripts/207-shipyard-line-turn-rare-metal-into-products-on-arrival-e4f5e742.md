# Shipyard line: turn rare metal into products on arrival

- Thread id: `thread:delegated-task:command%3Amcp%3Ad4eb7e5d-faf0-48a2-a6cf-8ed2552d3897%3Adelegate-task%3Ae4f5e742-47a8-4211-a633-c3c427bf438b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T21:49:43.845Z
- Provider/model: pi / anthropic/claude-opus-5-5
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T21:49:43.848Z

Act as the implementation sub-agent for this task.

You are preparing the factory side of a lunar rare-metal business in the live game "Space Race" (match ends tick 10,080; now ~3,960). Work in ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace. Read: runs/swarm/BRIEF.md (house rules), runs/swarm/diversify_beam.md, diversify_other.md, compute_costdown.md, docs_snapshot/actions.txt (build_assembly use_local_fabrication, shipyards, set_policy recipe), docs_snapshot/physics.txt (zero-g manufacturing rule: 'undisturbed orbital microgravity', solar_power_transmitter coupling), runs/swarm/cache/live_v1_schema_t2008.json (server v18.3 schema), runs/swarm/cache/catalog.json (modules with fab_* bill-of-materials fields, recipes, frames and slot counts, economy params such as hub storage limits), tools/resupply_watch.py (functions tick(), q(), receipt(), get(), fly(): our proven flight sequence; import but do not edit), tools/beam_expand.py. Do not start sub-agents. STRICT: no spending, no stands, no launches; do not touch live stations or background processes; never call GET /v1/catalog or /v1/company/state; never print the API token (../.env). Free server actions you MAY send via control.client.CompanyClient.submit_actions (fresh idempotency keys; receipts appear in spacerace.db stream_packets): register_blueprint for candidate designs, and build_assembly with use_local_fabrication:true at leo_freeflyer ONLY as refusal probes for blueprints that need materials we do not have (the server answers with the exact missing bill of materials for free; if a probe could actually succeed with our stock — we hold ~350 t structural_parts, ~320 t metals, ~3 t avionics there — do not send it, describe it instead).

Verified facts: we own a stowed shipyard kit kit-38923 (blueprint shipyard_v1 bp-38852 = frame_orbital + shipyard_core + 2 solar_array + radiator, 9.9 t) on our Earth pad; two fabricators are in orbit at leo_freeflyer (recipe fabricate_parts works with silicon + metals); the server said vacuum-only blueprints need 'an active orbital ShipyardCore at an orbital node' (berth currently 0 t); a one-transmitter power satellite (frame_orbital + solar_power_transmitter + radiator, 7.8 t, $107,670) CAN be built on Earth and earns ~1.36 MWh/tick (36 are flying; beamed energy price is $224/MWh and falling); a two-transmitter blueprint was vacuum-only and needed 0.8 t refined_rare + 0.9 t zero_g_semiconductors; stations at one node share electrical power; refined_rare, semiconductors, ores and ice cannot be bought on Earth; we expect our own lunar refined_rare (up to ~0.3-0.48 t/tick at the mine) to start arriving at leo_freeflyer within a few hundred ticks; Albion (co-36917) and others run public shipyards and bid $120-135k/t for refined_rare.

Goal: when the first tonne of refined_rare reaches leo_freeflyer it is turned into the most valuable thing within ticks, with zero idle time. Deliver:
1. What to build with rare metal, ranked by income per tonne of refined_rare and per dollar, at today's prices and after our own supply moves them: six- (or max-) transmitter power satellites (exact slot/heat/power budget; BOM from catalog fab_* fields; MWh per tick; note the beamed price curve P = 480/(1+0.65 Q/Q_cap) with Q now ~234 MWh vs Q_cap ~132), zero_g_semiconductors / zblan_fiber / zero_g_biopharma (shipyard_core recipes; need Earth return to sell: another agent is building a reentry capsule), fabricate_avionics, locally fabricated compute stations, transmitters for sale to rivals, or selling the metal raw at $120-135k/t. Include what each needs besides rare metal (silicon, avionics, water ice) and whether those can be bought on Earth and lifted.
2. Shipyard deployment plan: where (leo_freeflyer with our fleet and parts vs elsewhere), when to fly kit-38923 (it can share a flight: our rocket lifts 23.6 t), whether one shipyard_core is enough throughput (fab_rate, shipyard_capacity_t 120 t berth, one build at a time?), what site program it needs (our station program flight_sw/site_compute_v4c.py is generic: does a shipyard need recipe/priority keys?), the vibration / 'undisturbed microgravity' rule for zero-g recipes when 50+ assets share the node and get repaired and evade debris every tick (would a quieter node be needed?).
3. Exact, ordered action JSON for: deploying the yard; starting fabricate_zero_g_semiconductors; registering the best satellite blueprint; build_assembly use_local_fabrication for it; binding its program and policy. Register the candidate blueprints now (free) and send the refusal probes so the BOMs in your report are the server's own words.
4. tools/yard_ops.py: small steps with receipt checks and --dry-run (same style as tools/moon_ops.py) for the above, plus an 'auto' mode the orchestrator can leave running: whenever node inventory holds enough refined_rare (read via the free compact /v1/company/telemetry pull, at most one call per 16 ticks) it starts the next most valuable build. Dry-run test everything.
5. runs/swarm/mining/Y_yard.md (under 100 lines, VERIFIED/ASSUMED marked): the ranked table, the plan, what to buy and lift now so nothing is missing when metal arrives (tonnes and dollars), and the three unknowns that only the first real tonne will settle.
Final message: best use of the first 5 t and of a steady 0.3 t/tick, what to order now, and when to fly the yard.

### Assistant · 2026-12-12T21:54:45.377Z

Register the candidate blueprints first (free).

### Assistant · 2026-12-12T22:02:10.921Z

The yard is ready to fly and the tooling is dry-run tested; nothing has been spent. The main finding changes the plan: once a reentry capsule has sold biopharma once, it beats every satellite per tonne of refined_rare. Until then, satellites beat selling the metal raw.

**What the server told us (free actions, tick 4156–4166)**
- I registered three blueprints: `beam_6_v1` (bp-41779), `beam_7_v1` (bp-41780) and `yard_big_v1` (bp-41781). Their bills of materials come from the server's own blueprint records, read in one telemetry pull (fee 0):
  - **beam_6:** 2.4 t refined_rare, 2.7 t semiconductors, 4.81 t avionics, 21.1 t parts. It is 27.8 t, makes 2,520 kW, and is vacuum-only.
  - **yard_big:** has 3× the fabrication rate (3.0) and a 360 t berth, and needs only 0.5 t semiconductors.
- **Refusal probes:**
  - beam_6 and yard_big were refused with "requires an active orbital ShipyardCore (berth 0t)".
  - beam_one_v1 and compute_v3b got past the capability check and were refused only on "need 0.40t / 0.30t refined_rare (have 0.00t)". So our fabricators are enough to build non-vacuum designs locally. The yard is only needed for semiconductors and multi-transmitter satellites.
- Six transmitters plus two radiators is the safe maximum on one frame (about 322 K by the radiator formula; seven would sit near 346 K, where throttling starts). Income per tonne of rare is the same per transmitter on any frame.

**Ranking per tonne of refined_rare**
Prices at tick 4279: beamed energy $165/MWh, compute $83. Both are falling fast; beamed energy dropped 26% in 230 ticks. Lifetime values below assume prices keep falling at that kind of pace, which is a guess.

| Use | Value per tonne |
|---|---|
| Biopharma returned by capsule | ≈$353k, once (capsule unproven) |
| Compute station built locally | $431/tick, ≈$241k lifetime |
| beam_6 satellite | $284/tick, ≈$198k lifetime; best income per dollar of cash ($3.34/tick per $1k) |
| Raw sale to rivals | $120–135k |
| Semiconductor or ZBLAN export | $150–190k |
| fabricate_avionics | $50k |
| Transmitters for rivals | no buyer seen |

**Best use of the first 5 t:** one beam_6 (4.12 t of rare, including what goes into semiconductors). It proves the yard, the local build and the six-transmitter output, and adds 8.16 MWh/tick. Hold the rest unless `auto` finds a complete build.

**Best use of a steady 0.3 t/tick:**
- Before a capsule has landed and sold: leave `yard_ops auto --allow beam6 v3b` running. It builds whatever is worth most per tonne and waits rather than burning rare on a worse option.
- If the capsule test is close: add `--hold-for-bio`.
- Once a capsule has sold biopharma: switch the yard to biopharma (it uses 0.25 t rare/tick, worth about $109k/tick gross), build `yard_big_v1` for the surplus, and lift 23.6 t of water ice per 30 ticks.

**What to order now (about $435k):** one rocket carrying kit-38923 (9.9 t), 9.7 t silicon (about $19k) and 4.0 t avionics (about $128k). With the 9.65 t of avionics already at leo_freeflyer, that covers about 9 t of rare. No parts are needed; 367 t are on hand.

**When to fly the yard:** now, at least 30 ticks before the first tonne. Stay at leo_freeflyer: it is the cleanest LEO node, with one dodge per about 2,000 yard-ticks.

**Needs your OK first:** two of our compute stations (asm-37938, asm-38421) run the parts recipe and would eat the yard's silicon in about 16 ticks. `yard_ops fab-off --i-have-ok` switches them to a recipe that can't run; we have 367 t of parts, so we lose nothing. Never switch them to `fabricate_avionics`, which consumes refined_rare.

**Three unknowns the first real tonne will settle:**
- how fast the yard actually produces, and what resets its zero-g warm-up at a node with 55 of our assets;
- whether the local beam_6 build goes through, how long it takes, and what value it adds to our score;
- whether six transmitters on one frame really earn 8.16 MWh/tick.

Files are in `spacerace/`:
- `tools/yard_ops.py` (steps for plan, fly, deploy, upload, bind, recipe, fab-off, probe, build, status and auto; at most one telemetry pull per 16 ticks)
- `runs/swarm/mining/Y_yard.md` (the report, 95 lines)
- `runs/swarm/mining/Y_site_yard_v1.py` (the yard's station program)
- `runs/swarm/mining/Y_rank.py` (the ranking calculation)
