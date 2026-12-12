# Launch & debris report (written tick ~1060)

**Verdict: no rocket was ever lost to wind or debris in ascent.** All 5 ascents reached orbit in calm, clear weather.
Everything died *after* deployment: overheating first, debris strikes on unpowered/disabled craft second, and our
own dead hardware (8 Kessler break-ups + the launcher-5 deorbit burn-up) made most of the debris that did it.

Disclosure: I fetched `GET /v1/catalog` 8 times (ticks 931–1015, one 45 s × 8 loop, finished, nothing running now)
before COST ALERT 2, ≈ $2.1k of DSN fees. I never called `/v1/company/telemetry` or `/v1/company/state`.

## 1. What happened (VERIFIED: spacerace.db flight_logs, stream_packets event / action_receipt / telemetry_pulse)

| tick | vehicle → node | azimuth → inc | weather at launch | Max-Q | orbit | payload / fuel left |
|---|---|---|---|---|---|---|
| 221 | Starter Lifter → leo_return | 42.669° → 51.6° | clear, shear 5.92 m/s, lightning 0 | 21.0 kPa | 166×648 km | 9.2 t / 2.7 t |
| 347 | launcher-2 → leo_return | 42.669° → 51.6° | same | 20.6 | 154×599 | 9.2 / 3.1 |
| 369 | launcher-3 → leo_return | 42.669° → 51.6° | same | 20.8 | 171×714 | 9.2 / 2.7 |
| 371 | launcher-4 → leo_return | 42.669° → 51.6° | same | 20.9 | 196×589 | 9.2 / 3.1 |
| 575 | launcher-5 → leo_freeflyer | 73.691° → 28.5° | same | 21.0 | 168×543 | 12.9 / 4.6 |

- Max-Q limit is 52 kPa; we peaked at 21. Plane-change Δv was 0 on every flight. No `weather_override` was ever used.
- Only RUD: tick 629, launcher-5 **deliberate deorbit** with no heatshield (burn-through at 90.7 km) → `+9.0 t orbital debris at leo_freeflyer`.

Debris events on our assets (tick · victim · relative speed · state at the time):
- **leo_return strikes (−14 % health each, +1.9–3.4 t shrapnel each):** 263, 282 lifter (8.8, 10.5 km/s; battery 0, power 0) ·
  336, 349, 355, 361 station-1 (10.2, 12.6, 8.2, 11.0; site program bound but not enabled) · 401, 410, 444 station-2
  (11.7, 10.8, 10.0) · 415 lifter (11.0; bus 392 K). All labelled "unautonomous/unpowered".
- **leo_return dodges (0 damage):** 365 launcher-2 (9.5 km/s), 392 lifter (8.6 km/s) — both powered, no site program.
- **Thermal runaway > 395 K (the actual killer):** 397 station-4 (797 K), 416 lifter, 449 launcher-2, 451 launcher-4,
  458 launcher-3, 461 station-2, 463 station-3.
- **Kessler break-ups of the resulting wrecks ("uncontrolled"):** 398 station-4 (+7.0 t), 417 station-1 (+6.7), 440 lifter
  (+12.8), 462 launcher-2 (+13.8), 467 launcher-4 (+13.2), 468 launcher-3 (+14.0), 470 station-3 (+7.4), 478 station-2
  (+6.7). **≈ 82 t of debris seeded by us at leo_return**, 9.9–11.7 km/s each.
- **leo_freeflyer:** strikes on station-v2-1 at 629, 648, 654 (10.9, 8.9, 11.9 km/s) — all within 25 ticks of our own
  9 t launcher-5 debris. Dodges at 714 and 833. Wreck at 936, shattered at 970 (+9.8 t).
- Rate: 17 conjunctions in 1,438 of our assembly-ticks ≈ 1.2 % per assembly per tick.

## 2. Rules

**Debris model — NOT in the docs.** `docs_snapshot/*`, live `/docs/physics`, `/docs/actions`, `/docs/flight-vm`,
`/v1/schema` give only: telemetry fields `orbital_debris_t`, `collision_risk_pct`, `in_conjunction`; actuator
`evade_conjunction`; "health ≤ 0.05 becomes orbital wreck/debris"; stand scenarios `kessler_debris`,
`orbital_conjunction`. No formula. What follows is measured (catalog ticks 31, 877, 931–1022):

