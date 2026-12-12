"""Earth-orbit <-> lunar-orbit transfer planner for Space Race (work package B, mining.md section 5).

    uv run -q python -m tools.moon_transfer --tick 3446                 # outbound + return windows, vehicles, actions
    uv run -q python -m tools.moon_transfer --tick now                  # tick from GET /v1/health (free, no token)
    uv run -q python -m tools.moon_transfer --validate                  # ephemeris vs every cached catalog
    uv run -q python -m tools.moon_transfer --tick 3446 --from llo_depot --to leo_freeflyer
    uv run -q python -m tools.moon_transfer --calibrate receipt.txt --depart-tick 3457 --tof 120.5 \
            --from leo_freeflyer --to llo_depot --vehicle moon_pf1   # compare a real receipt with the model

Stdlib + our astro/ only. No server calls except the optional free /v1/health for --tick now.

What follows the docs (docs_snapshot/physics.txt section 3, VERIFIED against cached catalogs):
  * every node: M(t) = M0 + 2 pi t_hours / T_hours, t_hours = tick * 8.64, Kepler ellipse rotated by (inc, RAAN, argp)
    in its parent frame. Server (x, y, z) = our Kepler (X, Z, -Y).
  * "The server evaluates the 3D patched-conic Lambert transfer at (depart_sim_hours, tof_hours) and computes
    ejection + capture burns"; Oberth burn from a circular parking orbit: dv = sqrt(vinf^2 + 2 mu/r) - sqrt(mu/r).
  * Tsiolkovsky; hydrolox Isp_vac = 455 * (0.91 + 0.13 * eps_norm) = 473.2 s at eps 120; LH2 is 14.3 % of hydrolox.
What is OUR ASSUMPTION about the server (to be settled by the first live receipt, see calibrate()):
  * the Moon's orbit about Earth is not published: we use a = 384,400 km, e = 0.0549 and the gateway's angles
    (inc 5.145, RAAN 125.08, argp 318.15, M0 135.27, T 655.728 h). This reproduces the Moon centre recovered from the
    seven lunar surface nodes to < 0.1 km at all 15 cached ticks (so it is VERIFIED as the ephemeris, ASSUMED as the
    body the server's Lambert aims at).
  * departure time = execution tick * 8.64 h (post the action during tick T-1, it runs at the T boundary).
  * Lambert runs about Earth from the Earth-orbit node's own position (its phase matters) to the Moon's centre,
    prograde w.r.t. the departure orbit; the Earth-side burn is the plain vector difference |v_lambert - v_node|;
    the Moon-side burn is the docs' Oberth formula at the lunar node radius (llo_depot a = 1,837.4 km = 100 km
    parking orbit, both agree). Alternative models are printed for calibration.
  * transfer_mode "lambert" (docs: hohmann is an alias of lambert) evaluates exactly our tof; fast_burn/low_energy unknown.
  * aerobraking: the docs never define catalog `atmosphere_aerobrake_max` (0.6 at leo_freeflyer, 0.9 Earth); the only
    other hint is module `heatshield.aerobrake_shielding = 1.0`. We assume a craft with a heatshield removes
    min(atmosphere_aerobrake_max, shielding) of the arrival (capture) burn at that node.
  * LH2 boil-off `lh2_boiloff_per_tick` 0.0022 (catalog economy) applies to onboard LH2 while in transit.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from astro.kepler import OrbitalElements, state_at_hours  # noqa: E402
from astro.lambert import LambertError, lambert  # noqa: E402

H_PER_TICK = 8.64
G0 = 9.80665
MU_E = 398_600.4418
MU_M = 4_904.8695
R_MOON = 1737.4
ISP_HYDROLOX = 455.0 * (0.91 + 0.13 * 1.0)  # eps 120 -> eps_norm 1 -> 473.2 s
LH2_FRAC = 0.143
LH2_BOILOFF = 0.0022
CATALOG = os.path.join(ROOT, "runs/swarm/cache/catalog.json")
# Moon about Earth (our Kepler frame). VERIFIED: < 0.1 km vs the surface-node sphere centre at 15 cached ticks.
MOON_EL = OrbitalElements(384_400.0, 0.0549, 5.145, 125.08, 318.15, 135.27, 655.728)
# Earth-Moon Lagrange frames: the server places them on the Earth-Moon line. VERIFIED ratios (gateway, eml2_halo).
# Earth about the Sun (our frame; fitted by runs/swarm/mining/earthfit.py = J2000 values: a 1.00000261 AU,
# e 0.01671123, varpi 102.947, period 8766 h). Only used by the 'helio' alternative model.
MU_SUN = 1.32712440018e11
EARTH_EL = OrbitalElements(149_598_261.15, 0.01671123, 5e-5, -11.26063969522325, 114.20782969515824,
                           -2.48283999993733, 8766.0)
LAGRANGE_RATIO = {"earth_moon_l1": 0.849, "earth_moon_l2": 1.1557}
LUNAR_SURFACE = ["moon", "shackleton_rim", "shackleton_crater", "malapert_ridge", "mare_tranquillitatis",
                 "highland_basin", "farside_relay"]

VEHICLES = {  # dry t, propellant t, payload t (receipts t3367 for dry mass)
    "moon_pf1": dict(dry=6.1, prop=20.0, payload=0.0),
    "moon_lander_l2": dict(dry=9.5, prop=70.0, payload=14.8),
    "moon_tug_t1": dict(dry=9.7, prop=64.0, payload=5.0),
}


# ---------------------------------------------------------------- vectors & frames
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def scl(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def nrm(a): return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def srv_to_ours(v): return (v[0], -v[2], v[1])
def ours_to_srv(v): return (v[0], v[2], -v[1])


def oberth(vinf_kms, mu, r_km):
    vc = math.sqrt(mu / r_km)
    return (math.sqrt(vinf_kms ** 2 + 2.0 * vc * vc) - vc) * 1000.0


def kstate(el, t_h, mu):
    """Kepler state; position from the published period (docs), velocity scaled to the body's real mu.
    VERIFIED: catalog state_vector.vel_kms matches this to < 0.001 m/s (period-implied mu is off by up to 0.9 %)."""
    r, v = state_at_hours(el, t_h)
    return r, scl(v, math.sqrt(mu / el.mu_km3_s2))


def node_elements(n):
    oe = n["orbital_elements"]
    return OrbitalElements(oe["a"], oe["e"], oe["inc_deg"], oe["lon_asc_node_deg"], oe["arg_periapsis_deg"],
                           oe["mean_anomaly_0_deg"], oe["period_hours"])


# ---------------------------------------------------------------- ephemeris
class Ephemeris:
    """Geocentric states (our Kepler frame, km, km/s) of Earth-orbit, lunar-orbit and Earth-Moon-L1/L2 nodes."""

    def __init__(self, catalog):
        self.nodes = {n["id"]: n for n in catalog["nodes"]}
        self._el = {}

    def node(self, nid):
        if nid not in self.nodes:
            raise KeyError(f"unknown node {nid!r}")
        return self.nodes[nid]

    def parent(self, nid):
        return self.node(nid)["orbital_elements"]["parent"]

    def el(self, nid):
        if nid not in self._el:
            self._el[nid] = node_elements(self.node(nid))
        return self._el[nid]

    def moon(self, t_h):
        return kstate(MOON_EL, t_h, MU_E)

    def state(self, nid, t_h):
        if nid in ("moon_centre", "moon"):
            return self.moon(t_h)
        p = self.parent(nid)
        if p == "earth":
            return kstate(self.el(nid), t_h, MU_E)
        if p == "moon":
            if self.node(nid)["kind"] != "orbital":
                raise ValueError(f"{nid} is a surface node; use the landing builder")
            rm, vm = self.moon(t_h)
            r, v = kstate(self.el(nid), t_h, MU_M)
            return add(rm, r), add(vm, v)
        if p in LAGRANGE_RATIO:
            k = LAGRANGE_RATIO[p]
            rm, vm = self.moon(t_h)
            return scl(rm, k), scl(vm, k)
        raise ValueError(f"parent frame {p!r} of {nid} not supported")

    def rel_state(self, nid, t_h):
        """State relative to the node's own parent (what catalog state_vector.vel_kms reports)."""
        p = self.parent(nid)
        if p == "moon":
            return kstate(self.el(nid), t_h, MU_M)
        return self.state(nid, t_h)


