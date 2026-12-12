# D_ops.md — runbook for package D (LEO assembly, lunar ops, haul). Tool: `tools/moon_ops.py`. Data to tick ~3,690.
V = verified (source given), A = assumed. Nothing here has been run live: only `--dry-run` (prints the batch JSON, no HTTP).
Run from `systems-of-intelligence/spacerace`: `uv run -q python -m tools.moon_ops --tag s1 <step> [--dry-run] [--attempt N]`.
- One batch per sub-step; key `moon:<tag>:<step>:<sub>:a<attempt>`. Re-running with the same key does nothing (the server dedupes it). **After a failure, re-run with `--attempt N+1`**, and use `--from-sub` to skip the sub-steps that already passed.
- Each sub-step waits for its own ok receipt in `spacerace.db`, read-only (the supervisor's ingestor fills it). It aborts on an ok:false receipt that names its ids, or after a timeout, and then lists any failures it could not attribute. `QUEUED FOR PASS` receipts (V t287, t376, t628) push the wait out to `execute_tick` + 8.
- IDs learned from receipts are saved in `runs/swarm/mining/D_state_<tag>.json`. Logs go to `D_ops.log`; transfer, landing and shot receipts go to `D_calibration.jsonl` (feed them to `moon_transfer --calibrate`).
- Every batch is checked against the cached schema v18.3 before it is sent, because the server rejects unknown fields. Flights take the same `runs/swarm/pad.lock` as resupply_watch/beam_expand and wait up to 10 min for it. They bind **`ascent_x4`** (what the daemons have bound since t3598; override with `--ascent`). The script never calls /v1/catalog, /state or /telemetry. Its only GET is /v1/schema (free) before each launch.

## Steps (stage 1 = rows 0–4; the whole of stage 1 is `pathfinder-flight` then `depart`, `scan`, `ingest`, `land`)
| # | command | receipts that prove it | can go wrong → safe abort |
|---|---|---|---|
| 0 | `upload` (moon_descent_v1, site_pathfinder_v1, site_mine_v1; runs `tools/lint_vm.py` first) | `compiled & uploaded … '<name>' (gnc-/edge-…)` | lint or compile error → $0, fix the source. Upload only after packages A/C sign off |
| 1a | `pathfinder-flight` (sub `kit`) | `packed payload kit 'pf1-s1' (kit-N, blueprint moon_pf1, 6.1t) … for $40,192` | **refused for a parametric vehicle** → $0. Re-run `--from-sub kit --kit-mode repack --attempt 1`, which builds it unpacked, then `repack_assembly`. If that is refused too: scrap the pad assembly, then use a launcher whose top stage is the pathfinder (new design + one $2k stand). Never fly the 36 kN pf1 off Earth |
| 1b | sub `fly`: lifter build → buy LOX 431.61 / LCH4 91 / LH2 18.94 → refuel 414/90.2/15.7 → bind → launch on clear weather, `kits:[pf1 kit]`, `cargo:{lox 14.61, lh2 2.44}` | `built 'lifter-s1-pf'… $169,778`; three `bought`; `refueled`; `bound Ascent GNC`; `ORBIT ACHIEVED … payload 23.2t, fuel rem 3.7t`; event `<asm> arrived at leo_freeflyer` | scrub → holds and retries (8×). Build/prep fail → launcher stays on the pad, the pad lock is released, re-run with `--from-sub fly --attempt 1`. RUD → abort (kit lost, ≈$320k) |
| 1c | sub `arrive`, one batch: `deploy_kit` + `refuel_assembly` (by label, from node stock) + `transfer_propellant` launcher→pf1 (2.53 LOX / 0.41 LH2) | `deployed kit … as 'pf1-s1' (asm-N)`; `refueled … onboard now … LOX 14.61, LH2 2.44`; transfer receipt naming the launcher | label refused → resend by asm id (automatic). Transfer refused → retries as `refuel_assembly from_assembly_id` (automatic). Both refused → pf1 holds 17.05 t: B's model still closes at 3.87 km/s with D 1,870 m/s, **but not with D 2,400**. Then hold the launch until A has measured D |
| 1d | sub `bind`: site_pathfinder_v1 + policy + powered_descent moon_descent_v1 | `bound Edge Site Autonomy …`, `updated policy`, `bound … GNC 'moon_descent_v1'` | unknown program → run `upload` |
| 1e | sub `scrap` (refuses unless the transfer was confirmed; `--force` overrides) | `scrapped 'lifter-s1-pf' (asm) … +19.3t metals, +12.9t structural_parts` | — |
| 2 | `depart --who pf1 [--wait-arrival]` runs `moon_transfer --max-dv 4.0`, holds until window−1, posts its launch_transit | ok receipt `trn-*` naming the asm; the event `arrived at llo_depot` 11–23 ticks later | window already passed → abort, re-plan. To pick a different window, save the planner's JSON and pass `--action-file f.json --now` at window−1. On refusal, read the Δv in the text and run calibrate |
| 3 | `scan --preset polar [kreep] [--swathe lat,lon,r]` (one batch per swathe) | ok receipt naming the asm or "scan"; then `recon_geoscan` packets (only in a high_gain_pass) | "needs surface/landed" → land at Malapert (`land --lat -86 --lon 2.9`) and use the `assay_discovery` survey levels instead |
| 4 | `ingest` (reads `geoscan_cells`, which the ingestor fills — V `ingestor/store.py:264`, 0 rows so far, plus raw `stream_packets`; ranks by inverse-variance rare_earths − 1σ, slope ≤ 15°, boulder ≤ 0.3, near side, sun mask) → `D_scan_rank.json` | prints the top cells; **G1 grade ≥ 0.02** | no cells after 3 passes → check the ingestor is running. Packets live 32 ticks on the server |
| 5 | `land --who pf1 --from-rank 0 [--tof-hours 1 \| 0 = omit]` (binds descent first) | landing receipt plus the `flight_playback` for this asm with outcome `success` | RUD/timeout → abort, logged to D_calibration. Land ≥ 1 cell away from the later mine site (plume wear 0.035) |
| 6 | `stack-kits lander rig tug` (build only after G1; they keep their value stowed) | 3× `packed payload kit` | same packed/repack question as 1a |
| 7 | `stack-flight 1..4 [--with-tug on 4]` (manifest below) → `depart --who lander --kits rig` → `land --who lander --kits rig …` → `rig-deploy` | as 1b–1e; `deployed kit <rig>` at `site:moon:…`; `bound … 'site_mine_v1'`; policy set | lander short of propellant → `fuel-flight lander --n 5` |
| 8 | `shoot [--every 1]` (0.4 t refined_rare → llo_depot; ≈ 253 kWh at 1.68 km/s, the rig stores 365 kWh) | an ok receipt naming the rig or mass driver | too little stock → fails free; `--every` just retries |
| 9 | `deploy tug` → `fuel-flight tug --n 1..3` → `haul out` → `haul back --tonnes 5` → optional `transfer --to-company co-… --tonnes x` | as 2; the cargo shows up in leo_freeflyer stock | B's model: propulsive return −1.27 t (does **not** close), aerobrake +6.5 t. Decide only after the stage-1 receipt calibrates Δv |

**Mine-stack manifest** (lifter payload 23.6 t, 0.45 t margin; residual ≈ 3.3 t per flight goes into the lander; `fuel_cargo` re-sizes each flight from the lander's live `fuel_t`, so its LH2 boil-off is counted):
| flight | kits | propellant cargo | lander after | node stock afterwards |
|---|---|---|---|---|
| 1 | lander kit 9.5 t, deployed | 13.65 t | ≈ 17.0 t | 0, refuelled in the arrival batch |
| 2 | rig kit 14.8 t, **stays stowed** | 8.35 t | ≈ 28.6 t | 0 (+ rig kit) |
| 3 | — | 23.15 t | ≈ 55.1 t | 0 |
| 4 | tug kit 9.7 t (`--with-tug`) | ≈ 11.65 t | 70.0 t (full) | 0 (+ tug kit) |
The rig rides in the lander's `launch_transit kits:[rig]` (lander cargo_capacity 16 t ≥ 14.8 t; V the server checks kits against cargo capacity, t1468 receipt "cargo 0.0t + kits 14.3t exceeds 13.5t"), and `deploy_kit` runs on the surface. We do not use `dock_assemblies`: it needs a CW orbital_docking program, which we don't have, and it gains nothing here. Cargo can't hold an assembly. Each launcher adds +32 t metals/parts to LEO stock when scrapped.

## Action status (receipts in `spacerace.db.action_receipts`)
| action in the chain | status | evidence / free probe that settles it (a refused action costs $0) |
|---|---|---|
| build_assembly lifter_x2 / spot_trade / refuel at pad / bind ascent / launch Earth→LEO with kits+cargo / deploy_kit at LEO / bind_site / set_policy / scrap | PROVEN | 15+ flights, e.g. t3433–3438, t3639–3644 |
| build_assembly packed (modular blueprint) | PROVEN | `packed payload kit` t2226, t3377, t3636 |
| build_assembly packed **parametric** (moon_pf1, lander, tug) | UNKNOWN | step 1a itself, fails free. Or probe with the $38.8k lander kit, an asset we need anyway |
| repack_assembly | DOCUMENTED (0 receipts) | fallback only |
| refuel_assembly in orbit from node stock | UNKNOWN | probe: `refuel_assembly` asm=a daemon's spent launcher at LEO, lox 0.01 (no LOX at the node). "insufficient lox at 'leo_freeflyer'" means the path exists; any other refusal means it is blocked |
| transfer_propellant / refuel from_assembly_id | UNKNOWN (0 receipts) | probe: spent launcher → a beam station, lox 0.01. A tank-capacity error means the path works. The spent launcher lives about 2 ticks |
| upload/bind powered_descent program | DOCUMENTED | site/ascent uploads PROVEN (t3578, t3598) |
| launch_transit orbit→orbit with tof_hours; needs a bound program? | UNKNOWN (never flown) | probe: `launch_transit` a beam_one station (no stage) → llo_depot, tof from the planner. It should refuse for lack of Δv, and the text may print the server's Δv need, which is free calibration. Planner A: no RK4 phase, no program |
| land-anywhere target_body moon (needs tof_hours?) | UNKNOWN | same station probe with target_body/lat/lon, with and without tof_hours |
| scan_surface_swathe from LLO | UNKNOWN | probe: a station (no sensor_suite) scans moon. The refusal text names the precondition (sensor / location / body) |
| recon_geoscan ingestion | DOCUMENTED + code V | store.py persists cells with all 9 fields. Raw packets are read as a fallback |
| fire_mass_driver → llo_depot; custody of pods; **→ leo_freeflyer** | UNKNOWN | `probe-md-leo` (0.05 t) once the rig is down. Read llo_depot stock in one compact telemetry pull after the first shot |
| transfer_cargo; cancel_queued_command | DOCUMENTED | only used in sales or when a queue is stuck |
| node storage overflow at LEO (base 32 t non-hub, llo_depot hub 65 t: catalog economy; leo_freeflyer `is_market_hub:false`) | UNKNOWN effect | station-fab-1 reported `storage_full` t1966. We refuel in the arrival batch so cargo never rests. Site telem `storage_used_t/storage_cap_t` shows it free |
| tug aerobrake (`atmosphere_aerobrake_max` 0.6 at leo_freeflyer) | UNKNOWN | no free probe. The first `haul back` with a tonne or less tells us |

## Comms at the Moon (docs physics §5; live SKILL §5)
- **Pass:** the one dish at earth_alice_springs (V pad dish 150 Mbps) sweeps 129.6°/tick with a ±118° cone. The blind arc is 124° wide, smaller than one tick's step, so the Moon is **never out of pass two ticks running**. An off-Earth command waits at most 1 tick in `command_queue` (A: 2/3 of ticks are in pass). LEO assemblies have always reported `high_gain_pass` (V 1,763 pulses since t3300).
- **Light lag:** 2 × 1.28 s / 31,104 s → `ceil` would give 1 tick, but LEO shows `light_lag_ticks 0` (V t2234 snapshot), so A: 0–1 tick. The waits allow 10–24 ticks.
- **Blackout:** a surface site is dark when cos(lat)·cos(lon) < −0.05. Malapert (−86, 2.9) = +0.07 is fine. Every site poleward of |lat| 87.1° can never black out. At −86° a site blacks out once |lon| > 135.7°. The KREEP box (+20, −40) is near side. Onboard programs keep running in blackout.
- Scans and flight traces come down only during high_gain_pass and stay in the server window for 32 ticks: keep the ingestor up.

## Stage-1 cash and ticks (prices from receipts)
| item | $ | source |
|---|---|---|
| moon_pf1 kit | 40,192 | design $41,435 × mfg 0.97 (V lifter: 175,029 → 169,778) |
| lifter_x2 | 169,778 | V 12 receipts |
| launcher fuel 417 LOX + 91 LCH4 + 16.5 LH2 | 105,642 | V t3434 ($153/$343/$634 per t); was $116.6k at t2402 prices |
| cargo 14.61 LOX + 2.44 LH2 (AMM k 0.00026, bought in the same trades) | 3,919 | 2,368 + 1,551: marginal $162/t LOX, $636/t LH2 |
| **total** | **≈ $319.5k** (≤ $330k at older fuel prices) | mining.md had $390k with an assumed $95k pf1. Cash $4.34M (V pulse t3690) |
- Ticks: kit t0 → lifter +1 → prep +2 → launch +3 (+ scrub holds) → orbit +4 → arrived +5 → arrive batch +6 → bind +7 → scrap +8. Start about 10–15 ticks before the planner's window. Pf1 LH2 boil-off is small (B: 0.03 t over the transit), but don't park for 100 ticks. Then window wait 0–110, transit 11–23 (B: tof 114–200 h), scans 6–12, landing 1.
- Stage 2 (after G1): kits ≈ $254k (lander 38.8k, rig 168.8k A, tug 46.1k) + 4 flights × ≈ $280.5k = **≈ $1.38M**. Tug fuel: 3 more flights, ≈ $0.84M.
