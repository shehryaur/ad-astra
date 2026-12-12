# Results audit — co-36897 (written at tick ~950; all numbers from spacerace.db, read-only)

## 0. Urgent (VERIFIED, telemetry_pulse t937–t952)
- `station-v2-1` is at **health 0.05 (= wreck threshold), battery 0, power_ratio 0.0, bus 344 K**. `orbital_compute_revenue_usd` has been flat at **$136,127 since t937** → it earns nothing and is likely a wreck / about to be. Health went 0.22 (t877) → 0.16 (t897) → 0.10 (t917) → 0.05 (t937): about −0.28 %/tick, steeper than the −0.10 %/tick of t797–877.
- The program change at t846 (`site_compute_v3g`) coincides with revenue falling 170 → **62 $/tick** (t846–927) and then 0.
- Cash is still bleeding −$285 per charge (see §2 "unexplained drain"): about −$63 to −$91/tick over the last 100 ticks, with revenue now 0. `d10 = −28.6/tick, d50 = −89.4/tick` (results.json).

## 1. Where the $2.0M went (VERIFIED: sum of telemetry_pulse cash deltas ties out to the dollar)
Start cash **$4,000,000** (inferred: start NEV 4,159,271 − starter-lifter salvage 159,271). Cash at t135 was 3,996,759 = 4.0M − $1,241 DSN downlink (score.dsn_downlink_cost) − $2,000 flight stand #4. Cash at t947: **$1,981,417** → net **−$2.019M**.

