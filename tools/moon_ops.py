"""moon_ops — control-plane steps for the lunar mining programme (work package D, runs/swarm/mining.md).

Each step submits ONE batch with a deterministic idempotency key, then waits for the specific ok
action_receipt(s) in spacerace.db (filled by the supervisor's ingestor) and aborts with a clear
message on any ok:false. Every step takes --dry-run: it prints the batch JSON and touches nothing
(no HTTP, no env needed). Runbook: runs/swarm/mining/D_ops.md.

    uv run -q python -m tools.moon_ops <step> --tag s1 [--dry-run] [--attempt N] ...

Idempotency key = moon:<tag>:<step>:<sub>:a<attempt>. Re-running a step with the same key is a
no-op on the server (deduplicated), so after a FAILED step re-run with --attempt N+1.
State (ids learned from receipts) persists per tag in runs/swarm/mining/D_state_<tag>.json.
This module never calls /v1/catalog, /v1/company/state or /v1/company/telemetry.
"""
import argparse, json, math, os, re, shlex, sqlite3, subprocess, sys, time

DB = "spacerace.db"
LOG = "runs/swarm/mining/D_ops.log"
CAL = "runs/swarm/mining/D_calibration.jsonl"
RANK = "runs/swarm/mining/D_scan_rank.json"
SCHEMA_FILE = "runs/swarm/cache/live_v1_schema_t2008.json"
PAD_LOCK = "runs/swarm/pad.lock"            # same lock file as tools/resupply_watch.py / beam_expand.py
PAD, LEO, LLO = "earth_alice_springs", "leo_freeflyer", "llo_depot"
AZIMUTH = 73.691
SCHEMA_VERSION = "18.3.0"

BP = {"lifter": "bp-38376", "pf1": "bp-39788", "lander": "bp-41821", "tug": "bp-39790", "rig": "bp-41819"}   # stage 2: moon_lander_l4 / mine_rig_n1
BP["tugh"] = "bp-41979"   # haul_tug_h45 (H_haul.md, receipt t4211: dry 8.4 t, prop 45 t, $44,536)
DRY_T = {"pf1": 6.1, "lander": 17.6, "tug": 9.7, "rig": 22.6}         # design receipts t3367 (rig: mining.md)
PROP_T = {"pf1": 20.0, "lander": 176.0, "tug": 64.0}                  # hydrolox tank capacity
DRY_T["tugh"], PROP_T["tugh"] = 8.4, 45.0   # haul_tug_h45
LOX_FRAC = 0.857                                                      # hydrolox 85.7 % LOX / 14.3 % LH2 (docs)
LIFTER_PAYLOAD_T = 23.6                                               # ascent_x3 qualified payload on lifter_x2
PAYLOAD_MARGIN_T = 0.45
RESID_EXPECT_T = 3.4                                                  # upper-stage residual seen: 3.4-3.7 t
LIFTER_FUEL = {"lox": 414.0, "lch4": 90.2, "lh2": 15.7}               # proven refuel
LIFTER_BUY = {"lox": 417.0, "lch4": 91.0, "lh2": 16.5}                # proven buys (small pad surplus)
PROGRAMS = {"ascent": "ascent_x4",   # what resupply_watch/beam_expand bind since t3598 (gnc-40321); --ascent to override
             "descent": "moon_descent_v1", "pf_site": "site_pathfinder_v1",
            "mine_site": "site_mine_v1", "park_site": "site_pathfinder_v1"}
SOURCES = {"moon_descent_v1": ("flight", "powered_descent", "flight_sw/moon_descent.py"),
           "site_pathfinder_v1": ("site", None, "flight_sw/site_pathfinder_v1.py"),
           "site_mine_v1": ("site", None, "flight_sw/site_mine_v1.py")}
COST = {"lifter": 169778.0, "fuel": 105642.0, "pf1": 40192.0, "lander": 63260.0, "tug": 46061.0, "rig": 209520.0}
COST["tugh"] = 43200.0
CASH_FLOOR = 600000.0
SWATHES = {  # (lat, lon, radius_deg). 5x5 cells per scan: spacing = radius/2.
    "polar": [(-86.0, 2.9, 6.0), (-88.0, 60.0, 6.0), (-88.0, -60.0, 6.0), (-84.0, 30.0, 8.0), (-84.0, -30.0, 8.0), (-80.0, 0.0, 12.0)],
    "kreep": [(20.0, -40.0, 25.0), (10.0, -20.0, 12.0), (30.0, -15.0, 12.0)],
}
TICK_S = 2.5


class Abort(Exception):
    pass