# ---------------------------------------------------------------- validation against cached catalogs
def _gauss_newton_centre(points_dists, c0, iters=40):
    """Point c with |c - p_i| = d_i in least squares."""
    c = list(c0)
    for _ in range(iters):
        A = [[0.0] * 3 for _ in range(3)]
        b = [0.0] * 3
        for p, d in points_dists:
            v = [c[k] - p[k] for k in range(3)]
            r = math.sqrt(sum(x * x for x in v)) or 1e-9
            g = [x / r for x in v]
            res = r - d
            for i in range(3):
                b[i] -= g[i] * res
                for j in range(3):
                    A[i][j] += g[i] * g[j]
        M = [A[i] + [b[i]] for i in range(3)]
        for i in range(3):
            piv = max(range(i, 3), key=lambda r_: abs(M[r_][i]))
            M[i], M[piv] = M[piv], M[i]
            for r_ in range(3):
                if r_ != i:
                    f = M[r_][i] / M[i][i]
                    M[r_] = [M[r_][k] - f * M[i][k] for k in range(4)]
        c = [c[k] + M[k][3] / M[k][k] for k in range(3)]
    return c


def catalog_centres(N):
    """(Earth centre, Moon centre) in server heliocentric coordinates, from the catalog's own numbers only."""
    ids = [i for i in ("moon", "llo_depot", "geo_ring", "lunar_gateway", "eml2_halo", "meo_ring", "leo_freeflyer",
                       "leo_return", "eml4_shipyard", "sel1_sentinel", "shackleton_rim") if i in N]
    earth = _gauss_newton_centre([(N[i]["state_vector"]["pos_km"], N[i]["state_vector"]["earth_dist_km"]) for i in ids],
                                 N["earth"]["state_vector"]["pos_km"])
    mp = N["moon"]["state_vector"]["pos_km"]
    d = [mp[k] - earth[k] for k in range(3)]
    nd = math.sqrt(sum(x * x for x in d))
    pts = [(N[i]["state_vector"]["pos_km"], R_MOON) for i in LUNAR_SURFACE if i in N]
    moon = _gauss_newton_centre(pts, [mp[k] + R_MOON * d[k] / nd for k in range(3)])
    return earth, moon


def cached_catalogs():
    pats = ["runs/swarm/cache/*.json", "runs/swarm/cache/catalog", "runs/swarm/cache/launch/cat_*.json",
            "runs/catalog.json", "runs/swarm/cache/strat/*.json"]
    out = {}
    for pat in pats:
        for f in sorted(glob.glob(os.path.join(ROOT, pat))):
            try:
                with open(f) as fh:
                    c = json.load(fh)
            except Exception:
                continue
            if isinstance(c, dict) and "nodes" in c and "tick" in c:
                out.setdefault(c["tick"], (os.path.relpath(f, ROOT), c))
    return out


