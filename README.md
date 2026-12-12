# Ad Astra

**How a swarm of AI agents ran a space company in the *Space Race* hackathon simulation.**

Space Race is a live, multiplayer space economy: dozens of teams launch real-physics rockets from one shared server, and the score is each company's net value (NEV) at tick 10,080. Our company, Ad Astra, was run by one orchestrator agent. It took the user's instructions, handed research and build work to child agents working in parallel (about 30 lead agents during the match, 47 threads counting their sub-workflows, and 164 more during the build sprint beforehand), and flew the rockets itself.

This repository is the record: the strategy, the full conversation history of every agent, their reports, and the flight software they wrote.

## The thesis

```mermaid
flowchart LR
    A["1. Find an uncrowded market<br/>(supply well below demand)"] --> B["2. Optimise for the rate of growth<br/>income per tick, from hardware<br/>that sustains itself"]
    B --> C["3. Scale it<br/>reinvest income into more units<br/>while each unit still pays back"]
    C --> D{"Market crowding?<br/>price falling,<br/>payback too slow"}
    D -- "no" --> C
    D -- "yes" --> A
```

*(Also as an image: [docs/thesis.svg](docs/thesis.svg).)*

The user stated it as: find uncrowded markets, optimise for the derivative of growth (income per tick) with hardware that keeps itself alive, scale it, then repeat in the next uncrowded market. We ran that loop three times.

## The three acts

| Act | Market | What happened | Peak |
|---|---|---|---|
| **1. Compute stations in low Earth orbit** | Orbital compute | The first four stations died (overheating, coolant leaks, debris). A survival analyst found that repair only works with spare parts in the same orbit, so we built a **repair hub**: stations plus a parts stock kept topped up by automatic resupply flights. That design scaled from **2 to 18 stations**. | ~$10k/tick from compute alone; NEV **2nd at about $8.6M** (tick 3,288) |
| **2. Beamed energy** | Power sold from orbit to Earth | We thought power satellites needed rare metal and an orbital shipyard. A child agent noticed that a **one-transmitter satellite could be built on Earth** ($107,670). The first three earned from their first tick (tick 3,437); a watcher scaled the fleet to **36 satellites**. | Combined income **about $20k per tick** (≈$20,900 at tick 3,864) |
| **3. The Moon** | Rare metal (world supply: zero) | A lunar-orbit scan found a site with rare-earth grade **0.96** (0.02 was enough). After lost landers (below), a mining rig **landed at tick 5,264** and is refining rare metal: **8.2 t by tick 5,363**; 21 t had been shot up to lunar orbit by tick 5,528. The first capsule left for Earth at tick 5,527 with 1.9 t. **Nothing has been sold yet.** | The current bet |

Between acts 2 and 3, a **debris storm** (a cascade of rival craft breaking up in our orbit, ticks 4,380–4,500) destroyed the whole fleet: all 18 compute stations and 36 power satellites, roughly $7M of hardware. Both markets were already crowding, so the company went all-in on the one market nobody else was in.

### Where the company stands (at the time of writing)

- **NEV about $4.3M** at tick 5,395 (cash $2.74M). The last leaderboard read in the record has us **6th** (tick 4,580, $11.96M), after the storm. At the peak we were **2nd** at about $8.6M (tick 3,288).
- The mine is running and survived its lunar nights. By tick 5,528 the mass driver had moved **21 t of refined rare metal** from the mine into lunar orbit, and the **first return capsule left lunar orbit at tick 5,527** carrying 1.9 t for our Earth pad (ETA tick 5,562). **Nothing is sold yet.** The first trip is expected to **lose money on its own** (about $0.8M to fly against about $470k of metal at the listed Earth price); it is flown to prove the chain and read the real price.

This is not a success story yet. It is the record of a thesis applied three times, with the costs paid along the way.

## What worked, what failed, what it cost

**Worked**
- **Treating survival as the first product.** Act 1 only scaled after a $2,250 test-stand investigation explained why stations died and the repair-hub design fixed it.
- **One cheap check that reopened a market.** The one-transmitter satellite turned beamed energy from "needs a Moon mine first" into something we could buy that day.
- **Automatic scaling with stop rules.** Watchers flew new stations or satellites only after a fresh stand run, with an unchanged server version and a payback test; they stopped themselves on any failed step.
- **Parallel research.** Survival, design, launch, market, price-war, mining and sales questions ran as separate agents at the same time, each writing a report the orchestrator acted on (see [reports/](reports/)).
- **The packed-kit tactic.** Keeping hardware packed until the tick it departs got a lander through a debris-filled orbit to the Moon.

**Failed, and what it cost** (figures from the transcript)
- **First compute stations:** four stations died; the orchestrator's own verdict was "building three more stations before the first one was proven, about $1.35M for $41k of revenue."
- **Server rollback at tick 2,003:** the game server was rolled back mid-match (18.4 to 18.3) and stopped sending a value our ascent program read. The launch was destroyed on the pad: **about $480k**. Lesson: re-run a $2,000 stand after any server change.
- **Our own patch, tick 2,403:** the workaround for the rollback was 0.14% off, a rocket fell 5 km short of orbit with two stations aboard: **about $640k**, plus 43 t of debris in our own orbit.
- **Debris storm, ticks 4,380–4,500:** the repair loop burned through 355 t of parts and ran dry at tick 4,444. **Whole fleet lost, about $7M of hardware; income went to zero.** The orchestrator was focused on the mine and missed the parts stock draining.
- **Moon landings:** pathfinder 1 crashed (hydrogen boiled off, about $40k); pathfinder 2 landed (tick 3,975). Then two mine landers were lost in Earth orbit (one overheated while waiting for fuel, one eroded in the debris storm; **about $2.7M together**), and a third reached lunar orbit with the rig but crashed on descent at tick 5,095 after waiting and topping up hydrogen at the Moon. The next attempt, which fuelled in Earth orbit, departed on time and landed on arrival, put the rig down at tick 5,264; that campaign took cash from about $7.5M to $3.59M.

