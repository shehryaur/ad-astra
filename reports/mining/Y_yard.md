# Y_yard.md — turning lunar refined_rare into money at leo_freeflyer (data to tick 4279)
V = VERIFIED (source), A = ASSUMED. Spend: $0. Server actions sent: 1 register batch (3 blueprints), 1 probe batch
(4 local builds, all refused), 1 compact telemetry pull (fee 0.0), 2 × `/v1/market/macro`. No catalog/state call.
## Server's own words (t4156–4166)
- Registered (V receipts): `beam_6_v1` **bp-41779**, `beam_7_v1` bp-41780, `yard_big_v1` bp-41781 (frame_shipyard + core + 3 arrays + radiator).
- Blueprint records (V compact telemetry t4161, `blueprints.*.fab_*`):
  | bp | mass | refined_rare | semis | avionics | parts | heat / reject kW | gen kW | vacuum |
  |---|---|---|---|---|---|---|---|---|
  | beam_6_v1 | 27.8 t | **2.4** | **2.7** | 4.81 | 21.1 | 411 / 582 | 2,520 (draw 79) | yes |
  | beam_7_v1 | 30.6 t | 2.8 | 3.15 | 5.38 | 23.0 | 479 / 438 | 2,940 | yes |
  | beam_one_v1 | 7.8 t | 0.4 | 0.45 | 1.48 | 6.2 | 71 / 222 | 420 | **no** |
  | compute_v3b | 10.8 t | 0.3 | 0.75 | 2.24 | 8.5 | 195 / 390 | 480 | no |
  | yard_big_v1 | 21.75 t | 0 | 0.5 | 3.14 | 18.6 | 44 / 214 | 360 | yes; **fab_rate 3.0, berth 360 t** |
  | shipyard_v1 (kit-38923) | 9.9 t | — | — | — | — | 33 / 196 | 240 (draw 29.5) | no; fab_rate 1.0, berth 120 t |
- Probes at leo_freeflyer, `use_local_fabrication:true` (V receipts t4166):
  - beam_6_v1 / yard_big_v1: "vacuum-only blueprint … requires an active orbital ShipyardCore at an orbital node (current shipyard berth at 'leo_freeflyer': 0t)".
  - beam_one_v1: "physical BOM shortfall at 'leo_freeflyer': need 0.40t refined_rare (have 0.00t)". compute_v3b: "… need 0.30t refined_rare".
  - **So our fabricators are enough for non-vacuum local builds** (they passed the capability check); only the first missing
    commodity is named, so the semis check is A. Node stock t4161 (V): avionics 9.65 t, parts 367 t, metals 336 t, silicon 0, ice 0.
## 1. Ranking (Y_rank.py; macro t4279: beam $165/MWh, Q 394 / cap ~134; compute $83, Q 1,061 / cap ~105)
Our share (V, revenue ÷ price t4050–90): 57 MWh, 84 PFLOP. Income = marginal $ after our own price impact. Semis cost 0.636 t rare
+ 1.64 t silicon per t (V recipe). Cash = avionics $44.1k/t (Earth ask + $12.1k/t lift), silicon $14k/t, parts $3.6k/t (book).
"Life" = income × L_eff − cash, L_eff = τ(1−e^(−5,780/τ)); τ = price e-folding from rivals (A): 1,000 central (beam fell 26 % in 230 ticks).
| use of 1 t refined_rare | $/tick | life τ=1000 | life τ=3000 | $/tick per $1k cash | needs besides rare | status |
|---|---|---|---|---|---|---|
| **zero_g_biopharma → capsule → Earth** | one-off | **$353k** | $353k | — | 0.8 t silicon, 3.2 t water_ice (both Earth-buyable, lifted) | recipe V; return A (capsule agent) |
| compute_v3b, locally built | 431 | $241k | $680k | 2.28 | 2.9 t avionics, 1.6 t silicon, 11 t parts | build path V to BOM; downlink cap per node? A |
| **beam_6_v1** (6 tx + 2 rad) | 284 | $198k | $450k | **3.34** | 1.17 t avionics, 1.07 t silicon, 5.1 t parts | yield/tx V (1.36 MWh, 36 sats) |
| beam_one_v1, locally built | 287 | $144k | $400k | 2.01 | 2.2 t avionics, 1.07 t silicon | worse: 1.85× the avionics per tx |
| ZBLAN / semis export via capsule | one-off | $188k / $153k | | | silicon | A as biopharma |
| raw sale to rivals at the node | one-off | **$120–135k** | | | none | V bids (DMs t3681–3758) |
| fabricate_avionics | one-off | $50k | | | 2.3 t silicon | V recipe; worst |
| transmitters for sale to rivals | — | — | | | | no bid, listing or RFP seen: skip |
- Per-transmitter income is the same on any frame (rare is per transmitter); **6+2 is the max safe frame**: by the T⁴ bus
  formula (sink 255 K) beam_6 sits ~322 K, beam_7 ~346 K = thermal-throttle onset (A: heat may scale with sunlight). 8+0 ≈ 380 K.
