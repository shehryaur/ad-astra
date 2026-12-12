# SubQ re-review 2b: integration + flight_sw

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A49afa20c-4e02-4493-8d8d-3cd138f2af00`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:06:24.682Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:06:24.683Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp is fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; run `git pull` first and review HEAD (742dce3 or later). The live server starts at 10:30 today. Official specs as plain text in /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/ : docs_flight-vm.body.txt, docs_actions.body.txt, docs_protocol.body.txt, quickstart.body.txt, docs_physics.body.txt (read fully).

Check, in this order, and keep going even if one check is long:
1. spacerace/flight_sw/ascent.py and spacerace/flight_sw/booster_landing.py against the VM grammar (only documented builtins/types/statements; no tuples; 4,000 ops/step; 24,576 B; mem 65,536 B), real telem keys only, legal command keys and ranges per phase (ascent pitch -90..90; booster_landing pitch -180..180 with explicit retrograde; throttle exactly 0.0 or 0.32..1.0), explicit SECO latched in mem with peri >= 145 km, e < 0.22, apo < 4*target.
2. spacerace/tools/lint_vm.py: try to sneak undocumented syntax past it (write snippets, run `uv run python tools/lint_vm.py file step` from spacerace/). Also look for false positives on documented syntax.
3. spacerace/control/: every action payload's field names vs docs_actions (deny_unknown_fields); telemetry_pulse / action_receipt / flight_playback fields read vs docs_protocol.
4. spacerace/ingestor/transport.py websocket settings vs docs_protocol.
Run `cd spacerace && uv run pytest -q`.

Your FINAL message must be the report (do not end on a tool call): ranked concrete mismatches (file:line, doc quote, fix), likely first-contact failures, and what you verified clean. Terse.

### Assistant · 2026-12-12T09:12:18.401Z

# Review report — systems-of-intelligence @ 742dce3 (git pull: already up to date)

`cd spacerace && uv run pytest -q` → **142 passed** in 0.61 s.

## Ranked mismatches

1. **`flight_sw/booster_landing.py:49` — throttle can be illegal `(0, 0.32)`.**
   Doc: `docs_flight-vm.body.txt:39` `booster_landing{"throttle": 0.0 | 0.32..1.0, ...}`.
   `clamp(..., 0.0, 1.0)` returns any value in between. Over 50 seeds: 32 illegal commands, min **0.013** (e.g. alt 543 m, v_up −241 m/s → 0.070). The twin masks it: `sim/booster.py:109` applies `clamp(throttle, 0.32, 1.0)`, and the 5-seed test set happens to produce none (min nonzero 0.365). Server-side: out-of-range field → 400 bad_request.
   Fix: `if throttle > 0.0: throttle = max(throttle, 0.32)` (or return 0.0 explicitly).

2. **`flight_sw/ascent.py:23,74` — abort SECO can latch below the 145 km floor.**
   Doc: `docs_physics.body.txt:109` “Succeeds only when periapsis_m >= min_safe_peri, e < 0.22, apoapsis_m < 4 * target_alt”; Earth `min_safe_peri = 145 km` (`docs_physics.body.txt:128`). `ABORT_PERI_M = 130000.0`, and the branch latches `mem["seco"]` at `peri >= 130 km` → a 130–145 km orbit scores nothing.
   Fix: `ABORT_PERI_M >= 145_000`.

3. **`tools/lint_vm.py:109-113` — I/O reachable through a subscript callee bypasses lint.**
   Doc: `docs_flight-vm.body.txt:26` “NOT Supported (Compile Error …): … external imports, or I/O.”
   `__builtins__["open"]("f")` and `[print][0]("hi")` both lint OK (only `Name` callees are checked).
   Fix: reject `Call` unless `func` is a `Name` or `Attribute` with attr `get`.

4. **`tools/lint_vm.py:39` — non-VM constant types pass.** Doc types are float/int/bool/str/None/list/dict (`docs_flight-vm.body.txt:22`); `b"x"`, `1j`, `...` lint OK. Fix: in the Constant check allow only `(int, float, bool, str, NoneType)`.

5. **`tools/lint_vm.py:37,73-75` — def defaults/\*args/\*\*kwargs checked only on the entry.** `def helper(a, b=2)` or `def helper(*a, **k)` pass; the doc documents plain `def` only. Fix: run the arguments check on every `FunctionDef`.

6. **`tools/lint_vm.py:115-119` — loop `else` not rejected.** `for … else` / `while … else` pass; not a documented statement. Fix: reject `node.orelse`.

7. **`tools/lint_vm.py:39` — dict unpacking passes.** `{**d}`; documented dict surface is literals + `d[k]`/`d.get`. Fix: reject `ast.Dict` keys containing `None`.

8. **`tools/lint_vm.py:34,109-113` — `d.get` arity unchecked.** `d.get(k)` and `d.get(k, v, x)` pass although the doc shows `d.get(k, default)`. Related flight risk: `ascent.py:62,79` call one-arg `mem.get(...)`; if the VM requires the default this is a VmError. Fix arity check; pass explicit defaults in ascent.

9. **`tools/lint_vm.py:68,110` — false positive on nested defs.** A `def helper` inside `step` makes `helper()` fail as “unknown function” because `defined` only scans top level; the grammar lists `def` without a top-level restriction. Fix: collect defs scope-aware.

## Likely first-contact failures
- **Booster stand**: besides #1, the controller is tuned to the harness start (15 km, v_x=0), not the documented stand start (`docs_flight-vm.body.txt:62`: 62 km alt, 95 km downrange, v_r +380, v_t = v_rot+1550). Seeding the repo twin with the stand state: touchdown 12–60 m/s, pad error ~0.5 Mm for 20–120 t fuel (limits 3.5 m/s / 1.5 km RTLS) — approximate, but the local test state is not representative.
- **Ascent**: only on the low-fuel abort path (#2).
- **Linter holes (#3–#8)**: each burns a HITL attempt on a `compile_error` (400, $0) instead of failing before the stand.

## Verified clean
- **flight_sw**: both programs lint OK; only documented builtins/statements; no tuples; only real telem keys (`r_m, body_radius_m, body_mu_m3_s2, v_radial_ms, v_tangential_ms, alt_m, dyn_pressure_pa, stage_fuel_t, max_q_limit_pa, fairing_attached, mass_t`); ascent pitch −15..90 ⊂ −90..90, throttle 0.0/0.75/1.0; booster pitch 70..110 ⊂ −180..180 with explicit steering; SECO latched in mem gated on peri 160 km, e<0.22, apo<1.6 Mm; 3,431 B / 2,093 B, no loops in `step` (well under 4,000 ops/65,536 B).
- **control**: all five payloads (`spot_trade`, `refuel_assembly`, `upload_flight_software`, `bind_flight_software`, `launch_transit`) use documented field names only; valid phases/commodities; no `deny_unknown_fields` violations. `whoami`/worldview fields (`home_spaceport_id`, `fuel_t`, `in_transit`, `node_id`, `home_weather.clearance`) documented.
- **ingestor**: `telemetry_pulse` / `action_receipt` / `flight_playback` / `hello` / `stream_lagged` fields read in `store.py` and `worldview.py` all exist in docs_protocol; `transport.py` matches the protocol (wss `/ws/company/stream?ticket&after_seq`, `POST /v1/company/ws-ticket`, `GET /v1/company/stream` with `after_seq&limit<=1000`, Bearer, gzip, 0.5/1/2/5 s backoff, epoch reset, `stream_lagged` → HTTP backfill).
