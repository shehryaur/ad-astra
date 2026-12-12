# solar_rockets.md — would solar panels on the rockets help? (data to tick 2522; fleet figures at t2444)

**Verdict: no.** Solar on the launcher buys nothing in any form, and it costs ascent mass we do not have.
The useful finding is a different one: **our assemblies at a node already share power**, so arrays do not have to sit
on the frame that uses them. That allows a denser compute kit (best idea, §3), not a solar rocket.

Disclosure: no game actions, no spending, no server calls at all. Sources: `spacerace.db` (read-only),
`runs/swarm/cache/catalog.json` (t1808), `docs_snapshot/`, `live_v1_schema_t2008.json`, the other swarm reports.

## 1. Facts
| # | fact | status |
|---|---|---|
| F1 | A launcher can carry modules: `design_parametric_vehicle` takes `modules?`, `solar_area_m2?`, `radiator_area_m2?`; `frame_launcher` has 10 slots, `frame_orbital` 8. `vacuum_only` is forced only by cargo > 80 t, solar > 300 m², radiator > 220 m², frame_shipyard, or a nuclear/electric part. | VERIFIED docs (actions.txt l.127), schema v18.3, catalog `modules[].slot_capacity`. That the server accepts modules on a launcher: ASSUMED, we have never sent one (all our launcher blueprints have `modules: []`). |
| F2 | `solar_array` 0.85 t, $15,000 (× 0.97 at our pad = $14,550), 120 kW nominal, +4 kW heat. `radiator` 1.0 t, $9,000, 180 kW. LEO yield now 0.6475 × nominal (station telemetry: 310.8 kW from 480 kW). | VERIFIED catalog; snapshot t1966 `site_autonomy_mem.tel_s` 123.84 + 187 draw (asm-37704), −1.89 + 235 (asm-37938). |
| F3 | Our launcher has no generation: bp-37001 `power_gen_solar_kw` 0, draw 4 kW, heat 4 kW, reject 6 kW, battery 60 kWh, and it reaches orbit with the battery already at 0 (drained on the pad). The Starter Lifter's parametric 4.48 kW held 60 kWh while it was alone (t222–229), then went to 0 kWh / power 0.0 the tick station-1 was deployed in deficit (t230–283). | VERIFIED snapshot t1966 blueprints; telemetry t222–283, t576, t1273, t1503, t2215, t2238. |
| F4 | **Node power pool.** A launcher with zero generation sits at 60 kWh and power_ratio 1.0 whenever a station of ours with a surplus is at the node (launcher-5 t577–628, -6 t1275–1286, -7 t1504–1518, -8, -9, x2-1, x2-2). Alone, or beside a station in deficit, it is at 0 kWh (launcher-6 t1274, power 0.0; Starter Lifter t230–283, power 0.0, back to 60 kWh at t284–288 when station-1 stopped drawing; launcher-2 t358–359). | VERIFIED telemetry_pulse rows. We never sent `transfer_power` or `subscribe_power_grid` (0 receipts). |
| F5 | Stations import too: station-fab-1 (asm-37938, 3 arrays = 233 kW × health, draw 235 kW) held battery ≥ 89 of 90 kWh and power_ratio 1.0 for 690 ticks at health ≤ 0.95. Its own deficit is at least 2 kW, and 25–70 kW if generation scales with health (as `design.md` F1 measured); either would empty 90 kWh in 1–6 ticks. | VERIFIED telemetry t1520–2444. Size of the import above ~70 kW, and who is served first in a pool deficit: ASSUMED. (At t230–283 the station got 0.44 and the lifter 0.0, so a deficit can starve one craft completely.) |
| F6 | Scrap yield = 0.45 × dry mass metals + 0.30 × dry mass structural_parts, × health, on the **whole blueprint dry mass including the expended stage 1**: clone 47.16 t → 20.9 + 13.9 t; lifter_x2 43.1 t → 19.1 + 12.7 t. | VERIFIED 7 scrap receipts (t1287–2337). |
| F7 | Repair uses 0.49 × blueprint `fab_parts_t` × health restored: 0.54 t per +13 % on bp-37584 (8.5 t), 0.66 t per +13 % on bp-37891 (10.4 t). A launcher (`fab_parts_t` 38.6) would need about 19 t per 100 %. | VERIFIED for stations (284 repair receipts). ASSUMED for launchers (never repaired one). |
| F8 | Erosion hits launchers like stations, powered or not: launcher-9 1.00 → 0.90 in 4 ticks (t1855–1859) at 60 kWh, power 1.0. Stations lose about 1.2 %/tick (+12–14 % repaired every ~11 ticks, t2140–2230). | VERIFIED telemetry, receipts. |
| F9 | NEV: launcher in orbit = 0.80 × cost × health, no cut for the spent stage (t314: 107,513.76 = 0.8 × 199,088.90 × 0.675036, `stages_expended` 1). Node stock = 0.22 × base price (t1966: $65,418.84 ties out). One lifter_x2 alive = $135.8k × health; its scrap = $19.1k of stock. | VERIFIED snapshots t314, t1966. |
| F10 | lifter_x2 has no mass to spare: four flights at 23.4–23.6 t gave perigees 155.6, 147.4, 166.7 and **139.5 km (RUD t2403, limit 145 km, +43.3 t debris at our node)**. | VERIFIED receipts t2214, 2237, 2334, 2403; physics.txt l.148. |
| F11 | Early launchers died of Loop-A coolant leaks (events t297, 356, 376, 402, 620, 1859), then runaway 70–100 ticks after arrival (t416–458), then broke up (t440–468). Every launcher also raises `cryo_ullage` 1–2 ticks after arrival. Powered launchers with no program dodged 2 of 2 conjunctions (t365, t392); every strike on one was at power 0.0 or bus > 390 K (t263, 282, 415). | VERIFIED events table. |

