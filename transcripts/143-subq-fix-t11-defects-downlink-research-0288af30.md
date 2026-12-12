# SubQ fix T11 defects + downlink research

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0288af30-4e47-486b-984f-f5593d84e909`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:40:33.037Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:40:33.038Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t11fix origin/main`; commit, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/flight_sw/site_compute.py, spacerace/harness/compute_sim.py, spacerace/harness/COMPUTE.md, spacerace/harness/blueprints/compute_v1.json, their tests.

PART A RESEARCH FIRST (most important; decides whether the station earns anything). From spacerace/docs_snapshot/ (quote file:line): exactly how compute output is downlinked and paid: high_gain_pass definition, what creates a pass (Earth pads with with_ground_dish (actions.txt:143, default false), ground stations, relays, DSN), pass frequency/duration for a 400 km LEO station, whether output buffers between passes or only counts during passes, and whether our starter Earth pad has a dish. Cost/action to get a dish (build_earth_pad {spaceport_id, with_ground_dish?}, price) or relay. Write the answer as a "Downlink" section at the top of COMPUTE.md with a recommendation (e.g. "build_earth_pad with_ground_dish at <port> before deploying the station") and the realistic pass duty range; recompute revenue for that range.
PART B FIX review defects: (1) COMPUTE.md:72-75: state pass duty explicitly (revenue = 4.5 x thermal x min(1, cap) x pass duty) and its dish/relay dependency; (2) site_compute.py:97-99: when disabling (enabled=False) return duty_cycle 0, never a smoothed nonzero; (3) site_compute.py:66-73: cap heater power by available battery/solar so a cold start cannot drain the battery to 0% (compute_sim showed 0% and 2 power-limited ticks); below 218 K behaviour must be documented-safe; (4) compute_v1.json:3-8: modules are bare strings encoding no ratings: check the documented modules element schema (actions.txt:45-49, 126) and use counts/sizes if documented, else state clearly that ratings come from the catalog at 10:30 and what to check; (5) compute_sim.py:43-47: label thermal mass, env temp, m_proxy (should be 11.35) as assumptions. Keep lint_vm + vm_budget + return-key contract green; sim battery must never hit 0%.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, the Downlink answer (5 lines: what creates passes, does our pad have a dish, cost to add one, realistic pass duty, recommendation), one line per fix. Under 250 words. Hard stop 45 minutes.

### Assistant · 2026-12-12T13:43:05.899Z

Research done. Now implementing the fixes in the worktree.

### Assistant · 2026-12-12T13:44:55.239Z

Now the COMPUTE.md rewrite with the Downlink research section and the pass-duty revenue statement:

### Assistant · 2026-12-12T13:47:36.291Z

Full suite green (900 passed). Committing and pushing:

### Assistant · 2026-12-12T13:47:47.974Z

Commit `cd2de977fbec4f457a119d25d3e7990fdccc771d` pushed to main. Full suite: **900 passed** (114 s).

**Downlink**
1. What creates passes: an operational Earth ground dish (150 Mbps) inside its ±118° visibility cone during a `high_gain_pass`; `comms_relay` only adds a 1.35× bandwidth boost, and the DSN is metered but has no published geometry.
2. Our pad has a dish: yes, the starter pad includes a 150 Mbps dish.
3. Cost to add one: $250,000 dish, plus $650,000 and 12 ticks if a pad is needed.
4. Realistic pass duty at 400 km LEO: 236/360 = **0.656** (range 0.65–0.66), one 60.6 min pass per 92.4 min orbit, ~5.6 passes/tick; no compute buffer is documented.
5. Recommendation: don't buy a pad; deploy from the home port. Add a dish only at a port without one; skip the relay (cap isn't binding at 4.5 PFLOPs).

**Fixes**
1. COMPUTE.md: Downlink section added; revenue stated as 4.5 × thermal × min(1, cap) × pass duty, with dish/relay dependency and recomputed $1,814–$1,841/tick.
2. site_compute.py: disabling now returns `duty_cycle` 0 and clears the smoothed memory.
3. site_compute.py: heater capped by solar plus battery above a 50% reserve; below 218 K compute stays off and the heater only uses that budget. Cold starts stay above 22% battery with zero power-limited ticks.
4. compute_v1.json: modules element schema is undocumented, so bare strings stay; COMPUTE.md now says ratings come from `/v1/catalog` at 10:30 and what to check.
5. compute_sim.py: thermal mass and env temp labelled assumptions; `m_proxy` corrected to 11.35 t.
