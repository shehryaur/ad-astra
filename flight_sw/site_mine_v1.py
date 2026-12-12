# Site autonomy for the lunar mine rig mine_rig_m (bp-39791), work package C.
# frame_mobile + extractor + processor + 2 solar_array + radiator + mass_driver.
# Style and safety baseline: flight_sw/site_compute_v4.py (energy governor,
# always enabled). Sources: docs_snapshot/flight-vm.txt s3 (keys), physics.txt
# s5 (thermal), stand traces runs/hitl_1797102549.json (lunar_night, old program
# froze to death), runs/swarm/cache/stand3_high_heat_v4.json, runs/swarm/survival.md.
# NOTE: no doc we hold states drill/auger/glaze anomaly rules (only the key
# names); those thresholds are ASSUMED and the loop below is adaptive: it
# escalates the remedy while auger_glaze_mm grows and logs what worked in mem.
# Only scalars are written to mem, and only inside step_site (survival.md: list
# values / helper writes do not persist). Python subset only.

TICK_H = 8.64             # physics.txt s1: 8.64 h per tick
EXTRACT = "rare_earths"
RECIPE = "refine_rare_earths"
FALLBACK_REGOLITH = True  # stand/empty site: mine regolith if dep_rare_earths reads exactly 0
FULL_KW = 137.0           # catalog: 6+28+64*1.3+1.5+18 kW at duty 1 (fallback only)
DUTY_MAX = 1.0            # >1 overdrive costs wear^2.6 (catalog overdrive_wear_exponent)
BATT_DAY = 0.85           # bank target in daylight
BATT_DUSK = 1.0           # fill the bank before sunset
DUSK_TICKS = 6            # start filling this many ticks before dark
BATT_GAIN = 0.5           # fraction of bank error recovered per tick (v4)
T_SET_DAY = 250.0         # heater floor in daylight
T_SET_DARK = 252.0        # night hold: 14 K over the 238 K battery derate (physics s5)
T_SET_DUSK = 275.0        # pre-warm while the sun still pays for it
T_SET_DEEP = 226.0        # emergency floor when the bank cannot hold 252 K to sunrise
K_STOW = 0.0145           # stand_C_2: 2.21 kW holds 247.3 K at env 95 K, loop stowed
BASE_KW = 0.4             # stand_C_2: bank fell 22.6 kWh/tick with a 2.21 kW heater
K_LOSS = 0.023            # stand loss kW/K at env 95 K (-14 K/tick @237 K), = MLI 0.011+0.00075*16
HEAT_MAX = 60.0           # never ask more heat than the bank can deliver without brownout
T_TRIM_K = 326.0          # v4: trim duty from 326 K (derate/throttle starts 335/345 K)
T_HOT_K = 345.0           # physics s5: thermal throttle 345..410 K
T_CUT_K = 365.0
KP = 0.10               # heater kW per K of error (stable for C 0.7..8 kWh/K in site_sim_C)
KI = 0.03               # heater integral kW per K per tick
LOOP_OK_KPA = 225.0       # v4 / survival.md: loop A leak, isolate below 225 kPa
RPM_NOM = 60.0            # stand default: drill_rpm = 60 x duty (stand2, stand3 traces)
BIT_WARN_K = 480.0        # stand_C_1 saw 463 K with no anomaly; derate above 480 (ASSUMED limit)
BIT_MAX_K = 580.0         # ASSUMED: stop forward drilling here
GLAZE_CLEAR = 0.6         # mm: reverse-clear; stand_C_1 anomaly only at >= 1.39 mm
AMP_JAM = 1.8             # amps / (clean amps per rpm x rpm) that forces a clear
DUST_ON = 0.02            # sweep the arrays above 2 % dust coat
DARK_FLUX = 0.03


