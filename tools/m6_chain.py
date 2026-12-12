"""m4: packed lander at leo_return (see m4_plan.md).
Propellant waves of parallel lifter_x2 flights go to node inventory (LOX first, LH2 last); the lander kit flies in the
LAST wave, is deployed + site-bound + refuelled (ratio-restoring) + residuals in its arrival tick, then departs at the window
with the rig kit. Launchers are kept alive for their residual and scrapped after the transfer.
uv run -q python runs/swarm/mining/m4_chain.py --dep 4746 --tof 104.537 --waves ..."""
import argparse, json, math, re, sys, time
sys.path.insert(0, ".")
from tools import moon_ops as mo

LOG3 = "runs/swarm/mining/m3_flight.log"
LABEL = "lander-m6"
R = 0.857 / 0.143
CAP = 176.0
ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--dep", type=int, default=4593)
ap.add_argument("--tof", type=float, default=187.436)
ap.add_argument("--waves", default='[[{"lox":23.15},{"lox":23.15},{"lox":23.15}],[{"lox":23.15},{"lox":23.15}],[{"KIT":1,"lh2":5.55},{"lox":9.15,"lh2":14.0}]]')
ap.add_argument("--from-wave", type=int, default=0)
ap.add_argument("--attempt", type=int, default=0)
ap.add_argument("--max-par", type=int, default=3)
ap.add_argument("--node", default="leo_return")
ap.add_argument("--az", type=float, default=42.669)
ap.add_argument("--ascent", default="ascent_hl")
ap.add_argument("--lifter-bp", default="bp-38376")
ap.add_argument("--fuel", default='{"lox": 414.0, "lch4": 90.2, "lh2": 15.7}', help="launcher refuel")
ap.add_argument("--buy", default='{"lox": 417.0, "lch4": 91.0, "lh2": 16.5}', help="launcher propellant purchase")
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--fuelled", default="[]", help="launcher asm ids already fuelled+bound at the pad (buy only their cargo)")
ap.add_argument("--skip-buy", default="[]", help="commodities not to buy for launcher fuel (pad has them)")
A = ap.parse_args()
ops = mo.Ops("m6", dry_run=A.dry_run, attempt=A.attempt, step="w")
DRY = A.dry_run


def L(msg):
    line = time.strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    if not DRY:
        open(LOG3, "a").write(line + "\n")
        if any(k in msg for k in ("wave", "FINAL", "READY", "DEPART", "ABORT", "holding", "kit")):
            open("runs/swarm/mining/STATUS.txt", "w").write(line + "\n")


def T():
    return 0 if DRY else mo.tick()


def telem():
    if DRY:
        return {"assemblies": {}, "inventories": {A.node: {"lox": 120, "lh2": 21}}}
    from tools import resupply_watch as rw
    d = rw.get("/v1/company/telemetry")
    json.dump(d, open("runs/swarm/mining/m3_telem_last.json", "w"))
    return d


def submit(sub, acts, exp, to=12):
    return ops.submit(sub, acts, exp, timeout_ticks=to, soft=True)


