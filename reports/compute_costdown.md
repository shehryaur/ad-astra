# compute_costdown.md — staying the lowest-cost compute producer (data to tick 3271)
**Verdict.** Three things pay, in this order: (1) close two free revenue leaks (one station is thermally pinned right
now; the fleet idles at 94 % mean health) = **+$650/tick at $190**; (2) fly cluster-dense frames fed from the node power
pool: **$40.5k per PFLOP all-in against $71.3k for two v3b**; (3) duty > 1.0 could add 25–50 % output for almost no
hardware, but **nothing we own or can read says what it does**: it needs a $750 stand run and a new, non-earning
station before any earner is touched. Upkeep is no longer a cost problem (1 % of revenue).

State (t3271): price **$180.08**, supply 384 PFLOP, cap 102.3. We run 7 × v3b + 2 fabricator stations + 1 dense =
**11 clusters, 49.5 PFLOP nameplate**; income $7.9k/tick, cash $4.82M, parts 114.9 t, silicon 0 t. Disclosure: no game
actions, no spend, nothing bound or restarted; free reads only (`/v1/market/macro` ×2, `/v1/schema`, `/SKILL.md`,
`/v1/leaderboard` once each); no `/v1/catalog`, `/state` or `/telemetry`.

## Ranked levers ($/tick gross at the stated price; our own supply moves the price, so net ≈ ×0.90 / 0.92 / 0.94)
| # | lever | cost | @$190 | @$150 | @$110 | status | risk to live income |
|---|---|---|---|---|---|---|---|
| 1 | Un-pin `asm-38504` (bus stuck at 326.0 K, ~0.72 duty) | 0.33 t parts | +230 | +182 | +134 | leak VERIFIED, cause ASSUMED | none (routine repair) |
| 2 | Repair at ≤ 0.97, not ≤ 0.88 (mean health 0.94 → 0.985) | $0 | +423 | +334 | +245 | VERIFIED; no floor on small repairs ASSUMED | none |
| 3 | Flight: `compute_quad_v1` + 3-array tender (18 PFLOP, 22.85 t) | $729k | +3,369 | +2,660 | +1,950 | import VERIFIED to 235 kW, 580 kW ASSUMED | pool deficit if fleet health < 0.885 |
| 3b | Fallback: `compute_tri_v1` + 5-array tender (13.5 PFLOP, 23.0 t) | $703k | +2,527 | +1,995 | +1,463 | 315 kW import ASSUMED | none (power-neutral) |
| — | compare: two v3b (9 PFLOP, 21.6 t) | $642k | +1,684 | +1,330 | +975 | VERIFIED | none |
| 4 | Duty 1.25 on 7 v3b + dense (needs lever 2 for power) | $750 stand | +1,895 | +1,496 | +1,097 | ASSUMED entirely | unknown wear; test first |
| 5 | Duty 1.5 on the same + one 7-array tender | $264k | +3,790 | +2,993 | +2,195 | ASSUMED entirely | v3b at 327–333 K |
| 6 | No debris at our node (no repeat of the t2403 RUD) | $0 | saves ~90 t parts per event | | | VERIFIED | — |
## 1. Duty cycle above 1.0
- **Documented:** only the range 0..1.5 (actions.txt l.172, flight-vm.txt l.74, live schema v18.3, live SKILL.md l.412).
  No doc says what happens above 1.0. **Our history:** never above 1.0 (all 9 `set_policy` batches sent 1.0, every
  program clamps at 1.0, none of the 7 autonomy stand traces exceeds 1.0). VERIFIED.
- A bound program overwrites the policy every tick (t2666: `policy.duty_cycle` 0.817 on asm-38504 = program output),
  so `set_policy 1.25` does nothing on our stations; it takes a new program. VERIFIED. Also VERIFIED at duty ≤ 1:
  revenue = 4.5 × health × price per cluster to 0.1 % (t2972: $8,724 = 47.34 PFLOP × $184.31); draw = duty ×
  blueprint draw (187 kW v3b, 370 dense); generation = nominal × 0.646 × health (t2666).