def validate(nodes=("leo_freeflyer", "llo_depot", "lunar_gateway"), verbose=True):
    rows = []
    for tick, (fname, cat) in sorted(cached_catalogs().items()):
        N = {n["id"]: n for n in cat["nodes"]}
        eph = Ephemeris(cat)
        th = cat.get("sim_hours", tick * H_PER_TICK)
        earth, moonc = catalog_centres(N)
        row = {"tick": tick, "file": fname}
        rm, vm = eph.moon(th)
        row["moon_centre"] = (math.dist(ours_to_srv(rm), [moonc[k] - earth[k] for k in range(3)]),
                              1000 * math.dist(ours_to_srv(vm), N["moon"]["state_vector"]["vel_kms"]))
        for nid in nodes:
            if nid not in N:
                continue
            r, _ = eph.state(nid, th)
            _, vrel = eph.rel_state(nid, th)
            truth = [N[nid]["state_vector"]["pos_km"][k] - earth[k] for k in range(3)]
            row[nid] = (math.dist(ours_to_srv(r), truth),
                        1000 * math.dist(ours_to_srv(vrel), N[nid]["state_vector"]["vel_kms"]))
        rows.append(row)
    if verbose:
        cols = ["moon_centre", *nodes]
        print("EPHEMERIS VALIDATION  position error km / velocity error m/s (vel vs catalog state_vector, parent-relative)")
        print("  tick  " + "".join(f"{c:>24}" for c in cols) + "   file")
        for r in rows:
            print(f"  {r['tick']:>5} " + "".join(f"{r[c][0]:>14.3f} /{r[c][1]:>7.3f}" if c in r else f"{'-':>24}" for c in cols)
                  + "   " + r["file"])
        worst = {c: max(r[c][0] for r in rows if c in r) for c in cols}
        print("  worst position error km:", {k: f"{v:.1e}" for k, v in worst.items()})
    return rows


# ---------------------------------------------------------------- transfer model
MODELS = ("node", "oberth_both", "helio")


def leg(eph, frm, to, t0_h, tof_h, model="node"):
    """One patched-conic transfer. Returns dict or None (Lambert failure).

    model 'node'        (primary): Earth-side burn = |v_lambert - v_node|, Moon-side burn = Oberth at the lunar node radius.
    model 'oberth_both' (alt)    : Earth-side burn = Oberth(|v_lambert - v_node|, mu_E, |r_node|) as well.
    model 'helio'       (alt)    : literal interplanetary patched conic: Lambert about the SUN between the two nodes'
                                   absolute positions, v_inf relative to each node's parent body (Earth / Moon), Oberth
                                   at both ends at the node radius. Earth's gravity is ignored, so the LEO phase does not
                                   matter (every tick is a window).
    """
    if model == "helio":
        return _leg_helio(eph, frm, to, t0_h, tof_h)
    def end(nid, t_h):
        p = eph.parent(nid)
        if p == "moon":
            rb, vb = eph.moon(t_h)
            return rb, vb, ("moon", eph.el(nid).semi_major_axis_km)
        r, v = eph.state(nid, t_h)
        if p == "earth":
            return r, v, ("earth", eph.el(nid).semi_major_axis_km)
        return r, v, ("free", None)

    r1, vb1, k1 = end(frm, t0_h)
    r2, vb2, k2 = end(to, t0_h + tof_h)
    if k1[0] == "moon":
        normal = cross(*eph.moon(t0_h))
    else:
        normal = cross(*eph.state(frm, t0_h))
    try:
        v1, v2 = lambert(r1, r2, tof_h * 3600.0, MU_E, prograde=True, normal=normal)
    except (LambertError, ValueError, OverflowError, ZeroDivisionError):
        return None

    def burn(kind, vrel):
        if kind[0] == "moon":
            return oberth(vrel, MU_M, kind[1])
        if kind[0] == "earth" and model == "oberth_both":
            return oberth(vrel, MU_E, kind[1])
        return vrel * 1000.0

    vi1, vi2 = nrm(sub(v1, vb1)), nrm(sub(v2, vb2))
    d1, d2 = burn(k1, vi1), burn(k2, vi2)
    return {"t0_h": t0_h, "tof": tof_h, "dv1": d1, "dv2": d2, "dv": d1 + d2, "vinf1": vi1, "vinf2": vi2}


def _leg_helio(eph, frm, to, t0_h, tof_h):
    def end(nid, t_h):
        re_, ve_ = kstate(EARTH_EL, t_h, MU_SUN)
        r, v = eph.state(nid, t_h)
        p = eph.parent(nid)
        if p == "moon":
            rm, vm = eph.moon(t_h)
            body_v, burn = add(ve_, vm), ("moon", eph.el(nid).semi_major_axis_km)
        elif p == "earth":
            body_v, burn = ve_, ("earth", eph.el(nid).semi_major_axis_km)
        else:
            body_v, burn = add(ve_, v), ("free", None)
        return add(re_, r), body_v, burn
    r1, b1, k1 = end(frm, t0_h)
    r2, b2, k2 = end(to, t0_h + tof_h)
    try:
        v1, v2 = lambert(r1, r2, tof_h * 3600.0, MU_SUN, prograde=True, normal=cross(*kstate(EARTH_EL, t0_h, MU_SUN)))
    except (LambertError, ValueError, OverflowError, ZeroDivisionError):
        return None
    vi1, vi2 = nrm(sub(v1, b1)), nrm(sub(v2, b2))

    def burn(k, vi):
        if k[0] == "free":
            return vi * 1000.0
        return oberth(vi, MU_M if k[0] == "moon" else MU_E, k[1])
    d1, d2 = burn(k1, vi1), burn(k2, vi2)
    return {"t0_h": t0_h, "tof": tof_h, "dv1": d1, "dv2": d2, "dv": d1 + d2, "vinf1": vi1, "vinf2": vi2}