def log(msg):
    line = time.strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    try:
        with open(LOG, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def q(sql, args=()):
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def tick():
    return q("select max(tick) from stream_packets")[0][0]


def max_seq():
    return q("select coalesce(max(seq),0) from stream_packets")[0][0]


def latest_pulse():
    r = q("select payload_json from stream_packets where kind='telemetry_pulse' order by tick desc limit 1")
    return json.loads(r[0][0]) if r else {}


def pulse_asm(asm):
    for a in latest_pulse().get("assemblies", []):
        if asm in (a.get("assembly_id"), a.get("label")):
            return a
    return None


def split(total):
    """hydrolox tonnes -> (lox, lh2), rounded down to 0.01 t so the sum never exceeds total."""
    lox = math.floor(total * LOX_FRAC * 100) / 100
    return lox, math.floor((total - lox) * 100) / 100


def _schema_fields():
    try:
        s = json.load(open(SCHEMA_FILE))
        return {a["kind"]: set(a["fields"]) | {"kind"} for a in s["actions"]}
    except (OSError, ValueError, KeyError):
        return {}


def validate(actions):
    """Server is deny_unknown_fields: one stray key rejects the whole batch. Check against cached schema v18.3."""
    fields = _schema_fields()
    for a in actions:
        k = a.get("kind")
        if fields and k not in fields:
            raise Abort(f"unknown action kind {k!r}")
        extra = set(a) - fields.get(k, set(a))
        if extra:
            raise Abort(f"{k}: fields {sorted(extra)} are not in schema {SCHEMA_VERSION}")


# --------------------------------------------------------------------------- receipts
class Expect:
    """One receipt we need. ok_re: regex the ok summary must match. ids: strings whose presence in an
    ok:false summary attributes that failure to this step."""

    def __init__(self, name, ok_re, ids=(), kinds=("action_receipt",), pred=None):
        self.name, self.ok_re, self.ids, self.kinds = name, re.compile(ok_re), [i for i in ids if i], kinds
        self.pred = pred or (lambda d: True)
        self.hit = self.fail = None


class Ops:
    def __init__(self, tag, dry_run=False, attempt=0, step="x"):
        self.tag, self.dry, self.attempt, self.step = tag, dry_run, attempt, step
        self.state_path = f"runs/swarm/mining/D_state_{tag}.json"
        self.state = {}
        if os.path.exists(self.state_path):
            self.state = json.load(open(self.state_path))
        self._client = None

    # state ---------------------------------------------------------------
    def get(self, key, placeholder=None):
        v = self.state.get(key)
        if v is None:
            if self.dry:
                return placeholder or f"<{key}>"
            raise Abort(f"state '{key}' unknown for tag {self.tag}: run the earlier step or pass it explicitly")
        return v

    def put(self, **kw):
        self.state.update(kw)
        if not self.dry:
            json.dump(self.state, open(self.state_path, "w"), indent=1, sort_keys=True)

    # http ----------------------------------------------------------------
    @property
    def client(self):
        if self._client is None:
            if "SPACERACE_API_TOKEN" not in os.environ:
                for line in open("../.env"):
                    if "=" in line and not line.lstrip().startswith("#"):
                        k, v = line.strip().split("=", 1)
                        os.environ.setdefault(k, v.strip().strip('"'))
            from control.client import CompanyClient
            self._client = CompanyClient(os.environ["SPACERACE_API_URL"], os.environ["SPACERACE_API_TOKEN"])
        return self._client

    def key(self, sub):
        return f"moon:{self.tag}:{self.step}:{sub}:a{self.attempt}"

    def submit(self, sub, actions, expects, timeout_ticks=24, soft=False):
        validate(actions)
        key = self.key(sub)
        if self.dry:
            print(json.dumps({"idempotency_key": key, "actions": actions}, indent=1))
            return {e.name: None for e in expects}
        seq0, t0 = max_seq(), tick()
        resp = self.client.submit_actions(key, actions)
        if resp.get("deduplicated"):
            log(f"WARNING {key}: deduplicated by server (already submitted once). Looking for its receipts anyway.")
            seq0 = q("select coalesce(min(seq),0) from stream_packets where tick>=?", (t0 - 30,))[0][0]
        log(f"submitted {key}: {len(actions)} action(s) at tick {t0}")
        return self.wait(seq0, t0, expects, timeout_ticks, soft)

    def wait(self, seq0, t0, expects, timeout_ticks, soft=False):
        """soft=True: an attributed ok:false is stored in Expect.fail (returned as {"fail": summary}) instead of aborting."""
        deadline, seen, stray = t0 + timeout_ticks, set(), []
        while True:
            rows = q("select seq, tick, kind, payload_json from stream_packets where seq>? and kind in "
                     "('action_receipt','event','command_queued','flight_playback') order by seq", (seq0,))
            for seq, tk, kind, pj in rows:
                if seq in seen:
                    continue
                seen.add(seq)
                d = json.loads(pj)
                summ = d.get("summary") or d.get("message") or d.get("diagnostic") or ""
                if kind in ("command_queued",) or (kind == "action_receipt" and d.get("command_id")):
                    ex = d.get("execute_tick") or d.get("queued_for_pass_tick") or tk
                    deadline = max(deadline, ex + 8)
                    log(f"  queued for pass: {d.get('command_id')} target={d.get('target_node')} execute_tick={ex}")
                    continue
                if kind == "action_receipt" and d.get("ok") is False:
                    owner = next((e for e in expects if any(i in summ for i in e.ids)), None)
                    if owner and soft and owner.hit is None and owner.fail is None:
                        owner.fail = summ
                        log(f"  FAILED {owner.name}: {summ[:200]}")
                        continue
                    if owner:
                        raise Abort(f"{owner.name} FAILED at tick {tk}: {summ}")
                    stray.append(f"t{tk}: {summ}")
                    continue
                for e in expects:
                    if e.hit is None and e.fail is None and kind in e.kinds and e.ok_re.search(summ) and e.pred(d):
                        e.hit = {"tick": tk, "summary": summ, "created_id": d.get("created_id"), "data": d}
                        log(f"  ok {e.name}: {summ[:200]}")
                        break
            if all(e.hit or e.fail for e in expects):
                return {e.name: (e.hit or {"fail": e.fail}) for e in expects}
            if tick() > deadline:
                missing = [e.name for e in expects if not e.hit]
                raise Abort(f"timeout waiting for {missing} (submitted t{t0}); unattributed failures in window: {stray or 'none'}")
            time.sleep(TICK_S / 2)

    def wait_until_tick(self, target):
        if self.dry:
            return
        while tick() < target:
            time.sleep(TICK_S / 2)


def need_cash(ops, amount):
    if ops.dry:
        return
    cash = latest_pulse().get("cash", 0.0)
    if cash - amount < CASH_FLOOR:
        raise Abort(f"cash ${cash:,.0f} - ${amount:,.0f} would fall under the floor ${CASH_FLOOR:,.0f}")


def schema_ok(ops):
    if ops.dry:
        return
    s = ops.client.get_json("/v1/schema")
    if s.get("version") != SCHEMA_VERSION:
        raise Abort(f"server schema is {s.get('version')}, ascent_x3 was qualified on {SCHEMA_VERSION}: re-qualify first")


def pad_lock(ops):
    if ops.dry:
        return True
    for _ in range(240):   # wait up to ~10 min for the beam/resupply daemon's flight to clear the pad
        try:
            fd = os.open(PAD_LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode()); os.close(fd)
            return True
        except FileExistsError:
            time.sleep(TICK_S)
    raise Abort(f"{PAD_LOCK} held by another flight for 10 min (resupply/beam daemon); retry later")


def pad_unlock(ops):
    if not ops.dry:
        try:
            os.remove(PAD_LOCK)
        except FileNotFoundError:
            pass


# --------------------------------------------------------------------------- generic building blocks
def build_kit(ops, what, label, mode="packed"):
    """Packed PayloadKit at the pad. mode 'packed': build_assembly packed:true (one batch).
    mode 'repack' (fallback if parametric vehicles cannot be packed): build unpacked, then repack_assembly."""
    bp = BP[what]
    need_cash(ops, COST.get(what, 50000))
    if mode == "packed":
        r = ops.submit(f"kit-{what}", [{"kind": "build_assembly", "blueprint_id": bp, "node_id": PAD, "packed": True, "label": label}],
                       [Expect("packed kit", rf"packed payload kit '{re.escape(label)}' \(kit-\d+", [label, bp, what])])
        h = r["packed kit"]
        if h:
            m = re.search(r"\((kit-\d+), blueprint [^,]+, ([\d.]+)t\)", h["summary"])
            ops.put(**{f"{what}_kit": m.group(1), f"{what}_kit_t": float(m.group(2)), f"{what}_kit_label": label})
            log(f"{what} kit {m.group(1)} mass {m.group(2)} t")
        return
    r = ops.submit(f"build-{what}", [{"kind": "build_assembly", "blueprint_id": bp, "node_id": PAD, "label": label}],
                   [Expect("build", rf"built '{re.escape(label)}' \((asm-\d+)\)", [label, bp])])
    asm = re.search(r"\((asm-\d+)\)", r["build"]["summary"]).group(1) if r["build"] else f"<{what}_asm>"
    r = ops.submit(f"repack-{what}", [{"kind": "repack_assembly", "assembly_id": asm}],
                   [Expect("repack", r"kit-\d+", [asm, label])])
    if r["repack"]:
        s = r["repack"]["summary"]
        kit = r["repack"]["created_id"] or re.search(r"(kit-\d+)", s).group(1)
        m = re.search(r"([\d.]+)t", s)
        ops.put(**{f"{what}_kit": kit, f"{what}_kit_t": float(m.group(1)) if m else DRY_T[what], f"{what}_kit_label": label})


def x2_flight(ops, fl, kits, cargo):
    """Proven lifter_x2 sequence (tools/resupply_watch._fly): build, buy fuel+cargo, refuel, bind ascent_x3,
    launch on clear weather, wait for arrival at leo_freeflyer. Leaves the launcher alive (residual in it)."""
    kit_t = sum(ops.state.get(f"{k}_kit_t", DRY_T[k]) for k in kits)
    payload = kit_t + sum(cargo.values())
    if payload > LIFTER_PAYLOAD_T + 1e-6:
        raise Abort(f"{fl}: payload {payload:.2f} t exceeds the qualified {LIFTER_PAYLOAD_T} t")
    kit_ids = [ops.get(f"{k}_kit") for k in kits]
    schema_ok(ops)
    need_cash(ops, COST["lifter"] + COST["fuel"] + 800 * sum(cargo.values()))
    pad_lock(ops)
    try:
        label = f"lifter-{ops.tag}-{fl}"
        r = ops.submit(f"{fl}-build", [{"kind": "build_assembly", "blueprint_id": BP["lifter"], "node_id": PAD, "label": label}],
                       [Expect("lifter built", rf"built '{re.escape(label)}' \((asm-\d+)\)", [label, BP["lifter"]])])
        asm = re.search(r"\((asm-\d+)\)", r["lifter built"]["summary"]).group(1) if r["lifter built"] else f"<launcher_{fl}>"
        ops.put(**{f"{fl}_launcher": asm})
        buys = dict(LIFTER_BUY)
        for c, t in cargo.items():
            buys[c] = round(buys.get(c, 0.0) + t, 2)
        acts = [{"kind": "spot_trade", "node_id": PAD, "commodity": c, "delta_tonnes": t} for c, t in buys.items()]
        acts += [{"kind": "refuel_assembly", "assembly_id": asm, "lox_tonnes": LIFTER_FUEL["lox"], "lch4_tonnes": LIFTER_FUEL["lch4"], "lh2_tonnes": LIFTER_FUEL["lh2"]},
                 {"kind": "bind_flight_software", "assembly_id": asm, "phase": "ascent", "program_id": PROGRAMS["ascent"]}]
        exp = [Expect(f"buy {c}", rf"bought {t:.2f}t {c} at", [f"{c} at '{PAD}'", f"{c} at {PAD}"]) for c, t in buys.items()]
        exp += [Expect("refuel", rf"refueled {asm} at", [asm]), Expect("bind ascent", rf"bound Ascent GNC '{PROGRAMS['ascent']}'.*{asm}", [asm])]
        ops.submit(f"{fl}-prep", acts, exp)
        launch = {"kind": "launch_transit", "assembly_id": asm, "destination_node": LEO, "launch_azimuth_deg": AZIMUTH}
        if cargo:
            launch["cargo"] = cargo
        if kit_ids:
            launch["kits"] = kit_ids
        for attempt in range(8):
            if not ops.dry:
                for _ in range(400):
                    if latest_pulse().get("home_weather", {}).get("clearance") == "clear":
                        break
                    time.sleep(TICK_S)
                else:
                    raise Abort(f"{fl}: no clear weather; launcher {asm} left fuelled on the pad (re-run with --attempt)")
            try:
                r = ops.submit(f"{fl}-launch{attempt}", [launch],
                               [Expect("orbit", rf"ORBIT ACHIEVED.*", [asm, "SCRUB", "RUD"]),
                                Expect("arrived", rf"{asm} arrived at {LEO}", [], kinds=("event",))], timeout_ticks=40)
            except Abort as e:
                if "SCRUB" in str(e) and attempt < 7:
                    log(f"{fl}: scrub, holding for clear weather"); continue
                raise
            break
        if r["orbit"]:
            m = re.search(r"fuel rem ([\d.]+)t", r["orbit"]["summary"])
            ops.put(**{f"{fl}_resid_t": float(m.group(1)) if m else RESID_EXPECT_T, f"{fl}_orbit": r["orbit"]["summary"]})
        return asm
    finally:
        pad_unlock(ops)


def arrive(ops, fl, target_key, target_label, caps_t, cargo, deploy_kit=None):
    """Arrival tick at leo_freeflyer: (deploy the vehicle kit), refuel it from node inventory (the cargo just
    delivered, so node storage never holds it), and transfer the launcher's residual hydrolox into it."""
    launcher = ops.get(f"{fl}_launcher")
    resid = ops.state.get(f"{fl}_resid_t", RESID_EXPECT_T)
    cap_lox = round(caps_t * LOX_FRAC, 3)
    cap_lh2 = round(caps_t - cap_lox, 3)
    have_lox, have_lh2 = ops.state.get(f"{target_key}_lox", 0.0), ops.state.get(f"{target_key}_lh2", 0.0)
    ref_lox = round(min(cargo.get("lox", 0.0), cap_lox - have_lox), 2)
    ref_lh2 = round(min(cargo.get("lh2", 0.0), cap_lh2 - have_lh2), 2)
    r_lox, r_lh2 = split(resid * 0.97)
    tr_lox = math.floor(max(0.0, min(r_lox, cap_lox - have_lox - ref_lox)) * 100) / 100
    tr_lh2 = math.floor(max(0.0, min(r_lh2, cap_lh2 - have_lh2 - ref_lh2)) * 100) / 100
    tgt = target_label if deploy_kit else ops.get(f"{target_key}_asm")
    acts, exp = [], []
    if deploy_kit:
        kit = ops.get(f"{deploy_kit}_kit")
        acts.append({"kind": "deploy_kit", "kit_id": kit, "label": target_label})
        exp.append(Expect("deploy", rf"deployed kit {kit} as '{re.escape(target_label)}' \((asm-\d+)\)", [kit]))
    if ref_lox + ref_lh2 > 0:
        acts.append({"kind": "refuel_assembly", "assembly_id": tgt, "lox_tonnes": ref_lox, "lh2_tonnes": ref_lh2})
        exp.append(Expect("refuel", r"refueled \S+ at " + LEO, [tgt, f"at '{LEO}'"]))
    if tr_lox + tr_lh2 > 0:
        acts.append({"kind": "transfer_propellant", "from_assembly_id": launcher, "to_assembly_id": tgt, "lox_tonnes": tr_lox, "lh2_tonnes": tr_lh2})
        exp.append(Expect("transfer", rf"{launcher}", [launcher]))
    r = ops.submit(f"{fl}-arrive", acts, exp, timeout_ticks=12, soft=True)
    if deploy_kit:
        d = r.get("deploy") or {}
        if "fail" in d:
            raise Abort(f"deploy_kit failed: {d['fail']} (cargo is in {LEO} inventory; launcher {launcher} not scrapped)")
        if d.get("summary"):
            asm = re.search(r"\((asm-\d+)\)", d["summary"]).group(1)
            ops.put(**{f"{target_key}_asm": asm})
            retry = [x for x in acts if x["kind"] != "deploy_kit" and "fail" in (r.get("refuel" if x["kind"] == "refuel_assembly" else "transfer") or {})]
            if retry:  # refuel/transfer by label refused: same actions by asm id, one tick later
                for x in retry:
                    x["assembly_id" if x["kind"] == "refuel_assembly" else "to_assembly_id"] = asm
                log(f"retrying {[x['kind'] for x in retry]} with {asm}")
                exp2 = [e for e in exp if e.name in ("refuel", "transfer") and e.fail]
                for e in exp2:
                    e.fail, e.ids = None, e.ids + [asm]
                r.update(ops.submit(f"{fl}-arrive-b", retry, exp2, timeout_ticks=12, soft=True))
    if "fail" in (r.get("transfer") or {}) and "fail" not in (r.get("refuel") or {}):
        # documented alternative path for the same residual: refuel_assembly with from_assembly_id
        tgt2 = ops.state.get(f"{target_key}_asm", tgt)
        log(f"transfer_propellant refused ({r['transfer']['fail'][:120]}); trying refuel_assembly from_assembly_id={launcher}")
        alt = [{"kind": "refuel_assembly", "assembly_id": tgt2, "from_assembly_id": launcher, "lox_tonnes": tr_lox, "lh2_tonnes": tr_lh2}]
        r2 = ops.submit(f"{fl}-arrive-c", alt, [Expect("transfer", r"refueled \S+ at " + LEO, [launcher, tgt2])], timeout_ticks=12, soft=True)
        r["transfer"] = r2["transfer"]
    for name in ("refuel", "transfer"):
        if "fail" in (r.get(name) or {}):
            if name == "refuel":
                raise Abort(f"refuel_assembly from node inventory failed: {r[name]['fail']} (cargo stays in {LEO} inventory)")
            log(f"WARNING residual transfer failed: {r[name]['fail']}; launcher will NOT be scrapped without --force")
            r[name] = None
    m = re.search(r"LOX ([\d.]+), LH2 ([\d.]+)", (r.get("refuel") or {}).get("summary", ""))
    if m:
        have_lox, have_lh2 = float(m.group(1)), float(m.group(2))
    elif ref_lox + ref_lh2 > 0 and (ops.dry or r.get("refuel")):
        have_lox, have_lh2 = have_lox + ref_lox, have_lh2 + ref_lh2
    ops.put(**{f"{target_key}_lox": round(have_lox + tr_lox, 2), f"{target_key}_lh2": round(have_lh2 + tr_lh2, 2), f"{fl}_transfer_ok": bool(r.get("transfer"))})
    log(f"{target_key} onboard ≈ LOX {have_lox + tr_lox:.2f} / LH2 {have_lh2 + tr_lh2:.2f} t (caps {cap_lox}/{cap_lh2})")


def scrap(ops, fl, force=False):
    launcher = ops.get(f"{fl}_launcher")
    if not ops.dry and not ops.state.get(f"{fl}_transfer_ok") and not force:
        raise Abort(f"residual transfer from {launcher} not confirmed; scrap anyway with --force")
    ops.submit(f"{fl}-scrap", [{"kind": "scrap_assembly", "assembly_id": launcher}],
               [Expect("scrap", rf"scrapped '.*' \({launcher}\)", [launcher])])


def bind_programs(ops, asm, site_prog, descent=True):
    acts = [{"kind": "bind_site_autonomy", "assembly_id": asm, "program_id": site_prog},
            {"kind": "set_policy", "assembly_id": asm, "duty_cycle": 1.0, "enabled": True}]
    exp = [Expect("bind site", rf"bound Edge Site Autonomy '{site_prog}'.*{asm}", [asm, site_prog]),
           Expect("policy", rf"updated policy on {asm}", [asm])]
    if descent:
        acts.append({"kind": "bind_flight_software", "assembly_id": asm, "phase": "powered_descent", "program_id": PROGRAMS["descent"]})
        exp.append(Expect("bind descent", rf"bound \w+ GNC '{PROGRAMS['descent']}'.*{asm}", [asm, PROGRAMS["descent"]]))
    ops.submit("bind", acts, exp)


# --------------------------------------------------------------------------- steps
def step_upload(ops, a):
    """Upload (free) the descent + site programs written by packages A and C, after the local VM lint."""
    acts, exp = [], []
    for name in a.names or list(SOURCES):
        typ, phase, path = SOURCES[name]
        if not os.path.exists(path):
            raise Abort(f"{path} does not exist yet (owned by another package)")
        src = open(path).read()
        if len(src.encode()) > 24576:
            raise Abort(f"{path} is {len(src.encode())} B > 24,576 B")
        lint = subprocess.run([sys.executable, "tools/lint_vm.py", path, "step" if typ == "flight" else "step_site"], capture_output=True, text=True)
        if lint.returncode != 0:
            raise Abort(f"lint failed for {path}:\n{lint.stdout}{lint.stderr}")
        if typ == "flight":
            acts.append({"kind": "upload_flight_software", "name": name, "phase": phase, "source": src})
        else:
            acts.append({"kind": "upload_site_autonomy", "name": name, "source": src})
        exp.append(Expect(f"upload {name}", rf"uploaded .*'{name}'", [name]))
    if ops.dry:
        for x in acts:
            x["source"] = f"<{len(x['source'])} bytes>"
        print(json.dumps({"idempotency_key": ops.key("upload"), "actions": acts}, indent=1)); return
    ops.submit("upload", acts, exp)


def cargo_for_pf1(ops):
    kit_t = ops.state.get("pf1_kit_t", DRY_T["pf1"])
    total = min(LIFTER_PAYLOAD_T - kit_t - PAYLOAD_MARGIN_T, PROP_T["pf1"] - 2.5)
    lox, lh2 = split(total)
    return {"lox": lox, "lh2": lh2}


def step_pathfinder(ops, a):
    """Stage 1: pf1 kit + lifter_x2 + hydrolox cargo -> leo_freeflyer; deploy, refuel, residual, bind, scrap."""
    subs = ["kit", "fly", "arrive", "bind", "scrap"]
    todo = subs[subs.index(a.from_sub):] if a.from_sub else subs
    if "kit" in todo:
        build_kit(ops, "pf1", f"pf1-{ops.tag}", mode=a.kit_mode)
    cargo = cargo_for_pf1(ops)
    log(f"pf1 payload: kit {ops.state.get('pf1_kit_t', DRY_T['pf1'])} t + cargo {cargo} = "
        f"{ops.state.get('pf1_kit_t', DRY_T['pf1']) + sum(cargo.values()):.2f} t (limit {LIFTER_PAYLOAD_T})")
    if "fly" in todo:
        x2_flight(ops, "pf", ["pf1"], cargo)
    if "arrive" in todo:
        arrive(ops, "pf", "pf1", f"pf1-{ops.tag}", PROP_T["pf1"], cargo, deploy_kit="pf1")
    if "bind" in todo:
        bind_programs(ops, ops.get("pf1_asm"), PROGRAMS["pf_site"], descent=True)
    if "scrap" in todo:
        scrap(ops, "pf", force=a.force)


def planner_action(a, asm, origin, dest):
    """Run tools/moon_transfer.py (package B) and take its launch_transit JSON. Accepts a bare action,
    {"action": {...}, "depart_tick": N, "dv_ms": x} or {"actions": [...]}; or --action-file to bypass."""
    if a.action_file:
        doc = json.load(open(a.action_file))
    elif a.dry_run and not os.path.exists("tools/moon_transfer.py"):
        doc = {"action": {"kind": "launch_transit", "assembly_id": asm, "destination_node": dest, "tof_hours": "<from tools/moon_transfer.py>"},
               "depart_tick": None, "note": "planner not written yet"}
    else:
        t_now = tick()
        cmd = shlex.split(a.planner.format(asm=asm, origin=origin, dest=dest, tick=t_now))
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if out.returncode != 0:
            raise Abort(f"planner failed: {out.stderr[-500:]}")
        doc = None
        for line in out.stdout.splitlines():   # the planner prints {"actions": [launch_transit], "idempotency_key": "...-t<depart>"}
            line = line.strip()
            if line.startswith("{") and '"actions"' in line:
                try:
                    doc = json.loads(line)
                except ValueError:
                    continue
                break
        if doc is None:
            raise Abort(f"planner printed no actions JSON (no window within its horizon?): {out.stdout[-400:]}")
        m = re.search(r"-t(\d+)$", doc.get("idempotency_key", "")) or re.search(r"executes at the (\d+) boundary", out.stdout)
        if m and "depart_tick" not in doc:
            doc["depart_tick"] = int(m.group(1))
    act = doc.get("action") or (doc.get("actions") or [None])[0] or doc
    if act.get("kind") != "launch_transit" or "tof_hours" not in act or act.get("destination_node", dest) != dest:
        raise Abort(f"planner output has no launch_transit with tof_hours: {str(doc)[:300]}")
    act = dict(act, assembly_id=asm)
    return act, doc


def step_depart(ops, a):
    asm = a.asm or ops.get(f"{a.who}_asm")
    act, doc = planner_action(a, asm, a.origin, a.dest)
    if a.kits:
        act["kits"] = [ops.state.get(f"{k}_kit", k) for k in a.kits]
    if a.cargo:
        act["cargo"] = json.loads(a.cargo)
    dep = doc.get("depart_tick") or doc.get("tick")
    if dep and not a.now:
        if not ops.dry and tick() > dep - 1:
            raise Abort(f"window tick {dep} already passed (now {tick()}); re-run the planner")
        log(f"holding until tick {dep - 1} (one tick before the window at {dep})")
        ops.wait_until_tick(dep - 1)
    if not ops.dry:
        p = pulse_asm(asm)
        log(f"pre-departure telemetry {asm}: {p}")
    r = ops.submit(f"depart-{a.dest}-t{dep}", [act], [Expect("transit", rf"(trn-\d+|{asm}.*(->|transit|depart))", [asm])], timeout_ticks=10)
    if r["transit"]:
        rec = {"tick": r["transit"]["tick"], "asm": asm, "origin": a.origin, "dest": a.dest, "action": act,
               "planner": {k: v for k, v in doc.items() if k not in ("action", "actions")},
               "receipt": r["transit"]["summary"], "created_id": r["transit"]["created_id"],
               "dv_receipt_ms": [float(x) for x in re.findall(r"Δv[= ]*([\d.]+) ?m/s", r["transit"]["summary"])]}
        with open(CAL, "a") as f:
            f.write(json.dumps(rec) + "\n")
        ops.put(**{f"{a.who}_transit": r["transit"]["created_id"], f"{a.who}_node": a.dest})
        log(f"calibration record appended to {CAL}")
        if a.wait_arrival:
            ops.wait(max_seq(), tick(), [Expect("arrived", rf"{asm} arrived at {a.dest}", [asm], kinds=("event",))],
                     timeout_ticks=int(act["tof_hours"] / 8.64) + 12)


def swathe_list(a):
    sw = []
    for p in a.preset or []:
        sw += SWATHES[p]
    for s in a.swathe or []:
        lat, lon, r = (float(x) for x in s.split(","))
        sw.append((lat, lon, r))
    return sw


def step_scan(ops, a):
    asm = a.asm or ops.get("pf1_asm")
    sw = swathe_list(a)
    if not sw:
        raise Abort("no swathes: use --preset polar|kreep and/or --swathe lat,lon,radius")
    for i, (lat, lon, r) in enumerate(sw):
        act = {"kind": "scan_surface_swathe", "assembly_id": asm, "body_id": "moon", "center_lat_deg": lat, "center_lon_deg": lon, "radius_deg": r}
        ops.submit(f"scan{i}-{lat:+.0f}{lon:+.0f}", [act], [Expect("scan", rf"(scan|swathe|geoscan|GeoScan).*|{asm}", [asm, "sensor", "scan"])], timeout_ticks=10)
    log("scans accepted; cells arrive as recon_geoscan during high_gain_pass. Run: moon_ops ingest")


def load_cells(body="moon"):
    cells = {}
    for lat, lon, st, sig, gj, slope, boul, sun in q("select lat_deg, lon_deg, scanned_tick, noise_sigma, grades_json, terrain_slope_deg, boulder_hazard, horizon_sun_mask from geoscan_cells where body_id=?", (body,)):
        cells[(lat, lon, st)] = dict(lat=lat, lon=lon, tick=st, sigma=sig, grades=json.loads(gj), slope=slope, boulder=boul, sun=sun)
    for (pj,) in q("select payload_json from stream_packets where kind='recon_geoscan'"):
        d = json.loads(pj)
        for c in d.get("cells") or []:
            if c.get("body_id", d.get("body_id")) != body:
                continue
            k = (c.get("lat_deg"), c.get("lon_deg"), c.get("scanned_tick"))
            cells.setdefault(k, dict(lat=k[0], lon=k[1], tick=k[2], sigma=c.get("noise_sigma", 0.1), grades=c.get("grades", {}),
                                     slope=c.get("terrain_slope_deg", 99), boulder=c.get("boulder_hazard", 1), sun=c.get("horizon_sun_mask", 0)))
    return list(cells.values())


def rank_cells(cells, max_slope=15.0, max_boulder=0.3):
    agg = {}
    for c in cells:
        k = (round(c["lat"], 2), round(c["lon"], 2))
        g = agg.setdefault(k, dict(lat=k[0], lon=k[1], w=0.0, wre=0.0, wice=0.0, slope=[], boulder=[], sun=[], n=0))
        w = 1.0 / max(1e-4, c["sigma"]) ** 2
        g["w"] += w; g["wre"] += w * c["grades"].get("rare_earths", 0.0); g["wice"] += w * c["grades"].get("water_ice", 0.0)
        g["slope"].append(c["slope"]); g["boulder"].append(c["boulder"]); g["sun"].append(c["sun"]); g["n"] += 1
    out = []
    for g in agg.values():
        re_g, sig = g["wre"] / g["w"], 1.0 / math.sqrt(g["w"])
        slope, boul, sun = max(g["slope"]), max(g["boulder"]), min(g["sun"])
        visible = math.cos(math.radians(g["lat"])) * math.cos(math.radians(g["lon"])) >= -0.05
        ok = slope <= max_slope and boul <= max_boulder and visible
        score = (re_g - sig) * (0.5 + 0.5 * min(1.0, sun)) * (1.0 - boul) if ok else -1.0
        out.append(dict(lat=g["lat"], lon=g["lon"], rare_earths=round(re_g, 4), sigma=round(sig, 4), water_ice=round(g["wice"] / g["w"], 4),
                        slope=slope, boulder=boul, sun=sun, n_scans=g["n"], nearside=visible, landable=ok, score=round(score, 5)))
    return sorted(out, key=lambda x: -x["score"])


def step_ingest(ops, a):
    cells = load_cells()
    stored = q("select count(*) from geoscan_cells where body_id='moon'")[0][0]
    pk = q("select count(*) from stream_packets where kind='recon_geoscan'")[0][0]
    assays = [json.loads(p) for (p,) in q("select payload_json from stream_packets where kind='assay_discovery' and (payload_json like '%moon%' or payload_json like '%malapert%' or payload_json like '%shackleton%' or payload_json like '%site:moon%')")]
    ranked = rank_cells(cells, a.max_slope, a.max_boulder)
    log(f"geoscan_cells(moon)={stored}, recon_geoscan packets={pk}, unique cells={len(ranked)}, lunar assays={len(assays)}")
    for x in ranked[: a.top]:
        print(json.dumps(x))
    for s in assays[-5:]:
        print("assay", json.dumps(s))
    if not ops.dry:
        json.dump({"tick": tick(), "ranked": ranked, "assays": assays}, open(RANK, "w"), indent=1)
    best = next((x for x in ranked if x["landable"]), None)
    if best:
        log(f"best landable cell: lat {best['lat']} lon {best['lon']} rare_earths {best['rare_earths']}±{best['sigma']} (G1 needs >= 0.02)")


def step_land(ops, a):
    asm = a.asm or ops.get(f"{a.who}_asm")
    lat, lon = a.lat, a.lon
    if a.from_rank is not None:
        c = [x for x in json.load(open(RANK))["ranked"] if x["landable"]][a.from_rank]
        lat, lon = c["lat"], c["lon"]
    if lat is None or lon is None:
        raise Abort("give --lat/--lon or --from-rank N")
    ops.submit("bind-descent", [{"kind": "bind_flight_software", "assembly_id": asm, "phase": "powered_descent", "program_id": PROGRAMS["descent"]}],
               [Expect("bind descent", rf"bound \w+ GNC '{PROGRAMS['descent']}'.*{asm}", [asm])], timeout_ticks=10)
    act = {"kind": "launch_transit", "assembly_id": asm, "target_body": "moon", "target_lat_deg": lat, "target_lon_deg": lon}
    if a.tof_hours > 0:
        act["tof_hours"] = a.tof_hours
    if a.kits:
        act["kits"] = [ops.state.get(f"{k}_kit", k) for k in a.kits]
    r = ops.submit(f"land-{lat:+.1f}{lon:+.1f}", [act],
                   [Expect("land", rf"{asm}|site:moon|LANDED|TOUCHDOWN|Touchdown", [asm, "RUD", "site:moon"]),
                    Expect("playback", r"", [], kinds=("flight_playback",), pred=lambda d: d.get("assembly_id") == asm)], timeout_ticks=int(max(a.tof_hours, 0) / 8.64) + 14)
    pb = (r.get("playback") or {}).get("data") or {}
    rec = {"tick": tick() if not ops.dry else None, "asm": asm, "lat": lat, "lon": lon, "receipt": (r.get("land") or {}).get("summary"),
           "outcome": pb.get("outcome"), "touchdown_ms": pb.get("touchdown_speed_ms"), "fuel_left_t": pb.get("propellant_remaining_t"), "diag": pb.get("diagnostic")}
    if not ops.dry:
        with open(CAL, "a") as f:
            f.write(json.dumps({"land": rec}) + "\n")
        ops.put(**{f"{a.who}_node": f"site:moon:{lat}:{lon}", f"{a.who}_landing": rec})
        if pb.get("outcome") != "success":
            raise Abort(f"descent outcome {pb.get('outcome')}: {pb.get('diagnostic')}")
    log(f"landing: {rec}")


STACK = {  # stage-2 manifest (stage2_manifest.md): 7 x2 flights to moon_lander_l4; rig kit rides stowed, LH2 last
    1: dict(kits=["lander"], deploy="lander", cargo={"lox": 5.5}),
    2: dict(kits=["rig"], deploy=None, cargo={"lox": 0.5}),
    3: dict(kits=[], deploy=None, cargo={"lox": 23.1}),
    4: dict(kits=[], deploy=None, cargo={"lox": 23.1}),
    5: dict(kits=[], deploy=None, cargo={"lox": 23.1}),
    6: dict(kits=[], deploy=None, cargo={"lox": 23.1}),
    7: dict(kits=[], deploy=None, cargo={"lh2": 18.0, "lox": 5.1}),   # last: arrive <= window-2
}


def onboard_t(ops, key):
    """Lander/tug propellant onboard: live fuel_t from telemetry_pulse when in pass (includes LH2 boil-off), else tracked state."""
    asm = ops.state.get(f"{key}_asm")
    p = pulse_asm(asm) if (asm and not ops.dry) else None
    if p and p.get("fuel_t") is not None:
        return float(p["fuel_t"])
    return ops.state.get(f"{key}_lox", 0.0) + ops.state.get(f"{key}_lh2", 0.0)


def fuel_cargo(ops, target, kits):
    """Propellant cargo for one x2 flight: fill the payload, but never more than the target's tank needs
    after the expected launcher residual (so nothing is left lying in node storage)."""
    kit_t = sum(ops.state.get(f"{k}_kit_t", DRY_T[k]) for k in kits)
    room = LIFTER_PAYLOAD_T - kit_t - PAYLOAD_MARGIN_T
    need = PROP_T[target] - onboard_t(ops, target) - RESID_EXPECT_T * 0.97
    total = max(0.0, min(room, need))
    lox, lh2 = split(total)
    return {"lox": lox, "lh2": lh2} if total > 0.05 else {}


def step_stack_kits(ops, a):
    """Build the stage-2 kits on Earth (they keep their value stowed). Launch only after gate G1."""
    for what in a.which:
        build_kit(ops, what, f"{what}-{ops.tag}", mode=a.kit_mode)


def step_stack_flight(ops, a):
    n = a.n
    spec = STACK[n]
    kits = list(spec["kits"]) + (["tug"] if a.with_tug else [])
    cargo = json.loads(a.cargo) if a.cargo else dict(spec["cargo"])
    log(f"stack flight {n}: kits {kits} cargo {cargo} (lander onboard ≈ {ops.state.get('lander_lox', 0)}+{ops.state.get('lander_lh2', 0)} t)")
    fl = f"st{n}"
    subs = ["fly", "arrive", "bind", "scrap"]
    todo = subs[subs.index(a.from_sub):] if a.from_sub else subs
    if "fly" in todo:
        x2_flight(ops, fl, kits, cargo)
    if "arrive" in todo:
        arrive(ops, fl, "lander", f"lander-{ops.tag}", PROP_T["lander"], cargo, deploy_kit=spec["deploy"])
    if "bind" in todo and n == 1:
        bind_programs(ops, ops.get("lander_asm"), PROGRAMS["park_site"], descent=True)
    if "scrap" in todo:
        scrap(ops, fl, force=a.force)


def step_deploy(ops, a):
    """Deploy a stowed kit (e.g. the tug at leo_freeflyer) and bind the parking site program (conjunction evasion)."""
    kit, label = ops.get(f"{a.what}_kit"), f"{a.what}-{ops.tag}"
    r = ops.submit(f"deploy-{a.what}", [{"kind": "deploy_kit", "kit_id": kit, "label": label}],
                   [Expect("deploy", rf"deployed kit {kit} as '{re.escape(label)}' \((asm-\d+)\)", [kit])], timeout_ticks=12)
    asm = re.search(r"\((asm-\d+)\)", r["deploy"]["summary"]).group(1) if r["deploy"] else f"<{a.what}_asm>"
    ops.put(**{f"{a.what}_asm": asm})
    bind_programs(ops, asm, PROGRAMS["park_site"], descent=False)


def step_fuel_flight(ops, a):
    """Propellant-only x2 flight into a vehicle already at leo_freeflyer (tug fuelling, extra lander top-up)."""
    kits = a.kits or []
    cargo = fuel_cargo(ops, a.target, kits)
    fl = f"fuel-{a.target}-{a.n}"
    subs = ["fly", "arrive", "scrap"]
    todo = subs[subs.index(a.from_sub):] if a.from_sub else subs
    log(f"{fl}: kits {kits} cargo {cargo}, {a.target} onboard ≈ {onboard_t(ops, a.target):.2f} t")
    if "fly" in todo:
        x2_flight(ops, fl, kits, cargo)
    if "arrive" in todo:
        dk = a.target if (a.target in kits and not ops.state.get(f"{a.target}_asm")) else None   # tug kit rides along: deploy+fill in one batch
        arrive(ops, fl, a.target, f"{a.target}-{ops.tag}", PROP_T[a.target], cargo, deploy_kit=dk)
    if "scrap" in todo:
        scrap(ops, fl, force=a.force)


def step_rig_deploy(ops, a):
    """On the surface after the lander touched down with kits:[rig kit]: deploy, bind site_mine_v1, set the mining policy."""
    kit = ops.get("rig_kit")
    label = f"rig-{ops.tag}"
    r = ops.submit("rig-deploy", [{"kind": "deploy_kit", "kit_id": kit, "label": label}],
                   [Expect("deploy", rf"deployed kit {kit} as '{re.escape(label)}' \((asm-\d+)\)", [kit])], timeout_ticks=16)
    asm = re.search(r"\((asm-\d+)\)", r["deploy"]["summary"]).group(1) if r["deploy"] else "<rig_asm>"
    ops.put(rig_asm=asm)
    ops.submit("rig-bind", [{"kind": "bind_site_autonomy", "assembly_id": asm, "program_id": PROGRAMS["mine_site"]},
                            {"kind": "set_policy", "assembly_id": asm, "extract_target": "rare_earths", "recipe": "refine_rare_earths", "duty_cycle": 1.0, "enabled": True}],
               [Expect("bind", rf"bound Edge Site Autonomy '{PROGRAMS['mine_site']}'.*{asm}", [asm]), Expect("policy", rf"updated policy on {asm}", [asm])], timeout_ticks=16)


def step_shoot(ops, a):
    """fire_mass_driver: rig -> catch node. Insufficient stock fails for free, so --every N simply tries every N ticks."""
    asm = a.asm or ops.get("rig_asm")
    n = 0
    while True:
        act = {"kind": "fire_mass_driver", "assembly_id": asm, "destination_node": a.dest, "cargo": {a.commodity: a.tonnes}}
        try:
            r = ops.submit(f"shoot-{a.dest}-{n}", [act], [Expect("shot", rf"{asm}|mass.driver|fired|catapult", [asm, "mass_driver", a.commodity])], timeout_ticks=10)
            if r["shot"] and not ops.dry:
                with open(CAL, "a") as f:
                    f.write(json.dumps({"shot": {"tick": r["shot"]["tick"], "dest": a.dest, "t": a.tonnes, "receipt": r["shot"]["summary"]}}) + "\n")
        except Abort as e:
            if not a.every:
                raise
            log(f"shot {n} not fired: {e}")
        n += 1
        if not a.every or ops.dry:
            return
        ops.wait_until_tick(tick() + a.every)


def step_haul(ops, a):
    """Tug legs: 'out' leo_freeflyer->llo_depot, 'back' llo_depot->leo_freeflyer with refined_rare as cargo
    (taken from llo_depot node inventory, where catapult pods land). Same planner/receipt logic as depart."""
    a.who = getattr(a, "who", None) or "tug"
    if a.leg == "out":
        a.origin, a.dest, a.cargo = LEO, LLO, None
    else:
        a.origin, a.dest = LLO, LEO
        a.cargo = json.dumps({"refined_rare": a.tonnes}) if a.tonnes else None
    a.kits = None
    step_depart(ops, a)


def step_transfer(ops, a):
    """transfer_cargo of delivered metal at a node to a buyer company (custody hand-over for P2P/contract sales)."""
    ops.submit("transfer", [{"kind": "transfer_cargo", "node_id": a.node, "to_company_id": a.to_company, "cargo": {a.commodity: a.tonnes}}],
               [Expect("transfer", rf"{a.to_company}|transferr", [a.to_company, a.node])], timeout_ticks=10)


def step_probe_md(ops, a):
    """Free probe: is leo_freeflyer a legal mass-driver destination? 0.05 t pod; a refusal costs nothing."""
    a.dest, a.tonnes, a.every = LEO, 0.05, 0
    step_shoot(ops, a)


MD_PROBE_DESTS = ["leo_freeflyer", "lunar_gateway", "eml2_halo", "geo_ring", "llo_depot"]


def step_md_probes(ops, a):
    """Free destination probes (H_haul.md): one batch per catch node, 0.01 t while the rig holds no stock, so every shot is
    refused for free. 'insufficient <commodity>' = destination accepted; any other text = destination rule. Logged to CAL."""
    asm = a.asm or ops.get("rig_asm")
    for d in a.dests or MD_PROBE_DESTS:
        act = {"kind": "fire_mass_driver", "assembly_id": asm, "destination_node": d, "cargo": {a.commodity: a.tonnes}}
        r = ops.submit(f"mdprobe-{d}", [act], [Expect("probe", rf"{asm}|mass.driver|fired|catapult", [asm, "mass_driver", d])],
                       timeout_ticks=10, soft=True)
        if not ops.dry:
            with open(CAL, "a") as f:
                f.write(json.dumps({"md_probe": {"tick": tick(), "dest": d, "t": a.tonnes, "result": r.get("probe")}}) + "\n")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tag", default="s1")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--attempt", type=int, default=0)
    p.add_argument("--ascent", default=PROGRAMS["ascent"], help="ascent program bound on the lifter_x2")
    sp = p.add_subparsers(dest="step", required=True)
    s = sp.add_parser("upload"); s.add_argument("names", nargs="*")
    s = sp.add_parser("pathfinder-flight"); s.add_argument("--from-sub", choices=["kit", "fly", "arrive", "bind", "scrap"])
    s.add_argument("--kit-mode", choices=["packed", "repack"], default="packed"); s.add_argument("--force", action="store_true")
    planner = "uv run -q python -m tools.moon_transfer --tick {tick} --max-dv 4.0 --from {origin} --to {dest} --assembly {asm}"
    for name in ("depart", "haul"):
        s = sp.add_parser(name)
        s.add_argument("--asm"); s.add_argument("--planner", default=planner); s.add_argument("--action-file")
        s.add_argument("--now", action="store_true", help="submit immediately instead of waiting for depart_tick-1")
        s.add_argument("--wait-arrival", action="store_true")
        if name == "depart":
            s.add_argument("--who", default="pf1"); s.add_argument("--origin", default=LEO); s.add_argument("--dest", default=LLO)
            s.add_argument("--kits", nargs="*"); s.add_argument("--cargo", help='JSON, e.g. {"lox": 1.0}')
        else:
            s.add_argument("leg", choices=["out", "back"]); s.add_argument("--tonnes", type=float, default=0.0)
            s.add_argument("--who", default="tug", choices=["tug", "tugh"])
    s = sp.add_parser("scan"); s.add_argument("--asm"); s.add_argument("--preset", nargs="*", choices=list(SWATHES)); s.add_argument("--swathe", action="append")
    s = sp.add_parser("ingest"); s.add_argument("--top", type=int, default=15); s.add_argument("--max-slope", type=float, default=15.0); s.add_argument("--max-boulder", type=float, default=0.3)
    s = sp.add_parser("land"); s.add_argument("--asm"); s.add_argument("--who", default="pf1"); s.add_argument("--lat", type=float); s.add_argument("--lon", type=float)
    s.add_argument("--from-rank", type=int); s.add_argument("--tof-hours", type=float, default=1.0, help="0 = omit the field"); s.add_argument("--kits", nargs="*")
    s = sp.add_parser("stack-kits"); s.add_argument("which", nargs="+", choices=["lander", "rig", "tug", "tugh"]); s.add_argument("--kit-mode", choices=["packed", "repack"], default="packed")
    s = sp.add_parser("stack-flight"); s.add_argument("n", type=int, choices=list(STACK)); s.add_argument("--with-tug", action="store_true")
    s.add_argument("--cargo", help='override cargo JSON, e.g. {"lh2": 18.0, "lox": 5.1}')
    s.add_argument("--from-sub", choices=["fly", "arrive", "bind", "scrap"]); s.add_argument("--force", action="store_true")
    sp.add_parser("rig-deploy")
    s = sp.add_parser("deploy"); s.add_argument("what", choices=["tug", "tugh", "lander", "pf1"])
    s = sp.add_parser("fuel-flight"); s.add_argument("target", choices=["tug", "tugh", "lander", "pf1"]); s.add_argument("--n", type=int, default=1)
    s.add_argument("--kits", nargs="*"); s.add_argument("--from-sub", choices=["fly", "arrive", "scrap"]); s.add_argument("--force", action="store_true")
    s = sp.add_parser("shoot"); s.add_argument("--asm"); s.add_argument("--dest", default=LLO); s.add_argument("--tonnes", type=float, default=0.4)
    s.add_argument("--commodity", default="refined_rare"); s.add_argument("--every", type=int, default=0)
    s = sp.add_parser("probe-md-leo"); s.add_argument("--asm"); s.add_argument("--commodity", default="refined_rare")
    s = sp.add_parser("md-probes"); s.add_argument("--asm"); s.add_argument("--commodity", default="refined_rare")
    s.add_argument("--tonnes", type=float, default=0.01); s.add_argument("--dests", nargs="*")
    s = sp.add_parser("transfer"); s.add_argument("--node", default=LEO); s.add_argument("--to-company", required=True)
    s.add_argument("--commodity", default="refined_rare"); s.add_argument("--tonnes", type=float, required=True)
    a = p.parse_args(argv)
    PROGRAMS["ascent"] = a.ascent
    ops = Ops(a.tag, a.dry_run, a.attempt, a.step)
    fn = {"upload": step_upload, "pathfinder-flight": step_pathfinder, "depart": step_depart, "haul": step_haul, "scan": step_scan,
          "ingest": step_ingest, "land": step_land, "stack-kits": step_stack_kits, "stack-flight": step_stack_flight,
          "rig-deploy": step_rig_deploy, "deploy": step_deploy, "fuel-flight": step_fuel_flight, "shoot": step_shoot, "probe-md-leo": step_probe_md, "md-probes": step_md_probes, "transfer": step_transfer}[a.step]
    try:
        fn(ops, a)
    except Abort as e:
        log(f"ABORT [{a.step} tag={a.tag}]: {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
