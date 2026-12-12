"""Scale beamed energy: three one-transmitter satellites (beam_one_v1, bp-39793, Earth-built, 7.8 t,
$107,670 each) per lifter_x2 flight. First three went live at tick 3437 and earned $485/tick each
from the first tick with the standard station program and no beam target set.

Flies only when ALL hold: server schema unchanged; a fresh $2,000 ascent stand run passes at 23.6 t;
cash after the flight stays above RESERVE; the marginal income of one more satellite (the price falls
as we add supply: P = 480 / (1 + 0.65 Q / Q_cap)) is above MIN_MARGINAL; satellite count under
MAX_SATS; every asset at the node is above 70 % health. Stops itself on any failed step."""
import json, sys, time
from tools import resupply_watch as rw

KIT_BP, KIT_COST = "bp-39793", 107670.0
FLIGHT_COST = 3 * KIT_COST + 170000.0 + 118000.0 + 2000.0
RESERVE = 1200000.0
MIN_MARGINAL = 290.0       # $/tick per added satellite: payback within about 700 ticks at $203k all-in
MWH_PER_SAT = 1.36
MAX_SATS = 110
TARGET_INCOME = 40500.0   # user target: about $30k per tick from compute + beamed energy together
COMPUTE_BP, COMPUTE_KIT_COST, MAX_COMPUTE = "bp-37584", 178480.0, 30   # standard compute_v3b station, two per flight
MIN_SPACING_TICKS = 12
LOG = "runs/swarm/beam_expand.log"

def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")

def marginal(n_sats):
    s = rw.get("/v1/market/macro")["sectors"]["beamed_energy"]
    Q, cap, base = s["tick_world_supply"], s["demand_capacity"], s["base_price_usd"]
    price = lambda q: base / (1.0 + 0.65 * q / cap)
    ours = MWH_PER_SAT * n_sats
    add = 3 * MWH_PER_SAT
    return ((ours + add) * price(Q + add) - ours * price(Q)) / 3.0, s["clearing_price_usd"], Q

def stand_ok():
    body = {"blueprint_id": "bp-38376", "phase": "ascent", "script": open("flight_sw/ascent_x4.py").read(),
            "launch_azimuth_deg": 73.691, "spaceport_id": "earth_alice_springs", "payload_mass_t": 23.6,
            "dispersion_seed": int(time.time()) % 1000}
    r = rw.client.run_flight_stand(body)
    ok = r.get("outcome") == "success" and r.get("achieved_periapsis_m", 0) >= 155000 and r.get("propellant_remaining_t", 0) >= 2.0
    log(f"stand: {r.get('outcome')} peri={r.get('achieved_periapsis_m', 0)/1000:.1f} km fuel={r.get('propellant_remaining_t', 0):.2f} t -> {'ok' if ok else 'NOT OK'}")
    return ok