def wave(i, flights):
    """Build, fuel, launch len(flights) lifters in parallel; returns [(launcher, cargo)]."""
    fresh = [(j, f) for j, f in enumerate(flights) if not f.get("ASM")]
    labels = [f"lifter-m4-w{i}-{j}" for j, _ in fresh]
    built = {}
    if fresh:
        acts = [{"kind": "build_assembly", "blueprint_id": A.lifter_bp, "node_id": mo.PAD, "label": lb} for lb in labels]
        exp = [mo.Expect(lb, rf"built '{lb}' \((asm-\d+)\)", [lb]) for lb in labels]
        r = submit(f"w{i}-build", acts, exp)
        for (j, _), lb in zip(fresh, labels):
            h = r.get(lb) or {}
            if "summary" in h:
                built[j] = re.search(r"\((asm-\d+)\)", h["summary"]).group(1)
            elif DRY:
                built[j] = f"<{lb}>"
            else:
                L(f"  w{i} build {lb} FAILED: {h}")
    asms, kept = [], []
    for j, f in enumerate(flights):
        a = f.get("ASM") or built.get(j)
        if a:
            asms.append(a); kept.append({k: v for k, v in f.items() if k != "ASM"})
    flights = kept
    fl = list(zip(asms, flights))
    skip = set(json.loads(A.fuelled))
    buys = {}
    for _, c in fl:
        if _ not in json.loads(A.fuelled):
            for k, v in json.loads(A.buy).items():
                if k not in json.loads(A.skip_buy):
                    buys[k] = buys.get(k, 0.0) + v
        for k, v in c.items():
            if k != "KIT":
                buys[k] = buys.get(k, 0.0) + v
    acts, exp = [], []
    for c, t in buys.items():   # server: single spot trade volume cannot exceed 500 t
        nch = int(math.ceil(t / 480.0))
        for q_ in range(nch):
            acts.append({"kind": "spot_trade", "node_id": mo.PAD, "commodity": c, "delta_tonnes": round(t / nch, 2)})
            exp.append(mo.Expect(f"buy {c} {q_}", rf"bought [\d.]+t {c} at", ["volume cannot exceed"]))
    for a, _ in fl:
        if a in skip:
            continue
        acts += [{"kind": "refuel_assembly", "assembly_id": a, **{f"{k}_tonnes": v for k, v in json.loads(A.fuel).items()}},
                 {"kind": "bind_flight_software", "assembly_id": a, "phase": "ascent", "program_id": A.ascent}]
        exp += [mo.Expect(f"refuel {a}", rf"refueled {a} at", [a]), mo.Expect(f"bind {a}", rf"bound Ascent GNC '{A.ascent}'.*{a}", [a])]
    try:
        r = submit(f"w{i}-prep", acts, exp, to=6)
    except mo.Abort as e:
        L(f"  w{i} prep: {str(e)[:300]} (continuing; refuels decide)")
        r = {}
    if any(f"refuel {a}" in r and not (r.get(f"refuel {a}") or {}).get("summary") for a, _ in fl) and not DRY:
        L(f"  w{i} refuel not confirmed for some launchers: {[(k, v) for k, v in r.items() if k.startswith('refuel')]}")
    bad = [k for k, v in r.items() if v and "fail" in v]
    if bad:
        L(f"  w{i} prep failures: {[(k, r[k]['fail'][:150]) for k in bad]}")
    pending = list(fl)
    done = []
    for att in range(8):
        if not DRY:
            for _ in range(400):
                if mo.latest_pulse().get("home_weather", {}).get("clearance") == "clear":
                    break
                time.sleep(mo.TICK_S)
        acts, exp = [], []
        for a, c in pending:
            act = {"kind": "launch_transit", "assembly_id": a, "destination_node": A.node, "launch_azimuth_deg": A.az}
            cg = {k: round(v, 2) for k, v in c.items() if k != "KIT" and v > 0}
            if cg:
                act["cargo"] = cg
            if c.get("KIT"):  # "lander" or "rig"
                act["kits"] = [ops.get(f"{c['KIT']}_kit")]
            acts.append(act)
            exp += [mo.Expect(f"orbit {a}", rf"ORBIT ACHIEVED", [a, "SCRUB", "RUD"], pred=lambda d, a=a: True),
                    mo.Expect(f"arr {a}", rf"{a} arrived at {A.node}", [a], kinds=("event",))]
        # orbit receipts don't name the asm reliably: match arrivals per asm; orbit expects are best-effort
        exp = [e for e in exp if e.name.startswith("arr")] + [mo.Expect("orbit-any", r"ORBIT ACHIEVED", ["SCRUB", "RUD"])]
        r = submit(f"w{i}-launch{att}", acts, exp, to=30)
        nxt = []
        for a, c in pending:
            h = r.get(f"arr {a}") or {}
            if "summary" in h or DRY:
                done.append((a, c))
            else:
                nxt.append((a, c))
                L(f"  w{i} {a} not arrived: {h}")
        pending = nxt
        if not pending:
            break
        L(f"  w{i}: retrying launch for {[a for a, _ in pending]}")
    L(f"t{T()} wave {i} arrived: {[(a, c) for a, c in done]}")
    return done