- **The Banjo lead ("18 stations, $19.5k/tick").** Our intel log confirms the income ($18.8–20.0k/tick = 109 PFLOP).
  It also shows $3.754M of off-Earth assets = $4.27M cost basis = **$39k per PFLOP, the same as a v3b at duty 1.0**.
  24 one-cluster kits at $178k fit to 0.4 %; 18 two-cluster kits at our dense price ($236,680) fit to 0.2 % and would be
  running at 0.67 of nameplate. 18 one-cluster stations at duty 1.35 would be worth only $2.83M. So the lead points
  to two-cluster frames, **not** to overclocking. Their assets lose $62/tick in total: clean orbit, no upkeep.
- **If output, draw and cluster heat all scale with duty (ASSUMED),** on 7 v3b + dense (fabricator stations stay at
  1.0: they would reach 329–335 K at 1.25):
  - Duty 1.25: +420 kW draw against a pool surplus of 633 kW at fleet health 0.97 (375 kW at 0.88), so no new solar
    once lever 2 holds. v3b bus on one coolant loop: 318 K at health 0.97, 323 K at 0.88.
  - Duty 1.5: +840 kW, so one tender (7 arrays + 1 radiator, 9.95 t, $143.6k, 543 kW). v3b bus 327 K at health 0.97,
    333 K at 0.88; v4b trims at 326 K, so expect about 1.4 in practice.
  - The tender as briefed (frame + 8 arrays, no radiator) makes 35 kW of heat against 6 kW of rejection: runaway
    (ASSUMED, catalog arithmetic). Downlink cap 150,000 kbps ÷ 1200 = 125 PFLOP; if it is per node, it caps the site.
- **Confirmation that uses no earning station (design only):**
  1. $750 stand, `kessler_debris`, 72 ticks, seed 42. Our baseline on that rig: 279.0 K at duty 1.0, 271.7 K at 0.2,
     solar 60.8 kW, draw 36 kW, no damage while evading every tick. Program (passes `tools/lint_vm.py`):
     ```
     def step_site(telem, mem):
         n = mem.get("n", 0)
         mem["n"] = n + 1
         d = 1.0
         if n >= 18 and n < 36:
             d = 1.25
         elif n >= 36 and n < 54:
             d = 1.5
         h = 0.0
         if n == 15 or n == 16 or n == 33 or n == 34 or n == 51 or n == 52:
             h = 30.0
         mem["fs"] = max(mem.get("fs", 0.0), telem.get("fault_stress", 0.0))
         return {"duty_cycle": d, "enabled": True, "evade_conjunction": True, "coolant_loop": 3, "heater_kw": h, "cryocooler_kw": 0.0}
     ```
     Read in the trace: `duty_cycle` shows 1.25 and 1.5 (not clamped); the bus plateau rises ~2 K per step (heat
     scales); the battery falls ~45 / 123 / 200 kWh per heater tick (draw scales); health stays 1.0, no new
     `anomaly_code` in ticks 18–53, `final_mem.fs` stays low. The rig has no cluster: it cannot show PFLOP scaling.
  2. Live, on the next **new** station only: bind `site_compute_v4c` (v4b with `DUTY_MAX = 1.25` and
     `"cryocooler_kw": 0.0`) at deploy; all others keep `edge-37939`. Read `/v1/market/macro` on two ticks.
     Pass = revenue ÷ (4.5 × price) − Σ health of the old clusters = 1.25 × its clusters × health (resolves 0.05
     cluster); all batteries ≥ 80 kWh, `power_ratio` 1.0, its bus < 326 K; after 40 ticks its health fell no faster
     than its twin's and it has no `subsystem_fault` event. Fail = rebind `edge-37939`.
## 2. Denser hardware
- VERIFIED: power is pooled at the node (dense imports ~230 kW, full output for 650 ticks, battery 130/130).
- **New, INFERRED from temperature: a station's heat follows the power it generates itself, not what it imports.**
  The dense station earns on both clusters, yet its bus sits at 281.6 K, where its radiators reject only 150–190 kW;
  363 kW would put it at 307 K. And its temperature did not move when health went 0.88 → 1.00 (t2894–2896), which
  needs heat to scale with health, as its own generation does. So pool-fed frames should spend slots on clusters.
- Radiator model fitted to our stations (within 2 K): sink 240.7 K; one coolant loop gives 0.85 of capacity;
  capacity scales with health. A repair resets Loop A: the bus drops 8–14 K until it leaks again 6–66 ticks later.
