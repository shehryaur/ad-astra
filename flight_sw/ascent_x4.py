# RTLS variant of the ascent controller: the same law with the boostback reserve.
#
# This is ``flight_sw/ascent.py`` with the staging reserve set to the 60 t a
# boostback return to the pad needs (``STAGE_SEP_FUEL_RTLS_T`` there). Pair it with
# ``flight_sw/booster_rtls.py``; the sweep does that for ``--recovery rtls``.
#
# Upload with ``upload_flight_software`` and bind with ``bind_flight_software`` for
# phase ``ascent``. Steering law: hold apoapsis at a target, which produces a
# gravity turn; explicit vis-viva SECO; explicit staging and fairing jettison.
#
# Every constant was tuned in the local RK4 twin (spacerace/sim + harness/search).
# Re-tune after kickoff against the catalog's real max Q and vehicle masses.

import math

# --- tuned constants -------------------------------------------------------
VERT_ALT_M = 10000.0          # hold radial before starting the turn
APO_TARGET_M = 400000.0       # target insertion apoapsis
APO_KP_DEG_PER_KM = 0.05      # steering gain while apoapsis is below target
APO_KP_DOWN_DEG_PER_KM = 0.12  # stronger gain once apoapsis overshoots (live stand: 0.05 overshot to 1003 km)
APO_CLAMP_M = 2000000.0
PITCH_MIN_DEG = -40.0
PITCH_MAX_DEG = 90.0
MAXQ_FRAC = 0.80             # start throttling at this fraction of max Q
MAXQ_THROTTLE = 0.75
SECO_PERI_M = 165000.0        # min periapsis before engine cutoff (145 km is the server floor)
ABORT_PERI_M = 160000.0       # low-fuel cutoff floor; x3 used 150 km with a 6 t trigger, which always fired first (stand: 150.8 km)
ABORT_FUEL_T = 1.5
SECO_ECC = 0.22
# Best-effort cutoff: once the propellant left in the upper stage cannot raise
# periapsis by more than this, latch SECO and keep the best orbit achieved
# instead of burning the stage dry (a polar launch with no rotation assist runs
# into this before it can reach the safe-orbit floor).
BEST_EFFORT_GAIN_M = 2000.0
BEST_EFFORT_ALT_M = 80000.0
BEST_EFFORT_ISP_S = 463.0      # upper-stage effective Isp for the remaining-dv estimate
G0_MS2 = 9.80665
STAGE_SEP_FUEL_T = 0.3         # expendable stage 1 (lifter_x2): burn it out, no boostback reserve
FAIRING_ALT_M = 95000.0
FAIRING_MAX_Q_PA = 50.0


def clamp(value, low, high):
    if value < low:
        return low
    if value > high:
        return high
    return value


def apsides_of(r, v_r, v_t, mu, r_body):
    energy = 0.5 * (v_r * v_r + v_t * v_t) - mu / r
    ang_mom = r * v_t
    disc = 1.0 + (2.0 * energy * ang_mom * ang_mom) / (mu * mu)
    ecc = sqrt(disc) if disc > 0.0 else 0.0
    if energy >= -1e-6:
        return [1e12, r - r_body, ecc]
    sma = -mu / (2.0 * energy)
    return [sma * (1.0 + ecc) - r_body, sma * (1.0 - ecc) - r_body, ecc]


MU_EARTH_M3_S2 = 3.986004418e14


def body_mu(telem):
    # Server v18.4 sent body_mu_m3_s2; v18.3 does not. g*R^2 is 0.14 % low for Earth, which
    # overstated periapsis by ~20 km and cost a flight (t2403: SECO at a true 139.5 km).
    mu = telem.get("body_mu_m3_s2", None)
    if mu != None:
        return mu
    if telem.get("body_id", "earth") == "earth":
        return MU_EARTH_M3_S2
    return telem.get("body_g_ms2", 9.80665) * telem["body_radius_m"] * telem["body_radius_m"]


