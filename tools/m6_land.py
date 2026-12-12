"""m6: the tick the lander arrives at llo_depot, read its real fuel; if the fixed-mixture delta-v is >= 1,950 m/s land at once
at (18,-27) with the rig kit, then deploy the rig, bind site_mine_v1 and set the mining policy. No parking, no top-up."""
import json, math, subprocess, sys, time
sys.path.insert(0, ".")
from tools import moon_ops as mo
from tools import resupply_watch as rw
LOG3 = "runs/swarm/mining/m3_flight.log"
def L(m):
    line = time.strftime("%H:%M:%S ") + m; open(LOG3, "a").write(line + "\n"); open("runs/swarm/mining/STATUS.txt", "w").write(line[:500] + "\n")
asm = None
while True:
    try:
        asm = json.load(open("runs/swarm/mining/D_state_m6.json")).get("lander_asm")
    except Exception:
        asm = None
    if asm and mo.q("select 1 from stream_packets where kind='event' and payload_json like ?", (f"%{asm} arrived at llo_depot%",)):
        break
    time.sleep(1)
d = rw.get("/v1/company/telemetry"); a = d["assemblies"].get(asm, {})
lo, lh, h = a.get("fuel_lox_t") or 0.0, a.get("fuel_lh2_t") or 0.0, a.get("health")
u = min(lo / 0.857, lh / 0.143); m0 = 17.6 + 22.6 + lo + lh
dv = 4640 * math.log(m0 / (m0 - u)) if u > 0 else 0
L(f"m6: t{d['tick']} {asm} at llo_depot LOX {lo:.2f} LH2 {lh:.3f} usable {u:.1f} t dv {dv:.0f} m/s health {h}")
if dv < 1950:
    L(f"m6: dv {dv:.0f} < 1950: NOT landing (lander parked at llo_depot with the rig)"); sys.exit(1)
r = subprocess.run(["uv", "run", "-q", "python", "-m", "tools.moon_ops", "--tag", "m6", "land", "--who", "lander", "--kits", "rig", "--lat", "18.0", "--lon", "-27.0"], capture_output=True, text=True)
L("m6 land: " + " | ".join(l for l in (r.stdout + r.stderr).splitlines() if " ok " in l or "ABORT" in l or "FAIL" in l or "RUD" in l)[-900:])
if r.returncode != 0:
    L("m6: LAND STEP FAILED; not deploying"); sys.exit(2)
r = subprocess.run(["uv", "run", "-q", "python", "-m", "tools.moon_ops", "--tag", "m6", "rig-deploy"], capture_output=True, text=True)
L("m6 rig-deploy: " + " | ".join(l for l in (r.stdout + r.stderr).splitlines() if " ok " in l or "ABORT" in l or "FAIL" in l)[-900:])