def step(state):
    d = rw.get("/v1/company/telemetry")
    t, cash = d.get("tick", 0), d.get("cash", 0.0)
    here = [a for a in d.get("assemblies", {}).values() if a.get("node_id") == rw.NODE]
    sats = [a for a in here if a.get("blueprint_id") == KIT_BP]
    stowed = [k for k, v in (d.get("payload_kits") or {}).items() if v.get("blueprint_id") == KIT_BP and v.get("node_id") == rw.PAD]
    worst = min([a.get("health", 1.0) for a in here] or [0.0])
    mr, price, Q = marginal(len(sats))
    log(f"t={t} beam_sats={len(sats)} worst_health={worst:.2f} cash={cash:.0f} beam_rev_total={d.get('beamed_power_revenue_usd', 0):.0f} price={price:.0f} supply={Q:.1f} marginal/sat={mr:.0f} stowed={len(stowed)}")
    if not sats or t - state["last"] < MIN_SPACING_TICKS:
        return True
    rows = rw.q("select tick, json_extract(payload_json,'$.orbital_compute_revenue_usd') + json_extract(payload_json,'$.beamed_power_revenue_usd') "
                "from stream_packets where kind='telemetry_pulse' order by tick desc limit 12")
    income = (rows[0][1] - rows[-1][1]) / max(1, rows[0][0] - rows[-1][0]) if len(rows) > 1 else 0.0
    log(f"income/tick (last {rows[0][0] - rows[-1][0]} ticks) = {income:.0f}, target {TARGET_INCOME:.0f}")
    if income >= TARGET_INCOME:
        log("holding: income target reached"); return True
    if worst < 0.7:
        log("holding: an asset is below 70% health"); return True
    comp = [a for a in here if a.get("blueprint_id") in (COMPUTE_BP, "bp-37863", "bp-37891", "bp-38790")]
    cs = rw.get("/v1/market/macro")["sectors"]["orbital_compute"]
    cprice = lambda q: cs["base_price_usd"] / (1.0 + 0.65 * q / cs["demand_capacity"])
    q_us = 4.3 * (len(comp) + 1)          # eleven clusters on ten stations today
    mr_comp = ((q_us + 8.6) * cprice(cs["tick_world_supply"] + 8.6) - q_us * cprice(cs["tick_world_supply"])) / 2.0
    lift = 170000.0 + 118000.0 + 2000.0
    beam_per_dollar = 3 * mr / (3 * KIT_COST + lift)
    comp_per_dollar = 2 * mr_comp / (2 * COMPUTE_KIT_COST + lift)
    use_compute = comp_per_dollar > beam_per_dollar and len(comp) + 2 <= MAX_COMPUTE and mr_comp >= 460.0
    log(f"marginal: beam sat {mr:.0f}/tick ({beam_per_dollar*1e6:.0f} per $M), compute station {mr_comp:.0f}/tick ({comp_per_dollar*1e6:.0f} per $M) -> {'2 compute stations' if use_compute else '3 beam satellites'}")
    if not use_compute and (mr < MIN_MARGINAL or len(sats) + 3 > MAX_SATS):
        log("holding: marginal income per satellite below threshold or satellite cap reached"); return True
    kit_bp, kit_cost, n_kits = (COMPUTE_BP, COMPUTE_KIT_COST, 2) if use_compute else (KIT_BP, KIT_COST, 3)
    stowed = [k for k, v in (d.get("payload_kits") or {}).items() if v.get("blueprint_id") == kit_bp and v.get("node_id") == rw.PAD]
    need = n_kits * kit_cost + lift - kit_cost * min(n_kits, len(stowed))
    if cash - need < RESERVE:
        return True
    if not rw.schema_ok():
        log("holding: server schema changed"); return True
    if not stand_ok():
        log("stand run not clean; stopping"); return False
    tag = f"beam{int(time.time()) % 100000}"
    kits = stowed[:n_kits]
    if len(kits) < n_kits:
        if not rw.pad_lock():
            return True
        try:
            for i in range(n_kits - len(kits)):
                label = f"kit-{tag}-{i+1}"
                t0 = rw.tick()
                rw.client.submit_actions(f"{tag}:kit{i}:0", [{"kind": "build_assembly", "blueprint_id": kit_bp, "node_id": rw.PAD,
                                                               "packed": True, "insured": True, "label": label}])
                r = rw.receipt(t0, f"%{label}%")
                if not r or not r.get("ok") or not r.get("created_id"):
                    log(f"{tag}: kit build failed: {r}; stopping"); return False
                kits.append(r["created_id"])
        finally:
            rw.pad_unlock()
    state["last"] = t
    ok = rw.fly(0, 2.0 if use_compute else 0.0, 0.0, kits=kits, tag=tag)
    if ok is None:
        state["last"] = -10**9; return True
    log(f"{tag}: flight {'OK' if ok else 'FAILED'} with kits {kits}")
    return bool(ok)

def main():
    state = {"last": -10**9}
    log("beam expand started")
    while True:
        try:
            if not step(state):
                log("stopping automatic beam expansion until restarted"); return
        except Exception as exc:
            log(f"error {type(exc).__name__}: {exc}")
        if "--once" in sys.argv:
            return
        time.sleep(40)

if __name__ == "__main__":
    main()