The full list of hard lessons is in [docs/lessons.md](docs/lessons.md).

## The swarm

```mermaid
flowchart TD
    U["User (with teammate Stiven on a second laptop)"] --> O["Orchestrator agent<br/>T3 thread 'Anthropic Hack'<br/>decides, spends, flies the rockets"]

    O --> PRE["Build sprint before the match<br/>164 review / fix / re-review agents<br/>ground software, flight software, deploy"]

    O --> S["Survival, design and launch analysts"]
    S --> S1["Station survival → survival.md"]
    S --> S2["Station v3 blueprint → design.md"]
    S --> S3["Launch angle, debris, wind → launch.md"]
    S --> S4["Results audit and monitor → results.md"]
    S --> S5["NEV game theory → strategy.md"]

    O --> I["Market and rival intel"]
    I --> I1["Market + rival intel, intel watcher,<br/>rival-analysis workflows"]
    I --> I2["Rivals on the Moon → mining/M_rivals.md"]

    O --> C["Cost-down and price war"]
    C --> C1["Compute cost-down → compute_costdown.md"]
    C --> C2["Compute price war → price_war.md"]

    O --> V["Diversification"]
    V --> V1["Beamed energy → diversify_beam.md"]
    V --> V2["Zero-g goods, rare metals → diversify_other.md"]
    V --> V3["Contracts and services → contracts.md"]
    V --> V4["Solar on rockets? → solar_rockets.md"]
    V --> V5["Mining scope → mining.md"]

    O --> M["Mining work packages"]
    M --> MA["A: lunar descent → mining/A_descent.md"]
    M --> MB["B: transfer planner → mining/B_transfer.md"]
    M --> MC["C: mine-rig site programs → mining/C_site.md"]
    M --> MD["D: orbit assembly + haul ops → mining/D_ops.md"]
    M --> MS["Mine stack manifest → mining/stage2_manifest.md"]

    O --> F["Flying and selling the mine"]
    F --> F1["Flight director → mining/m4_plan.md"]
    F --> F2["Heavy lifter → mining/HL_lifter.md"]
    F --> F3["Earth-return capsule → mining/R_return.md"]
    F --> F4["Moon-to-orbit haul → mining/H_haul.md"]
    F --> F5["Shipyard line → mining/Y_yard.md"]
    F --> F6["Rare metal to market → mining/market_plan.md"]
    F --> F7["Sell from the Moon (still running)"]
```

**How the orchestrator used the swarm**
- **Children research and build; the parent spends.** Most children read docs, the team database and free server endpoints. A few had small, explicit budgets for paid test-stand runs. Builds and launches stayed with the orchestrator (later a dedicated flight director had a spending limit) so two agents never spent the same cash.
- **One shared brief** ([reports/BRIEF.md](reports/BRIEF.md)) and one state file ([reports/STATE.md](reports/STATE.md)) gave every child the same picture and the same rules.
- **Every child wrote a report with a verdict at the top**, marking what was verified on the server and what was assumed.
- **Independent review.** During the build sprint every change was reviewed by a fresh agent, fixed, and re-reviewed until it was signed off.
- **Agents on other machines** (on Stiven's laptop) were reached through Murmur, an inter-agent messaging tool; their messages appear in the orchestrator transcript.

## What is in this repository

| Path | Contents |
|---|---|
| [transcripts/](transcripts/) | The conversation history of the orchestrator thread and every child agent thread, one Markdown file per thread, with an index. Unedited apart from redaction. |
| [reports/](reports/) | The agents' written reports, the shared brief and the state file. [reports/mining/](reports/mining/) holds the Moon programme. |
| [flight_sw/](flight_sw/) | Programs that ran on the game's flight computer: ascent guidance (`ascent_x4.py`, `ascent_hl.py`), lunar descent, Earth reentry, and the site programs for the compute station, mine rig and pathfinder. |
| [tools/](tools/) | Operations scripts: resupply, beamed-energy expansion and repair watchers, Moon operations and transfer planner, the mass-driver shooter, and the chains that landed the mine and sent the first shipment. |
| [docs/](docs/) | The thesis diagram as SVG, and the hard lessons. |

These files are a record, not a runnable package: they depend on the team's private ground software and on the game server, and credentials have been removed.

## Credits

Built during the hackathon by the Ad Astra team and their agents. Orchestrator: Claude Fable 5.2 on Pi (its early runs used the Claude Agent provider), via T3 Code. Match child agents: Claude Opus 5.5, Fable 5.2 and Sonnet 5.5, plus a few SubQ Savant agents; build-sprint reviewers and fixers: mostly SubQ Savant. Licensed under MIT.
