# SubQ review: integration vs API contract

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A9ec45af3-7c55-47d5-a80e-8bcd27baf52c`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T08:45:44.068Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T08:45:44.069Z

Act as the review sub-agent for this task.

Review only; do not edit files. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Check that the pieces fit each other and the official API for match day (today, kickoff 10:30). Pieces: spacerace/ingestor/ (stream recorder), spacerace/flight_sw/ascent.py (onboard flight program for a Python-subset VM), spacerace/tools/lint_vm.py, spacerace/astro/, spacerace/control/. Official specs saved as text in /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/ : docs_flight-vm.body.txt, docs_actions.body.txt, docs_protocol.body.txt, quickstart.body.txt, docs_skill.body.txt (read them fully).

Verify: (1) flight_sw/ascent.py uses only VM-legal grammar and builtins, only real telem keys, returns legal command keys/ranges for phase ascent, explicitly cuts throttle to 0 inside the orbit envelope (peri>=145 km, e<0.22, apo<4*target), stays under 24,576 bytes and op budgets; is lint_vm.py strict enough (e.g. does it catch unsupported builtins, attribute access like math.foo that doesn't exist, try/with, imports)? (2) every action the control plane sends has exactly the documented field names (deny_unknown_fields) and value types; (3) control reads telemetry_pulse fields that the protocol actually emits (cash, home_weather.clearance, assemblies[].fuel_t, assembly_id) and flight_playback outcome strings ("success" etc.); (4) control/__main__.py's first-orbit path: whoami fields, catalog spaceport fields, azimuth inside corridor; (5) anything that would fail at 10:30 on first contact with the real server.

Report: ranked concrete mismatches (file:line, doc quote, fix), then risks you cannot resolve without the live server. Terse.

### Assistant · 2026-12-12T08:45:44.723Z

I'll start by exploring the repo structure and reading the official specs.

### Assistant · 2026-12-12T08:45:48.935Z

Reading the official specs first.

### Assistant · 2026-12-12T08:45:56.923Z

Specs read. Now the code.

### Assistant · 2026-12-12T08:54:13.535Z

Review complete (read-only). Five specs, all review targets, and the local checks: `lint_vm.py flight_sw/ascent.py step` → OK, `pytest -q` → 81 passed. `ascent.py` is 2,848 B (limit 24,576) and uses no loops, so op budgets are fine.

## Ranked mismatches (concrete, fixable now)

1. **`flight_sw/ascent.py:46,68` uses `math.sqrt` / `math.atan2` / `math.degrees`.** The VM spec guarantees only the bare builtins: *"abs, fabs, sqrt, sin, cos, ... atan2, ... radians, degrees, clamp(x, lo, hi), ... math.pi, math.e, math.tau"* (`docs_flight-vm:23`). `math.sqrt` is not in that list, and `lint_vm.py` never inspects `math.*` attributes, so this passes lint but could be a runtime `VmError` on the first step. **Fix:** use bare `sqrt(...)`, `atan2(...)`, `degrees(...)` and delete `import math`.

2. **`flight_sw/ascent.py:47-50,59` returns and unpacks a tuple.** Documented types are *"IEEE-754 f64 floats, ints, bools, strings, None, list, dict (d[k], d.get(k, default))"* (`docs_flight-vm:22`) — no tuple, and tuple-unpacking assignment is not in the grammar (`docs_flight-vm:18`: *"import math, def, return, if / elif / else, while, for x in range(...) / list, break, continue, pass"*). If the VM rejects tuple values, every step fails. **Fix:** return a list and index it (`aps = compute_apsides(telem)`; `apo = aps[0]` ...).

3. **`ingestor/transport.py:110-114`: `websockets.connect` with defaults.** Default `max_size` is 1 MiB; `flight_playback` carries a full 0.5 s `telemetry` (and `booster_telemetry`) trace (`docs_protocol:259-297`), which can exceed it → close 1009 → reconnect replays the same oversized packet forever. No `origin` is sent either, though `docs_protocol:8` says *"WebSocket Origin: wss://<MATCH_SERVER> (or ws:// on local dev)"*. **Fix:** `websockets.connect(url, max_size=None, origin=..., ping_interval=..., ping_timeout=...)`.

4. **`tools/lint_vm.py` is far weaker than the documented grammar** (`lint_vm.py:11-24,38,45-57`). I ran `lint_vm_source` on snippets and it returned `[]` for: list comprehension, f-string, set literal, walrus, `raise`, `math.factorial`, `@=`, and a `def step()` with the wrong signature. Doc: the grammar above, plus *"is / is not ..., lambda, class, try / except / finally, with, global / nonlocal, del, assert, yield, augmented operators //=, %=, **=, external imports, or I/O"* (`docs_flight-vm:24-26`) and the entry contract *"def step(telem, mem): -> dict"* (`docs_flight-vm:10`). This is the only guard before upload, and it false-OK'd `ascent.py`. **Fix:** forbid `ListComp/SetComp/DictComp/GeneratorExp/JoinedStr/FormattedValue/Set/NamedExpr/Raise/MatMult/Starred`, validate `math.<attr>` against the published set, and check the entry def's args are exactly `(telem, mem)`.

5. **`flight_sw/ascent.py:62` SECO has no latch and omits the apoapsis bound.** `docs_physics:109`: *"Succeeds only when periapsis_m >= min_safe_peri, e < 0.22, apoapsis_m < 4 * target_alt, AND your flight computer explicitly commands SECO (active_throttle < 0.01)."* With `peri >= 148 km` and `e < 0.22` the apo bound can't currently be violated (apo ≤ ~231 km), but if the server doesn't accept the cut tick the next tick re-ignites at 0.75/1.0 throttle. **Fix:** add `apo < 4.0 * APO_TARGET_M`, and latch via `mem` (`if mem.get("seco"): ...`) so a post-cut sample can never re-ignite.

6. **`ingestor/runner.py:106-126` skips the mandated cold-recovery snapshot on epoch reset.** `docs_protocol` §4.1: *"Record the epoch transition, reset last_seq = 0, and re-bootstrap state via one cold-recovery snapshot (GET /v1/company/state) + stream replay from after_seq = 0."* The runner records the transition and replays, but never fetches `/v1/company/state`. Not a 10:30 blocker (fresh cursor doesn't reset), but it matters after a server restart. **Fix:** one state fetch after a reset, or document why replay-only suffices.

7. **`control/missions.py:70` `round(launch_azimuth_deg, 3)` can exit the corridor.** `choose_azimuth` includes the exact bounds as candidates; rounding a bound like `119.9995` → `120.0` would make `launch_transit` return 400 (*"Validated against spaceport [min_azimuth_deg, max_azimuth_deg]"*, `docs_actions:127`). **Fix:** clamp to `[min, max]` after rounding.

No other mismatches: `ascent.py` telem keys (`r_m, body_radius_m, body_mu_m3_s2, v_radial_ms, v_tangential_ms, alt_m, dyn_pressure_pa, max_q_limit_pa, stage_idx, stage_fuel_t, fairing_attached`) and command fields/ranges (`throttle` 0.0|0.32..1.0, `pitch_deg`, `stage_sep`, `fairing_jettison`) are all documented; the five action payloads match `deny_unknown_fields` schemas exactly; `WorldView` reads only documented `telemetry_pulse` fields (`tick, cash, credit_debt, home_spaceport_id, home_weather.clearance, assemblies[].assembly_id/fuel_t`) and `flight_logs` only documented `flight_playback` fields; whoami fields used are documented, and the catalog spaceport fields (`id, lat_deg, lon_deg, min_azimuth_deg, max_azimuth_deg`) match `docs_physics:22`.

## Risks needing the live server (ranked)

1. **`stage_idx` base / `stage_fuel_t` semantics** (`ascent.py:65`). The spec lists both keys but never says whether `stage_idx` is 0- or 1-based or whether `stage_fuel_t` is current-stage or total. If 1-based, staging never fires and the mission never reaches orbit. First action at 10:30: run the $2,000 flight stand and log telem; or make staging index-agnostic with a `mem` latch keyed on observed `stage_idx` changes.
2. **Tuned constants vs the real catalog** (`ascent.py:7-8` admits *"Re-tune after kickoff"*). The SECO/staging/max-Q constants were tuned on the local twin; real masses, Isp, and max Q may differ. The flight stand is the only cheap validator.
3. **VM tuple support** (finding 2) — no local VM exists, so only the stand can prove it.
4. **`flight_playback` outcome string and timing.** Only `"success"` is documented (`docs_protocol:277`); `missions.py` also accepts `"orbit_achieved"` and fails on anything else. If the playback is delayed past `FLIGHT_TIMEOUT_TICKS = 40`, the mission just waits (no failure), which is safe; if the string differs, the mission fails. Watch the first playback.
5. **WebSocket Origin/max frame** (finding 3) — confirm the handshake and one real playback frame.
6. **Batch ordering** is fine: the quickstart itself sends the three trades + refuel in one batch and upload + bind + launch in one batch (`quickstart:122-138`), so no change needed.
