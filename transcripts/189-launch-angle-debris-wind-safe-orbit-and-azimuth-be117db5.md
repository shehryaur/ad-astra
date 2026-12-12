# Launch angle, debris + wind: safe orbit and azimuth

- Thread id: `thread:delegated-task:command%3Amcp%3A6d2e86ed-cf06-4696-9e2b-d6b72f6458af%3Adelegate-task%3Abe117db5-2dd3-4dd5-8ee4-56c68c6a3e61`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:37:24.533Z
- Provider/model: pi / anthropic/claude-fable-5-2
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:37:24.535Z

Act as the research sub-agent for this task.

First read ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace/runs/swarm/BRIEF.md in full and obey its rules. You are the LAUNCH & DEBRIS analyst in a swarm. Other children already cover station blueprint design (runs/swarm/design.md), station survival program (runs/swarm/survival.md), markets (runs/swarm/market.md) and an action audit (runs/swarm/results.md) — read any that exist, do not redo them.

A teammate believes our rockets/stations 'got intercepted by debris and because of the wind'. Establish exactly what happened and compute the launch geometry that avoids it next time, from the given equations.

Do:
1. Evidence: from spacerace.db (read-only; stream_packets kind event / flight_playback / action_receipt, flight_logs, control_missions) list every launch (5 of them: azimuth 42.7° → inc 51.6° to leo_return x4; azimuth 73.7° → inc 28.5° to leo_freeflyer x1) with weather at launch (wind_shear_ms, clearance), Max-Q, outcome, and every debris strike / Kessler collision / conjunction event with tick, node, relative speed, and whether the victim was powered/autonomous. State plainly whether wind or debris ever destroyed a rocket in ascent, versus stations after deployment, versus our own launcher stages left in orbit creating the debris (e.g. launcher-5 RUD at tick 629 added 9 t of debris at leo_freeflyer).
2. Rules: from docs_snapshot/physics.txt + actions.txt + live /docs/physics and /v1/catalog extract the exact debris model (orbital_debris_t per node, collision_risk_pct formula, what generates debris, decay/cleanup rate per node/altitude, who gets hit, how evade_conjunction and power state change the odds), the weather model (wind_shear limits, scrub/caution, weather_override 1.65x shear, lightning RUD), and the launch equations (cos(inc) = cos(lat)·sin(az), range-safety corridor for earth_alice_springs, node inclinations/altitudes, plane-change Δv).
3. Live data: current orbital_debris_t / collision risk for each candidate Earth-orbit node (catalog, public node/beacon endpoints in /v1/openapi.json, or our telemetry). Rank nodes by debris risk now and its trend.
4. Compute: for earth_alice_springs (take lat/lon and azimuth corridor from the catalog) the exact launch_azimuth_deg to each candidate node (leo_return, leo_freeflyer, sso_polar, meo_ring, geo_ring and any others), whether it lies inside the corridor, the plane-change Δv if not, and the payload our existing launcher blueprint delivers there (use astro/ and sim/ in this repo — run the local twin, cost $0). Also give a weather go/no-go rule (max wind_shear_ms, required clearance) and the disposal rule for spent launcher stages so we stop seeding our own debris (e.g. deorbit/scrap_assembly/repack — find what the rules allow).

No spending, no game actions. Report file: runs/swarm/launch.md, ending with one recommended (node, azimuth, weather rule, stage-disposal rule) and the exact `uv run -q python -m control first-orbit ...` style command (check its --help) the orchestrator should run.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:41:45.206Z

Orchestrator update (keep working on your task): (1) station asm-37139 was shattered at tick 970 (+9.8 t more debris at leo_freeflyer) — we have zero assets. (2) COST ALERT: something charges us $240–315 every few ticks; it matches excess pulls of GET /v1/company/telemetry or /v1/company/state (or hosted-MCP tools returning company state). Do not call those. If you have called them, stop and say so in your report. See the new section at the end of runs/swarm/BRIEF.md. (3) runs/swarm/results.md now exists (action audit incl. fuel cost ~$110k per launch at spot).

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T19:44:02.214Z

