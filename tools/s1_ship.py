"""s1: first shipment hardware. A tug (haul_tug_h45) carries a packed return capsule (ret_cap_v3 bp-42676) and the capsule's
methalox from leo_freeflyer to llo_depot. Two parallel lifter_x2, tug filled ratio-correct in the arrival tick, depart DEP.
uv run -q python runs/swarm/mining/s1_ship.py DEP TOF START"""
import json, math, re, sys, time
DEP, TOF, START = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
sys.argv = ["m6", "--node", "leo_freeflyer", "--az", "73.691", "--ascent", "ascent_x4", "--dep", str(DEP), "--attempt", "9", "--max-par", "4"]
sys.path.insert(0, "runs/swarm/mining"); sys.path.insert(0, ".")
import m6_chain as m4
from tools import moon_ops as mo
from tools import resupply_watch as rw
ops = m4.ops
TUG = "tug-s1"
def L(m):
    m4.L(m); open("runs/swarm/mining/STATUS.txt", "w").write(time.strftime("%H:%M:%S ") + "SHIP s1: " + m[:400] + "\n")
def tel():
    return rw.get("/v1/company/telemetry")
def fu(d, a):
    x = (d.get("assemblies") or {}).get(a, {}); return (x.get("fuel_lox_t") or 0.0), (x.get("fuel_lh2_t") or 0.0), x.get("health")
def show(r):
    return "; ".join(f"{k}: {(v or {}).get('summary', (v or {}).get('fail', 'n/a'))[:110]}" for k, v in r.items())
ops.state.pop("tugh_kit", None)
mo.build_kit(ops, "tugh", "tug-kit-s1")
t0 = rw.tick()
rw.client.submit_actions(f"s1:capkit:{t0}", [{"kind": "build_assembly", "blueprint_id": "bp-42676", "node_id": rw.PAD, "packed": True, "insured": True, "label": "retcap-1"}])
k = rw.receipt(t0, "%retcap-1%")
if not (k and k.get("ok") and k.get("created_id")):
    L(f"capsule kit build failed: {k}"); sys.exit(2)
ops.put(cap_kit=k["created_id"])
L(f"t{mo.tick()} kits: tug {ops.state.get('tugh_kit')} capsule {k['created_id']}; holding to t{START}")
while mo.tick() < START:
    time.sleep(0.5)
done = m4.wave("s1", [{"KIT": "tugh", "lox": 12.6, "lh2": 2.1}, {"KIT": "cap", "lox": 13.2, "lh2": 2.2, "lch4": 0.9}])
launchers = [a for a, _ in done]
d = tel(); kit = ops.get("tugh_kit")
acts = [{"kind": "deploy_kit", "kit_id": kit, "label": TUG},
        {"kind": "bind_site_autonomy", "assembly_id": TUG, "program_id": "site_pathfinder_v1"},
        {"kind": "set_policy", "assembly_id": TUG, "duty_cycle": 1.0, "enabled": True}]
exp = [mo.Expect("deploy", rf"deployed kit {kit} as '{TUG}' \((asm-\d+)\)", [kit]),
       mo.Expect("bind", r"bound Edge Site Autonomy 'site_pathfinder_v1'", [TUG]), mo.Expect("policy", r"updated policy", [TUG])]
for a in launchers:
    lo, lh, _ = fu(d, a)
    acts.append({"kind": "transfer_propellant", "from_assembly_id": a, "to_assembly_id": TUG, "lox_tonnes": math.floor(lo * 97) / 100, "lh2_tonnes": math.floor(lh * 97) / 100})
    exp.append(mo.Expect(f"tr {a}", rf"transferred .* from {a} ", [a]))
try:
    r = m4.submit("s1-arrive", acts, exp, to=6)
except mo.Abort as e:
    r = {}; L(f"arrive batch: {str(e)[:300]}")
L(f"t{mo.tick()} tug arrive: {show(r)}")
m = re.search(r"\((asm-\d+)\)", (r.get("deploy") or {}).get("summary", ""))
if not m:
    rows = mo.q("select payload_json from stream_packets where kind='action_receipt' and payload_json like ? order by tick desc limit 1", (f"%deployed kit {kit}%",))
    m = re.search(r"\((asm-\d+)\)", rows[0][0]) if rows else None
tug = m.group(1); ops.put(tug_s1_asm=tug)
time.sleep(2.5)
d = tel(); tl, th, hh = fu(d, tug); inv = (d.get("inventories") or {}).get("leo_freeflyer", {})
lox, lh2 = m4.ratio_refuel(tl, th, max(0.0, inv.get("lox", 0.0) - 3.4), inv.get("lh2", 0.0), 45.0 - tl - th - 0.2)
L(f"t{mo.tick()} tug onboard {tl:.2f}/{th:.3f} health {hh}; node lox {inv.get('lox',0):.2f} lh2 {inv.get('lh2',0):.2f} lch4 {inv.get('lch4',0):.2f}; refuel {lox:.2f}/{lh2:.3f}")
try:
    r = m4.submit("s1-refuel", [{"kind": "refuel_assembly", "assembly_id": tug, "lox_tonnes": round(lox, 2), "lh2_tonnes": round(lh2, 3)}] +
                  [{"kind": "scrap_assembly", "assembly_id": a} for a in launchers],
                  [mo.Expect("refuel", r"refueled \S+ at leo_freeflyer", [tug, "LOX:Fuel"])], to=6)
except mo.Abort as e:
    r = {}; L(f"refuel batch: {str(e)[:300]}")
L(f"t{mo.tick()} tug refuel: {show(r)}")
while mo.tick() < DEP - 1:
    time.sleep(0.4)
d = tel(); inv = (d.get("inventories") or {}).get("leo_freeflyer", {}); tl, th, hh = fu(d, tug)
cg = {"lox": min(3.12, math.floor(inv.get("lox", 0.0) * 97) / 100), "lch4": min(0.88, math.floor(inv.get("lch4", 0.0) * 97) / 100)}
act = {"kind": "launch_transit", "assembly_id": tug, "destination_node": "llo_depot", "tof_hours": TOF, "transfer_mode": "lambert", "kits": [ops.get("cap_kit")], "cargo": cg}
L(f"t{mo.tick()} depart tug {tl:.2f}/{th:.3f} health {hh} kits {act['kits']} cargo {cg}")
try:
    r = m4.submit("s1-depart", [act], [mo.Expect("transit", rf"{tug}", [tug])], to=6)
except mo.Abort as e:
    r = {"transit": {"fail": str(e)[:300]}}
if "summary" not in (r.get("transit") or {}):
    L(f"depart refused/unknown: {r}; retry without cargo")
    act.pop("cargo")
    try:
        r = m4.submit("s1-depart2", [act], [mo.Expect("transit", rf"{tug}", [tug])], to=6)
    except mo.Abort as e:
        r = {"transit": {"fail": str(e)[:300]}}
L(f"t{mo.tick()} tug depart: {show(r)}")
