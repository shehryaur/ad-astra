# SubQ FINAL review: control + ingestor

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A874fe3fa-3e82-4a3f-a0cf-b6f211011913`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:58:19.672Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:58:19.672Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-final-ctl origin/main` (must include 8e08c66); remove at the end.

FINAL sign-off review of spacerace/control/ and spacerace/ingestor/ as they stand. Recent commits to focus on: 130dbc5 (launch port), 40e9c08 (qualify idempotent), 005c9dc (heatshield preflight, control return), 82c67f6 (reset generation, atomic pull guard), 9812b4f (outcome_unknown + control ack), 9cd67c9 (receipt floor = max(max_receipt_seq, ingested cursor)), d7d18cf (qualify per port/phase/program, snapshot hash check, booster default, tof_hours), 8e08c66 (propellant shortfall only; relocate refuses wrong node).

Money-safety invariants to verify (write throwaway tests to prove any violation): no idempotency key is ever resent after an epoch change or server reset; at most one unresolved batch company-wide; never two paid state pulls within 32 ticks across processes/restarts; no paid HITL run repeated for the same (program hashes, phase, port); no spend without fail-closed attribution (gaps after the floor -> outcome_unknown; pre-connection gaps ignored); outcome_unknown blocks same-resource work until ack; propellant shortfall math never exceeds tank capacities (S1 319.8 t lox + 90.2 t lch4; S2 94.27 t lox + 15.73 t lh2) and handles stale tank state safely; first-orbit against a server with >16 ticks of history completes. Also check interactions between these changes (e.g. shortfall buy + receipt floor + reset generation; ack + strategist proposals). Run the full suite and the long-running-server e2e.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Hard stop 45 minutes. No network.

### Assistant · 2026-12-12T13:22:46.542Z

VERDICT DEFECTS

1. control/loop.py:343 (pending write-ahead) + control/missions.py:442 (may_have_reached)
   Severity: medium-low (potential double spend; needs a crash mid-POST plus a reset).
   Scenario: the loop records the batch with uncertain=False before every POST, and a retry POST re-uses the existing row without touching uncertain. A prior ConnectError also records uncertain=False. If the process dies while a later POST is in flight but after the server executed it, the row stays "pending"/"retrying" with uncertain=0. A server reset (epoch purge deletes the receipts that would have resolved it) or the 600 s giveup then abandons the batch; _fail_closed/_terminal_for see may_have_reached()==False and mark the mission FAILED, not outcome_unknown. The resource is released and a retry with a new idempotency key can buy the same fuel/launch again, even though the crashed attempt spent cash.
   Minimal fix: treat an in-flight attempt as may-have-reached - write uncertain=1 (or a "posting" marker) when recording the pending/retry row at loop.py:343, before submit_actions, or have may_have_reached return True for status in ("pending", "retrying"). The mission then ends outcome_unknown and holds the resource until `control ack`, as intended for every other uncertain path.

Everything else checked clean: 820 tests pass at 8e08c66; the long-running-server e2e (first spend after cold start) passes; a probe confirmed _preserve_paid_pull keeps the paid state-pull guard across reset_epoch(purge=True) and begin_state_pull refuses within the 32-tick window; receipt floors never move forward on retry (ledger.py:297); reset generations abandon rather than resend; shortfall refuel is capped at the documented stage capacities (319.8+94.27 t lox, 90.2 t lch4, 15.73 t lh2) and falls back to a full load on stale/unknown tank state; qualification idempotency is enforced by the partial unique index and the write-ahead pending row.
