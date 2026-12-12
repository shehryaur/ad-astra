"""Automatic repair-parts resupply for the leo_freeflyer station cluster.

Every ~20 ticks: read node inventory from the (free, 6 per 8 ticks) compact telemetry pull.
When structural_parts + parts makeable from metals on hand < LOW_T, fly one lifter_x2
(bp-38376, stand-qualified at 23.6 t on server v18.3, flown twice) carrying silicon
(to turn scrap metals into parts on the fabricator stations) and structural_parts,
then scrap the launcher at the node (+~12.7 t parts, +19 t metals).

Guards: server schema version and flight telem keys must match the ones the ascent
program was qualified on; cash floor; clear weather only; min spacing; max flights;
every step must return an ok receipt or the flight is abandoned and logged."""
import json, os, sqlite3, sys, time
import httpx
from control.client import CompanyClient

DB = "spacerace.db"
LOG = "runs/swarm/resupply_watch.log"
NODE, PAD = "leo_freeflyer", "earth_alice_springs"
LIFTER_BP = "bp-38376"
LOW_T = 30.0            # resupply when effective parts stock falls below this
CASH_FLOOR = 450000.0   # never fly if cash after the ~$380k flight would be under this
FLIGHT_COST = 380000.0
MIN_SPACING_TICKS = 60
MAX_FLIGHTS = 12
PAYLOAD_T = 23.5
SCHEMA_VERSION = "18.3.0"
REQUIRED_TELEM = ["apoapsis_m", "periapsis_m", "body_id", "r_m", "v_radial_ms", "v_tangential_ms", "body_radius_m", "body_g_ms2", "alt_m", "atm_pressure_pa",
                  "dyn_pressure_pa", "fairing_attached", "mass_t", "max_q_limit_pa", "nozzle_eps", "stage_fuel_t",
                  "stage_idx", "v_air_ms", "v_rel_tangential_ms"]

URL, TOKEN = os.environ["SPACERACE_API_URL"].rstrip("/"), os.environ["SPACERACE_API_TOKEN"]
H = {"Authorization": f"Bearer {TOKEN}", "Accept-Encoding": "gzip"}
client = CompanyClient(URL, TOKEN)

def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")

def q(sql, args=()):
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()

def tick():
    return q("select max(tick) from stream_packets")[0][0]

def get(path):
    r = httpx.get(URL + path, headers=H, timeout=20.0)
    r.raise_for_status()
    return r.json()

def receipt(t0, like, n=40):
    for _ in range(n):
        rows = q("select payload_json from stream_packets where kind='action_receipt' and tick>=? and payload_json like ?", (t0, like))
        if rows:
            return json.loads(rows[0][0])
        time.sleep(2.5)
    return None

def schema_ok():
    s = get("/v1/schema")
    keys = s.get("flight_computer_docs", {}).get("telem_keys", {})
    missing = [k for k in REQUIRED_TELEM if k not in keys]
    if s.get("version") != SCHEMA_VERSION or missing:
        log(f"ABORT: server schema changed (version {s.get('version')}, missing telem {missing}); re-qualify before flying")
        return False
    return True

PAD_LOCK = "runs/swarm/pad.lock"

def pad_lock():
    try:
        fd = os.open(PAD_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode()); os.close(fd)
        return True
    except FileExistsError:
        return time.time() - os.path.getmtime(PAD_LOCK) > 900 and (os.remove(PAD_LOCK) or False)

def pad_unlock():
    try:
        os.remove(PAD_LOCK)
    except FileNotFoundError:
        pass

def fly(n, silicon_t, parts_t, kits=None, tag=None, extra_cargo=None):
    """One lifter_x2 flight to NODE. kits: list of stowed kit ids to carry and deploy."""
    if not pad_lock():
        log("pad busy (another flight in progress); will retry"); return None
    try:
        return _fly(n, silicon_t, parts_t, kits or [], tag, extra_cargo or {})
    finally:
        pad_unlock()

