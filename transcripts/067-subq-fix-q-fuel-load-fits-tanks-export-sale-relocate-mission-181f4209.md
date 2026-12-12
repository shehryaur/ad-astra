# SubQ fix Q: fuel load fits tanks, export_sale + relocate missions

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A181f4209-d84f-4de4-9050-77da8961f2a8`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:13:00.103Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:13:00.104Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixq origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope: spacerace/control/ (missions.py, economy.py, __main__.py) and tests (test_control.py, test_economy.py). Another agent is editing spacerace/strategy/ (it uses control's public builders read-only): keep existing function names/signatures stable; only ADD. Don't touch supervisor/, fakeserver/, ingestor/.

Contract: spacerace/docs_snapshot/actions (exact field names; deny_unknown_fields) and quickstart (tank capacities).
1. Fuel load must not exceed the documented tanks: quickstart says Stage 1 = 319.8 t lox + 90.2 t lch4, Stage 2 = 94.27 t lox + 15.73 t lh2 (totals lox 414.07, lch4 90.2, lh2 15.73). control/missions.py STARTER_FUEL_LOAD_T currently loads lox 414.1 and lh2 15.8 (over capacity; a rejected load after buying = cash spent, tanks empty, mission never re-buys). Set load to lox 414.0, lch4 90.2, lh2 15.7 (buy amounts stay 415/91/16); keep min_fuel_t = FUEL_FULL_FRACTION * load sum. Add a test asserting load <= documented capacities.
2. export_sale mission kind in control/economy.py, reusing the existing single-batch stepper: one spot_trade with delta_tonnes < 0 at node 'earth' (or an Earth spaceport id) for a commodity we hold; data builder validates commodity enum, finite tonnes > 0 and <= 500 (sell sends -tonnes), sets resource f"sell:{commodity}". Note in a comment: non-export goods take a 0.50x scrap haircut; only provenance-backed space exports get the demand-curve price.
3. relocate mission kind: earth_surface_transfer {from_spaceport, to_spaceport, assembly_id?, cargo?} per docs (2..10 ticks, $0.08/t-km). Single batch; resource f"assembly:{assembly_id}" when an assembly moves (so it can't overlap a first_orbit on the same rocket); completion = its ok receipt (then a later first-orbit uses the new spaceport). CLI: `python -m control relocate --from X --to Y [--assembly asm_starter_lifter_1]` enqueues it.
4. In missions.py the weather-giveup note already suggests earth_surface_transfer: point it at `python -m control relocate`.
Tests with the real ControlLoop + Ledger + StoreReader over spacerace/ingestor/schema.sql and an httpx MockTransport: exact payloads (field names) for export_sale and relocate; resource guard prevents relocate while first_orbit is active on the same assembly; spending keys never rotate. `cd /tmp/wt-fixq/spacerace && uv sync -q && timeout 600 uv run pytest -q` green. Commit "fix(control): fuel load within documented tanks; export_sale and relocate missions" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T11:18:12.645Z

4573209 fix(control): fuel load within documented tanks; export_sale and relocate missions

495 passed (spacerace full suite, after rebase onto origin/main), worktree removed.