Orchestrator: cash-leak cause found. Every GET /v1/catalog bills ~$266 (DSN downlink fee) — your background loop fetching the catalog every 45 s is part of it. STOP fetching /v1/catalog now and kill any such loop; use runs/swarm/cache/catalog.json (tick 1022) and the cat_*.json you already have for the debris trend. See 'COST ALERT 2' at the end of runs/swarm/BRIEF.md. Continue your task.

### Assistant · 2026-12-12T19:46:09.834Z

Report is at `runs/swarm/launch.md`. Wind and debris never destroyed a rocket in ascent: all 5 launches reached orbit in clear weather (shear 5.92 m/s, Max-Q 21 kPa against a 52 kPa limit).

**Disclosure:** I fetched `GET /v1/catalog` 8 times (ticks 931–1015) before COST ALERT 2, about $2.1k in DSN fees. That loop has finished and nothing is running. I never called `/v1/company/telemetry` or `/v1/company/state`.

## What actually happened
- **Thermal runaway killed the hardware first.** Seven craft went over 395 K between ticks 397 and 463.
- **Debris only hit craft that were unpowered or disabled.** There were 13 strikes at about 14 % health each, all labelled "unautonomous/unpowered", and 4 dodges.
- **We seeded most of the debris ourselves.** Eight Kessler break-ups of our own wrecks put about 82 t into `leo_return`. The launcher-5 deorbit at tick 629 (no heatshield) added 9 t at `leo_freeflyer`, and station-v2-1 took three strikes within 25 ticks of it.

## Debris rules
The debris model is not in any doc; these numbers are measured from cached catalogs.
- **Decay per tick:** `leo_return` 2.53 % (half-life 27 ticks), `leo_freeflyer` 0.60 % (115 ticks), `leo_equatorial` / `sso_polar` / `meo_ring` 0.10 %, `geo_ring` 0.05 %.
- **Risk:** roughly 3 % per tonne in LEO plus a per-node floor; this is a fit, not a formula.

## Nodes we can reach from earth_alice_springs
The corridor is 35°–190°, latitude −23.7°.

| node | azimuth | debris t / risk % (tick 1022) | payload with existing launcher |
|---|---|---|---|
| `leo_return` | 42.669° (or 137.331°) | 0.95 / 19.8, falling fast | 11 t safe; 12.9 t works in only 5 of 9 dispersion cases |
| `leo_freeflyer` | 73.691° (or 106.309°) | 14.1 / 46.7, below 5 t around tick 1195 | 17 t |
| `sso_polar` | 188.305° | 118 / 100 | not flyable in the twin |

- **Out of reach:** `leo_equatorial` needs a 2.8 km/s plane change. `meo_ring` and `geo_ring` need 3.4–3.9 km/s after LEO, and the upper stage has about 0.8 km/s. `survival.md` prefers `meo_ring` "if reachable"; it is not.
- **Payload figures** come from the local twin flying `flight_sw/ascent_live.py`, the program flown on all 5 launches. It needed 4 t of ballast to match the two live flights, so treat the limits as ±1 t.
- **Wind:** the twin shows it is irrelevant up to 56 m/s shear (Max-Q 22 kPa). Only a `weather_override` launch at the worst scrub level breaks the vehicle up.

## Recommendation
- **Node and azimuth:** `leo_return` at 42.669°, with the kit at 11 t or less. If the v3 kit is 11–17 t, the only option is `leo_freeflyer` at 73.691°, and only once its debris is below about 5 t.
- **Weather:** launch on `clear` only (shear ≤ 22 m/s). Never use `weather_override`.
- **Stage disposal:** send `{"kind":"scrap_assembly","assembly_id":"<launcher asm>"}` the tick after `deploy_kit`. Never deorbit a launcher, and never leave anything unpowered in orbit. We have never run `scrap_assembly`, so "adds no debris" is assumed from the action text.

```
uv run -q python -m control first-orbit --dest leo_return --assembly <asm-id> --mission-id orbit-v3-1 \
  --program flight_sw/ascent_live.py --booster-program flight_sw/booster_rtls.py \
  --blueprint bp-37001 --kit <kit-id>
```

Stand run #12 already covers this program pair, blueprint, port and azimuth, so no new stand fee is due. Do not add `--refresh-catalog` (it triggers the $266 fetch). I suggest one catalog refresh right before launch to confirm `leo_return` debris is still under 3 t.