| bucket | $ | ticks / evidence |
|---|---:|---|
| compute_v1 kits ×4 (141,620 each) | 566,480 | t157, 317, 350, 354 (receipts) |
| compute_v2 kit (insured) | 188,180 | t564 |
| launchers 2–5 ×4 (190,682 each) | 762,726 | t340, 348, 352, 565 |
| fuel ×5 launches (LOX/LCH4/LH2 spot) | 567,502 | t219 104,559 · t345 108,547 · t366 115,600 · t368 124,530 · t573 114,266 |
| **capex + fuel subtotal** | **2,084,888** | 96.8 % of all spend |
| flight HITL stands, 7 charged × $2,000 | 14,000 | t<135 (#4), 199, 208, 215, 307, 342, 571 (3 more runs were `failed_not_charged`) |
| autonomy HITL stands 3 × $750 | 2,250 | t234, 254, 272 — **all three `survived:false`** |
| full state pulls | 5,000 | t315 and t427 ($2,500 each). #315 = ingestor pull at t314; **#427 is not in `state_pull_attempts`** → pulled out-of-band (ASSUMED manual/other tool) |
| DSN downlink (pre-t135) | 1,241 | snapshot score.dsn_downlink_cost, flat thereafter |
| $180 per remote command | 1,800 | 10 × at t288, 357, 359, 361, 379, 401, 577, 629, 706, 766 (each coincides with a queued/remote bind/policy/reentry receipt; ASSUMED the pass-link command fee) |
| **unexplained recurring drain** | **44,958** | 134 charges, see below |
| revenue (orbital compute) | **+136,127** | |
| **net** | **−2,018,xxx** | ties to cash |

**Unexplained drain (flag):** 134 charges of $240–$315 (sometimes 2× when a pulse was skipped): t339–345 (3), **t505–687 (≈$36.4k)**, **t853–now (≈$7.7k, still running)**. It continued through t505–563 when we owned **zero** assets, so it is not asset-based. Size matches protocol §"Excess compact pulls cost $150–$5,000". The ingestor only calls `/v1/company/state` and `tools/intel_watch.py` only public endpoints (grep-verified) → ASSUMED some other process or session is hitting metered `/v1/company/telemetry` (compact). Gaps t688–852 had none. Compare per-50-tick windows: 500:$8.9k 550:$10.7k 600:$11.1k 650:$5.6k 850:$3.2k 900:$4.5k.

**Revenue earned (VERIFIED, cumulative counter):** t230–357 station-1 alone ≈ $380/tick (48.3k); t373–397 four stations ≈ **$1,498/tick (36.0k)** — best ever; t397–577 ≈ $0; v2-1: t664–700 $233/tick, t700–766 $181, t766–846 $170, t846–927 $62, t937+ $0. Lumps of ~$2.5k at t357, t379, t577, t578 look like first-pass credits. All-time revenue is 6.3 % of spend.

## 2. Action ledger (tick · action · cost · result · earned/lost)
| tick | action | cost | result |
|---|---|---:|---|
| 153 | register compute_v1 (bp-36978) | 0 | 4 modules, 185 kW heat/draw, 940 kWh battery |
| 157 | kit compute-1 | 141,620 | station-1 later |
| 198–215 | flight stand ×3 (quals 5–7) | 6,000 | 2× fuel_exhausted, then success |
| 219–221 | fuel 104,559, ascent/booster bind, launch starter lifter | 104,559 | ORBIT #1 (166×648 km), kit-1 delivered |
| 230 | deploy station-1 @ leo_return | 0 | $380/tick until debris; died t417 (Kessler) |
| 234/254/272 | autonomy stand ×3 | 2,250 | all failed, bound anyway at t284 (54 ticks after deploy) |
| 288 | set_policy station-1 | 180 | ok |
| 307, 315 | stand, state pull | 4,500 | — |
| 317 | kit compute-2 | 141,620 | |
| 328–340 | design lifter_clone_v1, build launcher-2 | 190,682 | |
| 342–347 | stand, fuel 108,547, launch → ORBIT #2 | 110,547 | kit-2 delivered |
| 348–354 | launcher-3, kit-3, launcher-4, kit-4 | 664,603 | $665k committed in 7 ticks, 60 ticks after station-1's first thermal/coolant warnings |
| 357–361 | deploy station-2, bind, policy | 360 | ok |
| 366–371 | fuel ×2 (115,600 + 124,530), launches → ORBIT #3, #4 | 240,130 | |
| 373–402 | deploy stations 3,4; binds; policy | 360 | station-4: autonomy `failed` (program changed since enqueue), policy `unknown assembly` → never controlled |
| 397–478 | **all four stations + 3 launchers + lifter die** (8 thermal runaways, 8 Kessler collisions) | — | write-off: 4 kits $566k, launchers 2–4 $572k, lifter $159k |
| 427 | state pull | 2,500 | — |
| 561–565 | register compute_v2, kit-v2 (insured), launcher-5 | 378,862 | |
| 571–575 | stand 2,000, fuel 114,266, launch az 73.7 → ORBIT #5 (leo_freeflyer) | 116,266 | |
| 577–580 | deploy station-v2-1, bind site_compute, policy | 180 | ran 80 ticks at duty ≈ 0.2 (battery_pct 0..1 bug), earned ≈ $2.6k |
| 619–629 | "NO REENTRY SOFTWARE" warning → upload/bind unqualified `reentry_deorbit_v1`, deorbit launcher-5 | 180 | **RUD at T+40 s**, +9 t debris at leo_freeflyer → 3 strikes: station health 0.98 → 0.58 (t629–654) |
| 664–846 | 5 program rebinds v3, v3r, v3e, v3f, v3g | 360 | revenue/tick 233 → 181 → 170 → **62**; health still falls |

## 3. Server warnings/anomalies (67 events, t221–t833) and our reaction
| event | count / ticks | did our software react? |
|---|---|---|
| cryo_ullage (lifter, launchers 2–5) | 5 (223, 349, 371, 373, 577) | No (no cryocooler cmd; not fatal) |
| coolant_loop leak (station-1/2/3/4, lifter, launchers) | 10 (275, 285, 297, 356, 363, 376, 388, 402, 405, 620) | Only stations with a bound site program (`coolant_loop=2` FDIR, site_compute.py:103); never for launchers/lifter; st-1 loop A at 0 kPa by t314 |
| thermal_bus overheating | 2 (278 station-1, 390 station-4) | st-1 bound t284 and cooled; **st-4 never had a program → runaway t397 (7 ticks later)** |
| avionics_seu / SEL latch-up | 6 (331, 386, 408, 410, 452×2) | Lifter/launchers: no. Stations 2,3: program has `edac_scrub`/`avionics_power_cycle` but died t461/463 anyway |
| thermal_runaway (alert) | 8 (397–463) | No — no automated safing; fatal |
| Kessler collision (alert) | 8 (398–478) | No — consequence of runaways |
| hypervelocity debris strike (warn) "unautonomous/unpowered" | 13 (263…654) | No effective dodge. Message says "unautonomous/unpowered" even for station-1 (health 54 → 11 % t336–361) |
| RUD (alert) | 1 (629 launcher-5) | We caused it (unqualified reentry) |
| maintenance: degraded < 40 % (warn) | 1 (739) | Strategy loop printed ALERT text only; no throttle/safe action |
| conjunction avoided (info) | 4 (365, 392, 714, 833) | Yes — dodge works when powered + autonomous |
Strategy-loop decisions (supervisor.log) were text ALERTs and stale proposals (ids 12–15, 22–30 target dead asm-37037); no automated safing exists.

## 4. Five most expensive mistakes and the rule that prevents each
1. **Scaling to 3 more copies before the first article was proven (t338–374): ≈ $1.35M** (kits 2–4 $424,860 + launchers 2–4 $572,046 + fuel $348,677) for ≈ $41k revenue and 3 stations that died within 25–100 ticks. station-1 had already shown coolant leaks and 356 K at t275–278. **Rule: no capex copy until the first article has run ≥ 50 ticks at health ≥ 0.9, bus < 335 K, battery > 0, and earned ≥ 25 % of its cost; scale one at a time, cap any unproven design at 10 % of cash.**
2. **Fielding station-1 with no autonomy for 54 ticks and leaving the carrier in the same orbit: ≈ $0.40M** (kit $141,620 + fuel $104,559 + starter lifter $159k). The unpowered lifter and station took debris strikes; the lifter went runaway/Kessler and seeded the debris that killed all four. **Rule: bind + verify site autonomy in the same pass as deploy; never park a carrier vehicle with a station — move/dispose it or deploy into a clean orbit; abort the campaign on the first thermal_bus warning.**
3. **Re-fielding compute_v2 with an unvalidated program/power budget (t561–577): ≈ $0.50M** ($188,180 + $190,682 + $114,266 + $2,000) → $44k revenue in 360 ticks; the three autonomy stands (all `survived:false`) were ignored; first program ran at duty 0.2 for ~85 ticks; 5 later rebinds each cut revenue. **Rule: do not launch until the exact blueprint + program passes the $750 autonomy stand AND the local twin at full duty for 72 ticks; a failed stand blocks the bind.**
4. **Unqualified deorbit of launcher-5 (t624–629): ≈ $270k** (launcher $190,682 + ≈ 42 % of the v2 station's value and earning power from 9 t of debris in its own orbit). The server warned "NO REENTRY SOFTWARE" and we answered with an untested script. **Rule: never run an unqualified flight program near a live asset; an idle launcher costs $0 — leave it. Any hazardous manoeuvre needs a $2,000 stand pass first.**
5. **Cash leaks nobody watched: ≈ $51k** ($44,958 unexplained recurring drain + $5,000 state pulls + 5 stands that failed + $1,800 remote fees), plus churning the live program 5 times (v3g cut revenue 170 → 62/tick and hastened the wreck). **Rule: alert on any per-tick cash residual > $50 not matched to a receipt; never call metered endpoints (/state, /telemetry) outside the ingestor; every program change needs a revert trigger (revenue/tick −25 % within 10 ticks → roll back).**
Also: fuel is bought at one-shot spot price and our own buys moved LOX from $152/t to $196/t (+29 %, ≈ $18k extra on launch 4); only one kit per launch (payload fill not checked, ASSUMED) → each delivered kit cost ≈ 2× its value in launcher+fuel.

## 5. Monitor (running)
`tools/results_watch.py` (PID via `pgrep -f results_watch`) → `runs/swarm/results.json` (alerts list, health slope, ticks-to-wreck, new events) and `runs/swarm/results.log`; stdout `runs/swarm/results_watch.out`. Rewrites every ≥10 ticks. Alert rules: battery 0, bus_temp > 335 K or < 238 K, health slope < −0.5 %/tick, severity warning/alert events, cash falling (10- or 50-tick). First write also lists the last 12 historical events (backlog), so ignore the event alerts in the first write.
