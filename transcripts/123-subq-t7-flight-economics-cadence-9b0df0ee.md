# SubQ T7: flight economics + cadence

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A9b0df0ee-880d-4232-8303-8fa4144dab76`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:43:40.023Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:43:40.024Z

Act as the research sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t7 origin/main`; commit there, `git pull --rebase origin main`, `git push origin HEAD:main`, remove the worktree. Write ONLY FLIGHT_ECONOMICS.md (repo root) and optionally spacerace/harness/economics.py + spacerace/tests/test_economics.py (run the full suite if you add code). Read-only elsewhere.

Goal: a ranked, numbers-backed launch plan for the match. Using ONLY documented numbers (quote file:line from spacerace/docs_snapshot/: catalog prices, propellant_cost_mult, landing/pad fees, booster refurbish/turnaround, recovery saving 62%, export price curve P=P_base/(1+0.65 Q/Q_cap), NEV = cash + escrow + 1.10x active off-Earth infrastructure + fleets - debt, any contract/payload/service/tariff revenue documented) plus our committed results (spacerace/harness/SWEEP_RESULTS.md, TEMPLATES.md, STRATEGY.md, SOAK.md for credit), compute for each template we can fly (starter LEO delivery 0/2/8/13.5 t from Cape az90; return_v1_10t from TEMPLATES.md): cost per launch (expendable vs recovered booster), revenue / NEV gain per launch (what actually counts toward NEV: e.g. off-Earth infrastructure at 1.10x), minimum turnaround ticks between launches (pad, refurb, fueling, weather scrub probability if documented), hence max launches and the NEV-optimal plan over 10,080 ticks (1 tick = 8.64 sim h), with and without credit (2% origination + 0.00015/tick compounding). Flag every assumption that depends on match-day catalog values. Include a section "3 numbers to check at 10:30" and a section "what the strategist should prioritise" (short, concrete).

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, the ranked plan in <= 8 lines, the 3 numbers to check. Under 250 words. Hard stop 40 minutes. No network.

### Assistant · 2026-12-12T12:50:33.760Z

FLIGHT_ECONOMICS.md is committed and pushed to main.

Commit: adc98b9 (docs: flight economics and the 10,080-tick launch plan)

Ranked plan:
1. 13.5t LEO, Cape az90, expendable first flight; recover the booster.
2. 13.5t LEO again with the recovered core (-62% of B_S1).
3. return_v1 at 14t capsule (6t return) if a zero-g product exists; else another 13.5t LEO.
4. Credit only for a launch that repays in <500 ticks; no extra pads.
5. Never 0t except qualification; never heavy Vandenberg (0/20 orbit).

3 numbers to check at 10:30:
1. LCH4 spot + propellant_cost_mult: fuel is $749,902 at $1,000/t and 1.0x; each $100/t is $9,020/launch.
2. B_S1: recovery saves exactly 0.62*B_S1 per flight ($1M saves $620k); it sets whether we afford 1, 2 or 3 launches.
3. Best payload $/t (or compute_cluster mass/build cost): the 1.10x uplift is only 0.10*V, so a static LEO payload needs ~$1.3M/t to cover its launch; a compute cluster at 4.5 PFLOPs earns $2,702/tick.
