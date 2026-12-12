# SubQ guardian 2: plan + rules drift

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0945e99a-afa7-47e4-affc-0313ae356b65`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:20:10.497Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:20:10.498Z

Act as the review sub-agent for this task.

You are the team's "rules and plan guardian" for a one-day hackathon (server live 10:30 today, tools down 3:00 PM). Do not edit repo files. A previous guardian already read all 17 official pages and wrote a rules digest: /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/RULES_DIGEST.md (read it fully; the raw pages are in .../scratchpad/crawl/v3/*.body.txt if you need a quote). Do NOT re-crawl; spend your effort on the drift check below, and keep it to about 30 minutes.

Repo ~/Desktop/anthropic-hack/systems-of-intelligence (git pull first). Read CONTEXT.md, PLAN.md, STRATEGY.md, spacerace/README.md, and skim spacerace/{ingestor,sim,harness,flight_sw,tools,astro,control}. Owners: Shehryar's agent = astro/, control/, tools/lint_vm.py; Stiven's Pi agent (gleeful-spruce) = ingestor/, sim/, harness/, flight_sw/; Stiven's Claude agent (good-skiff) was assigned the strategic Claude Fable 5.2 + Durable layer and Azure deploy (spacerace/strategy, spacerace/deploy) and has not started.

Report drift, ranked by impact on winning:
(a) code or docs that contradict the official rules;
(b) PLAN.md / STRATEGY.md claims the code doesn't match, and code behaviour the docs don't mention;
(c) recommended steps from the official pages we have skipped that judges or scoring will notice (HITL before launch, /status endpoint, JSON logs, Durable traces, Azure single replica, credit handling, P2P/RFP use, the 4-track team split);
(d) concrete rule-allowed edges we are not using.
For each: source quote (page), repo location, smallest fix, and owner.

CRITICAL: your FINAL message must be the full report as plain text. Do not end on a tool call. If you run low on time, stop investigating and write the report with what you have.

### Assistant · 2026-12-12T09:27:30.769Z

RULES / PLAN GUARDIAN REVIEW
Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (branch main; `git pull` = already up to date)
Read: RULES_DIGEST.md, CONTEXT.md, PLAN.md, STRATEGY.md, spacerace/README.md, and all of spacerace/{ingestor,sim,harness,flight_sw,tools,astro,control}.
Repo state snapshot: 175 tests pass, 1 fails. Uncommitted working-tree changes exist in `spacerace/tools/lint_vm.py` and `spacerace/tests/test_lint_vm.py` (not from my review; I edited nothing). `spacerace/strategy/`, `spacerace/deploy/` and `spacerace/supervisor.py` do not exist.

Ranked by impact on winning:

1. (c) No Durable + Claude strategic layer, and no Durable traces to show.
   Source: resources page: "Have your cloud logs, local test runs, onboard flight code, and Durable traces pulled up so we can see your swarm running live." Also cb_hybrid-swarm: judges inspect the two-speed boundary (deterministic 1 s loop below, durable strategic agents above).
   Repo: `spacerace/strategy/` absent; no Durable/Anthropic client anywhere; `control/` stops at deterministic missions.
   Smallest fix: one minimal Durable workflow wrapping a Claude Fable 5.2 call that reads the SQLite store (crash trace / geoscan / RFP), writes its decision and trace id back to a `strategy_decisions` table, and a `control status --json` view to show it. Even one real trace beats a stub.
   Owner: good-skiff (idle). Reassign if it stays idle; this is the highest-value unstarted piece.

2. (c) No Azure deployment, no `/status` endpoint, no JSON logs, no single-replica pin.
   Source: resources page: "Deploy one replica (--min-replicas 1 --max-replicas 1) on Azure Container Apps or an Ubuntu VM with persistent storage for SQLite WAL or PostgreSQL." "Expose a read-only /status endpoint and JSON logs so judges can see live operations at your table." root: "Host your database, solvers, and control loop on Azure so your company stays online through judging and finals, even after laptops close."
   Repo: no Dockerfile, no Container App manifest, no `supervisor.py`; `control/loop.py:40` and `ingestor/runner.py:25` log plain text to stderr; `control status` is a CLI, not HTTP. PLAN.md says only ACR/storage/Container Apps environment exist.
   Smallest fix: add a tiny supervisor (or FastAPI/aiohttp app) that runs the ingestor + control loop in one process, serves read-only `GET /status` (tick, cursor, epoch, cash, debt, missions, last batch), emits one-line JSON logs, and deploy it as a single-replica Container App with an Azure Files mount for the SQLite WAL. Pin min=max=1.
   Owner: good-skiff for deploy, Stiven for the Azure subscription/Entra path; PLAN's Azure section is the current record.

3. (a/b) The core ascent flight program does not pass our own VM linter, and the test suite is red.
   Source: docs/flight-vm: "dict (d[k], d.get(k, default))". The uncommitted linter hardening in the working tree enforces exactly two arguments to `.get`.
   Repo: `spacerace/flight_sw/ascent.py:62` and `:79` use `mem.get("seco")`. `uv run python tools/lint_vm.py flight_sw/ascent.py step` prints two errors; `tests/test_lint_vm.py::test_both_flight_programs_lint_clean` fails. This also blocks `python -m control qualify`, which lints before spending.
   Smallest fix: change both to `mem.get("seco", False)`, then commit the linter/test changes (or revert them). Keep the linter: its two-arg rule matches the documented surface.
   Owner: gleeful-spruce (flight_sw) with the linter owner.

4. (b) PLAN.md contradicts the code and the actual ownership split.
   Source quotes: PLAN.md:10 "VM linter ... gleeful-spruce"; :12 "Astro workbench ... Proposed, confirm"; :13 "1 s control loop ... Proposed"; :22 "40 tests"; :49 "No VM-exportable flight_sw/ ascent program yet"; :51 "Booster landing / reentry / docking twins not started".
   Repo reality: astro and control are implemented and tested; `flight_sw/ascent.py` and `booster_landing.py` exist; `sim/booster.py` exists; there are 176 tests. The prompt's split says Shehryar's agent owns astro/, control/, tools/lint_vm.py and Stiven's Pi agent owns ingestor/, sim/, harness/, flight_sw/, which conflicts with PLAN's table.
   Smallest fix: rewrite the ownership table to the current three-agent split, mark astro/control done, flight_sw done-except-lint, booster twin done, and update the test count. Keep "Market / strategy angle: unassigned" until someone takes it.
   Owner: team lead / whoever maintains PLAN.md.

5. (c) HITL qualification is not recorded and does not gate launch.
   Source: quickstart step 05: "Once your ascent script passes local dispersion sweeps and a $2,000 HITL run on POST /v1/company/test-stand/flight, buy propellant, refuel, upload and bind your program, and launch inside your spaceport corridor."
   Repo: `control/__main__.py cmd_qualify` runs the paid stand, but writes only `runs/hitl_<ts>.json` (gitignored); nothing in `control/missions.py` checks it, so `first-orbit` can launch unqualified. `cmd_qualify` is also untested.
   Smallest fix: insert a `control_qualifications` row (blueprint, phase, seed, outcome, fee, timestamp) on a completed run, and in `step_first_orbit` refuse to enter `launch` unless a successful ascent qualification exists for the same program hash. Show it in `control status`.
   Owner: Shehryar's agent (control).

6. (a) Booster controller can command throttle between 0 and the 0.32 floor.
   Source: docs/flight-vm, return keys: `booster_landing {"throttle": 0.0 | 0.32..1.0, ...}`.
   Repo: `spacerace/flight_sw/booster_landing.py:49` clamps to `[0.0, 1.0]`; the hoverslam can easily produce e.g. 0.05-0.31, which is outside the documented valid set. `booster_landing.py` passes the linter but this is a command-range violation, not a grammar one.
   Smallest fix: after clamp, `if 0.0 < throttle < 0.32: throttle = 0.0` (coast) or `0.32`; use `telem["min_throttle"]` when present. Add a unit test over the profile.
   Owner: gleeful-spruce (flight_sw).

7. (c/d) No economic actions are implemented at all: market orders, P2P, RFPs, utility tariffs, credit draw/repay.
   Source: docs/actions market and P2P sections (`post_market_order`, `draw_credit`, `submit_rfp_bid`, `set_utility_tariff`, `publish_service_listing`, `propose_p2p_contract`, `propose_consortium`); resources track 4 "Economy & Strategy"; STRATEGY.md section 3 makes this the main non-export revenue line.
   Repo: grep for those action kinds outside tests returns zero hits. `control` can only buy fuel, refuel, upload/bind, launch.
   Smallest fix: add action builders and one mission each for (i) `draw_credit`/`repay_credit`, (ii) `post_market_order` for the starter fuel, (iii) `set_utility_tariff` on any depot/pad we own, (iv) `submit_rfp_bid` when `/v1/rfps` shows a bid window. Keep them behind the same receipt ledger.
   Owner: good-skiff for strategy selection; Shehryar's agent for the control missions.

8. (c/d) No off-Earth production, no `step_site` autonomy program, no second mission after first orbit.
   Source: docs/flight-vm: site autonomy is "mandatory on all off-Earth mining, refining, fabrication, shipyard, rover, relay, catapult, power-beaming, and compute assemblies"; docs/physics NEV pays 1.10x active off-Earth infrastructure.
   Repo: no `upload_site_autonomy` call, no `flight_sw/site_*.py`, no `build_*`/`set_policy`/`scan_surface_swathe` mission; `control` ends at `first-orbit`.
   Smallest fix: a `step_site` FDIR program (clear `sel_latched` with `avionics_power_cycle`, hold 245-335 K, cryocool over 225 kPa) plus one mission that deploys a small power/compute assembly and starts a recipe. This is what turns a single rocket into NEV.
   Owner: gleeful-spruce for the VM program, good-skiff for the asset choice.

9. (c) No team registration path in the repo.
   Source: quickstart step 01: "have one teammate call POST /v1/register and share the returned sr-... bearer token"; docs/protocol: "NEVER blindly retry: ... POST /v1/register".
   Repo: only `SPACERACE_API_TOKEN` env is read (`ingestor/config.py`, `control/__main__.py`); no register script.
   Smallest fix: a one-shot `scripts/register.sh` that POSTs name/email/members/passcode exactly once, prints only the token to a gitignored file, and never retries.
   Owner: anyone at 10:30; Stiven or Shehryar.

10. (c) No cold-recovery snapshot on epoch reset.
    Source: docs/protocol: "re-bootstrap state via one cold-recovery snapshot (GET /v1/company/state) + stream replay from after_seq = 0."
    Repo: `spacerace/README.md` "Notes / open questions" acknowledges it is out of scope; `ingestor/session.py` resets and replays only.
    Smallest fix: on an epoch change, make exactly one `GET /v1/company/state` (full snapshot is metered, but this is the documented once-per-reset case), persist it, then replay. Document the cost.
    Owner: gleeful-spruce (ingestor).

11. (b) Local twin uses 54 kPa max Q while STRATEGY says tune against 52 kPa.
    Source: quickstart: "max_q_pa = 54,000 Pa"; docs/physics default is 52,000 Pa; PLAN.md: "Max-Q limit: the quickstart table says 54 kPa; the physics default is 52 kPa. The catalog is authoritative at kickoff." STRATEGY.md says "Tune guidance against 52 kPa until the catalog says otherwise."
    Repo: `spacerace/sim/model.py:108` hardcodes `max_q_pa=54_000.0`; the harness therefore validates against the optimistic limit.
    Smallest fix: default the vehicle to the conservative 52,000 Pa and override from `/v1/catalog` at match time; re-run the holdout sweep.
    Owner: gleeful-spruce (sim/harness).

12. (a) Booster docstring tells the reader to pass the program to `launch_transit` as `booster_script`, which is not a valid field.
    Source: docs/actions `launch_transit` optional fields: `cargo?`, `kits?`, `transfer_mode?`, `entry_fpa_deg?`, `weather_override?` (no `booster_script`); docs: "deny_unknown_fields, so any extra field rejects the full batch." `booster_script` belongs to the flight stand.
    Repo: `spacerace/flight_sw/booster_landing.py:4`. `control/missions.py` does the right thing (uploads and binds phase `booster_landing`).
    Smallest fix: correct the docstring to "upload with phase booster_landing and bind to the assembly".
    Owner: gleeful-spruce.

13. (b) `first-orbit --dest` accepts any Earth shell, but the launch action never sends `tof_hours`.
    Source: docs/actions: Earth surface launches (earth_* -> LEO/SSO) need azimuth; "Orbital & inter-body transfers: require explicit tof_hours".
    Repo: `control/missions.py` launch action has only assembly/destination/azimuth; `astro.catalog.plan_earth_launch` resolves any shell including meo_ring/geo_ring. Default `leo_return` is safe; `--dest geo_ring` may 400.
    Smallest fix: restrict the launch mission to LEO/SSO destinations, or add `tof_hours=astro.earth_shell_tof_hours(...)` when the destination is beyond LEO.
    Owner: Shehryar's agent (control).

14. (b) Abort SECO can stop below the server's 145 km orbit floor.
    Source: docs: Earth orbit registers only when periapsis >= 145 km; docs/physics same.
    Repo: `spacerace/flight_sw/ascent.py` `ABORT_PERI_M = 130000.0` while `SECO_PERI_M = 160000.0`.
    Smallest fix: set `ABORT_PERI_M = 145_000.0` (or keep burning to 145 km).
    Owner: gleeful-spruce.

15. (c) The suggested four-track split is half-unstaffed.
    Source: resources page: "Suggested 4.5-hour team split (optional guide for teams of 2 to 5)" with tracks Infra & Azure, Physics & GNC, Durable + Claude, Economy & Strategy.
    Repo: STRATEGY.md work split covers Physics/GNC and part of Infra (control), with Durable/Claude and Azure assigned to the idle good-skiff and Economy unassigned; PLAN.md still says "Market / strategy angle: Unassigned".
    Smallest fix: assign one owner to each of the four tracks explicitly (or state which two are deliberately dropped) and put it in PLAN.md.
    Owner: the three agents / team lead.

16. (d) Rule-allowed edges still unused.
    Source: docs/actions and docs/physics (all legal today): `draw_credit`/`repay_credit` ($1.0M line, $2.5M after first orbit), `post_market_order` (P2P fuel at 50 bps), `set_utility_tariff` on our own pad/depot, `publish_service_listing` (`software_license`, `launch_rideshare`), sealed RFPs (`submit_rfp_bid`, 10% bond), consortium legs, `build_earth_pad` ($650k), `earth_surface_transfer` ($0.08/t-km), `weather_override` (risky), insurance (+8% premium / 45% RUD payout), booster reuse (-62% S1), mass driver on airless low-g bodies.
    Repo: none used; grep outside tests is zero for all of them.
    Smallest fix: pick the two with the shortest payback, most likely `draw_credit` for the first revenue mission and `post_market_order` for fuel, then one P2P listing/RFP bid. Do not add `weather_override` without a risk budget.
    Owner: good-skiff (selection) + Shehryar's agent (implementation).

17. (b) Smaller doc/test drift.
    Repo: `spacerace/README.md` says backoff `0.5 -> 1 -> 2 -> 4 -> 5 s`; docs/protocol says `0.5s -> 1s -> 2s -> 5s` (code caps at 5, harmless). PLAN's "40 tests" and "9 tests" are stale (176 collected). `control qualify` has no test, and its result file can be lost after a paid run.
    Smallest fix: update the README line and PLAN counts; add one test for `cmd_qualify` with a fake stand.
    Owner: the respective owners.

What already looks right (no drift found):
- Ingestor follows the protocol: fresh 60 s ticket per connect, `after_seq=<last_seq>`, `(stream_epoch, seq)` primary key, hello epoch/seq-regression reset, `buffer_evicted_before_seq` gap recording, `stream_lagged` HTTP backfill, capped backoff, no token/ticket logging. It stores all nine packet kinds raw and normalizes the documented ones.
- Control never polls `/v1/company/state` or `/v1/telemetry` in a loop; it reads only the ingestor's store.
- Metered test stands are single-attempt and never retried (`control/client.py`), while actions are retried only with a deterministic idempotency key.
- No secrets are committed; root `.gitignore` covers `.env`, `.env.*`, credentials and `*.pem`.
- Astro keeps the launch azimuth rounded inside the spaceport corridor, and `tof_hours` is checked against [1.0, 200000.0] before any transfer call.
- The upload/bind/launch field names match the quickstart (`source`, `program_id`, `launch_azimuth_deg`, `destination_node`).

Recommended order for the next hour:
1. Fix the two `mem.get` calls and get the suite green (5 minutes).
2. Write the supervisor with `/status` + JSON logs and deploy one replica (owner: good-skiff/Stiven).
3. Start the Durable trace path, even minimally, because it is explicitly judged (owner: good-skiff).
4. Record and gate HITL, then run the one paid qualification (owner: Shehryar).
5. Assign the Economy track or explicitly drop it, and update PLAN.md so the ownership table stops misleading the agents.
