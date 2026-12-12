# H_haul.md — INTERIM (tick ~4211). Moon surface → leo_freeflyer haul leg. V = verified, A = assumed.

## Answer in one line
Mass driver shoots refined_rare to **llo_depot**; a **hydrolox tug with a heatshield** (`haul_tug_h45`, or the existing
`moon_tug_t1` bp-39790) brings **~5 t per trip** to leo_freeflyer by aerobraking there. **Not a storable-propellant tug:**
on the same 43 t of propellant, methalox brings back 2.6 t and hydrolox 7.7 t. Boil-off is handled by loading propellant
into the tug on arrival and by loading extra LH2 (below), not by switching propellant.

## Why (numbers; script `runs/swarm/mining/H/sizing.py`)
- **Server Δv model (V, fits 2 receipts):** "oberth_both" (Oberth burn at both ends) gives 4,404 / 4,445 m/s against
  the live 4,517 / 4,433. B's "node" model gave 3,933 / 4,066, so it is too low. Best windows now
  (`H/legs.py`, 200 ticks from 4080): out LEO→LLO 4.39–4.45 km/s (t4100–4110, 4138–4148, 4181–4191, 4219–4224);
  back LLO→LEO 0.85 departure + **3.6 capture = 4.40–4.45 km/s** (t4081–85, 4121–26, 4157–61, 4197–4202, 4233–37, 4273–77).
  Windows recur about every 38 ticks. Budgets below add 150 m/s margin to every leg.
- **Aerobrake (A, unproven; the main risk):** leo_freeflyer has `atmosphere_aerobrake_max` 0.6, and the heatshield module
  has `aerobrake_shielding` 1.0. Assumed effect: the LEO capture burn ×0.4, so the return costs 0.85 + 1.44 + 0.15 = **2.44 km/s**.
- Round trip on LEO propellant only: out empty 4.55 km/s, back loaded 2.44 km/s, 37 ticks of LH2 boil-off compensated.

| tug | dry | propellant loaded at LEO | payload back (aero) | propulsive return, no aerobrake |
|---|---|---|---|---|
| **hydrolox, 45 t tank `haul_tug_h45` bp-41979** | **8.4 t (V receipt t4211), kit $44,536** | 43 t (2 flights) / 45 t | **7.0 t** / 8.1 t | does not close |
| hydrolox, 64 t tank `haul_tug_h64` bp-41980 (`moon_tug_t1` bp-39790 is 9.7 t) | 10.0 t (V), $50,086 | 43 t / 64 t (3 flights) | 4.0 t / **15.3 t** | 0.3 t (useless) |
| methalox (storable) 64 t `haul_tug_m64` bp-41981 | 8.1 t (V), $42,008 | 43 t / 64 t | **0.5 t** / 7.8 t | does not close |
| kerolox, 64 t tank | ≈ 7.6 t | 64 t | 4.1 t | does not close |
- **Without aerobraking, no tug of this size closes.** A propulsive tug needs ≈ 120 t of propellant for 7 t.
  The first trip is therefore also the aerobrake test: fly it with the first 1–5 t.
- **Boil-off rule (V rates from your news + catalog):** in a vehicle's tanks LH2 is lost at 0.22 %/tick. Because the
  mixture ratio is fixed, every tonne of LH2 lost strands 6 t of LOX. In node inventory LH2 loses 0.9 %/tick and LOX 0.45 %/tick.
  Rule 1: never leave propellant in node inventory. `refuel_assembly` it in the arrival batch.
  Rule 2: load LH2 = 0.143 × P / 0.9978^T and LOX = 0.857 × P, where T = ticks until the last burn.
  For T = 40 that is +1.2 % of the load. This alone would have saved the crashed lander.

## Setup: hardware, flights, cargo (prices from receipts: lifter $169.8k + fuel $105.6k; tug kit ≈ $40–47k)
| # | flight (lifter_x2, 23.6 t payload, 0.45 t margin) | kits | cargo | tug tanks afterwards |
|---|---|---|---|---|
| 1 | lifter + tug kit | h45 kit 8.4 t | hydrolox 14.75 t = `{"lox": 12.6, "lh2": 2.15}` | + residual 3.0–3.7 t → ≈ 18 t |
| 2 | propellant only | — | 23.15 t = `{"lox": 19.8, "lh2": 3.35}`, but cap at the tank (45 t) | ≈ 44–45 t → **≈ 7 t payload** |
| 3 (optional, 64 t tug) | propellant only | — | ≈ 21 t | 64 t → 15.9 t payload |
- Cost of the first 7-t delivery: kit $44.5k + 2 flights ≈ $550k = **≈ $595k (≈ $85k/t)**.
  Later trips need 2 propellant flights (≈ $550k) for 7 t with h45 (≈ $79k/t), or 3 flights for 15.3 t with h64 (≈ $54k/t).
  Free top-up: drain each beam lifter's 3.0–3.7 t residual into the tug (`transfer_propellant`) before it is scrapped.