def best_tof(eph, frm, to, tick, tof_lo=24.0, tof_hi=200.0, step=2.0, model="node", t_offset_h=0.0):
    t0 = tick * H_PER_TICK + t_offset_h
    best = None
    tof = tof_lo
    while tof <= tof_hi + 1e-9:
        r = leg(eph, frm, to, t0, tof, model)
        if r and (best is None or r["dv"] < best["dv"]):
            best = r
        tof += step
    if best is None:
        return None
    a, b = max(tof_lo, best["tof"] - step), min(tof_hi, best["tof"] + step)
    g = (math.sqrt(5) - 1) / 2

    def f(x):
        r = leg(eph, frm, to, t0, x, model)
        return (r["dv"] if r else 1e12), r
    c, d = b - g * (b - a), a + g * (b - a)
    fc, rc = f(c)
    fd, rd = f(d)
    for _ in range(40):
        if fc < fd:
            b, d, fd, rd = d, c, fc, rc
            c = b - g * (b - a)
            fc, rc = f(c)
        else:
            a, c, fc, rc = c, d, fd, rd
            d = a + g * (b - a)
            fd, rd = f(d)
    for cand in (rc, rd):
        if cand and cand["dv"] < best["dv"]:
            best = cand
    best = leg(eph, frm, to, t0, round(best["tof"], 3), model) or best  # what we will actually send
    best["tick"] = tick
    best["arrive_tick"] = math.ceil(tick + best["tof"] / H_PER_TICK - 1e-9)
    return best


def scan(eph, frm, to, tick, horizon, model="node"):
    return [r for r in (best_tof(eph, frm, to, t, model=model) for t in range(tick, tick + horizon)) if r]


def phase_free(eph, frm, to, tick, tof):
    """Lower bound if the server ignored the Earth-orbit node's phase: best burn over one node period."""
    p = eph.parent(frm) if eph.parent(frm) == "earth" else eph.parent(to)
    nid = frm if eph.parent(frm) == "earth" else to
    if p != "earth":
        return None
    per = eph.el(nid).orbital_period_hours
    best = None
    for i in range(24):
        dt = per * i / 24
        r = leg(eph, frm, to, tick * H_PER_TICK + dt, tof - dt if nid == frm else tof)
        if r and (best is None or r["dv"] < best["dv"]):
            best = r
    return best


def aero_fraction(eph, nid, shielding=1.0):
    n = eph.node(nid)
    return min(float(n.get("atmosphere_aerobrake_max", 0.0) or 0.0), shielding)


# ---------------------------------------------------------------- vehicles
def fly(name, dry, prop, payload, burns, isp=ISP_HYDROLOX, boiloff=LH2_BOILOFF, drop_payload_before=None):
    """burns: list of (label, dv_ms, ticks_of_coast_before_this_burn). Returns rows + final margin.

    Propellant is tracked as LOX + LH2 at the hydrolox split (85.7/14.3); boil-off takes LH2 only, and usable
    propellant is limited by whichever runs out first at the mixture ratio.
    """
    lox, lh2 = prop * (1 - LH2_FRAC), prop * LH2_FRAC
    rows = []
    ok = True
    for label, dv, coast in burns:
        lost = lh2 * (1 - (1 - boiloff) ** coast) if coast else 0.0
        lh2 -= lost
        usable = min(lox / (1 - LH2_FRAC), lh2 / LH2_FRAC)
        m0 = dry + payload + lox + lh2
        need = m0 * (1 - math.exp(-dv / (isp * G0)))
        short = need > usable + 1e-9
        ok &= not short
        use = min(need, usable)
        lox -= use * (1 - LH2_FRAC)
        lh2 -= use * LH2_FRAC
        left = min(lox / (1 - LH2_FRAC), lh2 / LH2_FRAC)
        dv_cap = isp * G0 * math.log(m0 / (m0 - usable)) if usable > 0 else 0.0
        rows.append(dict(label=label, dv=dv, m0=m0, used=need, boiloff_lh2=lost, left=left - (need - use),
                         dv_margin=dv_cap - dv, short=short))
    return rows, ok


def print_fly(title, rows, ok):
    parts = []
    for r in rows:
        parts.append(f"{r['label'].split(' ')[0]} {r['dv']:.0f}->{r['used']:.2f}t" + ("!" if r["short"] else ""))
    last = rows[-1]
    bo = sum(r["boiloff_lh2"] for r in rows)
    print(f"  {title:<44} {' | '.join(parts)} | left {last['left']:6.2f} t ({last['dv_margin']:+5.0f} m/s)"
          f"{f', boil-off {bo:.2f} t LH2' if bo else ''}  {'CLOSES' if ok else '*** NEGATIVE MARGIN ***'}")