def ratio_refuel(Lx, H, I_lox, I_lh2, room):
    lh2 = max(0.0, I_lh2)
    lox = R * (H + lh2) - Lx
    if lox > I_lox:
        lox = I_lox
        lh2 = max(0.0, (Lx + lox) / R - H)
    lox = max(0.0, lox)
    tot = lox + lh2
    if tot > room and tot > 0:
        lox, lh2 = lox * room / tot, lh2 * room / tot
    return math.floor(lox * 100) / 100 - 0.01, math.floor(lh2 * 1000) / 1000 - 0.001


def final(launchers):
    """Lander arrival tick: deploy, bind site, policy, refuel mixed from node, residual transfers (asm id after deploy)."""
    d = telem()
    inv = (d.get("inventories") or {}).get(A.node, {})
    resid = 0.0
    for a in launchers:
        x = (d.get("assemblies") or {}).get(a, {})
        resid += 0.0
    lox, lh2 = ratio_refuel(0.0, 0.0, inv.get("lox", 0.0), inv.get("lh2", 0.0), CAP - resid - 1.0)
    kit = ops.get("lander_kit")
    acts = [{"kind": "deploy_kit", "kit_id": kit, "label": LABEL},
            {"kind": "bind_site_autonomy", "assembly_id": LABEL, "program_id": "site_pathfinder_v1"},
            {"kind": "set_policy", "assembly_id": LABEL, "duty_cycle": 1.0, "enabled": True},
            {"kind": "refuel_assembly", "assembly_id": LABEL, "lox_tonnes": round(lox, 2), "lh2_tonnes": round(lh2, 3)}]
    exp = [mo.Expect("deploy", rf"deployed kit {kit} as '{LABEL}' \((asm-\d+)\)", [kit]),
           mo.Expect("bind site", r"bound Edge Site Autonomy 'site_pathfinder_v1'", [LABEL, "site_pathfinder_v1"]),
           mo.Expect("policy", r"updated policy on", [LABEL]),
           mo.Expect("refuel", r"refueled \S+ at " + A.node, [LABEL, "LOX:Fuel", f"at '{A.node}'"])]
    L(f"t{T()} FINAL: node inv lox {inv.get('lox', 0):.2f} lh2 {inv.get('lh2', 0):.3f}; refuel {lox:.2f}/{lh2:.3f}; launcher residual ≈ {resid:.2f}")
    r = submit("final-arrive", acts, exp, to=10)
    for k, v in r.items():
        L(f"  final {k}: {(v or {}).get('summary', (v or {}).get('fail', 'n/a'))[:200]}")
    h = r.get("deploy") or {}
    if "summary" not in h and not DRY:
        raise mo.Abort(f"lander deploy failed: {h}")
    asm = re.search(r"\((asm-\d+)\)", h["summary"]).group(1) if not DRY else "<lander>"
    ops.put(lander_asm=asm)
    retry = []
    for x, nm in zip(acts[1:], ["bind site", "policy", "refuel"]):
        if "fail" in (r.get(nm) or {}) and nm != "refuel":
            retry.append(dict(x, assembly_id=asm))
    if retry:
        r2 = submit("final-rebind", retry, [mo.Expect("bind site", r"bound Edge Site Autonomy", [asm]), mo.Expect("policy", r"updated policy", [asm])][:len(retry)], to=8)
        L(f"  rebind by asm: {r2}")
    # residuals + descent bind (mixed residual transfers proven)
    acts, exp = [], []
    d = telem()
    acts.append({"kind": "bind_flight_software", "assembly_id": asm, "phase": "powered_descent", "program_id": "moon_descent_v1"})
    exp.append(mo.Expect("bind descent", rf"bound \w+ GNC 'moon_descent_v1'.*{asm}", [asm, "moon_descent_v1"]))
    if "fail" in (r.get("refuel") or {}):
        s = (d.get("assemblies") or {}).get(asm, {})
        inv = (d.get("inventories") or {}).get(A.node, {})
        lox, lh2 = ratio_refuel(s.get("fuel_lox_t") or 0, s.get("fuel_lh2_t") or 0, inv.get("lox", 0), inv.get("lh2", 0), CAP - 1 - resid)
        acts.insert(0, {"kind": "refuel_assembly", "assembly_id": asm, "lox_tonnes": round(lox, 2), "lh2_tonnes": round(lh2, 3)})
        exp.insert(0, mo.Expect("refuel2", r"refueled \S+ at " + A.node, [asm, "LOX:Fuel"]))
    try:
        r = submit("final-resid", acts, exp, to=6)
    except mo.Abort as e:
        L(f"  final-resid: {str(e)[:200]} (continuing to depart)"); r = {}
    for k, v in r.items():
        L(f"  final {k}: {(v or {}).get('summary', (v or {}).get('fail', 'n/a'))[:200]}")
    sc = [{"kind": "scrap_assembly", "assembly_id": a} for a in launchers]
    if sc:
        try:
            r = submit("final-scrap", sc, [mo.Expect(f"scrap {a}", rf"scrapped '.*' \({a}\)", [a]) for a in launchers], to=4)
        except mo.Abort as e:
            L(f"  final-scrap: {str(e)[:160]} (continuing)")
    d = telem()
    s = (d.get("assemblies") or {}).get(asm, {})
    lo, lh = s.get("fuel_lox_t") or 0, s.get("fuel_lh2_t") or 0
    L(f"t{T()} LANDER READY {asm}: LOX {lo:.2f} LH2 {lh:.3f} usable {min(lo / 0.857, lh / 0.143) if lh else 0:.1f} health {s.get('health')} bus {(s.get('hardware') or {}).get('bus_temp_k')}")
    return asm


