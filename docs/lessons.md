# Hard lessons

From the orchestrator's state file ([../reports/STATE.md](../reports/STATE.md)) and the events in the transcript. Each one was paid for.

## Survival
- **Anything deployed in a debris orbit erodes.** At `leo_freeflyer` debris reached 304 t at tick 4,587, about 6–8% damage a tick. Keep kits packed until the tick before departure; packed kits do not erode.
- **Low Earth orbit is a pass-through only.** The organisers said debris rises for the rest of the match. Working assets belong on the lunar surface or in lunar orbit (`llo_depot`: 0.0 t debris).
- **Repair needs spare parts in the same orbit.** `auto_repair` consumes co-located structural parts; without a stock it does nothing. Watch the stock: in the debris storm the repair loop burned 355 t of parts and ran dry, and the whole fleet died.
- **Every deployed craft needs a site program bound in the same batch.** A lander left without its housekeeping program overheated and was lost while waiting for fuel.

## Propellant
- **Liquid hydrogen boils off** (about 0.22% a tick aboard, about 0.9% a tick in node inventory). Usable hydrolox is about 7 × the LH2 on board. Top up last and land on arrival.
- **Never park a hydrolox vehicle and top it up at the Moon.** That crashed the third mine lander at tick 5,095; the one that landed fuelled in Earth orbit, departed on time and landed the tick it arrived.
- **In-orbit refuelling must load LOX and LH2 together** (about 85.7% LOX by mass); oxygen-only loads are refused.

## The server
- **The server changes version mid-match (18.3 ↔ 18.4).** Run a $2,000 test-stand flight before flying after any change, and never index telemetry keys without a fallback. A rollback destroyed a $480k launch at tick 2,003, and an approximate workaround cost a $640k launch at tick 2,403.
- **Know which reads cost money.** `GET /v1/catalog` costs about $266; never call `/v1/company/state`. Compact `/v1/company/telemetry` is free (6 per 8 ticks).

## Strategy
- **Prove one unit before buying more.** The first compute build bought three more stations before the first was proven: about $1.35M for $41k of revenue.
- **A cheap check can reopen a closed market.** A one-transmitter power satellite turned out to be buildable on Earth, which made beamed energy available without a Moon mine.
- **Crowded markets fall underneath you.** With rivals flooding compute and beamed energy, income stayed flat at $19–20k a tick while we kept adding hardware. Stop when payback passes the horizon (the watcher stopped at about 700 ticks).
- **Do not advertise that you want or have a scarce resource** until you can deliver it (rule: at least 2 t in orbit).
- **Report results, not plans.** The user pushed back whenever a plan was reported as if it were a result; the state file tells the next operator to do the same.