def mission(vname, out_w, ret_w, descent, aerobrake_frac, boiloff=LH2_BOILOFF, veh=None, llo_wait=2):
    """pf1 / lander: TLI, LOI, wait llo_wait ticks in LLO, descent. Tug: out empty, waits in LLO until the return
    window (boil-off continues), back with its payload."""
    v = dict(VEHICLES[vname]) if veh is None else veh
    coast_out = out_w["tof"] / H_PER_TICK if out_w else 0
    if vname == "moon_tug_t1":
        # outbound empty, return with payload
        burns_out = [("TLI (eject leo_freeflyer)", out_w["dv1"], 0), ("LOI (capture llo_depot)", out_w["dv2"], coast_out)]
        r1, ok1 = fly(vname, v["dry"], v["prop"], 0.0, burns_out, boiloff=boiloff)
        left = r1[-1]["left"]
        cap = ret_w["dv2"] * (1 - aerobrake_frac)
        wait = max(0, ret_w["tick"] - out_w.get("arrive_tick", ret_w["tick"]))
        burns_ret = [("TEI (eject llo_depot)", ret_w["dv1"], wait),
                     (f"LEO capture ({'aero ' + str(aerobrake_frac) if aerobrake_frac else 'propulsive'})", cap,
                      ret_w["tof"] / H_PER_TICK)]
        r2, ok2 = fly(vname, v["dry"], max(left, 0.0), v["payload"], burns_ret, boiloff=boiloff)
        return r1 + r2, ok1 and ok2
    burns = [("TLI (eject leo_freeflyer)", out_w["dv1"], 0), ("LOI (capture llo_depot)", out_w["dv2"], coast_out),
             (f"powered descent D", descent, llo_wait)]
    return fly(vname, v["dry"], v["prop"], v["payload"], burns, boiloff=boiloff)


# ---------------------------------------------------------------- actions
def transit_action(assembly, dest, tof, cargo=None, kits=None, mode="lambert"):
    a = {"kind": "launch_transit", "assembly_id": assembly, "destination_node": dest, "tof_hours": round(tof, 3),
         "transfer_mode": mode}
    if cargo:
        a["cargo"] = cargo
    if kits:
        a["kits"] = kits
    return a


def landing_actions(assembly, site="malapert_ridge", lat=None, lon=None):
    by_node = {"kind": "launch_transit", "assembly_id": assembly, "destination_node": site}
    anywhere = {"kind": "launch_transit", "assembly_id": assembly, "target_body": "moon",
                "target_lat_deg": -86.0 if lat is None else lat, "target_lon_deg": 2.9 if lon is None else lon}
    return by_node, anywhere


# ---------------------------------------------------------------- calibration hook
_NUM = r"([-+]?\d+(?:\.\d+)?)"


def parse_receipt(text):
    """Pull every number the server is known/likely to print in a transfer receipt."""
    t = text.replace("\\u0394", "Δ")
    out = {}
    pats = {
        "dv_total_ms": [rf"(?:Δv|delta-?v|dv)\s*[=:]?\s*{_NUM}\s*m/s"],
        "dv_eject_ms": [rf"(?:eject\w*|departure|TLI|TEI|burn ?1)[^0-9\-+]{{0,25}}{_NUM}\s*m/s"],
        "dv_capture_ms": [rf"(?:captur\w*|insertion|arrival|LOI|burn ?2)[^0-9\-+]{{0,25}}{_NUM}\s*m/s"],
        "vinf_kms": [rf"v_?inf\w*\s*[=:]?\s*{_NUM}\s*km/s"],
        "tof_hours": [rf"tof\w*\s*[=:]?\s*{_NUM}\s*h", rf"{_NUM}\s*h(?:ours)?\s*(?:transit|tof)"],
        "fuel_rem_t": [rf"fuel rem\w*\s*{_NUM}\s*t", rf"prop\w* (?:rem\w*|left)\s*{_NUM}\s*t"],
        "prop_used_t": [rf"(?:prop\w*|fuel) (?:used|burn\w*)\s*{_NUM}\s*t"],
        "arrive_tick": [rf"(?:arriv\w*|ETA)[^0-9]{{0,20}}tick\s*{_NUM}", rf"eta[_ ]tick\w*\s*[=:]?\s*{_NUM}"],
    }
    for k, ps in pats.items():
        for p in ps:
            m = re.search(p, t, re.I)
            if m:
                out[k] = float(m.group(1))
                break
    m = re.search(rf"{_NUM}\s*x\s*{_NUM}\s*km", t)
    if m:
        out["orbit_km"] = (float(m.group(1)), float(m.group(2)))
    return out


