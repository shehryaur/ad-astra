# HL lifter: heavy launcher for leo_return (az 42.669 from earth_alice_springs)

## TL;DR (tick ~4730)
- **lifter_hl = bp-43234**. Program **ascent_hl = gnc-43472** (flight_sw/ascent_hl.py, sha abc93a007a, already uploaded). az **42.669**.
- **Payload 60 t** to leo_return at >= 2 % S2 margin. 62 t passed too, but with only 1.37 %.
- **Fuel load** (full tanks): **LOX 781.2 t, LCH4 143.0 t, LH2 45.8 t** (S1 = 507.0 LOX + 143.0 LCH4; S2 = 274.2 LOX + 45.8 LH2).
- Receipt: dry 83.3 t, prop 970 t, build $350,454. Per flight about $0.62-0.72 M (build plus propellant, see below).
- Existing **lifter_x2 bp-38376 must use ascent_hl, NOT ascent_x4**, to reach leo_return. With ascent_hl it carries 24 t (2.06 t left, 1.9 %); with ascent_x4 it fails at 15 t.

## Design (runs/swarm/mining/HL/lifter_hl_action.json)
frame_launcher, cargo_capacity_t 80, expendable. S1 methalox 650 t, 18 x 890 kN, eps 16. S2 hydrolox 320 t, 8 x 580 kN, eps 78. Fairing 6.0 x 18 m, max_q 54 kPa.
The 18.4 rules cap S1 at 650 t / 26,000 kN and S2+ at 320 t / 12,000 kN, so a 3.4x scale-up (S1 1,390 t) is illegal; a 2-stage at the caps is the largest legal vehicle.
That vehicle carries about 60-62 t to leo_return; 80 t is NOT reachable at 51.6 deg. 3-stage variants failed in the twin. Liftoff TWR is about 1.25 (baseline 1.2).
Server 18.4 telem: `apoapsis_m`/`periapsis_m`/`twr_local`/`max_accel_ms2` were REMOVED and `body_mu_m3_s2` was added. ascent_hl uses onboard vis-viva plus `max_thrust_kn`/`rot_vel_ms`.

## ascent_hl (new law; ascent_x4's apoapsis bias lofts at az 42.669)
Vertical to 60 m/s, then a 10 deg kick and a surface-relative gravity turn (AoA <= 12 deg vs air) up to 60 km. Above 60 km it tracks a radial-velocity profile
v_r_cmd = 0.008*(180 km - alt), with pitch = asin(a_r_needed / (max_thrust_kn/mass_t)). The program stages each stage at <= 0.3 t and SECOs explicitly at onboard periapsis >= 165 km.
The server reports SECO at about 161-162 km periapsis (all stands). Any stage count works (NUM_STAGES = 2). It passes the linter. Twin: 9/9 dispersion corners at 55 and 60 t for shear 5.9 / 31 / 45 m/s.

## Stands (runs/swarm/mining/stand_HL_<n>.json), $16k spent
| n | vehicle | prog | az | t | result | peri x apo km | S2 left |
|1|x2 bp-38376|ascent_x4|73.691|23.6|SUCCESS|180.4x520.1|3.50 t (18.4 still flies the old rocket to freeflyer)|
|2|x2|ascent_x4|42.669|15|FAIL fuel_exhausted|-711x2910|0|
|3|HL bp-43234|ascent_hl|42.669|55|SUCCESS|161.0x575.3|12.43 t (3.9 %)|
|4|x2|ascent_hl|42.669|18|SUCCESS|168.4x294.7|13.41 t|
|5|HL|ascent_hl (SECO 175 test)|42.669|62|SUCCESS|161.8x566.7|4.39 t (1.37 %)|
|6|x2|ascent_hl|42.669|24|SUCCESS|169.6x332.2|2.06 t (1.9 %)|
|7|HL|ascent_hl|42.669|60|SUCCESS seed 4701|162.3x593.4|6.57 t (2.05 %)|
|8|HL|ascent_hl|42.669|60|SUCCESS seed 4702|161.5x555.6|6.99 t (2.18 %)|
HL at the leo_return pass bar: **4/4** (3 seeds at 55-60 t). Not stand-tested to leo_freeflyer; it carries more there (more rotation help), but 80 t (the cap) is not verified.

## Fuel cost per HL flight (spot ask x exp AMM, k = 0.00026; average factor (e^kQ - 1)/kQ)
- LOX 781.2 t: kQ = 0.203, average 1.108x start price, and the price ends 1.225x higher. spot_trade is limited to <= 500 t per action, so buy 391 + 390.2 (path-independent, same cost).
  At a start price of $220-330/t (our last four buys started at about $221 and climbed about 10 %/buy to $296) it costs **$190k-286k**.
- LCH4 143.0 t at about $385 x 1.019 = **$56k**. LH2 45.8 t at about $645 x 1.006 = **$30k**. **Total about $276k-372k**, plus the $350k build.
- Back-to-back flights compound LOX by about 22 % per flight unless the impact decays between buys.

## One flight (exact actions)
1. build_assembly {blueprint_id: bp-43234, node_id: earth_alice_springs, label: "hl-N"}
2. spot_trade earth lox +391.0; lox +390.2; lch4 +143.0; lh2 +45.8 (plus any cargo propellant, e.g. lox +51.43, lh2 +8.57)
3. refuel_assembly {assembly_id: hl-N, lox_tonnes: 781.2, lch4_tonnes: 143.0, lh2_tonnes: 45.8}
4. bind_flight_software {assembly_id: hl-N, phase: ascent, program_id: gnc-43472}
5. launch_transit {assembly_id: hl-N, destination_node: leo_return, launch_azimuth_deg: 42.669, kits: [...], cargo: {lox: x, lh2: y}}. Kits + cargo <= 60 t. Wait for clear weather.
6. At leo_return: transfer_propellant hl-N -> lander (the S2 residual, about 6.6-7.0 t, already 6:1 hydrolox, about 5.8 LOX + 1.0 LH2; leave about 0.5 t). Then scrap_assembly hl-N.

## Manifest for the 186 t lander stack at leo_return (60 t per flight, 3 flights)
Stack: lander kit 17.6 + rig kit 22.6 + 146 t hydrolox (LOX 125.1 + LH2 20.9). 2 flights deliver 120 + about 13 residual = 133 t, which is not enough, so it takes 3.
- F1: lander kit 17.6 + LOX 36.34 + LH2 6.06 (42.4 t). Keep the kit STOWED.
- F2: rig kit 22.6 + LOX 32.06 + LH2 5.34 (37.4 t).
- F3: LOX 51.43 + LH2 8.57 (60 t).
- Cargo propellant 139.8 t plus 3 residuals of about 6.5 t (19.5 t) = about 159 t, against 146 t needed plus boil-off (LH2 0.9 %/tick in node inventory). Fly them back to back.
- Tick before departure: deploy_kit lander, dock rig, then ONE mixed refuel_assembly (lox 125.1, lh2 20.9) from node inventory, plus transfer_propellant from F3's S2 if it is still unscrapped.
- If both kits are already in orbit and get relocated: F1/F2 carry 60 t of propellant each (LOX 51.43 / LH2 8.57), F3 carries 26 t (22.3 / 3.7). Residuals cover the boil-off.
- x2 fallback (24 t per flight with ascent_hl) needs 8 flights for 186 t, so it is not viable in the storm window.
