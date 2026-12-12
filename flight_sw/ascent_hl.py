# ascent_hl: closed-loop ascent for lifter_hl (any stage count), server v18.4.
#
# Law: hold a commanded radial velocity profile v_r_cmd(alt) that climbs to
# H_TARGET_M and flattens, solving for the pitch whose radial thrust component
# delivers the needed radial acceleration (gravity minus centrifugal plus a
# P-term on the v_r error). Uses telem max_thrust_kn / mass_t (thrust-to-mass),
# so it adapts to any TWR and never lofts the way ascent_x4's apoapsis bias did
# at az 42.669. AoA is clamped around the air-relative flight path while dynamic
# pressure is high. SECO is explicit (throttle 0) once periapsis >= SECO_PERI_M.
# Apsides from onboard vis-viva with body_mu_m3_s2 (18.4 removed apoapsis_m).

NUM_STAGES = 2
VERT_ALT_M = 1500.0           # straight up to clear the pad
H_TARGET_M = 180000.0         # altitude at which v_r_cmd reaches zero
VR_MAX_MS = 1400.0            # cap on commanded climb rate
VR_GAIN = 0.008               # v_r_cmd = VR_GAIN * (H_TARGET_M - alt)  [1/s]
VR_KP = 0.08                  # radial accel per m/s of v_r error [1/s]
VR_MIN_MS = -150.0
KICK_SPEED_MS = 60.0          # below this airspeed: vertical
KICK_DEG = 10.0                # initial pitch-over from vertical, then hold prograde
GT_END_ALT_M = 60000.0        # gravity turn (zero AoA) below this; v_r law above
AOA_MAX_DEG = 6.0             # max |pitch - fpa_air| while q > AOA_Q_PA
AOA_Q_PA = 1500.0
GT_AOA_MAX_DEG = 12.0        # q*sin(12 deg) stays < 0.3*max_q up to q ~ 75 kPa
PITCH_MIN_DEG = -45.0
MAXQ_FRAC = 0.80
MAXQ_THROTTLE = 0.75
SECO_PERI_M = 165000.0  # stands: server reports ~161-162 km at SECO (pass >= 160)
SECO_ECC = 0.22
ABORT_PERI_M = 160000.0
ABORT_FUEL_T = 1.0
STAGE_SEP_FUEL_T = 0.3
FAIRING_ALT_M = 95000.0
FAIRING_MAX_Q_PA = 50.0
MU_EARTH_M3_S2 = 3.986004418e14


def clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


def body_mu(telem):
    mu = telem.get("body_mu_m3_s2", None)
    if mu != None:
        return mu
    return MU_EARTH_M3_S2


def apsides(telem):
    r = telem["r_m"]
    v_r = telem["v_radial_ms"]
    v_t = telem["v_tangential_ms"]
    mu = body_mu(telem)
    rb = telem["body_radius_m"]
    energy = 0.5 * (v_r * v_r + v_t * v_t) - mu / r
    h = r * v_t
    disc = 1.0 + (2.0 * energy * h * h) / (mu * mu)
    ecc = sqrt(disc) if disc > 0.0 else 0.0
    if energy >= -1e-6:
        return [1e12, r - rb, ecc]
    sma = -mu / (2.0 * energy)
    return [sma * (1.0 + ecc) - rb, sma * (1.0 - ecc) - rb, ecc]


def step(telem, mem):
    if mem.get("seco", False):
        return {"throttle": 0.0, "pitch_deg": 0.0}
    alt = telem["alt_m"]
    q = telem["dyn_pressure_pa"]
    fuel = telem["stage_fuel_t"]
    v_r = telem["v_radial_ms"]
    v_t = telem["v_tangential_ms"]
    r = telem["r_m"]
    idx = telem["stage_idx"]
    last = idx >= NUM_STAGES - 1
    aps = apsides(telem)
    apo = aps[0]
    peri = aps[1]
    ecc = aps[2]

    if peri >= SECO_PERI_M and ecc < SECO_ECC:
        mem["seco"] = True
        return {"throttle": 0.0, "pitch_deg": 0.0}
    if last and fuel < ABORT_FUEL_T and peri >= ABORT_PERI_M and ecc < SECO_ECC:
        mem["seco"] = True
        return {"throttle": 0.0, "pitch_deg": 0.0}

    stage_sep = False
    n_sep = mem.get("n_sep", 0)
    if (not last) and idx == n_sep and fuel <= STAGE_SEP_FUEL_T:
        mem["n_sep"] = n_sep + 1
        stage_sep = True
    jettison = telem["fairing_attached"] and alt > FAIRING_ALT_M and q < FAIRING_MAX_Q_PA

    throttle = MAXQ_THROTTLE if q > MAXQ_FRAC * telem["max_q_limit_pa"] else 1.0

    v_air_t = telem.get("v_rel_tangential_ms", v_t)
    v_air = sqrt(v_r * v_r + v_air_t * v_air_t)
    fpa_air = degrees(atan2(v_r, max(v_air_t, 1e-6)))
    if alt < VERT_ALT_M or v_air < KICK_SPEED_MS:
        pitch = 90.0
    elif alt < GT_END_ALT_M and not mem.get("gt_done", False):
        # Gravity turn on the surface-relative flight path (wind-independent),
        # AoA against the air-relative path kept small while q is high.
        v_s_t = v_t - telem.get("rot_vel_ms", 0.0) * r / telem["body_radius_m"]
        fpa_s = degrees(atan2(v_r, max(v_s_t, 1e-6)))
        pitch = min(fpa_s, 90.0 - KICK_DEG)
        if q > AOA_Q_PA:
            pitch = clamp(pitch, fpa_air - GT_AOA_MAX_DEG, fpa_air + GT_AOA_MAX_DEG)
    else:
        mem["gt_done"] = True
        mass = telem["mass_t"]
        a_thr = telem.get("max_thrust_kn", 0.0) * throttle / max(mass, 1e-3)  # kN/t = m/s^2
        vr_cmd = clamp(VR_GAIN * (H_TARGET_M - alt), VR_MIN_MS, VR_MAX_MS)
        mu = body_mu(telem)
        a_r_need = mu / (r * r) - v_t * v_t / r + VR_KP * (vr_cmd - v_r)
        if a_thr <= 0.1:
            pitch = fpa_air
        else:
            s = clamp(a_r_need / a_thr, -1.0, 1.0)
            pitch = degrees(asin(s))
        if q > AOA_Q_PA:
            pitch = clamp(pitch, fpa_air - AOA_MAX_DEG, fpa_air + AOA_MAX_DEG)
        pitch = clamp(pitch, PITCH_MIN_DEG, 90.0)
    return {
        "throttle": throttle,
        "pitch_deg": pitch,
        "stage_sep": stage_sep,
        "fairing_jettison": jettison,
    }
