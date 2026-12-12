# Fix tick-rate assumptions: live = 2.5 s/tick

- Thread id: `thread:delegated-task:command%3Amcp%3A2e020a4f-4c92-41d9-8006-0c089ea5fbaf%3Adelegate-task%3Aea8c3238-4160-493f-8055-a13fefbd8b75`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T18:06:32.779Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:06:32.780Z

Act as the implementation sub-agent for this task.

URGENT, push within 15 minutes. Targeted tests only. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/. Pull origin main first. SHARED CHECKOUT: another delegate may edit flight_sw/, harness/ and control/missions.py, so don't touch those. Stage by explicit path. Push: `git pull --rebase --autostash origin main && git push origin HEAD:main`. No network calls.

Fact: the live match server runs 10,080 ticks at 2.5 s per tick (~7 h), with 32-tick stream retention. The code and prompts assume 1 tick = 1 s.
Do:
1. spacerace/strategy/facts.py:34 and any prompt text: make the seconds-per-tick come from the server. GET /v1/health exposes tick_ms; check how the ingestor/supervisor reads health. Use env SPACERACE_TICK_S as an override, default 2.5. The text should read "1 tick = <X> s of wall clock; a match is 10,080 ticks (~<hours> h)".
2. grep strategy/, supervisor/, control/ (except missions.py), ingestor/ and scripts/ for conversions that assume 1 s/tick: seconds<->ticks, timeouts expressed in ticks, staleness gates (STRATEGY_MAX_STATE_AGE_TICKS), tier intervals, autopilot "every 30 s", spend-brake per-hour windows, the credit bridge, retention (16-tick ring vs the live 32). Fix each one to use the real tick rate, or confirm it's tick-native and correct. List each.
3. Make sure nothing assumes the stream ring is 16 ticks when the server says 32 (the receipt floor / pre-connection gap logic should read the server value if available).
Your FINAL message MUST be plain text: pushed SHA and the list of conversions found (fixed / already fine). Stop after that.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:13:08.514Z

Correction: the live whoami reports retention_window_ticks = 16, not 32. Don't change any 16-tick ring assumption to 32; read the server value where cheap, else keep 16. The tick rate is confirmed as 2.5 s (health tick_ms 2500).