def calibrate(receipt_text, eph, frm, to, depart_tick, tof, vehicle=None, payload=None, prop=None):
    """Compare one real launch_transit receipt with every model variant. Returns a dict; prints a report."""
    got = parse_receipt(receipt_text)
    print("CALIBRATION  receipt numbers parsed:", got or "(none - paste the summary text verbatim)")
    preds = {}
    for dt_ticks in (0, -1, 1):
        for model in MODELS:
            r = leg(eph, frm, to, (depart_tick + dt_ticks) * H_PER_TICK, tof, model)
            if r:
                preds[f"{model}@T{dt_ticks:+d}"] = r
    pf = phase_free(eph, frm, to, depart_tick, tof)
    if pf:
        preds["phase_free@T+0"] = pf
    report = {"parsed": got, "models": {}}
    for k, r in preds.items():
        d = {"dv": r["dv"], "dv1": r["dv1"], "dv2": r["dv2"]}
        if "dv_total_ms" in got:
            d["err_total"] = got["dv_total_ms"] - r["dv"]
        if "dv_eject_ms" in got:
            d["err_eject"] = got["dv_eject_ms"] - r["dv1"]
        if "dv_capture_ms" in got:
            d["err_capture"] = got["dv_capture_ms"] - r["dv2"]
        report["models"][k] = d
        errs = " ".join(f"{e}={d[e]:+.0f}" for e in ("err_total", "err_eject", "err_capture") if e in d)
        print(f"  {k:<20} pred dv {r['dv']:6.0f} (eject {r['dv1']:5.0f}, capture {r['dv2']:5.0f})  {errs}")
    if "dv_total_ms" in got:
        bestk = min(report["models"], key=lambda k: abs(report["models"][k]["err_total"]))
        report["best_model"] = bestk
        print(f"  -> closest model: {bestk} (receipt - model = {report['models'][bestk]['err_total']:+.0f} m/s)")
    if vehicle and "fuel_rem_t" in got:
        v = dict(VEHICLES[vehicle])
        m0 = v["dry"] + (payload if payload is not None else v["payload"]) + (prop if prop is not None else v["prop"])
        p_used = (prop if prop is not None else v["prop"]) - got["fuel_rem_t"]
        dv_impl = ISP_HYDROLOX * G0 * math.log(m0 / (m0 - p_used))
        report["dv_implied_by_fuel"] = dv_impl
        print(f"  fuel used {p_used:.2f} t on m0 {m0:.2f} t implies dv {dv_impl:.0f} m/s at Isp {ISP_HYDROLOX:.1f} s")
    return report


# ---------------------------------------------------------------- CLI
def tick_now():
    env = {}
    try:
        with open(os.path.join(os.path.dirname(ROOT), ".env")) as fh:
            for line in fh:
                if "=" in line and not line.lstrip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    env[k] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    url = os.environ.get("SPACERACE_API_URL") or env.get("SPACERACE_API_URL")
    with urllib.request.urlopen(url.rstrip("/") + "/v1/health", timeout=20) as r:  # free, unauthenticated
        return int(json.load(r)["tick"])


# ---------------------------------------------------------------- stage-2 calibration (2 live receipts)
# VERIFIED receipts: t3805 tof 129.873 h -> 4517 m/s; t3955 tof 146.220 h -> 4433 m/s (D_calibration.jsonl).
# Residuals (receipt - model): node +584/+367, oberth_both +113/-12, helio +305/+258, phase_free +607/+472.
# Adopted: server ~= 'oberth_both' (Oberth at BOTH ends, Lambert from the LEO node's phase at T*8.64 h) + 50 m/s;
# upper bound = max(oberth_both + 113, helio + 305) so a window is safe under either surviving model.
CAL_BIAS = 50.0
CAL_UPPER = (113.0, 305.0)


def calibrated(eph, frm, to, tick, horizon, max_dv=4.65, n=12):
    rows = scan(eph, frm, to, tick, horizon, model="oberth_both")
    out = []
    for r in rows:
        h = leg(eph, frm, to, r["tick"] * H_PER_TICK, r["tof"], "helio")
        r = dict(r, expected=r["dv"] + CAL_BIAS, upper=max(r["dv"] + CAL_UPPER[0], (h["dv"] if h else 0) + CAL_UPPER[1]),
                 helio=h["dv"] if h else float("nan"))
        if r["upper"] <= max_dv * 1000.0:
            out.append(r)
    return out[:n]


def windows(rows, max_dv, n):
    return [r for r in rows if r["dv"] <= max_dv][:n]


