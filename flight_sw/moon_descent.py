def step(telem, mem):
    P_DEORB = -150000.0
    H_GATE = 200.0
    VR_GATE = -12.0
    FRAC = 0.97
    T_RESERVE = 150.0
    H_IGN = 2500.0
    S_IGN = 0.45
    A_TERM = 0.9
    V_TD = 1.3
    alt = telem.get("alt_m", 0.0)
    vr = telem.get("v_radial_ms", 0.0)
    vt = telem.get("v_tangential_ms", 0.0)
    rot = telem.get("rot_vel_ms", 4.62)
    vh = vt - rot
    mu = telem.get("body_mu_m3_s2", 4.9048695e12)
    rb = telem.get("body_radius_m", 1737400.0)
    r = telem.get("r_m", rb + alt)
    t = telem.get("t", 0.0)
    m = max(0.1, telem.get("mass_t", 10.0))
    n = int(telem.get("engine_count", 1))
    if n < 1:
        n = 1
    f1 = telem.get("single_engine_thrust_kn", 0.0)
    if f1 <= 0.0:
        f1 = telem.get("max_thrust_kn", 10.0) / n
    fuel = telem.get("stage_fuel_t", 1.0)
    a_one = f1 / m
    a_max = a_one * n
    g = mu / (r * r)
    out = {"throttle": 0.0, "pitch_deg": 180.0, "active_engines": n, "divert_cmd_ms": 0.0, "anchor_grapple": False}
    if fuel <= 0.0005:
        return out
    mode = mem.get("mode", 0)
    if mode == 0:
        en = 0.5 * (vr * vr + vt * vt) - mu / r
        hh = r * vt
        peri = -1.0e9
        if en < 0.0:
            sma = -mu / (2.0 * en)
            ecc = sqrt(max(0.0, 1.0 + 2.0 * en * hh * hh / (mu * mu)))
            peri = sma * (1.0 - ecc) - rb
        if peri > P_DEORB:
            out["throttle"] = 1.0
            mem["mode"] = 0
            return out
        mode = 1
    if mode <= 2:
        # E-guidance to the gate (H_GATE, VR_GATE, vh = 0) with a linear-acceleration profile over time-to-go T:
        # radial a0 = 6(hG - h)/T^2 - 2(2 vr + vrG)/T + g_eff (averaged over the burn), horizontal -vh/T; T so that |a| = FRAC*a_max
        aa = FRAC * a_max
        gef = g - (vt * vt + vt * rot + rot * rot) / (3.0 * r)
        c1 = 6.0 * (H_GATE - alt)
        c2 = -2.0 * (2.0 * vr + VR_GATE)
        if mode == 1:
            th = abs(vh) / aa
            ar = c1 / (th * th) + c2 / th + gef
            if ar < S_IGN * aa and alt > H_IGN and t + th < 2400.0 - T_RESERVE:
                mem["mode"] = 1
                return out
            mode = 2
        aa2 = aa * aa
        vh2 = vh * vh
        lo = 2.0
        hi = 1.5 * abs(vh) / aa + 120.0
        it = 0
        while it < 20:
            T = 0.5 * (lo + hi)
            ar = c1 / (T * T) + c2 / T + gef
            if ar * ar + vh2 / (T * T) > aa2:
                lo = T
            else:
                hi = T
            it = it + 1
        T = hi
        if T > 3.0 and alt > H_GATE:
            mem["mode"] = 2
            ar = c1 / (T * T) + c2 / T + gef
            ah = -vh / T
            ac = hypot(ar, ah)
            if ac > a_max:
                ar = min(ar, 0.98 * a_max)
                ah = sqrt(max(0.0, a_max * a_max - ar * ar))
                if vh > 0.0:
                    ah = -ah
                ac = a_max
            out["throttle"] = clamp(ac / a_max, 0.32, 1.0)
            out["pitch_deg"] = degrees(atan2(ar, ah))
            return out
        mode = 3
    mem["mode"] = 3
    g_eff = g - vt * vt / r
    v_ref = -(V_TD + min(sqrt(2.0 * A_TERM * max(0.0, alt)), 0.2 * max(0.0, alt)))
    a_r = g_eff + A_TERM * (1.0 if alt > 1.0 else 0.0) + 0.9 * (v_ref - vr)
    a_t = -vh / 2.5
    lim = 0.5 * max(a_r, 0.5)
    a_t = max(-lim, min(lim, a_t))
    a_r = max(0.0, a_r)
    a_cmd = hypot(a_r, a_t)
    k = 1
    while k < n and k * a_one < max(1.25 * g, 1.05 * a_cmd):
        k = k + 1
    thr = a_cmd / (k * a_one)
    if thr < 0.2:
        thr = 0.0
    elif thr < 0.32:
        thr = 0.32
    elif thr > 1.0:
        thr = 1.0
    out["throttle"] = thr
    out["active_engines"] = k
    out["pitch_deg"] = degrees(atan2(a_r, a_t))
    return out
