# Site autonomy for the pathfinder moon_pf1 (bp-39788): frame_orbital +
# sensor_suite + 40 m2 solar (~12.8 kW) + 8 m2 radiator + hydrolox stage.
# Waits in llo_depot (~60 % sunlit, debris) then lands. Baseline: site_compute_v4.py.
# Python subset only; scalars in mem only, written inside step_site.

TICK_H = 8.64
FULL_KW = 11.0          # catalog: frame_orbital 4 + sensor_suite 7 kW
DUTY_MIN_ORBIT = 0.05   # v4: never "unpowered" in orbit (survival.md (a)1)
BATT_TARGET = 0.7
T_SET = 252.0           # 14 K over the 238 K battery derate (physics s5)
T_SET_DEEP = 226.0      # emergency floor (> 218 K freeze) when the bank cannot hold 252 K
K_STOW = 0.0145         # stand_C_2 stowed-loop loss kW/K
BASE_KW = 0.4           # stand_C_2 keep-alive draw
T_TRIM_K = 326.0        # v4 thermal trim
K_LOSS = 0.016          # MLI 0.011 + 0.00075 * ~7 t (physics s5)
KP = 0.10               # heater kW per K of error
KI = 0.03               # heater integral kW per K per tick
LOOP_OK_KPA = 225.0
ULL_SET = 200.0         # hold ullage well under the 285 kPa relief valve (physics s5)
CRYO_HARD = 60.0        # Carnot COP(LH2 @ 280 K) = 0.28*20.3/260 = 0.022 -> 1 kW lifts 22 W (physics s5)
SURFACE = ["malapert_ridge", "shackleton_rim", "shackleton_crater", "moon", "mare_tranquillitatis",
           "highland_basin", "farside_relay"]