def main():
    if not ops.state.get("rig_kit"):
        mo.build_kit(ops, "rig", "rig-kit-m4")
        L(f"rig kit {ops.state.get('rig_kit')}")
    if A.start and not DRY:
        L(f"holding until t{A.start}")
        while T() < A.start:
            time.sleep(1)
    if not ops.state.get("lander_kit"):
        mo.build_kit(ops, "lander", "lander-kit-m4")
        L(f"lander kit {ops.state.get('lander_kit')}")
    waves = json.loads(A.waves)
    alive = ops.state.get("alive_launchers", [])
    for i, w in enumerate(waves):
        if i < A.from_wave:
            continue
        last = i == len(waves) - 1
        if last and not DRY and T() < A.dep - 10:
            L(f"last wave (lander kit): holding until t{A.dep - 10}")
            while T() < A.dep - 10:
                time.sleep(mo.TICK_S / 2)
        L(f"t{T()} wave {i} start: {w}")
        done = []
        for k in range(0, len(w), A.max_par):
            done += wave(f"{i}{k}" if k else i, w[k:k + A.max_par])
        alive += [a for a, _ in done]
        ops.put(alive_launchers=alive)
        if not last:
            # launchers older than ~15 ticks: scrap now (they will not survive the storm long enough)
            pass
    asm = final(alive)
    ops.put(alive_launchers=[])
    if DRY:
        return
    act = {"kind": "launch_transit", "assembly_id": asm, "destination_node": mo.LLO, "tof_hours": A.tof, "transfer_mode": "lambert", "kits": [ops.get("rig_kit")]}
    json.dump({"action": act, "depart_tick": A.dep}, open("runs/swarm/mining/depart_m6.json", "w"))
    L(f"t{T()} depart file written (dep {A.dep}); waiting for t{A.dep - 1}")
    while T() < A.dep - 1:
        time.sleep(mo.TICK_S / 3)
    try:
        r = submit(f"depart-{A.dep}", [act], [mo.Expect("transit", rf"{asm}|trn-", [asm, "kit"])], to=10)
    except mo.Abort as e:
        r = str(e)[:300]
    L(f"t{T()} DEPART: {r}")


if __name__ == "__main__":
    try:
        main()
    except mo.Abort as e:
        L(f"ABORT: {e}")
        sys.exit(2)
