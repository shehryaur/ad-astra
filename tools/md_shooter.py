"""Ship refined metal from the lunar mine to llo_depot with the rig's mass driver (verified t5308: 700 kWh per tonne,
0 propellant, arrives 2 ticks later). Fires ONLY in daylight at the site and with a full battery, because the rig needs
~2,700 of its 2,870 kWh to survive the 41-tick night (sunrises observed/derived: 5337, 5419, ... every 82 ticks)."""
import time
from tools import resupply_watch as rw
RIG, SITE, DEST = "asm-44946", "site:moon:18.0:-27.0", "llo_depot"
LOG = "runs/swarm/mining/md_shooter.log"
def log(m): open(LOG, "a").write(time.strftime("%H:%M:%S ") + m + "\n")
log("shooter started")
while True:
    try:
        d = rw.get("/v1/company/telemetry"); t = d["tick"]
        a = d["assemblies"].get(RIG, {}); batt = a.get("battery_kwh") or 0.0
        stock = (d["inventories"].get(SITE) or {}).get("refined_rare", 0.0)
        phase = (t - 5337) % 82
        lit = 2 <= phase <= 33
        if lit and batt >= 2500 and stock >= 0.5 and a.get("health", 0) > 0.3:
            q = round(min(stock - 0.05, 1.2), 2)
            rw.client.submit_actions(f"md:{t}", [{"kind": "fire_mass_driver", "assembly_id": RIG, "destination_node": DEST, "cargo": {"refined_rare": q}}])
            log(f"t={t} fired {q} t (stock {stock:.2f}, batt {batt:.0f}); llo_depot has {(d['inventories'].get(DEST) or {}).get('refined_rare', 0):.2f}")
        elif t % 10 == 0:
            log(f"t={t} hold: lit={lit} phase={phase} batt={batt:.0f} stock={stock:.2f} health={a.get('health')} llo={(d['inventories'].get(DEST) or {}).get('refined_rare', 0):.2f}")
    except Exception as e:
        log(f"error {type(e).__name__}: {e}")
    time.sleep(4)
