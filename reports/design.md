# design.md — STATION DESIGNER report (data to tick 1043)

**Verdict: do not build yet.** `compute_v3` below is power- and heat-safe by arithmetic fitted to our own telemetry,
but payback is 270–480 ticks at $311–$250 and no station of ours has ever held health for that long. One unexplained
health decay (F5) and two server behaviours (slot limit, kit-mass limit) must be confirmed first. All are cheap to test.

**Disclosure:** I called `GET /v1/catalog` twice (t877, t1043) before COST ALERT 2, so ≈$530 of the leak is mine.
No loops, none running. I never called `/v1/company/state` or `/telemetry`. I also read `/v1/market/macro`, docs, openapi.

## Findings
F1. **compute_v2 was not under-built for power; it lost health.** VERIFIED (state snapshot t950 + telemetry).
  Blueprint stats: gen 360 kW nominal, draw 188.5, heat 193, reject 570, battery 940 kWh.
  Generation fitted from battery slopes (t768, t846–889): **gen ≈ 360 × 0.59 × health** = 212 kW at health 1.0.
  That covers 188.5 kW with 12 % margin, so v2 sustains 100 % duty only while health ≥ 0.89. It was at 0.58 after
  three debris strikes (t629–654) and never recovered. The brief's "solar far below 180 kW" is true only because health was 0.2–0.35.
F2. **Everything scales with health.** VERIFIED: revenue = 4.5 × duty × health × power_ratio × price
  (t577: $2,606 = 4.5 × $579; t766: duty 0.6, h 0.35 → $458; t768: duty 0.2 → $152). Radiator capacity too:
  `Q = reject × health × louver(T) × (T⁴ − 3.226e9)/9.19e9` reproduces 278.4 K@h0.57, 281.4 K@h0.39, 324 K@h0.22, 329 K@h0.20.
F3. **No eclipse bridging is needed.** VERIFIED: battery sat flat at 940 kWh for 100 ticks at duty 0.2; the server
  averages sunlight over the tick. A battery_bank only buffers faults. Frame + cluster already store 90 kWh.
F4. **`repair_kw` draws nothing and repairs nothing in orbit.** VERIFIED by energy balance (80 kW commanded at t766–845,
  balance closes with 0 kW). Repair needs co-located structural_parts. Do not budget 20 kW for it; do not count on it.
F5. **Unexplained decay: health × 0.9953 per tick from t665 to the wreck** (0.57 → 0.05), independent of duty.
  VERIFIED as a rate; cause UNKNOWN. It was absent at t580–628 (h 1.0, duty 0) and on station-1 at h 0.69 idle.
  It began the tick the first program with `auto_repair: True` + running compute was bound. Candidates: auto_repair
  without parts, running compute while damaged, or the debris field after launcher-5 broke up. This is the top risk.
F6. **Debris strikes hit only "unautonomous/unpowered" stations** (13 strikes); with `evade_conjunction` bound, 4 of 4
  conjunctions were dodged. VERIFIED (events). Each strike costs 14 % health.
F7. **Pass fraction at leo_freeflyer = 0.905** (one low_rate_beacon tick in ~13, t580–889). VERIFIED.
  Bandwidth cap: node link shows 150,000 kbps → 125 PFLOP. Not binding up to 27 clusters. VERIFIED (snapshot t950).
F8. **Price:** $274.5/PFLOP-tick at t1043, world supply 182 vs capacity 94. VERIFIED (macro). Adding 9 PFLOP → $267.
F9. **Launcher:** `lifter_clone_v1` has `cargo_capacity_t` 13.5 (snapshot). Local twin (launch agent's calibrated
  `launch_sim.py`, 9 dispersion corners, az 73.691): with the 60 t RTLS reserve it lifts 16 t; **with the reserve
  burned (expendable stage 1) it lifts 23.6 t 9/9 with 3.2 t fuel left, 26 t 9/9 with 1.3 t**, 30 t fails. VERIFIED in twin only.
  Boosters have never been recovered, so the reserve buys nothing today.