- At +60 MWh / +40 PFLOP of our own: beam_6 $235/tick/t ($359k life τ=3000), v3b $404. Compute is 10× saturated, beam 3×.
- Beamed-price curve check (V): 480/(1+0.65·394/134) = $165. beam_6 adds 8.16 MWh (2.7 % of Q) → −$3.1/MWh on our 57 MWh.
- Conclusion: biopharma beats every sat once a capsule has sold once; until then sats beat raw sale by 1.5–5× (τ-dependent).
## 2. Shipyard plan
- **Where: leo_freeflyer** (V: rare, parts, avionics, fabricators and the fleet are there; catalog t3288 debris 0.28 t, the cleanest
  LEO shell — leo_equatorial 66 t, sso_polar 117 t, leo_return 0.36 t but 49 % risk). Our conjunction events: 4–8 per 250 ticks
  for all 55 assets (V events) → ≈1 dodge per 2,000 yard-ticks. No quieter node is needed.
- **Vibration rule:** `vibration_sensitive: true` on all 3 zero-g recipes (V catalog); live SKILL names `microgravity_disturbed_tick` only.
  station-fab-1's streak reached 1,000 through dodges and starvation (V, non-sensitive recipe). The yard program evades only on a
  real `in_conjunction` (never on node risk %, which v4b/v4c do every tick at 8.8 % risk) and counts streak resets in mem (A: own dodge = disturbance).
- **Throughput (A):** one batch per tick × fab_rate × mastery (0.38 → +0.155/tick → 1.12): 0.55 t semis/tick for 0.35 t rare, or
  0.45 t biopharma for 0.25 t rare. One shipyard_v1 covers a 0.3 t/tick mine on semis-for-sats (sats need only 42 % of rare as semis).
  On biopharma it saturates at 0.25 t rare/tick → then build `yard_big_v1` (fab_rate 3.0, 0.5 t semis = 0.32 t rare).
- Builds: Earth builds settle in the same tick (V); local build time / berth occupancy unknown (A: instant). Berth 120 t ≫ 27.8 t.
- **Program:** v4c is generic but never outputs `recipe` (policy persists, V fab stations) and evades every tick. Use
  `runs/swarm/mining/Y_site_yard_v1.py` (lint OK): picks the recipe from `inv_*` each tick (semis to 3.25 t stock, then hold at duty
  0.05 so rare piles up for the build; MODE "bio" for biopharma), priority 5, heater for the cold side. Satellites: `edge-37939` (v4b) as the 36 beam_one.
- **Silicon thief (V):** asm-37938 and asm-38421 run `fabricate_parts` (0.3 t silicon/batch each) and will eat the yard's silicon in
  ~16 ticks. Parts stock is 367 t (3,000 ticks of repairs), so switch them to `alloy_niobium_nozzles` (needs pgms → starves) first.
  If the server refuses that recipe id, try `zero_g_biopharma` (wrong module). **Never `fabricate_avionics`** (eats refined_rare).
- **When:** fly kit-38923 now (≥ 30 ticks before the first tonne). It costs only the ride and lets the yard's first probe of
  beam_6 return the real BOM line instead of "berth 0t". One dedicated flight: kit 9.9 t + silicon 9.7 t + avionics 4.0 t = 23.6 t.