| fact | value | status |
|---|---|---|
| Decay per tick | leo_return **2.53 %** (half-life 27 ticks) · leo_freeflyer **0.60 %** (115 ticks) · leo_equatorial, sso_polar, meo_ring 0.10 % · geo_ring 0.05 % | VERIFIED: constant over 3 clean intervals each |
| Sources | strike shrapnel +2–3.4 t; wreck break-up +6.7–14 t (≈ 0.75 × dry mass); failed reentry +9 t | VERIFIED (events) |
| collision_risk_pct | not a pure function of debris: ≈ 3 %/t in LEO, 1.7 %/t MEO, 1.6 %/t GEO, plus a per-node floor (leo_return 17–20 % at ~1 t); caps at 100 | INFERRED (fit) |
| Who gets hit | craft that are unpowered, disabled or wrecks; wrecks shatter within 1–24 ticks | VERIFIED (events) |
| Dodging | see `survival.md` (stand: always-evade dodged 10/10; evade only on `in_conjunction` was struck 5/5; a dodge costs ~1 kWh) | VERIFIED there |

**Weather (docs + 820 of our pulses):** clearance `clear` seen at shear 5.9–22.0 m/s, `caution` 22.1–33.4, `scrub`
34.1–55.9. `scrub` holds on the pad unless `weather_override: true`, which flies through 1.65× shear plus a stochastic
lightning RUD. Alice Springs was clear 85 %, caution 8 %, scrub 7 % of ticks. Wind enters only through air-relative
velocity (Q, angle of attack); RUD limits are Q > 52 kPa or Q·sin(aoa) > 15.6 kPa.

**Launch geometry (docs §2):** `cos(inc) = cos(lat)·sin(az)`, `v_rot = 465.1·cos(lat)·sin(az)`,
`dv_plane = 2·v_orb·sin(|Δinc|/2)`. Azimuth must be inside the port corridor; the server has no auto-azimuth.
Earth launches go to LEO/SSO shells; anything higher is a second `launch_transit` with `tof_hours`.

## 3. Debris now, ranked (cached catalogs; debris t / risk %)

| rank | node | t877 | t931 | t979 | t1015 | t1022 | trend |
|---|---|---|---|---|---|---|---|
| 1 | meo_ring | 1.91 / 3.3 | 1.81 / 3.1 | 1.73 / 3.0 | 1.67 / 2.9 | 1.66 / 2.8 | slow fall — unreachable (§4) |
| 2 | geo_ring | 5.68 / 9.0 | 5.52 / 8.8 | 5.39 / 8.6 | 5.30 / 8.4 | 5.28 / 8.4 | slow fall — unreachable |
| 3 | **leo_return** | 23.0 / 84.4 | 5.86 / 25.0 | 2.83 / 19.4 | 1.14 / 17.9 | **0.95 / 19.8** | falling fast; self-cleans |
| 4 | leo_freeflyer | 3.80 / 28.3 | 11.99 / 41.0 | 18.29 / 57.8 | 14.73 / 48.3 | 14.12 / 46.7 | our wreck; < 5 t only by tick ~1195 |
| 5 | leo_equatorial | 23.1 / 75.1 | 21.9 / 70.6 | 20.9 / 66.9 | 20.1 / 64.2 | 20.0 / 63.7 | barely decays — unreachable |
| 6 | sso_polar | 126 / 100 | 120 / 100 | 114 / 100 | 118 / 100 | 118 / 100 | saturated, fresh break-up at 984 |

leo_return still has other teams' traffic (a rival craft was struck there at tick 952, +2.2 t), but any shrapnel
halves every 27 ticks. At leo_freeflyer the same shrapnel lingers 4× longer.

## 4. Geometry and payload from earth_alice_springs

Port (catalog): lat −23.7°, lon 133.88°, elevation 1,240 m, corridor **[35°, 190°]**.

| node | alt km / inc | exact azimuth(s) | in corridor | v_rot m/s | plane change | payload, existing launcher (bp-37001) |
|---|---|---|---|---|---|---|
| leo_return | 400 / 51.64° | **42.669°** or 137.331° | yes / yes | +289 | 0 | 9.2 t: 9/9, 2.6 t fuel left · 11 t: 9/9, 1.2 t · 12 t: 9/9, 0.5 t · **12.9 t: 5/9** |
| leo_freeflyer | 560 / 28.5° | **73.691°** or 106.309° | yes / yes | +409 | 0 | 12.9 t: 9/9, 4.5 t left · 16 t: 9/9, 2.2 t · 17 t: 9/9, 1.6 t · 20 t: 0/9 |
| sso_polar | 620 / 97.6° | 188.305° (351.7° is outside) | yes | −62 | 0 | twin: 0/9 even empty; not flyable with this program |
| meo_ring | 20,200 / 55.0° | 38.785° or 141.215° (plane only) | yes / yes | +267 | 0 | LEO parking only (9.2 t: 1.3 t left); then needs 3,416 m/s Hohmann |
| leo_equatorial | 400 / 2.5° | none (min inc = 23.7° at az 90°) | — | — | **2,821 m/s** | unreachable |
| geo_ring | 35,786 / 0.2° | none (az 90° → 23.7°) | — | — | 1,252 m/s at GEO + 3,854 m/s Hohmann | unreachable |