F10. **Parametric solar/radiator area is worse than modules** (0.32 kW/m² and 0.75 kW/m², but ~2.5× the mass and cost per
  kW, from starter-lifter vs clone blueprint deltas). VERIFIED arithmetic on two blueprints. Use modules.

## Node comparison (catalog t1043; reachability from Alice Springs, lat −23.7)
| node | debris t / risk | sun factor | reachable with our stages | verdict |
|---|---|---|---|---|
| leo_freeflyer | 12.4 / 42 % (was 3.8 / 28 % before our wreck; decays ~0.08 t/tick) | 0.59 measured | az 73.691 or 106.309, plane change 0 (flown t575) | **chosen** |
| leo_return | 0.6 / 18 % (was 23 / 84 % at t877) | 0.68 measured (station-1 power_ratio 0.44) | az 42.669; twin: 12.9 t only 5/9 with reserve | alternative, see below |
| leo_equatorial | 19.6 / 62 % | — | needs 21° plane change ≈ 2.8 km/s | no |
| sso_polar | 115 / 100 % | — | twin: 0/9 at any payload | no |
| meo_ring, geo_ring | 1.6 / 2.8 %, 5.2 / 8.3 % | ~0.86, ~0.98 (docs, unmeasured) | need a transfer stage we have not designed or flown | later |
leo_return is now cleaner and sunnier than freeflyer, and our own dish serves it with no peering (snapshot: freeflyer
links via co-36899's dish, $180 fee). I did not twin leo_return without the RTLS reserve; if the launch agent shows
≥ 23.6 t there, prefer it (az 42.669). Debris figures move fast; re-read the cached catalog before committing.

## compute_v3 (file `runs/swarm/compute_v3.json`)
`{"name":"compute_v3","frame":"frame_orbital","modules":["compute_cluster","solar_array"×4,"radiator"×3]}` — 8 of 8 slots.
| budget | value (catalog arithmetic) |
|---|---|
| mass | 3.0 + 2.4 + 4×0.85 + 3×1.0 = **11.8 t** |
| build cost | (34 + 72 + 60 + 27) k × 0.97 = **$187,210** |
| power in | 480 kW nominal × 0.59 = 283 kW at health 1.0 |
| power out | 180 + 4 (frame) + 4.5 (radiators) = 188.5 kW → 50 % margin; full duty down to **health 0.67** |
| heat | 176 + 16 + 3 = 195 kW vs reject 570 kW → 285 K at h 1.0, 296 K at h 0.7 (band 238–335 K) |
| storage | 90 kWh (no battery_bank, per F3) |
Twin run (`runs/swarm/cache/design_station_sim.py`, 60 ticks, $274): h 1.0 → $1,116/tick, Tmax 285 K, 0 brownouts;
with the F5 decay → $974/tick average, still duty 1.0 at tick 60 (v2 would be at duty 0.82).
Why not two clusters on one frame: 2 clusters need 373 kW = 6.3 arrays plus ≥ 2 radiators = 10+ slots; frame_orbital has 8.
The way to more clusters per launch is **two kits on one launch** (`launch_transit … kits:[a,b]`), 23.6 t.

## Launcher: `lifter_x2` (file `runs/swarm/lifter_x2_action.json`)
Same two stages as the clone, stage 1 `reusable:false`, `cargo_capacity_t` 26. Fly with `stage_sep_fuel_t = 0`.
Cost is UNVERIFIED until the design receipt prints it (clone: $190,682; expect about the same). Fuel ≈ $110k
(five past fills: $104–125k). The existing ascent program was only twinned at this mass, not stand-qualified.

## Economics (health 1.0, pass 0.905; payback = total cost ÷ revenue, no decay)
| option | PFLOP | kits | + launcher + fuel | $/PFLOP | $/tick @311 / @250 | payback ticks @311 / @250 |
|---|---|---|---|---|---|---|
| 1 × compute_v3 on existing clone | 4.5 | $187k | $488k | $108k | 1,267 / 1,018 | 385 / 479 |
| **2 × compute_v3 on lifter_x2** | 9.0 | $374k | $675k | **$75k** | 2,533 / 2,036 | **267 / 332** |
| compute_v3 + beam_v1 on lifter_x2 | 4.5 + 2.65 MWh | $361k | $662k | — | 2,473 / 2,224 | 267 / 297 |
| 5 SPT + 2 radiators (24.0 t) | 6.64 MWh | $380k | $681k | — | 2,960 (energy at $446) | 230 |
At today's $274 the dual-compute option earns $2,175/tick → 310 ticks. With the F5 decay unsolved, none of these pays back.
The leader's ≈ $20k/PFLOP is appraised station hardware; ours is $41.6k/PFLOP for the kits alone, $75k with the launch.
We cannot match it from LEO with 8-slot frames: the gap is launch cost and 0.59 sun, not the cluster.

## Beamed-energy variant `beam_v1` (file `runs/swarm/beam_v1.json`): 2 SPT + 1 radiator
Catalog arithmetic: 11.6 t, $173,630, heat 139 kW vs reject 258 kW → 301 K, self-powered (840 kW nominal, 25.5 kW draw).
Output = 2 × 0.42 MW × 8.64 h × 0.62 (LEO coupling, docs) × 0.59 (sun) = **2.65 MWh/tick** → $1,206/tick at $455.
UNVERIFIED, we have never flown one: (a) whether revenue needs a `power_beam_target_node` or receiver, (b) whether the
0.82 `power_beam_efficiency` applies (would give $990/tick), (c) whether the sun factor is applied on top of coupling.
The energy market is 6 % saturated against compute's 194 %, so its price will hold longer. It is the better second kit
once (a)–(c) are known; it is a guess until then.

## Recommended actions, in order (first three are free)
1. Register and read receipts (no cash; confirms 8-slot acceptance and prints launcher dry mass and cost):
   `uv run -q python -m control blueprint register --file runs/swarm/compute_v3.json`
   `uv run -q python -m control blueprint register --file runs/swarm/beam_v1.json`
   POST the action in `runs/swarm/lifter_x2_action.json` (the CLI only does `register_blueprint`).
   Stop if lifter_x2 cost > $230k or dry mass > 47.2 t (the twin assumed the clone's mass).
2. Ask a rival or read `/v1/comms`/docs for how SPT revenue is credited (resolves beam (a)–(c)) before buying beam_v1.
3. Program rules for v3 (program agent): bind in the same tick as `deploy_kit`; `evade_conjunction` always;
   duty = clamp((gen − base) / 180, 0, 1) so the battery never empties; **`auto_repair` off** until F5 is resolved.
4. $750 autonomy stand, `kessler_debris`, 72 ticks, the exact v3 program. Must show: `survived: true`, final health ≥ 0.95,
   0 brownout ticks, 0 overheat ticks, max bus < 335 K. Read the per-tick `health` in the trace.
5. Second $750 run, same seed, `auto_repair: True`. If health falls ~0.5 %/tick only in this run, F5 is solved.
   The stand takes no blueprint_id, so it tests the program, not compute_v3's power budget; that rests on F1–F3.
6. $2,000 flight stand: `blueprint_id lifter_x2`, `payload_mass_t 23.6`, az 73.691, ascent program with reserve 0.
   Go only if orbit is achieved with ≥ 2 t propellant remaining.
7. Only then: build 2 × compute_v3 (packed) + lifter_x2, launch az **73.691** to leo_freeflyer, deploy and bind both
   in the arrival tick, leave the launcher alone (no deorbit). Hold further spend until 100 ticks at health ≥ 0.95.

## Top 3 risks
1. **F5 health decay (0.47 %/tick, cause unknown).** At that rate revenue halves every 150 ticks and nothing pays back.
2. **Compute price.** Supply went 29 → 182 PFLOP in 320 ticks; at 400 PFLOP the price is $164 and dual-v3 payback is 500+ ticks.
3. **Unflown assumptions in the launch:** kit mass limited by `cargo_capacity_t`, two kits per `launch_transit`, and a
   23.6 t ascent with 3.2 t margin (twin only). Any one failing loses the $675k. leo_freeflyer debris (42 %) is ours and still high.
