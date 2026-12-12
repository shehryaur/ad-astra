# Ad Astra — state for autonomous running (written by the orchestrator at tick ~4655)

## Goal (user's standing orders)
1. Get hardware that sustains itself. 2. Scale it for income per tick. 3. Repeat in uncrowded markets.
The only live plan is the lunar rare-metal mine. Take risk for speed; losing rockets is acceptable. No more compute or
beamed-energy spending (both markets flooded; whole LEO fleet lost to the debris storm at leo_freeflyer, ticks 4380-4500).

## Position
Cash ~$10.9M, NEV ~$12.0M (6th). Income ~0. Match ends tick 10,080.
Rare-metals and zero-g markets: world supply 0. Best cell: Moon lat 18.0, lon -27.0, rare_earths 0.96 (pathfinder 2 landed there t3975).

## Proven live
launch (lifter_x2 bp-38376 + ascent_x4, 23.6 t to leo_freeflyer, az 73.691; passes on server 18.4) · kit deploy · in-orbit refuel
(must be LOX+LH2 together, ~85.7 % LOX) · transfer_propellant · LEO->llo_depot transfer (~4.43-4.52 km/s) · scan from LLO ·
powered landing (moon_descent_v1, ~1.84 km/s) · repack_assembly (needs >= 50 % health; kits do not erode).
Stand-proven only: big lander descent (bp-41821 + 22.6 t), return capsule (bp-42676 + reentry_v2, 8 t cargo).
Never done: running the mine, mass driver, LLO->LEO haul (needs aerobraking), Earth sale.

## Hard lessons
- Anything deployed in a debris orbit erodes (leo_freeflyer: 304 t debris at t4587, ~6-8 %/tick). Keep kits packed until the tick before departure.
- LH2 boils off (aboard ~0.22 %/tick, in node inventory ~0.9 %/tick); usable hydrolox ~ 7 x LH2. Top up last, land on arrival.
- Every deployed craft needs a site program bound in the deploy batch.
- The server changes version (18.3 <-> 18.4): stand-run before flying after any change; never index telem keys without a fallback.
- GET /v1/catalog costs ~$266; never call /v1/company/state. Compact /v1/company/telemetry is free (6 per 8 ticks).
- Do not advertise that we want or have rare metal until >= 2 t is in LEO.

- Organisers say debris rises for the rest of the match: never STATION a working asset in low Earth orbit. LEO is a
  pass-through only (kits packed, depart within a tick or two). Working assets live on the lunar surface or in lunar orbit
  (llo_depot: 0.0 t debris). Sell by flying product straight from the Moon to an Earth pad.

## Running agents (reports in runs/swarm/mining/)
- Flight director (authority to act and spend): assembling lander + rig at leo_freeflyer with the lander kept packed (plan m3b);
  log m3_flight.log, milestones STATUS.txt, plan m4_plan.md (leo_return fallback).
- Heavy lifter (80 t class, new ascent law for leo_return): HL_lifter.md.
- Sales chain without LEO parking (direct Moon-to-Earth capsule, Earth export sale, shipyard at llo_depot): S_sales.md, tools/moon_sales.py.
Finished reports: HL_lifter (lifter_hl bp-43234: 60 t to leo_return; lifter_x2 + ascent_hl gnc-43472: 24 t to leo_return), A_descent, B_transfer, C_site, D_ops, H_haul (tug + aerobrake, ~$595k for first 7 t), R_return (capsule),
Y_yard (shipyard, tools/yard_ops.py), M_rivals, market_plan, stage2_manifest.

## After the rig lands
1. Confirm refined_rare accumulates at 'site:moon:18.0:-27.0' (compact telemetry inventories).
2. Fly the haul tug (H_haul.md: `moon_ops --tag h1 stack-kits tugh` ...) so it is at llo_depot before the first shot; run the free mass-driver probes.
3. Follow S_sales.md: capsules go straight from the Moon to Earth; any shipyard goes to llo_depot, not LEO.
4. First products: one six-transmitter satellite or zero-g goods returned by capsule; sell a little raw metal at $120k+/t to named buyers.
5. Then scale: second rig, second tug.

## Daemons
All fleet daemons are stopped (repair_watch, resupply_watch, beam_expand, watchdog). rfp_watch (read-only alerts) and
intel_watch are running. Do not restart the fleet daemons.

## For the watchdog (the agent that sends the user's turns)
You stand in for the user. The user's standing orders are at the top of this file; their style is short and urgent.
What to ask the orchestrator each turn, in this order:
1. "Where are we?" — it must answer with tick, cash, income per tick, rank, and the mine's current step from
   runs/swarm/mining/STATUS.txt. Push back if it reports a plan as if it were a result.
2. If the rig has not landed: "What is blocking the landing and what did you do about it in the last 100 ticks?"
3. If the rig has landed: "Is metal accumulating? When is the first sale?" then "Scale it" (second rig, more capsules) once
   one sale has cleared. The user will commit up to ~$10M once the chain works end to end.
4. Never approve new compute or power-satellite spending, anything parked in low Earth orbit, or advertising our rare metal
   before >= 2 t is deliverable.