def _fly(n, silicon_t, parts_t, kits, tag, extra_cargo):
    tag = tag or f"auto{n}"
    t0 = tick()
    client.submit_actions(f"{tag}:build:0", [{"kind": "build_assembly", "blueprint_id": LIFTER_BP, "node_id": PAD, "label": f"lifter-{tag}"}])
    r = receipt(t0, f"%lifter-{tag}%")
    if not r or not r.get("ok") or not r.get("created_id"):
        log(f"{tag}: launcher build failed: {r}"); return False
    asm = r["created_id"]
    cargo = {}
    acts = [{"kind": "spot_trade", "node_id": PAD, "commodity": "lox", "delta_tonnes": 417.0},
            {"kind": "spot_trade", "node_id": PAD, "commodity": "lch4", "delta_tonnes": 91.0},
            {"kind": "spot_trade", "node_id": PAD, "commodity": "lh2", "delta_tonnes": 16.5}]
    if silicon_t > 0.05:
        cargo["silicon"] = round(silicon_t, 1)
        acts.append({"kind": "spot_trade", "node_id": PAD, "commodity": "silicon", "delta_tonnes": cargo["silicon"]})
    if parts_t > 0.05:
        cargo["structural_parts"] = round(parts_t, 1)
        acts.append({"kind": "spot_trade", "node_id": PAD, "commodity": "structural_parts", "delta_tonnes": cargo["structural_parts"]})
    for commodity, tonnes in extra_cargo.items():
        cargo[commodity] = round(tonnes, 2)
        acts.append({"kind": "spot_trade", "node_id": PAD, "commodity": commodity, "delta_tonnes": cargo[commodity]})
    acts += [{"kind": "refuel_assembly", "assembly_id": asm, "lox_tonnes": 414.0, "lch4_tonnes": 90.2, "lh2_tonnes": 15.7},
             {"kind": "bind_flight_software", "assembly_id": asm, "phase": "ascent", "program_id": "ascent_x4"}]
    t1 = tick()
    client.submit_actions(f"{tag}:prep:0", acts)
    r1 = receipt(t1, f"%refueled {asm}%")
    r2 = receipt(t1, f"%bound Ascent GNC 'ascent_x4'%{asm}%")
    if not (r1 and r1.get("ok") and r2 and r2.get("ok")):
        log(f"{tag}: prep failed refuel={r1} bind={r2}; launcher {asm} left on the pad"); return False
    for attempt in range(8):
        for _ in range(300):
            w = q("select json_extract(payload_json,'$.home_weather.clearance') from stream_packets where kind='telemetry_pulse' order by tick desc limit 1")[0][0]
            if w == "clear":
                break
            time.sleep(2.5)
        else:
            log(f"{tag}: no clear weather; launcher {asm} left on the pad"); return False
        t2 = tick()
        client.submit_actions(f"{tag}:launch:{attempt}", [{"kind": "launch_transit", "assembly_id": asm, "destination_node": NODE,
                                                             "launch_azimuth_deg": 73.691,
                                                             **({"cargo": cargo} if cargo else {}), **({"kits": kits} if kits else {})}])
        out = None
        for _ in range(40):
            rows = q("select payload_json from stream_packets where kind in ('action_receipt','event') and tick>=? and "
                     "(payload_json like '%ORBIT ACHIEVED%' or payload_json like '%SCRUB%' or payload_json like '%RUD%' or payload_json like '%exceeds%' or payload_json like '%insufficient%' or payload_json like '%orbit_not_achieved%')", (t2,))
            if rows:
                out = rows[0][0]; break
            time.sleep(2.5)
        if out and "SCRUB" in out:
            continue
        break
    if not out or "ORBIT ACHIEVED" not in out:
        log(f"{tag}: LAUNCH FAILED or unconfirmed: {str(out)[:300]}"); return False
    for _ in range(30):
        if q("select 1 from stream_packets where kind='event' and tick>=? and payload_json like ?", (t2, f"%{asm} arrived%")):
            break
        time.sleep(2.5)
    if kits:
        t4 = tick()
        client.submit_actions(f"{tag}:deploy:0", [{"kind": "deploy_kit", "kit_id": k, "label": f"station-{tag}-{i+1}"} for i, k in enumerate(kits)])
        new = []
        for _ in range(30):
            rows = q("select payload_json from stream_packets where kind='action_receipt' and tick>=? and payload_json like '%deployed kit%'", (t4,))
            new = [json.loads(r[0]).get("created_id") for r in rows]
            if len(new) >= len(kits):
                break
            time.sleep(2.5)
        acts = []
        for a in new:
            acts += [{"kind": "bind_site_autonomy", "assembly_id": a, "program_id": "site_compute_v4b"},
                     {"kind": "set_policy", "assembly_id": a, "duty_cycle": 1.0, "enabled": True}]
        if acts:
            client.submit_actions(f"{tag}:bind:0", acts)
        log(f"{tag}: deployed {new} from kits {kits}")
        if len(new) < len(kits):
            log(f"{tag}: WARNING only {len(new)} of {len(kits)} kits confirmed deployed; launcher NOT scrapped"); return False
    t3 = tick()
    client.submit_actions(f"{tag}:scrap:0", [{"kind": "scrap_assembly", "assembly_id": asm}])
    r = receipt(t3, f"%scrapped%{asm}%")
    log(f"{tag}: delivered {cargo}; scrap: {(r or {}).get('summary')}")
    return True

def main():
    flights, last_flight = 0, -10**9
    log("resupply watch started")
    while True:
        try:
            d = get("/v1/company/telemetry")
            inv = (d.get("inventories") or {}).get(NODE, {})
            parts, metals, silicon = inv.get("structural_parts", 0.0), inv.get("metals", 0.0), inv.get("silicon", 0.0)
            makeable = min(metals / 1.4, silicon / 0.3) * 1.25
            eff = parts + makeable
            cash, t = d.get("cash", 0.0), d.get("tick", 0)
            stations = [a for a in d.get("assemblies", {}).values() if a.get("node_id") == NODE]
            log(f"t={t} parts={parts:.1f} metals={metals:.1f} silicon={silicon:.1f} eff={eff:.1f} cash={cash:.0f} stations={len(stations)} fee={d.get('dsn_downlink_fee_charged')}")
            if eff < LOW_T and stations and flights < MAX_FLIGHTS and t - last_flight >= MIN_SPACING_TICKS:
                if cash - FLIGHT_COST < CASH_FLOOR:
                    log("parts low but cash below floor; not flying")
                elif schema_ok():
                    # silicon to convert the metals on hand plus the ~19 t the scrapped launcher adds
                    sil = min(10.0, max(0.0, (metals + 19.0) * 0.3 / 1.4 - silicon))
                    flights += 1; last_flight = t
                    ok = fly(int(time.time()) % 100000, sil, PAYLOAD_T - sil)
                    if ok is None:
                        flights -= 1; last_flight = -10**9
                    elif not ok:
                        log("flight failed; stopping automatic resupply until restarted"); return
        except Exception as exc:
            log(f"error {type(exc).__name__}: {exc}")
        time.sleep(50)

if __name__ == "__main__":
    main()