## 2. Each idea, yes or no
1. **`solar_array` in the launcher's slots so the rocket is powered — NO.**
   - Not needed: at our node the pool already holds the launcher at 60 kWh (F4), and we scrap it 1–3 ticks after arrival.
   - Wasted on scrap: a $14,550 array becomes 0.38 t metals + 0.26 t parts (F6).
   - It needs a radiator too. Launcher reject is 6 kW; by the docs formula (physics.txt l.187, 238 K sink from `design.md` F2)
     one array (8 kW heat) settles near 340–353 K, two near 383 K, three run away past 395 K. ASSUMED arithmetic: the same
     formula gives 311 K for the bare launcher against 301 K observed.
   - Array + radiator = 1.85 t to orbit and $23.3k, on a vehicle that has just failed on perigee at 23.6 t (F10).
2. **Parametric `solar_area_m2` instead — NO.** It is the cheap form (Starter Lifter vs clone: +0.28 t, +$2,510 for
   4.48 kW solar + 9 kW radiator, VERIFIED blueprints), and that much was enough for a launcher on its own (F3). But at
   our node the pool already does the job (F4), and a neighbour in deficit drains the launcher anyway (F3). The only use
   would be a launcher parked at a node where we have no station; then copy the Starter Lifter's areas (m² values ASSUMED).
3. **Solar + a bound `step_site` so the launcher stays in orbit instead of being scrapped — NO during the match.**
   - Power is not the problem (F4). A site program would handle the coolant leak and dodging (F11). Erosion is the problem:
     holding a launcher at health costs about 0.5 × 38.6 × 1.2 % ≈ 0.23 t parts/tick (F7, F8), as much as five stations
     (0.05 t/tick each), to protect $136k of appraisal.
   - Unrepaired it is a wreck in roughly 100–250 ticks and then shatters at our own node (as at t440–468).
   - Scrap is worth more: 12.7 t parts + 19.1 t metals (→ about 17 t more parts through the fabricator, 1.4 t metals +
     0.3 t silicon per 1.25 t). One tonne of parts on a v3b restores 0.24 health = $37.7k of NEV plus its revenue.
   - **Endgame exception, no solar involved — YES.** Do not scrap a launcher once the stock covers the remaining ticks
     (roughly the last one or two launches). Bind edge-37939 to it and, on the last tick, spend leftover parts on repairs:
     stations first ($37.7k per tonne), then launchers (about $7–8k per tonne) against $924 per tonne left in stock.
     Worth about +$100k per launcher alive at the end. ASSUMED: F7 for launchers, and that a site program binds to one.
4. **Launcher as the station (compute_cluster + arrays + radiators, or a fabricator, in its 10 slots) — NO.**
   - It looks cheap: one cluster costs $131k and 6.95 t as launcher modules against $178k and 10.8 t as a v3b kit, and
     nothing in the rules blocks it (F1; these modules are not vacuum-only, bp-37584 `vacuum_only: false`).
   - But it can never be scrapped (−12.7 t parts, −19.1 t metals per launch), and its repair bill scales with the launcher's
     38.6 t `fab_parts_t`: about 0.26 t parts/tick for two clusters, against 0.10 t for two v3b stations (F7, ASSUMED).
   - Its mass rides the upper stage to orbit, so payload falls tonne for tonne (ASSUMED 1:1; the twin's 4.0 t ballast in
     `launch.md` is this frame mass). It is appraised at 0.80, not 0.88 (F9). Whether a cluster on a `frame_launcher`
     earns at all is ASSUMED. The dense kit in §3 gets the same saving with none of these.
5. **`transfer_power` from a solar launcher to stations — NO.** It moves battery kWh between co-located assemblies
   (actions.txt l.200); the launcher holds 60 kWh, the stations are full, and the pool already does this (F4, F5).