def step_site(telem, mem):
    n = mem.get("n", 0)
    mem["n"] = n + 1
    T = telem.get("bus_temp_k", 280.0)
    env = telem.get("env_temp_k", None)
    if env == None:
        env = telem.get("ambient_temp_k", 220.0)
    flux = telem.get("solar_flux", 1.0)
    if flux == None:
        flux = 1.0
    ttl = telem.get("ticks_to_lighting_change", None)
    if ttl == None:
        ttl = 99
    sol = telem.get("solar_gen_kw", None)
    full = telem.get("full_duty_draw_kw", FULL_KW)
    if full == None or full < 1.0:
        full = FULL_KW
    dark = flux < DARK_FLUX
    dusk = (not dark) and ttl <= DUSK_TICKS

    # --- battery (battery_pct is 0..1 on the live server: survival.md (a)1) ---
    cap = telem.get("battery_cap_kwh", None)
    kwh = telem.get("battery_kwh", None)
    if cap == None or cap <= 0.0:
        cap = 365.0
    if kwh == None:
        pct = telem.get("battery_pct", 1.0)
        if pct > 1.5:
            pct = pct / 100.0
        kwh = pct * cap

    # --- heater: hold the bus warm (feed-forward + PI, energy-aware night setpoint) ---
    # physics s5: freeze damage < 218 K (stand: -30 %/tick), battery derates < 238 K
    # and then cannot feed the heater (stand t3/t7 power_ratio 0.05-0.09).
    tset = T_SET_DAY
    if dark:
        # hold 252 K if the bank lasts to sunrise at the measured night heater power,
        # else the warmest temperature it can afford (stand_C_2: stowed loss 2.21 kW at
        # 247 K vs 95 K, i.e. K_STOW 0.0145 kW/K, plus ~0.4 kW base draw), floor 226 K
        # (> 218 K freeze; battery derate < 238 K still leaves ~20 kW for a 2 kW heater).
        ks = mem.get("ks", K_STOW)
        tset = env + (0.9 * kwh / (TICK_H * max(ttl, 1)) - BASE_KW) / ks
        tset = min(max(tset, T_SET_DEEP), T_SET_DARK)
    elif dusk and kwh > 0.7 * cap:
        tset = T_SET_DUSK       # store heat while solar still pays for it (C ~2 kWh/K)
    # feed-forward = docs MLI leak at the setpoint (K_LOSS fits the stand), plus PI
    # on the error; the integral absorbs the unknown radiator/louver share.
    err = tset - T
    hi = mem.get("hi", 0.0)
    if T < tset + 20.0:
        hi = hi + KI * err
        if err > 6.0:
            hi = hi + KI * err               # double integral rate when well below the hold
    else:
        hi = 0.8 * hi
    hi = min(max(hi, -10.0), 30.0)
    mem["hi"] = hi
    kff = K_LOSS
    if dark:
        kff = mem.get("ks", K_STOW)          # loop stowed in the dark
    heater = kff * max(0.0, tset - env) + hi + KP * err
    if T < 230.0:
        heater = heater + 3.0  # recover fast toward the derate line
    if T > tset + 20.0:
        heater = 0.0                         # far above the hold: off (soft band avoids limit cycles)
    heater = min(max(heater, 0.0), HEAT_MAX)
    if dark and n > 0 and T > env + 50.0 and abs(T - mem.get("tp", T)) < 1.0:
        # near-steady night tick: learn the real stowed loss coefficient
        mem["ks"] = min(max(0.7 * mem.get("ks", K_STOW) + 0.3 * heater / (T - env), 0.005), 0.05)
    mem["tp"] = T

    # --- drill / auger FDIR (stand_C_1 silica_glaze evidence) ---
    # glaze grows ~0.08 mm/tick at any rpm >= 30; yield = 0.035 t/rpm x (1 - 0.32 glaze);
    # ONE reverse tick (-60 rpm, bakeout 50, purge) took 1.43 -> 0.00 mm and 0.44 -> 0.00 mm.
    # Anomaly "drilling_load" was raised only at >= 1.39 mm. Slowing down never helped.
    glaze = telem.get("auger_glaze_mm", 0.0)
    bit = telem.get("drill_bit_temp_k", 293.0)
    amps = telem.get("auger_motor_amps", 0.0)
    rpm_now = telem.get("drill_rpm", 0.0)
    ab = mem.get("ab", 0.0)                # clean-auger amps per rpm, learned at low glaze
    if glaze < 0.2 and rpm_now > 20.0 and amps > 0.0:
        if ab <= 0.0:
            ab = amps / rpm_now
        else:
            ab = 0.9 * ab + 0.1 * amps / rpm_now
    mem["ab"] = ab
    clear = glaze >= GLAZE_CLEAR
    if ab > 0.0 and rpm_now > 20.0 and amps > AMP_JAM * ab * rpm_now:
        clear = True                         # binding auger: shed it now
        mem["amp_n"] = mem.get("amp_n", 0) + 1
    if mem.get("rev", 0) > 0 and glaze > 0.05:
        clear = True                         # last reverse did not finish: once more
    if dark or kwh < 0.3 * cap:
        clear = False                        # a clear costs ~190 kWh (stand_C_1 t2): only with power
    rpm_f = 1.0
    if bit > BIT_WARN_K:
        rpm_f = max(0.0, 1.0 - (bit - BIT_WARN_K) / (BIT_MAX_K - BIT_WARN_K))
    bake = 0.0
    purge = False
    if clear:
        rpm_f = -1.0                         # reverse the auger one tick to shed glaze
        bake = 50.0
        purge = True
        mem["rev_n"] = mem.get("rev_n", 0) + 1
    mem["rev"] = 1 if clear else 0
    if telem.get("stack_fouling", 0.0) > 0.3:
        purge = True                        # ASSUMED: purge a fouled processor stack

    # --- dust: EDS sweep when lit (solar_dust_coat) ---
    dust = telem.get("solar_dust_coat", 0.0)
    eds = 0.0
    if (not dark) and dust > DUST_ON:
        eds = min(25.0, 5.0 + 100.0 * dust)

    # --- energy governor (v4): supply measured from the battery delta ---
    s = mem.get("s", None)
    prev = mem.get("kwh", None)
    load = mem.get("load", 0.0)
    tel_s = None
    if sol != None:
        tel_s = sol
    if s == None or prev == None:
        s = 0.5 * full
        if tel_s != None:
            s = tel_s
    else:
        meas = load + (kwh - prev) / TICK_H
        if kwh >= 0.995 * cap:
            s = max(s, meas) + 0.15 * full   # bank full: probe upward
        elif kwh <= 0.01 * cap:
            s = min(s, meas) - 0.05 * full   # bank empty: back off
        else:
            s = 0.4 * s + 0.6 * meas
        ptel = mem.get("tel_s", None)
        if tel_s != None and ptel != None:
            s += tel_s - ptel
    if dark:
        s = 0.0
    s = min(max(s, 0.0), 3.0 * full)
    mem["s"] = s
    if tel_s != None:
        mem["tel_s"] = tel_s
    mem["kwh"] = kwh
    target = BATT_DAY
    if dusk:
        target = BATT_DUSK
    bank_kw = BATT_GAIN * (kwh - target * cap) / TICK_H
    if bank_kw > 0.0 and dusk:
        bank_kw = 0.0                        # do not spend the bank before night
    extra = heater + bake + eds
    duty = (s - extra + bank_kw) / full
    if dark:
        duty = 0.0                           # hibernate: keep-alive loads only

    # --- thermal trim (v4 integral cap) ---
    tcap = mem.get("tcap", 1.0)
    if T > T_TRIM_K:
        tcap = tcap - 0.04 * (T - T_TRIM_K)
    elif T < T_TRIM_K - 4.0:
        tcap = tcap + 0.1
    tcap = min(max(tcap, 0.0), DUTY_MAX)
    mem["tcap"] = tcap
    duty = min(duty, tcap)
    if T > T_HOT_K:
        duty = min(duty, 0.2)
    if T < 238.0:
        duty = min(duty, 0.2)                # cold bank: keep loads small (physics s5 derate)
    duty = min(max(duty, 0.0), DUTY_MAX)
    if T > T_CUT_K or telem.get("in_transit", False):
        duty = 0.0
    if duty < 0.05:
        duty = 0.0
    rpm = RPM_NOM * min(duty, 1.0) * rpm_f
    if rpm_f < 0.0:
        rpm = -RPM_NOM                       # reverse runs even at low duty
    if duty <= 0.0 and rpm > 0.0:
        rpm = 0.0
    mem["load"] = duty * full + heater + bake + eds

    # --- extraction target (fallback when the site has no rare earths) ---
    target_c = EXTRACT
    recipe = RECIPE
    dep = telem.get("dep_rare_earths", None)
    zd = mem.get("zd", 0)
    if dep != None and dep <= 0.0 and telem.get("inv_rare_earths", 0.0) < 0.01:
        zd = zd + 1
    else:
        zd = 0
    mem["zd"] = zd
    # 6 ticks = one survey level (catalog prospect_ticks_per_level); stand_C_1 read dep 0
    if FALLBACK_REGOLITH and zd > 6 and telem.get("dep_regolith", 0.0) > 0.0:
        target_c = "regolith"
        recipe = "smelt_regolith"

    out = {"enabled": True, "priority": 3, "duty_cycle": duty, "extract_target": target_c,
           "recipe": recipe, "heater_kw": heater, "drill_rpm": rpm, "bakeout_kw": bake,
           "purge_valve_open": purge, "eds_dust_sweep_kw": eds}

    # --- coolant: dual when healthy, isolate a leaking loop; stow in the dark ---
    a = telem.get("loop_a_kpa", 240.0)
    b = telem.get("loop_b_kpa", 240.0)
    loop = 3
    if a < LOOP_OK_KPA or b < LOOP_OK_KPA:
        loop = 2
        if a > b:
            loop = 1
    if dark and T < 290.0 and duty <= 0.0:
        loop = 0                             # stowed: louvers shut, keep the heat in
    out["coolant_loop"] = loop

    # --- radiation / avionics ---
    if telem.get("sel_latched", False):
        out["avionics_power_cycle"] = True   # flight-vm s1: SEL latches loads at full draw
        out["edac_scrub"] = True
    elif telem.get("edac_seu_count", 0) > 0 or telem.get("flare_active", False):
        out["edac_scrub"] = True
    if telem.get("in_conjunction", False) or telem.get("collision_risk_pct", 0.0) > 0.0:
        out["evade_conjunction"] = True      # survival.md: unevading = -14 %/strike; 0 on the surface

    # --- stand diagnostics (scalars only) ---
    mem["mx_glz"] = max(mem.get("mx_glz", 0.0), glaze)
    mem["mx_bit"] = max(mem.get("mx_bit", 0.0), bit)
    mem["mx_amp"] = max(mem.get("mx_amp", 0.0), amps)
    mem["mx_dust"] = max(mem.get("mx_dust", 0.0), dust)
    mem["mn_T"] = min(mem.get("mn_T", 999.0), T)
    mem["mx_T"] = max(mem.get("mx_T", 0.0), T)
    mem["mx_heat"] = max(mem.get("mx_heat", 0.0), heater)
    if dark:
        mem["dk_n"] = mem.get("dk_n", 0) + 1
        mem["dk_kwh"] = mem.get("dk_kwh", 0.0) + heater * TICK_H
    mem["dep_re"] = -1.0 if dep == None else dep
    mem["sol"] = -1.0 if sol == None else sol
    mem["full"] = full
    mem["cap"] = cap
    mem["ttl"] = ttl
    mem["anom"] = 1 if telem.get("has_active_fault", False) else 0
    return out
