# Site autonomy v4 for orbital compute stations (survival analyst, swarm run).
#
# What v1..v3 got wrong on the live server (evidence: runs/swarm/survival.md):
#   * `enabled: False` (v2's low-battery branch, hit forever because battery_pct
#     is a 0..1 fraction) makes the station "unautonomous/unpowered": it cannot
#     dodge debris and takes -14 % health per strike. v4 NEVER disables.
#   * v3 bang-bangs duty on battery state: full tick -> empty battery -> brownout.
#     v4 runs an energy-balance governor: it measures the real power surplus
#     from the battery delta each tick and commands the duty the array can
#     actually sustain, holding the bank near BATT_TARGET.
#   * Thermal: compute output is 1.0 only below 335 K; v4 trims duty from 326 K.
#
# Only documented actuator keys are returned. Python subset only.

TICK_H = 8.64
DUTY_MIN = 0.05          # never 0: stay "powered/autonomous" so evasion works
DUTY_MAX = 1.0
BATT_TARGET = 0.60       # hold the bank here (fraction of capacity)
BATT_GAIN = 0.5          # fraction of the bank error spent/recovered per tick
T_TRIM_K = 326.0         # start trimming duty (junction derate begins 335 K)
T_HOT_K = 345.0
T_CUTOFF_K = 365.0
T_COLD_K = 240.0
T_FREEZE_K = 225.0
LOOP_OK_KPA = 225.0
REPAIR_KW = 20.0
USE_REPAIR = False  # live t1338+: health decay went 0.04 -> 0.27 %/tick the moment auto_repair switched on
EVADE_RISK_PCT = 5.0     # pre-emptive dodge above this node collision risk
LOG = False              # True only on the HITL stand (logs telem into mem)