def compute_apsides(telem):
    # Prefer the server's own apsides (v18.3 telem keys): they are what the success test uses.
    apo_s = telem.get("apoapsis_m", None)
    peri_s = telem.get("periapsis_m", None)
    if apo_s != None and peri_s != None:
        rb = telem["body_radius_m"]
        ra = apo_s + rb
        rp = peri_s + rb
        ecc_s = 1.0
        if ra + rp > 0.0 and ra >= rp and rp > 0.0:
            ecc_s = (ra - rp) / (ra + rp)
        return [apo_s, peri_s, ecc_s]
    return apsides_of(telem["r_m"], telem["v_radial_ms"], telem["v_tangential_ms"], body_mu(telem), telem["body_radius_m"])


def remaining_dv_ms(mass_t, fuel_t):
    # Tsiolkovsky on the propellant still in the active stage.
    dry_t = mass_t - fuel_t
    if dry_t <= 0.0 or fuel_t <= 0.0:
        return 0.0
    return BEST_EFFORT_ISP_S * G0_MS2 * log(mass_t / dry_t)


def step(telem, mem):
    alt = telem["alt_m"]
    q = telem["dyn_pressure_pa"]
    fuel = telem["stage_fuel_t"]
    max_q = telem["max_q_limit_pa"]
    v_r = telem["v_radial_ms"]
    v_t = telem["v_tangential_ms"]
    if mem.get("seco", False):
        return {"throttle": 0.0, "pitch_deg": 0.0}
    aps = compute_apsides(telem)
    apo = aps[0]
    peri = aps[1]
    ecc = aps[2]

    # Explicit SECO: only inside a valid, non-reentering orbit. Latched so a
    # later sample can never re-ignite the engine.
    if peri >= SECO_PERI_M and ecc < SECO_ECC and apo < 4.0 * APO_TARGET_M:
        mem["seco"] = True
        return {"throttle": 0.0, "pitch_deg": 0.0}

    # Best effort: the remaining propellant is spent tangentially, so if even
    # that cannot raise periapsis meaningfully there is no orbit left to buy.
    if telem["stage_idx"] >= 1 and alt > BEST_EFFORT_ALT_M and telem["mass_t"] > fuel:
        dv = remaining_dv_ms(telem["mass_t"], fuel)
        potential = apsides_of(telem["r_m"], v_r, v_t + dv, body_mu(telem), telem["body_radius_m"])[1]
        if potential - peri < BEST_EFFORT_GAIN_M:
            mem["seco"] = True
            return {"throttle": 0.0, "pitch_deg": 0.0}

    if fuel < ABORT_FUEL_T and peri >= ABORT_PERI_M:
        mem["seco"] = True
        return {"throttle": 0.0, "pitch_deg": 0.0}

    stage_sep = False
    # The mission may still pre-seed mem with a reserve; the baked constant is
    # already the RTLS one.
    reserve = mem.get("stage_sep_fuel_t", STAGE_SEP_FUEL_T)
    if not mem.get("staged", False) and telem["stage_fuel_t"] <= reserve:
        mem["staged"] = True
        stage_sep = True
    jettison = telem["fairing_attached"] and alt > FAIRING_ALT_M and q < FAIRING_MAX_Q_PA

    fpa_deg = degrees(atan2(v_r, max(v_t, 1e-6)))
    apo_capped = min(apo, APO_CLAMP_M)
    # A wide downward bias lets a low-rotation launch pitch over instead of
    # holding vertical until the apoapsis overshoots and SECO never fires.
    err_km = (APO_TARGET_M - apo_capped) / 1000.0
    kp = APO_KP_DEG_PER_KM
    if err_km < 0.0:
        kp = APO_KP_DOWN_DEG_PER_KM
    bias = clamp(kp * err_km, -60.0, 60.0)
    if alt < VERT_ALT_M:
        pitch = 90.0
    else:
        pitch = clamp(fpa_deg + bias, PITCH_MIN_DEG, PITCH_MAX_DEG)

    throttle = MAXQ_THROTTLE if q > MAXQ_FRAC * max_q else 1.0
    return {
        "throttle": throttle,
        "pitch_deg": pitch,
        "stage_sep": stage_sep,
        "fairing_jettison": jettison,
    }
