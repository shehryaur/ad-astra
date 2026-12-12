# SubQ merge + review t2-nochute (c2d52c7)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ad6ceb241-9c63-4093-b538-1968262c4713`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:56:47.680Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:56:47.680Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-nochute origin/main`; remove at the end.

Step 1 MERGE origin/t2-nochute (c2d52c7, gleeful-spruce): removes the undocumented chute_deploy output and chute_armed latch from flight_sw/reentry.py; sim/reentry.py now auto-deploys chutes when has_chutes is true; tests/test_return_keys.py audits that every flight_sw return dict uses only keys documented for its FlightPhase. `git merge --no-ff origin/t2-nochute`; resolve conservatively. Full suite (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), VM lint on flight_sw/*.py, harness vm_budget. Only if green: push to main. Merge commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Step 2 REVIEW (20 min): (a) compare test_return_keys.py's allowed-key table against spacerace/docs_snapshot/flight-vm.txt section 2.2 (Return Command Dictionary by FlightPhase) line by line for every phase our programs use, including value ranges (e.g. aoa_cmd_deg -30..30, bank_deg -180..180, throttle 0.0 or 0.32..1.0, active_engines 1..N) and whether the test checks ranges, not only key names; (b) confirm no flight_sw program can emit an out-of-range value (clamps present); (c) reproduce 20 seeds for stand entry 8 t, 14 t and -6.0 deg; (d) VM limits.

FINAL message MUST be plain text even if out of time: merged SHA (or why not), `VERDICT CLEAN` or `VERDICT DEFECTS`, short results table, defects file:line + fix. Under 300 words. Hard stop 35 minutes. No network.

### Assistant · 2026-12-12T12:06:22.202Z

Merged and pushed: **d310b1d** (origin/main, after re-merging origin/main four times as other agents pushed; full suite re-run after each code-changing merge).

VERDICT CLEAN

| Check | Result |
|---|---|
| Full suite after merge | 699 passed |
| VM lint flight_sw/*.py | OK: ascent, booster_landing, reentry |
| harness/vm_budget.py | PASS all 3; max 406/4000 ops/step, mem ≤332 B/65,536, source ≤6,205/24,576 B |
| (a) test_return_keys CONTRACT vs flight-vm 2.2 | Matches key sets, required/optional flags and ranges for ascent, booster_landing, atmospheric_reentry (throttle 0.0 or 0.32..1.0; pitch -90..90 / -180..180; aoa -30..30; bank -180..180; engines ≥1; bool flags). Test does check literal ranges and has negative tests for bad key/range/missing key. |
| (b) Runtime ranges | Clamped: ascent pitch clamp(-40,90), throttle 0.75/1.0; reentry aoa clamp(15,30), bank 0/180, throttle 0.0; booster pitch from atan2 (≤180) plus terminal clamp(72,108), throttle clamp(0.32,1.0), engines clamp(1,9). |
| (c) 20 seeds | 8 t @ -3.5°: 20/20 landed; 8 t @ -6.0°: 20/20; 14 t @ -3.5°: 20/20; 14 t @ -6.0°: 20/20. Worst TD 7.42 m/s (limit 8), worst load 11.6 g (limit 14.5). |
| (d) VM limits | Within op, mem and source budgets. |

Defects: none.

Non-blocking note: test_return_keys only range-checks values it can evaluate statically (literals/module constants); computed values such as `aoa`, `pitch` and `throttle` are skipped, and `active_engines` has no upper-bound check against N. The (b) clamp review covers the computed values.