- Payload column = local twin (`runs/swarm/cache/launch/launch_sim.py`, $0): program `flight_sw/ascent_live.py`
  (sha 6809356e10, the one flown on all 5 launches), 60 t booster reserve, 9 dispersion corners, live-shear wind law.
  The twin needed +4.0 t ballast to reproduce both live flights (fuel left 3.0 vs 2.7–3.1 t; 4.8 vs 4.6 t; Max-Q 20.9 vs
  21.0 kPa). Two calibration points only — treat payload limits as ±1 t.
- **MEO/GEO are out of reach:** the upper stage (dry ≈ 10 t, Isp 464 s) with 12.9 t aboard and 4.6 t of fuel has
  ≈ 830 m/s. MEO needs ≈ 11.6 t of fuel left even with zero payload; the twin leaves 8.1 t. (`survival.md` prefers
  meo_ring "if reachable" — it is not, with this launcher.)
- Cutting the 60 t booster reserve does **not** work with the current guidance: at az 42.669° reserves of 45/30/15/5 t
  gave 0/9 in the twin (timeouts, unfaired heating). It would need a retune plus a $2,000 stand run. Not recommended now.
- **Wind is a non-issue for this vehicle** (twin, 12.9 t to freeflyer): shear 5.9 → 21.3 kPa, 33.4 → 21.6 kPa,
  55.9 → 22.0 kPa, all 9/9. At 92 m/s (worst scrub × 1.65 override) 3/9 break up on angle of attack.

## 5. Recommendation

1. **Node: `leo_return`, azimuth 42.669°** (inc 51.64°, plane change 0). Lowest debris we can reach (0.95 t vs 14.1 t),
   cleans itself 4× faster than leo_freeflyer, and it is a market hub. **Kit must be ≤ 11 t** (12.9 t is a coin flip).
   If the v3 kit comes out at 11–17 t, the only node that carries it is leo_freeflyer (73.691°) — then wait until its
   debris is below ~5 t (≈ tick 1195 if nobody else breaks up there) rather than launch into 14 t.
2. **Weather rule:** launch only on `clearance == "clear"` (shear ≤ 22 m/s; the mission code already holds otherwise).
   `--allow-caution` is physically safe per the twin (≤ 33.4 m/s) if a hold drags on. **Never `weather_override`.**
3. **Stage disposal rule:** the docs allow exactly two clean exits for a spent stage in orbit —
   `scrap_assembly` (idle, not in transit → metals + structural_parts at the node) and `repack_assembly`.
   - Scrap the launcher the tick after `deploy_kit` succeeds: `{"kind": "scrap_assembly", "assembly_id": "<launcher asm>"}`.
     The parts land in leo_return inventory, where `repair_assembly` can use them at $0.
   - **Never deorbit a launcher** (no heatshield → +9 t debris in our own orbit). Never leave any craft unpowered or
     disabled in orbit; scrap anything that drops below ~0.15 health before it becomes a wreck (wrecks shatter and
     yield only 0.35 × dry mass).
   - UNVERIFIED: we have never run `scrap_assembly`; that it adds no debris is assumed from the action text.
4. **Station side** (owned by `survival.md`): bind and enable the site program in the same batch as `deploy_kit`,
   with always-on `evade_conjunction`.

Command (after `control build` gives the launcher id and the v3 kit exists; qualification #12 already covers this
exact program pair, blueprint, port and azimuth, so no new stand fee):

```
uv run -q python -m control first-orbit --dest leo_return --assembly <asm-id> --mission-id orbit-v3-1 \
  --program flight_sw/ascent_live.py --booster-program flight_sw/booster_rtls.py \
  --blueprint bp-37001 --kit <kit-id>
```

- Do **not** add `--refresh-catalog` ($266 fetch), `--allow-caution` or `--unqualified`. The planner picks 42.669° itself.
- If it refuses on qualification, the files changed since stand run #12 (expected shas 6809356e10 / 8ed153bc91) — stop
  and check rather than pass `--unqualified`.
- Fallback for a heavier kit: `--dest leo_freeflyer --allow-dest-mismatch` (az 73.691°, qualification #13), only once
  leo_freeflyer debris is below ~5 t.
- Ask for ONE catalog refresh right before committing the launch: confirm leo_return `orbital_debris_t` < 3 t.
