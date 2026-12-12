# SubQ re-review: fakeserver (08bc16e) + catalog_check (498320b)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A41daf164-3e12-4d69-a8c4-492c70316761`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:38:40.810Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:38:40.811Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-fc origin/main`; remove it at the end. Targets at origin/main: (A) spacerace/fakeserver/ + tests/test_e2e.py + tests/test_economy.py changes in 08bc16e; (B) spacerace/tools/catalog_check.py + tests + scripts/kickoff.sh changes in 498320b. Official contract: spacerace/docs_snapshot/ (protocol, actions, flight-vm, physics, quickstart).

(A) Prior review findings claimed fixed: launches fly the loaded tanks (empty -> failed receipt, short -> RUD/vehicle lost); refuel fails on short/empty and home pad only; VM sandbox with no Python builtins, import math only, 4k ops/step, 12M/flight, depth 16, 256 items, 64 KiB mem, runtime errors -> vm_error and the stand charges; playback 'success' vs stand 'orbit_achieved' with explicit map; destination + tof/fpa checked at enqueue; 400s for unknown spaceport/bad after_seq; JSON 404; spot sells at 0.50x mid; deterministic ticks via FakeServer.step(); enqueue checks for economy actions; NEV = cash + escrow - debt. Verify each with scratch scripts; especially try to escape the VM sandbox (dunder attribute access, getattr-free tricks, string formatting, recursion bombs, huge lists, while True) and to make the e2e pass with a broken control step. Remaining known gaps (per-node custody, non-home tariffs, cancel_listing, ticket expiry, 429 caps) are accepted for now.
(B) Prior findings claimed fixed: inf/NaN/huge ints/strings -> MISSING; bool fields need bools; a <= 0, ZeroDivision/Overflow caught; any crash exits 2 so kickoff stops even with --accept-diff; directory/deep JSON -> 2; strict --json; kickoff tests for exit 2/3. Verify with hostile catalogs.
Run `cd /tmp/wt-fc/spacerace && uv sync -q && timeout 240 uv run pytest -q` and test_e2e.py 5 times.

FINAL message plain text, not a tool call: two sections (A) and (B), each starting with exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS", then ranked defects (file:line, input, expected vs actual, minimal fix) and nitpicks. Terse.

### Assistant · 2026-12-12T10:51:36.138Z

(A) 08bc16e -- fakeserver, test_e2e, test_economy

VERDICT: DEFECTS

1. `fakeserver/actions.py:62` `_is_number` accepts non-finite floats.
   Input: `POST /v1/company/actions {"actions":[{"kind":"spot_trade","node_id":"earth","commodity":"lox","delta_tonnes":NaN}]}` (same for every NUMERIC_FIELDS value, e.g. refuel `*_tonnes`).
   Expected: 400 bad_request, as `actions.py:105` already does for non-finite listing prices.
   Actual: 200 `ok:true`; `cash_usd` and inventory become NaN; whoami then serves `"cash_usd": NaN` (invalid JSON), and `cost > self.cash` is False forever, so every later purchase succeeds without payment. `abs(NaN) > 500` also passes the spot-trade cap.
   Minimal fix: `return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)`.

2. `fakeserver/vm.py:158` module-level code is exec'd with no trace and no op budget.
   Input: upload_flight_software source `while True:\n    pass\n\ndef step(telem, mem):\n    return {}\n` via `/v1/company/actions`.
   Expected: a compile_error like the one inside step, where `while True` immediately yields "> 4000 ops in one step".
   Actual: `compile_step` never returns; the tick loop blocks and the whole server wedges (GET /v1/health times out 1 s later). Module-level `sum(range(10**9))` similarly costs 6.4 s per upload.
   Minimal fix: run the module-level exec under the same `sys.settrace` counter as `BudgetedProgram`, or restrict module-level statements in `lint_tree`.

3. `fakeserver/vm.py:184` catches only `(TypeError, ValueError)`; `OverflowError` escapes `fly_ascent`.
   Input: stand script `def step(telem, mem):\n    return {'throttle': pow(2, 10**5), 'pitch_deg': 90.0}\n` (`pow` is a documented builtin; huge ints are legal VM values).
   Expected: 200 with outcome `script_error`/`vm_error` (a string throttle already gives `script_error`).
   Actual: `POST /v1/company/test-stand/flight` returns HTTP 500, traceback at `sim/ascent.py:225` `float(commands['throttle'])`.
   Minimal fix: add `OverflowError` to the except tuple at vm.py:184 (or float-convert commands inside the VM and map failures to VmError).

Nitpicks:
- `fakeserver/vm.py:95-111` charges one op per line event, so builtins get unbounded C work for one op: `max(range(10**9))` = 8.0 s in a single step, `sum(range(10**8))` = 0.6 s, `[0]*10**7` / `'a'*10**8` allocate freely. The documented 4,000 ops/step does not bound wall clock or memory. Fix: charge `len(range)` (or cap range span), cap `pow` exponents and sequence sizes.
- `fakeserver/world.py:277` negative refuel tonnes are silently clamped (`max(0.0, min(value, ...))`) and only surface as a short-load receipt; a per-action validation error would be clearer.

Verified clean: full suite 338 passed; `tests/test_e2e.py` 5/5 passed (1.40-1.46 s); determinism (same actions -> identical packet stream twice); sandbox escape attempts all blocked (dunders, `getattr`, `.format`, f-strings, `__builtins__`, `math.__dict__`, `math.pi.__class__`, `{}.get.__self__`, `while True`/`range(10**12)` in step, recursion depth, nested shared-exponential lists, huge list/str); an e2e with a first_orbit stepper that buys but never loads fuel fails in 0.6 s, so the test is not vacuous.

(B) 498320b -- catalog_check, its tests, scripts/kickoff.sh

VERDICT: CLEAN

Hostile catalogs checked: inf/NaN/huge int/string-as-number/bool-as-number -> MISSING (never a crash); bool fields reject ints (`reusable: 0` -> MISSING); `semi_major_axis_km` 0 -> Malformed, 1e-320 -> no Infinity in `--json` (strict JSON parses); inverted corridor, list lat, dict-instead-of-list records -> MISSING; directory, missing, empty, scalar, 200k-deep and non-JSON input -> exit 2 "BAD CATALOG"; the crash path stays exit 2 even with `--allow-missing`, and `scripts/kickoff.sh:117` always stops on exit 2 (exit 3 only continues with `--accept-diff`); kickoff/catalog tests 26 passed.

Nitpick: `tools/catalog_check.py:355` catches `JSONDecodeError` but not plain `ValueError`; a >4300-digit integer literal raises `ValueError` from `json.loads` and is reported as "checker crashed" instead of "is not valid JSON". Exit code is still the correct 2. Fix: add `ValueError` to that except tuple.