Things only a human can do (ask the real user if they are around): talk to other teams at the venue; ask the organisers
about the mid-match server changes (a rollback destroyed a $480k launch at tick 2003) and about leaderboard corrections.

## If everything is wiped and has to be rebuilt
Symptoms: no assemblies in telemetry, cash near $4M, tick reset, or the token rejected.
1. Check the server first: `curl $SPACERACE_API_URL/v1/health` (tick, paused?) and `/v1/company/whoami` with the bearer token
   from `../.env`. If the token is rejected, the company must be re-registered (`uv run -q python -m control register`,
   one shot, never retried) and the new token saved to `../.env`.
2. Restart the ground segment from `systems-of-intelligence/spacerace`: `set -a; . ../.env; set +a` then
   `nohup uv run python -m supervisor &` (ingestor + control; it fills spacerace.db). Check `uv run -q python -m control status`.
3. Check the server version (`/v1/schema` -> version) and re-run one $2,000 ascent stand before any launch.
4. Blueprints and uploaded programs may be gone. Everything needed to recreate them is on disk:
   - rockets: runs/swarm/lifter_x2_action.json (23.6 t to leo_freeflyer with flight_sw/ascent_x4.py);
     runs/swarm/mining/HL_lifter.md (lifter_hl 60 t and lifter_x2 24 t to leo_return with flight_sw/ascent_hl.py);
   - lunar vehicles and rig: runs/swarm/mining/stage2_designs.json, mining.md section 4; programs flight_sw/moon_descent.py,
     flight_sw/site_mine_v1.py, flight_sw/site_pathfinder_v1.py; return capsule: R_return.md + flight_sw/reentry_v2.py;
   - station program (only if ever needed again): flight_sw/site_compute_v4c.py.
   design_parametric_vehicle / register_blueprint / upload_* are free; re-send them and use the NEW ids from the receipts.
5. Do NOT rebuild the old business (compute stations, power satellites in LEO). Go straight to the Moon:
   scan result is known (lat 18.0, lon -27.0, rare_earths 0.96; whole region lat -5..45, lon -65..-15 is rich), so no
   pathfinder is needed; run the mine stack (m4_plan.md / stage2_manifest.md, tools/moon_ops.py), keep kits packed in LEO,
   land at a lunar sunrise, then the sales chain in S_sales.md.
6. Tools that drive the flights: tools/moon_ops.py (steps, --dry-run), tools/moon_transfer.py (--calibrated windows),
   tools/resupply_watch.py (fly(): one lifter_x2 flight with receipts checks). Logs: runs/swarm/mining/*.log.

## UPDATE tick 5380 — THE MINE IS RUNNING (read this first)
- Rig 'rig-m6' asm-44946 landed t5264 at site:moon:18.0:-27.0, deployed t~5280, program site_mine_v1, recipe refine_rare_earths.
  It survived its first night (battery back to 2,870 kWh at t5363). Stock: 8.17 t refined_rare at t5363 (~0.1 t/tick average).
- Mass driver works to llo_depot / lunar_gateway / eml2_halo (700 kWh/t, 2 ticks); NOT to LEO or GEO directly.
  Daemon tools/md_shooter.py ships refined_rare to llo_depot in daylight only (log runs/swarm/mining/md_shooter.log).
  Never fire at night: the rig needs almost its whole battery to survive 41 dark ticks.
- Shipment 1 hardware: tug 'tug-s1' asm-45241 left LEO t5377 carrying packed return capsule kit-45197 (ret_cap_v3 bp-42676)
  + capsule methalox as cargo; ETA llo_depot t5390. Old tug 'tug-t1' asm-44163 is also at llo_depot. Lander asm-44756 sits by the rig.
- NEXT (orchestrator does this itself, no sub-agents for flights): when >= 6 t refined_rare is at llo_depot (first daylight
  shots from t~5421): deploy_kit kit-45197 at llo_depot, refuel it (lox 3.12 + lch4 0.88 from node inventory, in one refuel),
  upload/bind flight_sw/reentry_v2.py for phase atmospheric_reentry, then launch_transit capsule -> earth_alice_springs with
  cargo {refined_rare: 6-8}, entry_fpa_deg about -6 (lunar return; stand-proven at 11 km/s), then spot_trade negative delta
  at the pad. All of that is UNFLOWN: read each receipt. See runs/swarm/mining/R_return.md.
- Economics warning: one capsule trip costs ~$0.8M (two rockets + tug + capsule) and 8 t of refined_rare sells for ~$470k
  on Earth. The first trip is to prove the chain and read the real price. To make money per trip the cargo must be worth
  > $100k/t (pgms, thorium, zero-g goods) or trips must get cheaper; S_sales.md (agent still running) is working on that.
- What worked for the landing (repeat exactly): tools runs/swarm/mining/m6_chain.py (3 waves of parallel lifter_x2 to
  leo_freeflyer, lander kit packed until the last wave, full tank 150/25, depart on time) + m6_land.py (land on arrival
  after a fuel check). Never park a hydrolox vehicle and top it up at the Moon: that crashed lander-m4 (t5095).
- Cash ~$2.7M at t5380. All compute/beam daemons stay off.