6. **`power_beamer` + utility tariff on a launcher or tug — NO.** 1.8 t, $25k, 140 kW (catalog). Fully subscribed at the
   rival's $0.35/kWh it earns 140 × 8.64 × 0.35 = $423/tick; the same power in our own cluster earns about $900
   (a station makes about $1,200/tick on 187 kW, t2515–2522).
   No buyer is known at leo_freeflyer, and Bluehats took $14k of utility revenue in 1,000 ticks (`strategy.md` §4e).
7. **`solar_power_transmitter` on the rocket — NO.** Vacuum-only: receipt t1937 "requires Vacuum Orbital Shipyard".
8. **Docking a solar craft to a station to pass the 8-slot limit — NO, and unnecessary.** The docs only say
   `dock_assemblies` "mates two co-located idle assemblies" and runs a mandatory CW `orbital_docking` flight (capture
   ≤ 2.2 m, ≤ 0.45 m/s, ≤ 18°, within 900 s; actions.txt l.158–159, physics.txt l.162–164). Nothing says docked modules
   share slots, power or health. We have no docking program ($2,000 per stand run), and F4 already shares power undocked.
9. **Arrays on one frame, clusters on another, fed by the pool — YES. See §3.**

## 3. Best idea: one array-light, cluster-dense kit fed by the fleet's idle surplus
- The fleet over-builds solar. Seven stations carry 3,240 kW nominal = 2,098 kW × health against 1,405 kW draw:
  about **420 kW idle at health 0.87** (the repair trigger), 546 kW at 0.93. A cluster needs 180 kW.
- `compute_dense_v1`: 8 of 8 slots, **13.5 t, $236,680, 9 PFLOP** (catalog arithmetic). Draw 370 kW, own generation
  155 kW × health, so it imports about 230 kW. Heat 363 kW against 774 kW reject, ratio 2.13 (v3b: 2.0, runs 306–310 K).
- Against two v3b kits (21.6 t, $356,960, 9 PFLOP) it saves **8.1 t and $120k for the same compute**. Fly it alone
  with parts/silicon cargo at ≤ 19 t; that also restores the ascent margin lost at t2403 (F10).
- Fleet after it: 2,253 kW × health against 1,775 kW, break-even health 0.79.
```
{"actions":[{"kind":"register_blueprint","name":"compute_dense_v1","frame":"frame_orbital",
  "modules":["compute_cluster","compute_cluster","radiator","radiator","radiator","radiator","solar_array","solar_array"]}],
 "idempotency_key":"bp-compute-dense-v1"}
```
- Fallback, inside the import range already seen on station-fab-1 (F5): `compute_lite_v1` = v3b minus two arrays,
  9.1 t, $149,380, imports about 47 kW. Two per launch = 18.2 t, saving 3.4 t and $58k.
  `{"kind":"register_blueprint","name":"compute_lite_v1","frame":"frame_orbital","modules":["compute_cluster","solar_array","solar_array","radiator","radiator"]}`
- Later, dense + lite on one launch = 13.5 PFLOP in 22.6 t (three clusters, not two), but only while fleet nominal solar
  stays ≥ 1.93 × fleet draw (break-even health 0.80), i.e. about three arrays per cluster across the node.
- **What is not proven:** a 230 kW import into one frame, and which craft is starved if the pool runs short (F5).

**The one cheap check (free, before any build): a load probe on one v3b for 2 ticks.** Upload and bind this to
asm-38504, read the next two pulses, then rebind `edge-37939`.
```
def step_site(telem, mem):
    n = mem.get("n", 0)
    mem["n"] = n + 1
    out = {"duty_cycle": 1.0, "enabled": True, "priority": 3, "coolant_loop": 3, "evade_conjunction": True}
    if n < 2 and telem.get("bus_temp_k", 300.0) < 325.0:
        out["heater_kw"] = 150.0
        out["cryocooler_kw"] = 120.0
    return out
```
- It adds 270 kW of load, so the station draws 457 kW against about 289 kW of its own: a 168 kW import.
- **Pass:** its battery stays ≥ 80 kWh and power_ratio 1.0 in both pulses, its bus rises ≥ 8 K (proves the loads were
  real), and no other station's battery or power_ratio drops. Then register and build `compute_dense_v1`.
- **Fail** (battery 0 or power_ratio < 1): the pool does not carry that much; use `compute_lite_v1` or stay on v3b.
- **Inconclusive** (no temperature rise): the heater/cryocooler do not draw on the live server; treat as unproven.
- Risk: $0 cash; up to two ticks of one station's revenue (about $2.4k) if the bus passes 335 K. The loads add about
  288 kW of heat, so the 325 K guard will usually end the probe after one tick. ASSUMED: that these two
  actuators draw power on a station with no cryo tanks (documented in flight-vm.txt l.74, never used by us), and that
  an unqualified program may be bound for 2 ticks.
- First article: deploy with `set_policy duty_cycle 0.5` (import about 45 kW), then 0.75, then 1.0, one step per 3 ticks,
  watching every station's battery. Stop at the first step where any battery falls.
