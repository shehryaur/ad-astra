# Run rival/market intel watcher

- Thread id: `thread:provider:claudeAgent:native-thread:provider-thread%3Aprovider%3AclaudeAgent%3Anative-thread%3Apending%253Arun%253Athread%253A4d60db76-828d-459d-afc0-1e7fefcc3ded%253Aordinal%253A1%3Aa7a5b41bf490d0a56`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T19:24:32.429Z
- Provider/model: claudeAgent / claude-sonnet-5-5
- Messages: 2

---

### Agent-injected message · 2026-12-12T19:24:32.429Z

You are running a read-only intelligence watcher for our team ("Ad Astra", company_id co-36897) in a live space-economy game match. Goal: find where money is being made so we can copy what works.

Setup:
- Repo: ~/Desktop/anthropic-hack/systems-of-intelligence/spacerace
- Credentials: run `set -a; . ../.env; set +a` from that dir. It sets SPACERACE_API_URL and SPACERACE_API_TOKEN. NEVER print the token or any key.
- Use the token as `Authorization: Bearer $SPACERACE_API_TOKEN`.
- There is a ready script: tools/intel_watch.py. It polls free endpoints every 25 ticks and writes runs/intel.json + runs/intel.jsonl. Start it detached: `nohup uv run python tools/intel_watch.py >> runs/intel_watch.log 2>&1 < /dev/null & disown`. If it crashes (check runs/intel_watch.log), fix the parsing bug in tools/intel_watch.py and restart it. It must NEVER call paid endpoints.

HARD RULES (money):
- ONLY use these FREE GET endpoints: /v1/health, /v1/company/whoami, /v1/leaderboard, /v1/market/macro, /v1/market/orderbook, /v1/rfps, /v1/catalog, /v1/p2p/listings.
- NEVER call /v1/company/state, any telemetry?compact=0, or any POST. Those cost $2.5k-$25k each or change state.
- Do NOT edit anything outside tools/intel_watch.py and runs/.
- Do not start or stop the supervisor (python -m supervisor) or touch spacerace.db.

Your task (about 15 minutes of watching, then report):
1. Get the watcher running and confirm runs/intel.json updates.
2. Over at least 3 polls, analyse:
   a) Which rivals' net value (NEV) is rising, and by how much per tick. Infer HOW from the score fields: off-Earth asset value, orbital_compute_revenue_usd, utility_revenue, rfp_wins, booster_recovered_count, earth_orbit_achieved, rud_count, overheat_ticks.
   b) /v1/rfps: open RFPs, bid counts, closing ticks, payouts. Flag any with few or no bids that a company with only Earth launch capability and LEO compute stations could plausibly win. Note requirements.
   c) /v1/market/macro: each market's price vs base, saturation and world supply trend. A supply drop means rival stations are dying; a rise means they're adding.
   d) Our own NEV trend from whoami.
3. Final report (plain text, under 300 words): top 3 money-making strategies rivals are using right now, with evidence; RFPs worth bidding on, with why; market saturation ranking (least crowded and highest margin first); and whether the watcher is still running (PID).

### Assistant · 2026-12-12T19:29:56.627Z

Watcher is running (PID 65343, wrapper 65341). `runs/intel.json` is updating about every 25 ticks, and I checked it over 5 polls (ticks 616 to 723). I fixed `tools/intel_watch.py` because it never parsed the `sectors` key in the macro data (markets came out empty) or the right RFP field names. It only calls free endpoints.

**Our NEV (co-36897):** falling, from 2.298M at tick 616 to 2.052M at tick 723, roughly 2.3k per tick. Rank went from 43 to 42. Off-Earth assets dropped from 332k to 88k, so our stations are dying. Compute revenue is still creeping up, from 97k to 110k, and overheat is stuck at 124 ticks. We hold about 1.96M in cash.

**Rivals:** about 34 of 44 companies sit at the 4.159M starting value with zero activity. Only 5 rivals ever hold off-Earth assets. This means NEV can only go down for active players.
- **Strategy 1:** do nothing. The top 13 are flat at 4,159,271.
- **Strategy 2:** co-36899 is the only clear riser, gaining about +130k NEV per poll (about 4-5k per tick, 62-154k per poll). Its off-Earth assets grew from 0.9M to 0.68M-plus, it has 4 booster recoveries, and it earns utility revenue (9k). It holds the only RFP bid (218k on the LEO relay).
- **Strategy 3:** co-36927 rose once (+72k, off-Earth about 794k, no revenue yet). co-36967 and co-36898 recover boosters (1 and 9) but have no revenue.

**RFPs:**

| RFP | Payout | Bids | Bid deadline (tick) | Requirement |
|---|---|---|---|---|
| `mars_jezero_comms_sla` | 460k | 0 | 900 | Comms, bandwidth 115, low Mars orbit, 220 ticks |
| `zero_g_semiconductor_return` | 920k | 0 | 640 | Deliver 6 units of zero-G semiconductors to Earth |

- **Not viable for us:** both need deep-space or manufacturing capability beyond Earth launch plus LEO compute. Mars is the least-contested.
- **Possibly viable:** the zero-G semiconductor lot (920k) might suit us, but its deadline (640) is already past at tick 726 and nobody has won it.
- **Other open RFPs:** `crater_night_power_sla`, `farside_comms_sla` and `hera_apophis_nea_survey` all have 0 bids and passed bid deadlines. `leo_constellation_telemetry_sla` has 1 bid, from co-36899.

**Markets, least crowded and highest margin first:**
1. **Zero-G manufacturing:** price 1.00 of base (175k per tonne), saturation 0, world supply 0.
2. **Rare metals:** price 1.00 of base (105k per tonne), saturation 0, world supply 0.
3. **Beamed energy:** price 0.97 of base, saturation 0.04, supply about 5.
4. **Orbital compute:** price fell from 0.91 to 0.83 of base, saturation rose from 0.15 to 0.32, supply doubled from 14 to 29. Rivals are piling in and our margin is eroding.