## Order (in parallel with the mine flights)
1. **Use `haul_tug_h45` (bp-41979, dry 8.4 t V).** It is the cheapest craft that brings back ≥ 5 t on 2 flights. Go to h64 (bp-41980) only when the mine makes > 8 t per trip.
2. `build_assembly {blueprint_id: "bp-41979", node_id: earth_alice_springs, packed: true, label: "tug-h1"}`.
3. Flight 1: lifter + `kits:[tug-h1]` + cargo `{"lox": 12.6, "lh2": 2.15}`. Arrival batch: `deploy_kit` → `refuel_assembly`
   (all cargo) → `transfer_propellant` launcher→tug → bind `site_pathfinder_v1` (evasion) → scrap the launcher.
   This is the same as `moon_ops pathfinder-flight` with the tug.
4. Flight 2: cargo `{"lox": 19.8, "lh2": 3.35}`. Same arrival batch.
5. Depart LEO→LLO in an out-window (oberth_both, from t4215: 4219–4224, 4255, 4288–4293, 4331–4341, 4374; return windows 4235, 4275–76, 4311, 4351–52), using `moon_transfer` (use oberth_both Δv, below).
6. At llo_depot: the rig's shots land there (A: our node inventory). Return with `cargo {"refined_rare": X}` in the next
   back-window (cargo is drawn from llo_depot inventory: V for Earth→LEO launches). The cargo appears in leo_freeflyer inventory.
7. Read the return receipt's Δv. If it is ≈ 2.3–2.5 km/s, the aerobrake works; if ≈ 4.4, it does not (see risks).

## Mass driver (first view)
- Energy (V formula): E = v² / 4,464 kWh per tonne. llo_depot at ≈ 1.63–1.68 km/s needs 600–630 kWh/t; lunar escape
  (2.38 km/s) needs 1,270 kWh/t. 0.5 t/tick to LLO needs ≈ 37 kW of average daytime surplus on top of the mining load.
- The schema names `llo_depot` and `lunar_gateway` as example catch nodes. Free probes once the rig exists (stock 0, so they are refused): one batch each,
  `{"kind":"fire_mass_driver","assembly_id":"<rig>","destination_node":"<D>","cargo":{"refined_rare":0.01}}` for
  D in leo_freeflyer, lunar_gateway, eml2_halo, geo_ring, llo_depot. "insufficient refined_rare" means D is accepted;
  "not a catch node / unreachable" means refused. **If leo_freeflyer is accepted, no tug is needed.**

## Top risks
1. Aerobrake rule unknown. If it is not applied, the return costs 4.4 km/s and a 64 t tug brings back < 1 t.
   Fallback: refuel at llo_depot with lunar propellant, or deliver by an Earth reentry capsule (Δv ≈ 1 km/s from LLO).
2. Custody of mass-driver pods at llo_depot (do they need our assembly there?). Keep the tug or pf at llo_depot before the first shot.
3. llo_depot collision risk is 3.7 %/tick-class. Bind an evading site program on the tug.
4. Planner B's "node" model under-predicts by 400–580 m/s. Plan with oberth_both + 150 m/s.

## First three commands (tools/moon_ops.py, tested with --dry-run; tag h1)
1. `uv run -q python -m tools.moon_ops --tag h1 stack-kits tugh`: builds the packed kit of bp-41979 (≈ $43k).
2. `uv run -q python -m tools.moon_ops --tag h1 fuel-flight tugh --kits tugh --n 1`: lifter, cargo lox 12.64 / lh2 2.11,
   arrival batch = deploy_kit, refuel, transfer the residual, then scrap. Afterwards bind the evader:
   `{"kind":"bind_site_autonomy","assembly_id":"tugh-h1","program_id":"site_pathfinder_v1"}`.
3. `uv run -q python -m tools.moon_ops --tag h1 fuel-flight tugh --n 2`: fills to ≈ 44 t. Then
   `haul out --who tugh` (planner; set `--max-dv 4.6` in --planner: B's node model is about 450 m/s low).
   New step `md-probes --asm <rig>` sends the 5 free mass-driver destination probes.
(Full report follows: ZBO power rule, the lunar-ice option, cycle timeline, new moon_ops steps.)
