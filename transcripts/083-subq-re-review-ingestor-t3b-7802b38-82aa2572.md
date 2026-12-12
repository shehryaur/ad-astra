# SubQ re-review: ingestor T3b (7802b38)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A82aa2572-cbeb-48f7-b2a5-3b5882816373`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:32:26.606Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:32:26.608Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ing-rr origin/main` (must include 7802b38); remove at the end.

Adversarial re-review of spacerace/ingestor/ after 7802b38. Context: websocket stream with a 16-tick server ring; hello carries epoch, latest_seq, evicted info, current_tick; backfill pages; DSN metering: 1 full GET /v1/company/state per 32 ticks free, overage $2.5k-25k EACH, so any extra paid pull is a real loss. The commit claims: same-epoch seq regression purges that epoch's rows (stream_packets, action_receipts, events, dm_received, gaps, state_snapshots, stream_epoch_transitions) in one transaction with the cursor reset while preserving a snapshot's pull as an attempt; BackfillResult carries current_tick; unknown tick defers if any snapshot/attempt exists; state_pull_attempts committed before every paid GET and the 32-tick guard reads attempts+snapshots; plan_hello decides epoch first and records 1..evicted-1 in the new epoch; deferred recovery (epoch, due_tick) fires when a packet reaches due_tick; backoff resets after 8 healthy packets.

Hunt: any path that can issue two paid GETs within 32 ticks (restart, crash, two processes/leaders sharing the store, epoch flaps, tick going backwards after reset, clock/tick unknown); any path that never recovers state (deadlock where attempt exists but never succeeds — is there an eventual retry after 32 ticks?); purge deleting rows the control plane needs (ledger/receipts for an unresolved batch -> must fail closed, not double-send; check control/ledger.py + loop.py interplay); gaps filled_at semantics; migration of existing DBs (new table/columns on an old store). Write throwaway tests proving each defect. Run `cd spacerace && uv sync -q && timeout 900 uv run pytest -q` (one known unrelated failure: test_kickoff bash 3.2 array; ignore).

FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Finish within 35 minutes. No real network.

### Assistant · 2026-12-12T11:37:21.544Z

Now let me write throwaway adversarial tests to probe the hunt list.