- Launch manifests (8-slot `frame_orbital`, catalog × 0.97, flight $285k):
  | manifest | mass | kits | PFLOP | $/PFLOP with flight | pool power |
  |---|---|---|---|---|---|
  | 2 × v3b | 21.6 t | $357k | 9 | $71.3k | +248 kW |
  | **quad (4 clusters, 2 radiators, 2 arrays) + tender (3 arrays, 1 radiator)** | 22.85 t | $444k | **18** | **$40.5k** | −362 kW |
  | tri (3 clusters, 2 radiators, 3 arrays) + tender (5 arrays, 1 radiator) | 23.0 t | $418k | 13.5 | $52.1k | +37 kW |
  - Quad: 16.3 t, $358.9k, draw 727 kW, own 155 kW × health, own heat ~160 kW against 462 kW of rejection.
  - After the quad flight the fleet breaks even on power at health 0.885, so lever 2 must be in first. The tri
    flight breaks even at 0.775. Repair parts per PFLOP per % health: 0.0093 t v3b, 0.0056 dense, 0.0031 quad.
- `frame_static` (12 slots, 4 t, $18k): no doc line limits it to surfaces and none says it works in orbit. It saves at
  most $16k per frame and a "static pad" may be unable to dodge debris. Not worth a flight. ASSUMED.
  `frame_shipyard` (18 slots) is vacuum-only (needs a deployed ShipyardCore, receipt t2686) and its clusters need
  zero-g semiconductors + refined_rare, which Earth does not sell (receipts t2741). Blocked.
## 3. Upkeep (350 repair receipts; pulses t2599–2999)
- **Last 400 ticks: 25.6 t over 3,493 station-ticks = 0.0073 t per station-tick, 0.00062 t per tonne per tick.**
  Last 200 ticks: 0.0022 t per station-tick, about $9 per station per tick at the book price.
- It follows node debris: erosion 1.17 %/tick after our t2403 breakup, 0.29 % at t2666 (11.7 t debris), 0.05 % now;
  about 0.025 %/tick per tonne, capped near 1.2 %. One breakup costs ~90 t of parts for ten stations (68 t for 7–8
  stations over t2404–2800), which is the whole stock. Keep flights ≤ 23.0 t and scrap launchers on arrival.
- Mass does not matter: the 13.5 t dense and a 10.8 t v3b erode in step (repaired on the same ticks, t2775, t2895);
  fabricator stations erode ~8 % faster. Parts = 0.49 × blueprint `fab_parts_t` × health restored (0.49 t per 12 % on
  v3b, 0.60 dense), up to +25 % per action. Linear, so a higher repair threshold uses the same parts.
- Per tonne delivered: node book $3,990–4,200; Earth + lift $16.5k; book metals through our fabricators $5.5k (needs
  0.24 t lifted silicon per tonne). Each scrapped launcher brings 12.8 t free. **Buy nothing now** (unused parts score
  $924/t); bid on the book only if erosion passes 0.5 %/tick with stock under 60 t.
- The fabricators cost no compute output (revenue reconciles with both at full count). Each draws 48 kW and adds 38 kW
  of heat fed or starved, so those two run at 320–326 K. Keep both: `repair_assembly` needs one at the node (t1432).
## 4. Revenue leaks
- None from link (0 ticks off `high_gain_pass` in 400), power (0 ticks below ratio 1.0) or faults. VERIFIED.
- **Health:** revenue is proportional to it and the fleet averages 0.938–0.946. The largest leak (lever 2).
- **`asm-38504` (station-exp7832-2): bus pinned at 326.0 K on ~610 of the last 680 ticks, and now (t3001→).** Fleet
  revenue is short by 0.26–0.35 cluster when it is pinned (t2650–2912, t3271) and by 0.00 when it is not (t2962,
  t2990): about $165k lost so far, $211/tick now. It began with the `load_probe` bound at t2591–2596; the t2666
  snapshot shows `cryocooler_kw_cmd: 120` still set and `site_compute_v4b` never writes that key (ASSUMED cause).
  Not explained: after the t2934 repair it ran at 296–298 K and full output for 66 ticks, until Loop A leaked at t3001.
## 5. Break-even
- To hold $8.5k/tick we need 57 PFLOP at $150, 77 at $110, 113 at $75. We deliver 46–49. Levers 1+2 add 3.4, one
  quad flight 18, duty 1.25 another 10 if it is real.