## 3. Ordered actions (all via tools/yard_ops.py; every step has --dry-run; keys yard:<step>:<sub>:a<N>)
```
0  uv run -q python -m tools.yard_ops fab-off --i-have-ok                       # needs OK: touches 2 earning stations
   {"actions":[{"kind":"set_policy","assembly_id":"asm-37938","recipe":"alloy_niobium_nozzles"},
               {"kind":"set_policy","assembly_id":"asm-38421","recipe":"alloy_niobium_nozzles"}],"idempotency_key":"yard:fab-off:fab-alloy_niobium_nozzles:a0"}
1  uv run -q python -m tools.yard_ops fly-yard --avionics 4.0                    # $435k: resupply_watch.fly(kits=[kit-38923], silicon 9.7, avionics 4.0)
   (if the kit reached orbit stowed:) {"actions":[{"kind":"deploy_kit","kit_id":"kit-38923","label":"yard-1"}],"idempotency_key":"yard:deploy:deploy:a0"}
2  uv run -q python -m tools.yard_ops upload            # {"kind":"upload_site_autonomy","name":"site_yard_v1","source":<Y_site_yard_v1.py>}
3  uv run -q python -m tools.yard_ops yard-bind         # starts fabricate_zero_g_semiconductors:
   {"actions":[{"kind":"bind_site_autonomy","assembly_id":"<yard asm>","program_id":"<edge of site_yard_v1>"},
               {"kind":"set_policy","assembly_id":"<yard asm>","recipe":"fabricate_zero_g_semiconductors","duty_cycle":1.0,"priority":5,"enabled":true}],"idempotency_key":"yard:yard-bind:bind:a0"}
4  uv run -q python -m tools.yard_ops probe --bp beam6  # free; refuses itself if stock could build it → server prints the BOM gap
5  uv run -q python -m tools.yard_ops build --bp beam6  # when rare ≥ 2.4, semis ≥ 2.7:
   {"actions":[{"kind":"build_assembly","blueprint_id":"bp-41779","node_id":"leo_freeflyer","use_local_fabrication":true,"label":"beam6-y1"}],"idempotency_key":"yard:build:build-beam6-y1:a0"}
   {"actions":[{"kind":"bind_site_autonomy","assembly_id":"<asm>","program_id":"edge-37939"},
               {"kind":"set_policy","assembly_id":"<asm>","duty_cycle":1.0,"enabled":true}],"idempotency_key":"yard:build:bind-beam6-y1:a0"}
6  uv run -q python -m tools.yard_ops auto --allow beam6 v3b    # leave running: ≤1 telemetry pull / 16 ticks
   capsule test imminent → add --hold-for-bio ; capsule sold once → upload --mode bio, yard-bind --mode bio, auto --bio-proven
```
`auto` builds the complete-BOM option with the highest life value per t rare above the floor (raw $120k, or biopharma $354k);
it waits (does not fall back) when the best option only lacks rare/semis, keeps the yard bound, and logs ORDER lines.
## 4. Buy and lift now (so nothing is missing when metal arrives)
| item | t | $ | covers |
|---|---|---|---|
| kit-38923 (owned) | 9.9 | 0 | yard |
| silicon (Earth ask $1,926) | 9.7 | 18.7k | 5.9 t semis = 2.2 beam_6 or 7.9 v3b (≈ 9.1 t rare of builds) |
| avionics (ask $32.1k) | 4.0 | 128k | with 9.65 t on node: 2.6 beam_6 (keep 1 t for repairs) |
| lifter_x2 + fuel | — | 288k | proven flight (resupply_watch.fly) |
| **total** | 23.6 | **≈ $435k** | first ~9 t of rare with zero idle time |
- Parts: none (367 t). Second flight (when rare flows): 10 t avionics + 13 t silicon (≈ 2 beam_6 + semis), $370k cargo+$288k ride.
- Biopharma (only after a capsule sells): 23.6 t water_ice ≈ $2.6k cargo per flight = 30 ticks of one yard; silicon 0.2 t/batch.
## 5. Three unknowns only the first real tonne settles
1. **Yard rate and streak:** t semis per tick at duty 1, whether warm-up wastes inputs, and what resets the vibration-sensitive
   streak at a 55-asset node (read `active_recipe_streak`, `last_output_note`, mem `resets`/`evades` in `yard_ops status`).
2. **Local vacuum build:** does beam_6 build with the BOM complete (hidden checks, build time, berth use), and what `cost_basis`
   / NEV appraisal a locally fabbed asset gets (import cost $460k → +$500k NEV per beam_6, or ~0?).
3. **Six-transmitter yield:** 8.16 MWh/tick (6 × 1.36) and bus ~322 K as computed, or less (shared pool draw, heat, coupling)?
   First 20 ticks of `beamed_power_revenue_usd` after the build settle it; if < 6 × beam_one, auto should prefer beam_one/v3b.