def transfer_angle(eph, frm, to, t0_h, tof_h):
    p1 = eph.moon(t0_h)[0] if eph.parent(frm) == "moon" else eph.state(frm, t0_h)[0]
    p2 = eph.moon(t0_h + tof_h)[0] if eph.parent(to) == "moon" else eph.state(to, t0_h + tof_h)[0]
    c = sum(a * b for a, b in zip(p1, p2)) / nrm(p1) / nrm(p2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def robustness(eph, frm, to, r, dtof=None, dt0=0.02):
    """(transfer angle deg, worst total dv for departure +-0.02 h and tof +-0.5 h, or +-0.02 h when the destination
    is an Earth-orbit node whose arrival phase moves 4.5 deg per 0.02 h). Near 180 deg the Lambert plane is
    ill-conditioned: a window there is a cliff, and the server's solver may disagree with ours."""
    if dtof is None:
        dtof = 0.02 if eph.parent(to) == "earth" else 0.5
    t0 = r["tick"] * H_PER_TICK
    worst = 0.0
    for a in (-dt0, 0.0, dt0):
        for b in (-dtof, 0.0, dtof):
            x = leg(eph, frm, to, t0 + a, r["tof"] + b)
            worst = max(worst, x["dv"] if x else 1e9)
    return transfer_angle(eph, frm, to, t0, r["tof"]), worst


def print_windows(title, rows, n, eph, frm, to, aero=0.0):
    print(title)
    print("  dep_tick    tof_h  eject capture  TOTAL  arrive | vinf_dep vinf_arr | angle robust | 1 tick late | helio model"
          + (f" | aerobrake {aero:.2f}" if aero else ""))
    for r in rows[:n]:
        ang, rob = robustness(eph, frm, to, r)
        x = leg(eph, frm, to, (r["tick"] + 1) * H_PER_TICK, r["tof"])
        h = leg(eph, frm, to, r["tick"] * H_PER_TICK, r["tof"], "helio")
        edge = "*" if r["tof"] >= 199.99 or r["tof"] <= 24.01 else " "
        ae = f" | {r['dv1'] + r['dv2'] * (1 - aero):9.0f}" if aero else ""
        print(f"  {r['tick']:>8} {r['tof']:8.3f}{edge}{r['dv1']:5.0f} {r['dv2']:7.0f} {r['dv']:6.0f} {r['arrive_tick']:>7} |"
              f" {r['vinf1']:8.3f} {r['vinf2']:8.3f} | {ang:5.1f} {rob:6.0f} | {x['dv'] if x else float('nan'):11.0f} | {h['dv'] if h else float('nan'):11.0f}{ae}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tick", default=None, help="current/first departure tick, or 'now' (GET /v1/health)")
    ap.add_argument("--from", dest="frm", default="leo_freeflyer")
    ap.add_argument("--to", default="llo_depot")
    ap.add_argument("--max-dv", type=float, default=4.3, help="km/s threshold for listed windows")
    ap.add_argument("--horizon", type=int, default=400)
    ap.add_argument("--pick-dv", type=float, default=4.0, help="km/s: the action is built for the first window below this")
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--descent", type=float, default=2400.0, help="lander powered-descent dv m/s (A, being measured)")
    ap.add_argument("--no-boiloff", action="store_true")
    ap.add_argument("--catalog", default=CATALOG)
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--assembly", default="<asm-id or label>")
    ap.add_argument("--cargo", default=None, help="e.g. lox=1.5,lh2=0.25")
    ap.add_argument("--kits", default=None, help="comma list of kit ids/labels")
    ap.add_argument("--calibrate", default=None, help="file with the receipt text (or '-' for stdin)")
    ap.add_argument("--depart-tick", type=int, default=None)
    ap.add_argument("--tof", type=float, default=None)
    ap.add_argument("--vehicle", default=None)
    ap.add_argument("--calibrated", action="store_true",
                    help="stage-2 model: oberth_both + 50 m/s (upper bound printed); --max-dv applies to the upper bound")
    ap.add_argument("--json", action="store_true", help="with --calibrated: print one JSON line per window")
    a = ap.parse_args(argv)

    with open(a.catalog) as fh:
        cat = json.load(fh)
    eph = Ephemeris(cat)
    if a.validate:
        validate()
        return
    if a.calibrate:
        text = sys.stdin.read() if a.calibrate == "-" else open(a.calibrate).read()
        calibrate(text, eph, a.frm, a.to, a.depart_tick, a.tof, a.vehicle)
        return
    if a.tick is None:
        ap.error("--tick required (or --validate / --calibrate)")
    tick = tick_now() if a.tick == "now" else int(a.tick)
    if a.calibrated:
        ws = calibrated(eph, a.frm, a.to, tick, a.horizon, a.max_dv, a.n)
        if a.json:
            for r in ws:
                act = transit_action(a.assembly, a.to, r["tof"])
                print(json.dumps({"action": act, "depart_tick": r["tick"], "arrive_tick": r["arrive_tick"],
                                  "dv_ms": round(r["expected"]), "dv_upper_ms": round(r["upper"])}))
            return
        print(f"CALIBRATED windows {a.frm} -> {a.to} from tick {tick} (upper <= {a.max_dv} km/s): server-expected = oberth_both + "
              f"{CAL_BIAS:.0f}; upper = max(oberth_both + {CAL_UPPER[0]:.0f}, helio + {CAL_UPPER[1]:.0f})")
        print("  dep_tick    tof_h  oberth_both  EXPECTED  UPPER  helio  arrive")
        for r in ws:
            print(f"  {r['tick']:>8} {r['tof']:8.3f} {r['dv']:12.0f} {r['expected']:9.0f} {r['upper']:6.0f} {r['helio']:6.0f} {r['arrive_tick']:>7}")
        return
    boil = 0.0 if a.no_boiloff else LH2_BOILOFF
    maxdv = a.max_dv * 1000.0
    rev = (a.to, a.frm)
    print(f"tick {tick}; horizon {a.horizon}; threshold {a.max_dv} km/s; catalog tick {cat['tick']} "
          f"(elements are static, any catalog works); departure = execution tick x 8.64 h (A)\n")
    fwd = scan(eph, a.frm, a.to, tick, a.horizon)
    bwd = scan(eph, *rev, tick, a.horizon)
    wf, wb = windows(fwd, maxdv, a.n), windows(bwd, maxdv, a.n)
    print_windows(f"TRANSFER {a.frm} -> {a.to}: next {a.n} departure ticks with total <= {a.max_dv} km/s "
                  f"(model 'node'; * = tof at grid edge)", wf, a.n, eph, a.frm, a.to)
    if fwd:
        b = min(fwd, key=lambda r: r["dv"])
        print(f"  best in horizon: tick {b['tick']} tof {b['tof']} h total {b['dv']:.0f} m/s; "
              f"{sum(r['dv'] <= 4000 for r in fwd)} ticks <= 4.0 km/s, {sum(r['dv'] <= 4300 for r in fwd)} <= 4.3 km/s")
    print()
    af = aero_fraction(eph, rev[1]) if eph.parent(rev[1]) == "earth" else 0.0
    print_windows(f"RETURN {rev[0]} -> {rev[1]}: next {a.n} with propulsive total <= {a.max_dv} km/s", wb, a.n,
                  eph, *rev, aero=af)
    if af:
        cheap = [r for r in bwd if r["dv1"] + r["dv2"] * (1 - af) <= 2500]
        print(f"  with aerobrake (A: capture burn x {1 - af:.2f}) {len(cheap)} of {len(bwd)} ticks are <= 2.5 km/s; "
              f"next: " + ", ".join(f"t{r['tick']} {r['tof']:.1f}h {r['dv1'] + r['dv2'] * (1 - af):.0f}" for r in cheap[:6]))
    print()

    if eph.parent(a.frm) == "earth" and a.to == "llo_depot" and wf:
        allret = [r for r in bwd if r["dv"] <= maxdv]

        def ret_after(ow, cheapest):
            later = [r for r in allret if r["tick"] > ow["arrive_tick"]]
            if not later:
                return None
            return min(later[:4], key=lambda r: r["dv"]) if cheapest else later[0]
        best = min(wf, key=lambda r: r["dv"])
        typ = sorted(wf, key=lambda r: r["dv"])[len(wf) // 2]
        scen = [("best", best, ret_after(best, False)), ("typical (median of listed)", typ, ret_after(typ, False))]
        hb = leg(eph, a.frm, a.to, best["tick"] * H_PER_TICK, best["tof"], "helio")
        rb = scen[0][2]
        hr = leg(eph, *rev, rb["tick"] * H_PER_TICK, rb["tof"], "helio") if rb else None
        if hb and hr:
            scen.append(("best IF the server uses the helio model", dict(hb, tick=best["tick"], arrive_tick=best["arrive_tick"]),
                         dict(hr, tick=rb["tick"])))
        print(f"VEHICLE CHECK  Isp {ISP_HYDROLOX:.1f} s, descent D = {a.descent:.0f} m/s, "
              f"LH2 boil-off {boil * 100:.2f} %/tick in transit; tug returns on a return window after it arrives")
        print("  (per burn: dv m/s -> propellant t; '!' = not enough propellant; left = usable propellant at the end)")
        for label, ow, rw in scen:
            print(f" [{label}: out t{ow['tick']} tof {ow['tof']:.1f} h {ow['dv']:.0f} m/s"
                  + (f"; return t{rw['tick']} tof {rw['tof']:.1f} h {rw['dv']:.0f} m/s]" if rw else "]"))
            for vn in VEHICLES:
                if vn == "moon_tug_t1":
                    if not rw:
                        continue
                    for frac in (0.0, af):
                        rows, ok = mission(vn, ow, rw, a.descent, frac, boil)
                        print_fly(f"{vn} out empty, back with {VEHICLES[vn]['payload']} t, "
                                  f"{'aerobrake' if frac else 'propulsive'}", rows, ok)
                    v = VEHICLES[vn]
                    rows, ok = fly(vn, v["dry"], v["prop"], v["payload"],
                                   [("TEI", rw["dv1"], 0), ("LEO capture", rw["dv2"], rw["tof"] / H_PER_TICK)], boiloff=boil)
                    print_fly(f"{vn} return only, full tanks at llo_depot, propulsive", rows, ok)
                else:
                    rows, ok = mission(vn, ow, rw, a.descent, 0.0, boil)
                    print_fly(f"{vn} payload {VEHICLES[vn]['payload']} t", rows, ok)
        print("NEXT 3 OUTBOUND WINDOWS - does each vehicle close? (usable propellant left, t; tug = propulsive / aerobrake)")
        for ow in wf[:3]:
            rw = ret_after(ow, False)
            cells = []
            for vn in VEHICLES:
                if vn == "moon_tug_t1":
                    if not rw:
                        cells.append(f"{vn}: no return window in horizon")
                        continue
                    l0 = mission(vn, ow, rw, a.descent, 0.0, boil)[0][-1]["left"]
                    l1 = mission(vn, ow, rw, a.descent, af, boil)[0][-1]["left"]
                    cells.append(f"{vn} (back t{rw['tick']} {rw['dv']:.0f}) {l0:+.2f}/{l1:+.2f}")
                else:
                    cells.append(f"{vn} {mission(vn, ow, rw, a.descent, 0.0, boil)[0][-1]['left']:+.2f}")
            print(f"  t{ow['tick']} tof {ow['tof']:.3f} h {ow['dv']:.0f} m/s: " + "; ".join(cells))
        print()

    pick = [r for r in fwd if r["dv"] <= min(maxdv, a.pick_dv * 1000.0)]
    if pick:
        nxt = pick[0]
        cargo = dict(kv.split("=") for kv in a.cargo.split(",")) if a.cargo else None
        cargo = {k: float(v) for k, v in cargo.items()} if cargo else None
        kits = a.kits.split(",") if a.kits else None
        act = transit_action(a.assembly, a.to, nxt["tof"], cargo, kits)
        print(f"ACTION for the next window <= {a.pick_dv} km/s, t{nxt['tick']} tof {nxt['tof']} h {nxt['dv']:.0f} m/s (post while the server tick is {nxt['tick'] - 1}; it executes at the "
              f"{nxt['tick']} boundary):")
        print(json.dumps({"actions": [act], "idempotency_key": f"moon-xfer-{a.frm}-{a.to}-t{nxt['tick']}"}))
        if a.to == "llo_depot":
            n1, n2 = landing_actions(a.assembly)
            print("Landing from llo_depot (after a powered_descent program is bound), either form:")
            print("  " + json.dumps(n1))
            print("  " + json.dumps(n2))
            print("Bind first: " + json.dumps({"kind": "bind_flight_software", "assembly_id": a.assembly,
                                               "phase": "powered_descent", "program_id": "<gnc-* moon descent>"}))
        print("Flight phases: the orbital departure and the capture are impulsive patched-conic burns (no RK4 phase, "
              "no program; A). powered_descent needs a bound program; orbital_docking only for dock_assemblies; "
              "an Earth-surface launch needs ascent; atmospheric_reentry only to land on Earth. Off-Earth industry "
              "(rig) needs bind_site_autonomy.")


if __name__ == "__main__":
    main()