def step_site(telem, mem):
    n = mem.get("n", 0)
    mem["n"] = n + 1
    T = telem.get("bus_temp_k", 280.0)
    env = telem.get("env_temp_k", None)
    if env == None:
        env = telem.get("ambient_temp_k", 200.0)
    flux = telem.get("solar_flux", 1.0)
    if flux == None:
        flux = 1.0
    ttl = telem.get("ticks_to_lighting_change", None)
    if ttl == None:
        ttl = 99
    surface = telem.get("node_id", "") in SURFACE
    dark = flux < 0.03
    full = telem.get("full_duty_draw_kw", FULL_KW)
    if full == None or full < 1.0:
        full = FULL_KW
    cap = telem.get("battery_cap_kwh", None)
    kwh = telem.get("battery_kwh", None)
    if cap == None or cap <= 0.0:
        cap = 50.0
    if kwh == None:
        pct = telem.get("battery_pct", 1.0)
        if pct > 1.5:
            pct = pct / 100.0
        kwh = pct * cap

    # --- heater: feed-forward + PI, energy-aware night hold (as site_mine_v1) ---
    tset = T_SET
    kff = K_LOSS
    if dark:
        kff = K_STOW                         # loop stowed (stand_C_2: 0.0145 kW/K)
        tset = env + (0.9 * kwh / (TICK_H * max(ttl, 1)) - BASE_KW) / K_STOW
        tset = min(max(tset, T_SET_DEEP), T_SET)
    err = tset - T
    hi = mem.get("hi", 0.0)
    if T < tset + 20.0:
        hi = hi + KI * err
        if err > 6.0:
            hi = hi + KI * err               # double integral rate when well below the hold
    else:
        hi = 0.8 * hi
    hi = min(max(hi, -5.0), 20.0)
    mem["hi"] = hi
    heater = kff * max(0.0, tset - env) + hi + KP * err
    if T < 230.0:
        heater = heater + 3.0
    if T > tset + 20.0:
        heater = 0.0                         # far above the hold: off (soft band avoids limit cycles)
    heater = min(max(heater, 0.0), 30.0)

    # --- cryocooler: integral on the worst ullage (relief vents > 285 kPa) ---
    ull = max(telem.get("lh2_ullage_kpa", 110.0), telem.get("lox_ullage_kpa", 110.0))
    fuel = telem.get("fuel_lh2_t", 0.0) + telem.get("fuel_lox_t", 0.0)
    cryo = mem.get("cryo", 0.0)
    up = ull - mem.get("ullp", ull)
    # power-aware cap: never more than 80 % of last tick's measured supply
    ccap = min(CRYO_HARD, max(1.0, 0.8 * mem.get("s", 5.0)))
    if fuel > 0.001 or ull > 115.0:
        if ull > ULL_SET or (ull > 150.0 and up > 0.0):
            cryo = max(1.4 * cryo, cryo + 0.5 + 0.05 * max(0.0, ull - 150.0) + 0.1 * max(0.0, up))
        elif ull < 140.0 and up <= 0.0:
            cryo = 0.8 * cryo - 0.2
    else:
        cryo = 0.0
    if ull > 260.0:
        cryo = max(cryo, 0.5 * ccap)         # near the 285 kPa relief: act at once
    cryo = min(max(cryo, 0.0), ccap)
    if T > 330.0:
        cryo = min(cryo, 2.0)                # 1.15 x cryo heat lands on our bus (physics s5)
    mem["cryo"] = cryo
    mem["ullp"] = ull

    # --- energy governor (v4) for the sensor duty ---
    sol = telem.get("solar_gen_kw", None)
    s = mem.get("s", None)
    prev = mem.get("kwh", None)
    if s == None or prev == None:
        s = 0.5 * full
        if sol != None:
            s = sol
    else:
        meas = mem.get("load", 0.0) + (kwh - prev) / TICK_H
        if kwh >= 0.995 * cap:
            s = max(s, meas) + 0.15 * full
        elif kwh <= 0.01 * cap:
            s = min(s, meas) - 0.05 * full
        else:
            s = 0.4 * s + 0.6 * meas
        if sol != None and mem.get("sol", None) != None:
            s += sol - mem.get("sol", 0.0)
    s = min(max(s, 0.0), 4.0 * full)
    mem["s"] = s
    if sol != None:
        mem["sol"] = sol
    mem["kwh"] = kwh
    if kwh < 0.25 * cap and cryo > 1.0:
        cryo = 1.0                           # empty bank: keep the bus alive first
    duty = (s - heater - cryo + 0.5 * (kwh - BATT_TARGET * cap) / TICK_H) / full
    tcap = mem.get("tcap", 1.0)
    if T > T_TRIM_K:
        tcap = tcap - 0.04 * (T - T_TRIM_K)
    elif T < T_TRIM_K - 4.0:
        tcap = tcap + 0.1
    tcap = min(max(tcap, 0.05), 1.0)
    mem["tcap"] = tcap
    duty = min(max(duty, 0.0), tcap)
    if not surface:
        duty = max(duty, DUTY_MIN_ORBIT)
    if dark:
        duty = 0.0
    mem["load"] = duty * full + heater + cryo

    out = {"enabled": True, "priority": 3, "duty_cycle": duty, "heater_kw": heater,
           "cryocooler_kw": cryo}
    a = telem.get("loop_a_kpa", 240.0)
    b = telem.get("loop_b_kpa", 240.0)
    loop = 3
    if a < LOOP_OK_KPA or b < LOOP_OK_KPA:
        loop = 2
        if a > b:
            loop = 1
    if dark and T < 290.0:
        loop = 0
    out["coolant_loop"] = loop
    if (not surface) or telem.get("in_conjunction", False) or telem.get("collision_risk_pct", 0.0) > 0.0:
        out["evade_conjunction"] = True      # survival.md: 10/10 dodged when sent every tick
    if telem.get("sel_latched", False):
        out["avionics_power_cycle"] = True
        out["edac_scrub"] = True
    elif telem.get("edac_seu_count", 0) > 0 or telem.get("flare_active", False):
        out["edac_scrub"] = True

    mem["mx_ull"] = max(mem.get("mx_ull", 0.0), ull)
    mem["mx_cryo"] = max(mem.get("mx_cryo", 0.0), cryo)
    mem["mn_T"] = min(mem.get("mn_T", 999.0), T)
    mem["mx_T"] = max(mem.get("mx_T", 0.0), T)
    mem["lh2"] = telem.get("fuel_lh2_t", -1.0)
    mem["lox"] = telem.get("fuel_lox_t", -1.0)
    mem["cap"] = cap
    mem["full"] = full
    return out
