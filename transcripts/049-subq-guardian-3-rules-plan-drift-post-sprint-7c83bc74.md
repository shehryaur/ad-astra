# SubQ guardian 3: rules + plan drift (post-sprint)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A7c83bc74-f2bd-46da-905b-004c99cedda8`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:53:23.280Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:53:23.281Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-guard3 origin/main`; remove it at the end. You are the team's rules-and-plan guardian for a one-day hackathon (server live 10:30 today, tools down 3:00 PM, finals 4:30). Rules digest (read it, do not re-crawl): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/RULES_DIGEST.md; raw official pages are in spacerace/docs_snapshot/ and .../scratchpad/crawl/v3/*.body.txt.

Since the last guardian, the team built: supervisor (/status, /healthz, /readyz, JSON logs, leader lease, backups), Claude Fable 5.2 strategist, Azure deploy script (BUILD=acr|local|image), economy missions, HITL qualify gate, register command, catalog_check, kickoff.sh + RUNBOOK.md, fakeserver + e2e, teammcp (read-only MCP over our DB), booster landing at the stand start, ingestor cold recovery. Read PLAN.md, STRATEGY.md, RUNBOOK.md, spacerace/README.md and skim spacerace/.

Report, ranked by impact on winning, ~30 minutes max: (a) anything in code or docs that contradicts the official rules (field names, limits, fees, timing, scoring); (b) docs (PLAN/STRATEGY/RUNBOOK/README) out of date with the code; (c) what judges will look for at 3:00 PM (per the official pages) that we still cannot show live, and the cheapest way to show it; (d) the single most valuable thing still missing for score (NEV) in the 4.5-hour window, given what exists; (e) match-day risks in RUNBOOK order (what fails first at 10:30 and how we'd notice). For each: source quote, repo location, smallest fix, suggested owner (engaging-cosmos: astro/control/supervisor/strategy/deploy/teammcp/lint; gleeful-spruce: ingestor/sim/harness/flight_sw; good-skiff: fakeserver/catalog_check/kickoff/RUNBOOK).

IMPORTANT: your FINAL message must be the written report in plain text, not a tool call. If time runs short, write the report with what you have.

### Assistant · 2026-12-12T11:02:54.890Z

Review sub-agent report. Repo reviewed: origin/main at d254940 in a clean worktree (removed at the end of this review). `uv run pytest -q` there: 381 passed in 11.29 s. Rules digest was read from RULES_DIGEST.md; no re-crawl.

======================================================================
(a) CODE OR DOCS THAT CONTRADICT THE OFFICIAL RULES
======================================================================

1. Starter Lifter max Q: we fly to 52 kPa, the quickstart says 54 kPa
   Source: docs_snapshot/quickstart.txt:155 "max_q_pa = 54,000 Pa" (and STRATEGY.md:40 "guidance against 52 kPa until the catalog says otherwise").
   Repo: spacerace/sim/model.py STARTER_LIFTER max_q_pa=52_000.0; spacerace/sim/ascent.py uses it as the RUD line.
   Why it matters: every ascent is tuned 2 kPa (~4%) under the documented limit, so we leave payload/dV margin on the table on every launch.
   Smallest fix: at kickoff run tools/catalog_check.py --home and, if the catalog says 54,000, change the constant and rerun tests/test_ascent.py dispersion sweeps.
   Owner: gleeful-spruce (sim); good-skiff (catalog_check DIFF line).

2. Fuel load slightly above the documented tank capacities
   Source: quickstart.txt:133 "Full Fuel Order 415t LOX · 91t LCH4 · 16t LH2"; :143 "410.0 t (319.8 t lox + 90.2 t lch4)"; :149 "110.0 t (94.27 t lox + 15.73 t lh2)".
   Repo: spacerace/control/missions.py:43 STARTER_FUEL_LOAD_T = {"lox_tonnes": 414.1, "lch4_tonnes": 90.2, "lh2_tonnes": 15.8}. LOX is 414.1 vs 414.07 available, LH2 is 15.8 vs 15.73.
   Why it matters: if refuel_assembly rejects an over-capacity load, the first-orbit batch is rejected after the propellant was already bought, and the mission deliberately never re-buys.
   Smallest fix: load 414.0 / 90.2 / 15.7 and keep min_fuel_t at FUEL_FULL_FRACTION of that sum.
   Owner: engaging-cosmos (control).

3. Interest notation differs from the official action list
   Source: docs_snapshot/actions.txt draw_credit: "2% origination fee + 0.00015/tick interest; debt subtracted from NEV".
   Repo: STRATEGY.md:18 "Draw has 2% origination + 0.015%/tick interest"; STRATEGY.md:67 repeats it.
   Why it matters: 0.00015 and 0.015% are the same rate, but a reader can take 0.015 as 1.5% per tick when sizing a draw.
   Smallest fix: write "0.00015/tick (= 0.015%)" in STRATEGY.md.
   Owner: engaging-cosmos (strategy docs).

(Everything else I checked agrees with the docs: 64-action batch cap matches protocol.txt:430 "action queue cap (64/tick)"; retry rules match protocol.txt:49-50; the five stand phases, $2,000 stand fee, booster limits (72 kPa, 14.5 g, 3.5 m/s, RTLS 1.5 km / ASDS 20-680 km), throttle floor 0.32, VM grammar and the orbit-insertion criteria in physics.txt:148 all match the code.)

======================================================================
(b) DOCS OUT OF DATE WITH THE CODE
======================================================================

1. Test count
   PLAN.md:22 "spacerace/ ground segment: 259 tests passing" - it is 381 at d254940.
   Fix: update the number or drop it (it rots). Owner: engaging-cosmos.

2. Durable hook still not wired
   PLAN.md:13 "Durable hook pending check-in" and PLAN.md:81; but spacerace/strategy/strategist.py:171 defaults to LocalTracer ("Durable Intelligence hook ... wired at check-in").
   Fix: wire the Durable tracer at check-in or state plainly that the strategist runs with the local tracer. Owner: engaging-cosmos (strategy).

3. Relocation promised in the runbook but not implemented
   RUNBOOK.md step 9: "then fails so we can relocate (earth_surface_transfer)"; STRATEGY.md lists earth_surface_transfer as available. No mission kind for it exists - control/missions.py:210 only prints it in a failure note.
   Fix: add a small relocate mission kind, or change the note to "relocate by hand". Owner: engaging-cosmos (control) with good-skiff (RUNBOOK).

4. weather_override discussed but never sent
   STRATEGY.md describes weather_override; control/missions.py:218-223 builds launch_transit without it, so we always hold safely on a scrub. That is the right default, but the doc implies the option exists in the loop.
   Fix: one line in STRATEGY.md, or pass the flag when the strategy decides. Owner: engaging-cosmos.

======================================================================
(c) WHAT JUDGES LOOK FOR AT 3:00 PM THAT CANNOT BE SHOWN LIVE
======================================================================

1. "durable Claude strategy above, live logs, saved traces" (STRATEGY.md:10)
   Live we can show only the SQLite strategy_decisions table and JSON logs; the tracer is local and there is no durable workflow.
   Cheapest: keep /status open on the projector plus `python -m strategy log`, and have three saved decision traces (request ids, inputs hash, tokens) in a file. Better: wire the Durable tracer.

2. A booster landing and a full flight
   Per STRATEGY.md:48 the 10,080-tick match may end ~13:18, before judging, so a landing may not be live.
   Cheapest: a 60-90 s screen recording of the fakeserver e2e rehearsal (launch -> booster landing -> receipts), and the 381-test run as the credibility line.

3. Cloud deployment / HA supervisor
   Without an Azure deploy there is nothing to show but the script. PLAN.md still says the trial run waits on Stiven's az login.
   Cheapest: if az login arrives, deploy before 3:00 PM and show the Container App revision plus /readyz; otherwise show deploy/azure.sh and a local `python -m supervisor` with /status and /healthz.

4. Revenue and NEV growth
   Cannot be shown if no economy mission actually executes (see d).
   Cheapest: one executed order with its receipt in the ledger and the NEV line in /status.

======================================================================
(d) SINGLE MOST VALUABLE THING STILL MISSING FOR NEV
======================================================================

Close the loop from strategy decision to executed economy mission, starting with an export sale.

Source: docs_snapshot/actions.txt spot_trade: "delta_tonnes < 0 sells physically returned provenance-backed space exports into Earth's 4 elastic demand curves (non-exports take a 0.50x scrap haircut)."

Repo: control/economy.py:191 ECONOMY_STEPPERS has draw_credit, repay_credit, market_order, cancel_market_order, service_listing, pad_tariff - there is no spot_trade sell and no set_policy (power beam). supervisor/__main__.py only logs the strategist's decisions (strategy/strategist.py:171 LocalTracer, decisions written to strategy_decisions); nothing turns a decision into a mission. So the strategist can pick beamed_energy or orbital_compute and no order, build or beam follows. Ranking is NEV, and this is the only path from what we have to NEV.

Smallest version in 4.5 h: an export_sale stepper (one spot_trade batch at the Earth node with a non-rotating key, reusing step_single_batch) plus a supervisor task that reads the latest decision and enqueues one mission; add set_policy (power_beam_target_node) only if beamed power wins at 10:30.

Owner: engaging-cosmos (control/economy + strategy); good-skiff can wire the decision -> mission executor.

======================================================================
(e) MATCH-DAY RISKS IN RUNBOOK ORDER (what fails first at 10:30)
======================================================================

1. Step 1-2 register (one-shot). Wrong passcode or team name -> 4xx; a retry after a landed registration -> 409. Notice: no .spacerace_token / a 4xx in the kickoff log. Do not retry blindly; check /v1/leaderboard first.
2. Step 3-5 catalog. The max-Q DIFF (a.1) and any other constant drift stop kickoff.sh unless --accept-diff. Notice: DIFF lines from catalog_check (exit 1).
3. Step 6 lint. A VM construct outside the allow-list is a 400 compile_error on the paid stand. Notice: lint_vm output. Free to fix, so run it before step 7.
4. Step 7 qualify ($2,000). A completed stand that does not reach orbit is charged, and transport errors are never auto-retried. Notice: runs/hitl_*.json; check cash before rerunning.
5. Step 8-9 first orbit. ~520 t propellant is bought; if the load is rejected (a.2) cash is spent and the tanks stay empty, and the mission fails without re-buying. Notice: mission note in `python -m control status`.
6. Step 9 supervisor. Telemetry stale > 10 s holds every mission; a WS epoch reset makes old batches "stale" and fails them; a weather scrub holds up to 600 ticks then fails with no relocation mission (b.3). Notice: /status telemetry_stale, mission notes, ALERT lines in the JSON logs.
7. Azure deploy. This fails first on the deploy side: deploy/azure.sh defaults to BUILD=acr and its own comment says "ACR Tasks are paused on Azure free credits", and az login is still missing. Notice: the ACR build error text; fall back to BUILD=local (needs Docker) or BUILD=image.
8. Strategy spend. STRATEGY_INTERVAL_S=90 -> ~$30-60, worst ~$185 per strategy/__main__.py. A bad ANTHROPIC_API_KEY or rate limit shows as retryable errors in the supervisor logs; the strategist never crashes the loop by design.