- **Adding capacity** (quad flight, $729k, 16.8 net PFLOP) pays back inside the match above $729k ÷ (16.8 × ticks
  left): **$6 today**, $21 at t8,000, $75 at t9,500. Payback within 1,000 ticks needs $43, within 500 ticks $87.
  Two v3b: $11 today, $76 and $153 for those paybacks. The kits also stay in the score at 0.88 × cost × health.
- **An existing station** costs only parts: a v3b covers upkeep above **$2 per PFLOP-tick** at today's debris, $44
  after a breakup with parts from the book, $174 if parts had to be flown. Never switch one off.
## Top 3 actions
**1. Close the two leaks (free).**
- `{"actions":[{"kind":"repair_assembly","assembly_id":"asm-38504"}],"idempotency_key":"repair:asm-38504:<tick>"}`
  Check first: latest pulse has asm-38504 ≥ 325.5 K and health ≤ 0.97. Pass: bus under 320 K within 3 ticks.
- `tools/repair_watch.py`: `THRESH = 0.88` → `0.97`, then restart that watcher (I touched nothing). Check on the first
  receipt: a v3b reads about "+3%, 0.12 t parts". If small repairs are refused or cost over 0.2 t, use 0.93.
- Durable fix for asm-38504 (rebinds an earning station: needs the user's OK). Check first on the next free state
  pull: `assemblies["asm-38504"].hardware.cryocooler_kw_cmd`. If 0, stop: the cause is elsewhere. If 120, upload v4b
  (source in `control_batches`, tick 1516) with `"cryocooler_kw": 0.0` added to `out`, then send
  `{"actions":[{"kind":"bind_site_autonomy","assembly_id":"asm-38504","program_id":"<new edge id>"}],"idempotency_key":"fix-38504-cryo"}`.
**2. Find out what duty > 1 does ($750) before any plan depends on it.**
`POST /v1/company/test-stand/autonomy` `{"code":"<program in §1>","scenario":"kessler_debris","ticks":72,"seed":42}`
(a compile error is refunded). Then the live step in §1 on the next new station. No earner gets duty > 1 until both pass.
**3. Register the dense kits (free), then fly the quad once lever 2 is in.**
```
{"actions":[{"kind":"register_blueprint","name":"compute_quad_v1","frame":"frame_orbital","modules":["compute_cluster","compute_cluster","compute_cluster","compute_cluster","radiator","radiator","solar_array","solar_array"]},
 {"kind":"register_blueprint","name":"solar_tender_3s1r","frame":"frame_orbital","modules":["solar_array","solar_array","solar_array","radiator"]},
 {"kind":"register_blueprint","name":"compute_tri_v1","frame":"frame_orbital","modules":["compute_cluster","compute_cluster","compute_cluster","radiator","radiator","solar_array","solar_array","solar_array"]},
 {"kind":"register_blueprint","name":"solar_tender_5s1r","frame":"frame_orbital","modules":["solar_array","solar_array","solar_array","solar_array","solar_array","radiator"]}],"idempotency_key":"bp-costdown-01"}
```
- Receipts must show quad 16.3 t / 727 kW draw / 462 kW rejection, tenders 6.55 t and 8.25 t, tri 14.75 t.
  Before building the quad pair, all three must hold; otherwise fly tri + `solar_tender_5s1r`, which needs none:
  (a) lowest station health ≥ 0.95 for 50 ticks; (b) pool surplus ≥ 500 kW, where surplus = 4,440 × sun factor ×
  mean health − 2,149 and sun factor = (`site_autonomy_mem.tel_s` + 187) ÷ (480 × health) on any v3b in a free state
  pull (0.698 at t1966, 0.646 at t2666); (c) asm-38504 no longer pinned (a latched cryocooler is 120 kW of pool).
- On arrival deploy the tender first and bind `edge-37939` to both. v4b ramps itself from duty 0.05 by 0.15 per tick
  and backs off if its own battery falls. Pass = every battery ≥ 80 %, every `power_ratio` 1.0, quad bus 270–300 K,
  revenue up by 4 clusters × health. If any battery falls, bind a copy of v4b with `DUTY_MAX = 0.5` to the quad.
