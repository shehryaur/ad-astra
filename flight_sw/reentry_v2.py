# reentry_v2: atmospheric_reentry program for the ret_cap return capsule (Earth).
#
# Command dictionary (server v18.3): aoa_cmd_deg -30..30, bank_deg -180..180,
# optional throttle 0 | 0.32..1. Chutes are sequenced by the server
# (HeatshieldSpec.has_chutes: drogue ~10.1 km, main ~2.7 km AGL on the stand);
# there is no chute command, the program only reads chutes_deployed.
#
# Every telem key is read with telem.get() and a fallback, and only keys that
# the v18.3 schema lists are used, so a renamed/removed key cannot raise.
#
# Law:
#  * hypersonic: aoa held at 30 deg (largest belly drag and largest lift);
#    the vertical lift fraction u = cos(bank) tracks an altitude-rate
#    reference, with a skip guard (climbing above 80 km rolls lift down) and a
#    g guard (above G_SOFT the lift is rolled fully up).
#  * left-over deorbit propellant that would put the capsule over the chute
#    mass limit is burned off retrograde early in the entry (alt > 40 km, g < 8).
#  * under chutes: aoa 0. The main canopy alone gives ~8.6 m/s at 13 t at the
#    1240 m Alice Springs pad, over the 8.0 m/s limit, so a terminal retro
#    burn (sea-level engine, eps 20) brings the descent rate to V_TGT. The
#    burn starts when the throttle needed to stop by H_TD reaches IGN_FRAC.
#  * telemetry beacon: under chutes bank_deg (no effect with aoa 0) carries
#    100 * ablator_remaining / ablator_at_entry, so the playback shows the
#    ablator margin.

import math

G_SOFT = 6.0             # g; full lift-up above this (limit 14.5)
SKIP_ALT_M = 80000.0
HDOT_GAIN = 0.02         # lift fraction per m/s of v_r error
MASS_MARGIN_T = 0.3
V_TGT = 3.0              # m/s, target descent rate at H_TD
H_TD = 1.0               # m
IGN_FRAC = 0.5           # ignite when the needed throttle (0.5 s look-ahead) reaches this
RETRO_ALT_M = 400.0      # retro logic armed below this altitude
V_TRIG = 5.0             # only burn if descending faster than this
RESERVE_T = 0.12         # propellant kept for the terminal burn
BURNOFF_ALT_M = 40000.0  # excess propellant is burned (retrograde) above this altitude


def ref_vr(speed):
    if speed > 6500.0:
        return -60.0
    if speed > 3000.0:
        return -120.0
    return -400.0


def step(telem, mem):
    alt = telem.get('alt_m', 0.0)
    vr = telem.get('v_radial_ms', 0.0)
    speed = telem.get('speed_ms', telem.get('v_air_ms', 0.0))
    gl = telem.get('g_load', 0.0)
    abl = telem.get('ablator_remaining_t', 0.0)
    mass = telem.get('mass_t', 0.0)
    cmax = telem.get('chute_max_mass_t', 14.0)
    fuel = telem.get('stage_fuel_t', 0.0)
    tmax = telem.get('max_thrust_kn', 0.0)
    g = telem.get('local_g_ms2', 9.8)
    chutes = telem.get('chutes_deployed', False)

    if mem.get('n', 0) == 0:
        mem['abl0'] = abl
        mem['burning'] = 0
        mem['veq'] = 0.0
    mem['n'] = mem.get('n', 0) + 1
    beacon = 0.0
    if mem['abl0'] > 0.0:
        beacon = 100.0 * abl / mem['abl0']

    if chutes:
        thr = 0.0
        v = -vr
        if alt > RETRO_ALT_M:
            mem['veq'] = v                     # steady descent rate under the canopy
        elif fuel > 0.001 and tmax > 0.0 and (v > V_TGT or mem['burning'] == 1):
            veq = mem['veq']
            if veq < v:
                veq = v
            a_req = (v * v - V_TGT * V_TGT) / (2.0 * max(alt - H_TD - 0.5 * v, 0.5))
            if a_req < -2.0:
                a_req = -2.0
            drag = mass * g * (v / veq) * (v / veq)
            need = (mass * (a_req + g) - drag) / tmax   # kN / kN (mass in t)
            if mem['burning'] == 0 and v > V_TRIG and need >= IGN_FRAC:
                mem['burning'] = 1
            if mem['burning'] == 1:
                thr = need
                if thr > 1.0:
                    thr = 1.0
                if thr < 0.32:
                    thr = 0.32 if thr > 0.16 else 0.0
        return {'aoa_cmd_deg': 0.0, 'bank_deg': beacon, 'throttle': thr}

    u = 1.0
    if speed > 1200.0:
        u = HDOT_GAIN * (ref_vr(speed) - vr)
        if alt > SKIP_ALT_M and vr > 0.0:
            u = -1.0
        if gl > G_SOFT:
            u = 1.0
    if u > 1.0:
        u = 1.0
    if u < -1.0:
        u = -1.0
    bank = degrees(acos(u))

    thr = 0.0
    if fuel > RESERVE_T and mass > cmax - MASS_MARGIN_T and alt > BURNOFF_ALT_M and gl < 8.0:
        thr = 1.0
    return {'aoa_cmd_deg': 30.0, 'bank_deg': bank, 'throttle': thr}