def step_site(telem, mem):
    n = mem.get("n", 0)
    mem["n"] = n + 1
    temp = telem.get("bus_temp_k", 290.0)
    health = telem.get("health", 1.0)
    full = telem.get("full_duty_draw_kw", 180.0)
    if full == None or full < 1.0:
        full = 180.0

    # --- battery state (battery_pct is a 0..1 fraction on the live server) ---
    cap = telem.get("battery_cap_kwh", None)
    kwh = telem.get("battery_kwh", None)
    if cap == None or cap <= 0.0:
        cap = 850.0
    if kwh == None:
        pct = telem.get("battery_pct", 1.0)
        if pct > 1.5:
            pct = pct / 100.0
        kwh = pct * cap

    # --- heater (freeze damage < 218 K) ---
    heater = 0.0
    if temp < T_FREEZE_K:
        heater = 150.0
    elif temp < T_COLD_K:
        heater = min(120.0, max(10.0, (T_COLD_K - temp) * 6.0))

    # --- repair policy ---
    repair = 0.0
    do_repair = False
    parts = telem.get("inv_structural_parts", 0.0)
    # auto_repair consumes co-located structural_parts (stand: 0.34 t per 14 %);
    # without parts it does nothing, so do not spend repair_kw on it.
    if USE_REPAIR and parts > 0.01 and (health < 0.97 or telem.get("has_active_fault", False)):
        do_repair = True
        repair = REPAIR_KW

    # --- supply estimator: kW the array really leaves for controllable loads ---
    s = mem.get("s", None)
    prev = mem.get("kwh", None)
    load = mem.get("load", 0.0)
    tel_s = None
    sol = telem.get("solar_gen_kw", None)
    if sol != None:
        tel_s = sol - telem.get("base_draw_kw", 8.5)
    if s == None or prev == None:
        s = 0.5 * full
        if tel_s != None:
            s = tel_s
    else:
        d_kw = (kwh - prev) / TICK_H
        meas = load + d_kw
        if kwh >= 0.995 * cap:
            # bank full: true surplus is at least `meas`; probe upward
            s = max(s, meas) + 0.15 * full
        elif kwh <= 0.01 * cap:
            # bank empty: `meas` over-states the supply; back off
            s = min(s, meas) - 0.05 * full
        else:
            s = 0.4 * s + 0.6 * meas
        ptel = mem.get("tel_s", None)
        if tel_s != None and ptel != None:
            s += tel_s - ptel
    s = min(max(s, 0.0), 2.0 * full)
    mem["s"] = s
    if tel_s != None:
        mem["tel_s"] = tel_s
    mem["kwh"] = kwh

    bank_kw = BATT_GAIN * (kwh - BATT_TARGET * cap) / TICK_H
    duty = (s - heater - repair + bank_kw) / full

    # --- thermal trim (integral cap, relaxes when cool) ---
    tcap = mem.get("tcap", 1.0)
    if temp > T_TRIM_K:
        tcap = tcap - 0.04 * (temp - T_TRIM_K)
    elif temp < T_TRIM_K - 4.0:
        tcap = tcap + 0.1
    tcap = min(max(tcap, DUTY_MIN), DUTY_MAX)
    mem["tcap"] = tcap
    duty = min(duty, tcap)
    if temp > T_HOT_K:
        duty = min(duty, 0.2)
    duty = min(max(duty, DUTY_MIN), DUTY_MAX)
    if temp > T_CUTOFF_K:
        duty = 0.0
    if telem.get("in_transit", False):
        duty = 0.0
    mem["load"] = duty * full + heater + repair

    # cryocooler_kw is commanded every tick: actuators latch, and a 120 kW cooler command left by a
    # one-off load test (t2591) stayed on under v4b and pinned asm-38504 at 326 K.
    out = {"duty_cycle": duty, "enabled": True, "heater_kw": heater, "priority": 3, "cryocooler_kw": 0.0}

    # --- coolant: dual when both headers are healthy, isolate a leaking loop ---
    a = telem.get("loop_a_kpa", 240.0)
    b = telem.get("loop_b_kpa", 240.0)
    if a >= LOOP_OK_KPA and b >= LOOP_OK_KPA:
        out["coolant_loop"] = 3
    elif b >= a:
        out["coolant_loop"] = 2
    else:
        out["coolant_loop"] = 1

    # --- hazards ---
    conj = telem.get("in_conjunction", False)
    if conj or telem.get("collision_risk_pct", 0.0) >= EVADE_RISK_PCT:
        out["evade_conjunction"] = True
    if telem.get("sel_latched", False):
        out["avionics_power_cycle"] = True
        out["edac_scrub"] = True
    elif telem.get("edac_seu_count", 0) > 0:
        out["edac_scrub"] = True
    if do_repair:
        out["auto_repair"] = True
        out["repair_kw"] = repair

    if LOG:
        # stand-only: scalar probes (lists / helper writes do not persist in mem)
        if conj:
            mem["conj_n"] = mem.get("conj_n", 0) + 1
            if mem.get("conj_first", -1) < 0:
                mem["conj_first"] = n
        mem["p_solar"] = telem.get("solar_gen_kw", -1.0)
        mem["p_full"] = telem.get("full_duty_draw_kw", -1.0)
        mem["p_base"] = telem.get("base_draw_kw", -1.0)
        mem["p_hgen"] = telem.get("heat_gen_kw", -1.0)
        mem["p_hrej"] = telem.get("heat_reject_kw", -1.0)
        mem["p_bpct"] = telem.get("battery_pct", -1.0)
        mem["p_cap"] = telem.get("battery_cap_kwh", -1.0)
        mem["p_parts_inv"] = parts
        mem["p_parts_max"] = max(mem.get("p_parts_max", -1.0), telem.get("repair_parts_needed_t", -1.0))
        mem["p_fs_max"] = max(mem.get("p_fs_max", -1.0), telem.get("fault_stress", -1.0))
        mem["p_health"] = health
        mem["p_lpr_min"] = min(mem.get("p_lpr_min", 9.0), telem.get("last_power_ratio", 9.0))
    return out
