# SubQ critique: design + strategy

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae59f0319-39be-475a-9fd1-334ec9cc736e`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T08:45:50.772Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T08:45:50.772Z

Act as the design sub-agent for this task.

Critique only; do not edit files. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Read CONTEXT.md, PLAN.md, STRATEGY.md, spacerace/README.md and skim spacerace/{ingestor,sim,harness,flight_sw,astro,control}. Official hackathon material is saved as text in /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/*.body.txt (root, sim, resources, docs_skill, docs_physics, docs_actions are most relevant).

Context: a team builds an autonomous agent swarm that runs a space company in a shared live physics sim; ranking is NEV (net worth), judges also inspect the architecture at 3 PM. Build window is 10:30-3:00 today. Already built: stream ingestor, local ascent RK4 twin + tuner, VM flight program, astro workbench (azimuth, Kepler, Lambert), 1 s control loop with a first-orbit mission. Not built: strategic Claude layer, Azure deploy, booster landing, any revenue mission.

Answer: (1) the 5 highest-value things still missing, ordered, with why and rough effort; (2) design flaws in what exists (coupling, failure modes, what breaks when the server or ingestor restarts, mission model limits for running many concurrent missions); (3) critique STRATEGY.md's economic plan using the actual NEV formula, credit terms and export demand curves — what would you change, with numbers; (4) what judges will likely look for and what we should have on screen. Be concrete and terse.

### Assistant · 2026-12-12T08:45:51.437Z

I'll start by reading the repo docs and skimming the code.

### Assistant · 2026-12-12T08:50:32.717Z

Read everything; here's the critique.

---

## 1. Five highest-value things still missing (ordered)

1. **A live, repeatable launch path (first orbit actually flown, then N more).** One HITL ascent run ($2k) → upload/bind → launch → confirm via `flight_playback`. Why: it gates the $2.5M line, every orbital market, every export, and every revenue mission. Effort: 1–2 h if the ascent program is right; unbounded if it RUDs.
2. **One export revenue line, end to end** (off-Earth build → `step_site` → `set_policy` → settlement). Why: revenue is per tick and the horizon is thousands of ticks; a 0.1 t/tick zero-g line at $175k/t is $17.5k/tick ≈ $176M over 10,080 ticks. Nothing else compounds like this. Effort: 3–4 h.
3. **Multi-mission control plane** (queue, receipt correlation, resource leases, epoch/staleness handling, async dispatch). Why: it is the dependency for (1), (2) and (4); the current model is single-mission with a global receipt window. Effort: 2–3 h.
4. **Booster recovery** (reentry + landing twins, two more VM programs). Why: −62% on Stage 1's build share, but it needs the two hardest flight phases (ablator/heating, 3.5 m/s touchdown) and only pays on the *next* launch. Effort: 3 h+.
5. **Strategic Claude layer + judge dashboard** (Claude Fable 5.2 over SQLite; macro/RFP/P2P/leaderboard; visible decision log). Why: judges walk the floor at 3 PM and this is half the score. Effort: 2 h.

Dependency note: 3 must land incrementally *with* 1 and 2, not after.

## 2. Design flaws in what exists

**Correctness (control plane)**
- `control/missions.py:_window_receipts` is **global**, not per mission. Any unrelated failed receipt in the window fails the mission; two unrelated successes satisfy `await_bind` and it launches with **unbound software** → ascent with no program → RUD. This is the #1 bug for concurrency. Correlate on `created_id`/`command_id`.
- Idempotency key includes `attempt`, so a retry is a **new key**. If a receipt is lost (ingestor down > 8 ticks, or 16-tick eviction), fuel is re-bought and `launch_transit` is re-submitted; the server rejects the second launch (in transit) → 400 → mission failed. Never rotate the key unless you have a *known* 400.
- No epoch awareness anywhere in `control/` (`worldview.py` only uses `stream_epoch` in an ORDER BY). After a server restart, replayed receipts from the old epoch satisfy/poison missions, and `Ledger.already_submitted()` suppresses re-sends that the new server has no dedupe memory of → silent stall.
- No staleness guard: if the ingestor dies, `latest_view()` returns the same frozen tick forever; `await_weather` holds forever and `in_flight` never times out. Add wall-clock age → HOLD.
- The loop is blocking: one mission's HTTP retries (0.35+0.8+1.6 s) stall every other mission; fixed `sleep(1.0)` drifts off tick boundaries. With K missions you cannot hold 1 s. Wake on `telemetry_pulse`, dispatch from a queue with a per-tick budget.
- No admission control for the **64 actions/tick** cap or 4 launches/tick → 429 storms compound across missions.
- No resource leases: two missions can fuel the same assembly, buy the same propellant, or queue for the single pad.
- No mission DAG: `first_orbit` is terminal at DONE; nothing chains launch → transfer → deploy → return. And `data` is an unversioned dict used as the mission schema.

**Restart / durability**
- **Deploy is unbuilt and the DB is the single point of truth.** SQLite on an ephemeral Container App filesystem loses the whole match history on any restart. Put it on Azure Files or move to Postgres before anything else in the deploy path.
- No supervisor, no `/status`, no metrics; nothing restarts the ingestor or the loop.
- Ingestor restart itself is safe (atomic cursor), but a >16-tick outage is permanent data loss, and there is no cold-recovery `GET /v1/company/state` (README acknowledges; the ICD mandates it on epoch reset).
- `store.persist_packet` never detects a **seq jump** in the WS stream (`seq > last_seq` just advances the cursor): a hole is silently permanent. Record a gap on `seq > last_seq + 1`, and record the residual gap from `min_available_seq` after a backfill.
- Backfill runs synchronously inside the frame handler → the ring can overflow again while it runs.

**Sim / flight-software limits**
- The twin models physics but **not the VM**: no 4,000 ops/step, no 12M ops/flight, no 24,576 B source cap, no `mem` 65,536 B, no latch-on-VmError semantics. A program that flies locally can die in the VM, and the last actuator command latches at full power → RUD.
- `sim/guidance.py` duplicates `flight_sw/ascent.py` constants: two sources of truth already drifting (min-safe-peri 145 km in `harness/search.py`, 148 km in the VM, `atm_top+35` in `sim/ascent.py`). Generate the VM source from the tuned params or run the VM source in the twin.
- SECO margin is thin: 148 km peri vs 145 km minimum with `e < 0.22`. Target 160–170 km.
- No abort logic: if peri never reaches target, it burns to depletion. No throttle-up fallback.
- Twin covers 1 of 5 flight phases (no reentry, landing, docking), payload 0 t, fairing mass estimated, no live `wind_shear_ms` branch.
- Max-Q mismatch (52 vs 54 kPa) means the current program throttles at 41.6 kPa and leaves performance on the table. Re-tune at kickoff.

## 3. STRATEGY.md economics

- **The horizon assumption dominates everything.** 10,080 ticks at 1 tick/s = 2.8 h from 10:30 → the match ends ~13:18, before judging. If it restarts, all assets reset and only the architecture survives; if it runs to 3 PM (~16,200 ticks), compounding dominates. This is a blocking question at 10:30, not a footnote.
- **Reorder #2 and #4.** Booster recovery pays only on the *next* launch and needs the two hardest VM programs; a revenue line pays every tick. Build the revenue hardware first (builds take ticks), recover boosters in parallel only if you have a spare agent.
- **"Least crowded" is the wrong selector.** Price at `Q_world/Q_cap` = 0.1/0.25/0.5/1.0 is 93.9/86.0/75.5/60.6% of base, and marginal revenue is `(1+0.65Q/Qc)^-2` (36.7% at Q=Qc). Crowding barely matters below ~0.5 Q_cap. Select by **time-to-first-production**, not by crowding.
- **Pick beamed power first, not zero-g.** Zero-g ($175k/t) is worth ~36× beamed power per unit, but it requires a physical reentry return to Earth (heatshield + chutes + reentry program + recovery) before it settles. Beamed power settles in place, and `leo_return` is a market hub at 0.62 coupling (sso 0.88, geo 1.00). Shortest path to first dollars = power beamer at `leo_return`.
- **Missing revenue class:** P2P utility tariffs (`set_utility_tariff`: depot fuel, power subscriptions, relay, pad, shipyard berth), `publish_service_listing`, consortium legs, and sealed RFPs (`submit_rfp_bid` 35–100% of ceiling, 10% bond, escrowed cash still counts in NEV). These are not subject to the world export curve and are priced by negotiation; a LEO depot is a monopoly for every rival who runs out of propellant. STRATEGY only mentions pad tariff and rideshare.
- **Credit is a scheduling tool, not a strategy.** $2.5M at 0.00015/tick = $375/tick = $3.78M over 10,080 ticks (151% of principal) + $50k origination. Leveraging into 1.10×-appraised infra nets +$250k book gain, which interest eats in 667 ticks. Draw only against a mission with payback < ~600 ticks and repay from first receipts. Also: repayment is NEV-neutral (−cash, −debt), so never hold idle cash while carrying debt.
- **NEV-formula details the plan ignores:** 1.10× applies only to *active* off-Earth infra (wrecks 0.05×) → build only what you will keep powered; repair rather than rebuild. Escrowed cash counts → resting orders and RFP bonds are cheap. Extra Earth pads count at 1× → throughput buy, not an NEV play. Consumed propellant is dead NEV → don't stockpile.
- **Buy inputs early.** Earth ask is 1.07× mid × exp(0.00026·Q) for chemical propellants: a 520 t load is ~14.5% impact → ~22.5% over mid. Impact is path-independent and shared with rivals, so it only rises through the day. Buy early, or buy on the P2P book (50 bps, uniform price).
- **No redundancy.** One starter rocket and one ascent program carry the whole plan. Budget a second vehicle and one more HITL run.
- Moon: agree, skip for extraction today (mass driver + 25 t/shot is the long-run play, not a 4-hour one).

## 4. What judges will look for / what should be on screen

Judges are Durable Intelligence founders, Anthropic, M12, and the Superpowers creator. They will look for: the five subsystems actually separated; a **deterministic hot loop with the LLM off the critical path**; multi-agent coordination that is *durable* (survives restarts, hands off, audits); meaningful use of Claude Fable 5.2, Durable workflows and Azure; and a fleet actually doing something on the broadcast.

On screen at 3 PM:
- **NEV stack + rank**: cash, escrow, off-Earth infra at 1.10×, fleets, stockpiles, debt; NEV over time.
- **The 3D broadcast** of your fleet, plus a J2000 orbital plot from `astro/`.
- **Mission queue**: per-mission state, idempotency key, receipt status, weather/pass hold, retry count.
- **Flight trace**: altitude vs time with max-Q, staging, SECO markers for the last launch.
- **Market macro**: `Q_world`, price, and your production per commodity; a Claude decision log with inputs → decision → outcome.
- **Stream health**: gaps = 0, epoch transitions, reconnects, packets persisted, uptime, "survived restart at 12:41".
- **One architecture slide** mapping the 5 subsystems to the real stack (SQLite WAL, Azure Container Apps, Claude Fable 5.2, Durable workflows) and the latency split (1 s deterministic / minutes strategic).
- **The "server kept 16 ticks, we kept everything" number**, and a 60–90 s spoken script.
