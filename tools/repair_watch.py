"""Keep stations repaired: when a station's health drops to <= THRESH, send one
repair_assembly (free: uses co-located structural_parts + a fabricator at the node;
live t1519: +25 % health for 1.06 t parts). Reads our DB only; one action per repair."""
import json, os, sqlite3, time
from control.client import CompanyClient

DB = "spacerace.db"
THRESH = 0.96          # revenue is exactly proportional to health and parts used are linear in health restored (compute_costdown.md), so repair early
COOLDOWN_TICKS = 4
LOG = "runs/swarm/repair_watch.log"

def latest():
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        row = c.execute("select tick,payload_json from stream_packets where kind='telemetry_pulse' order by tick desc limit 1").fetchone()
    finally:
        c.close()
    return (row[0], json.loads(row[1])) if row else (None, None)

def main():
    client = CompanyClient(os.environ["SPACERACE_API_URL"], os.environ["SPACERACE_API_TOKEN"])
    last = {}
    while True:
        try:
            tick, p = latest()
            for a in (p or {}).get("assemblies", []):
                h, aid = a.get("health"), a.get("assembly_id")
                if h is None or a.get("in_transit") or str(a.get("node_id", "")).startswith("earth_"):
                    continue
                if "station" not in str(a.get("label", "")):
                    continue
                if 0.05 < h <= THRESH and tick - last.get(aid, -999) >= COOLDOWN_TICKS:
                    r = client.submit_actions(f"repair:{aid}:{tick}", [{"kind": "repair_assembly", "assembly_id": aid}])
                    last[aid] = tick
                    with open(LOG, "a") as f:
                        f.write(f"t={tick} repair {aid} health={h} -> {r.get('ok')}\n")
        except Exception as exc:  # keep running; log and retry next cycle
            with open(LOG, "a") as f:
                f.write(f"error {type(exc).__name__}: {exc}\n")
        time.sleep(6)

if __name__ == "__main__":
    main()
