# SubQ re-review (retry): ingestor T3b

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae1b3a84c-d2c6-4ea9-bc63-e5ca9bc5af1b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:43:29.381Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:43:29.382Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> worktree remove --force /private/tmp/wt-ing-rr 2>/dev/null; git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ing-rr2 origin/main`; remove at the end.

Adversarial re-review of spacerace/ingestor/ after 7802b38. Context: websocket stream, 16-tick server ring; hello carries epoch, latest_seq, evicted info, current_tick; backfill pages; DSN metering: 1 full GET /v1/company/state per 32 ticks free, overage $2.5k-25k EACH. 7802b38 claims: same-epoch seq regression purges the epoch's rows in one transaction with the cursor reset (preserving a snapshot's pull as an attempt); BackfillResult carries current_tick; unknown tick defers if any snapshot/attempt exists; state_pull_attempts committed before every paid GET and the 32-tick guard reads attempts+snapshots; plan_hello decides epoch first, records gap 1..evicted-1 in the new epoch; deferred recovery (epoch, due_tick) fires when a packet reaches due_tick; backoff resets after 8 healthy packets.

Hunt (limit yourself to the top 4 and 25 minutes of probing): (1) any path to two paid GETs within 32 ticks (restart, two processes sharing the store, epoch flaps, tick going backwards after reset); (2) a stuck state where an attempt exists but recovery never succeeds (does it retry after 32 ticks?); (3) purge deleting receipts the control plane needs for an unresolved batch (control/ledger.py + loop.py must fail closed, never double-send); (4) migration of an old store lacking the new table.

IMPORTANT: Your FINAL message MUST be plain text (not a tool call), even if you run out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 350 words. Hard stop at 35 minutes. No real network.

### Assistant · 2026-12-12T11:55:52.505Z

VERDICT DEFECTS

1. spacerace/ingestor/store.py:19 (EPOCH_PURGE_TABLES) + spacerace/control/loop.py:264 (epoch-only staleness check) — HIGH. A same-epoch seq regression is a server restart (the purge exists for exactly that), yet control is never told: view.epoch is unchanged, so a pending/retrying batch is re-POSTed with the same idempotency key after backoff (loop.py:272) to a server whose dedup memory may be gone, executing the actions twice. The purge also deletes that batch's action_receipts and stream_gaps, so it can neither resolve nor fail closed on evidence. Minimal fix: persist a reset generation/timestamp when reset_epoch(..., purge=True) runs; in _dispatch/_unresolved_batch treat any open batch first attempted before the latest reset as stale (abandon + fail the mission, never resend).

2. spacerace/ingestor/store.py:429,451 + runner.py:262-280 — MEDIUM. The paid-pull guard is check-then-act across processes: latest_state_pull_tick() and record_state_pull_attempt() are separate transactions, so two ingestors sharing the DB (standalone `python -m ingestor` plus supervisor, or a restored copy) can both read the same latest tick before either writes, then both GET /v1/company/state inside one 32-tick window ($2.5k–25k each). There is no await between the read and write, so only multi-process/cross-store is exposed. Minimal fix: BEGIN IMMEDIATE, re-read, insert, commit (or a conditional upsert `... WHERE tick IS NULL OR excluded.tick - tick >= 32` with a changes() check), and skip the GET when the insert did not win.

3. spacerace/ingestor/runner.py:226-236,280 — LOW. If a same-epoch reset also moves current_tick backwards, the preserved attempt keeps due at old_tick+32, so cold recovery stalls until the new stream reaches the old tick (possibly the rest of the match). Probe: attempt 500 with tick 100 defers; tick 532 yields exactly one GET. It retries after 32 ticks when ticks advance, so this is fail-closed, not a double pull. Minimal fix: on a detected seq_regressed reset, cap due at hello_tick+32.

Clean: old-store migration (missing state_pull_attempts / stream_gaps.filled_at) opens and preserves rows; a failed GET does re-arm and retry after 32 ticks.
