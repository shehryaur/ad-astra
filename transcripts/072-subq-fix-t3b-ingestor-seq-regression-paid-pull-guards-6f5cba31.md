# SubQ fix T3b: ingestor seq regression + paid-pull guards

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A6f5cba31-bc6e-4cfd-bc43-108eff591c21`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:20:25.239Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:20:25.240Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Make a clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add -b t3b-fixes /private/tmp/t3b-fixes origin/main`, work there; at the end `git pull --rebase origin main`, run the full suite (`cd spacerace && uv run pytest -q`), `git push origin HEAD:main`, remove the worktree.

Scope: spacerace/ingestor/ (runner.py, store.py, session.py, backfill.py) and spacerace/tests/ for the ingestor. Fix these review findings on fdb58c3, each with a regression test that fails before and passes after:
1. Same-epoch seq regression (hello latest_seq < stored seq, ICD "restarted/reset"): runner.py ~160 reset_cursor keeps the dead stream's epoch-keyed rows, and INSERT OR IGNORE (store.py ~136-142) drops the new packets. On seq_regressed reset, purge that epoch's rows (stream_packets, action_receipts, events, dm_received, gaps; invalidate state_snapshots/stream_epoch_transitions for it) in one transaction before replay. Make sure control/ readers (receipts_after etc.) stay consistent.
2. The 32-tick paid-pull guard (DSN: 1 full state pull per 32 ticks free, overage $2.5k-25k each) is bypassed when the reset tick is unknown (runner.py ~117-119, ~185-195; backfill.py drops page current_tick). Carry current_tick into BackfillResult/_pending_cold; when the tick is unknown, defer unless no snapshot/attempt exists at all for any epoch.
3+4. Persist a pull-attempt/intent row (epoch, tick, wall time) in the DB BEFORE every GET /v1/company/state, and apply the 32-tick guard to attempts (not only successful snapshots). This stops the failed-GET retry loop on every reconnect and the double pull after a crash between GET and snapshot commit. Upsert the snapshot afterwards.
5. On an epoch-change hello, the eviction gap is recorded against the old epoch (runner.py ~142-147, session.py ~36-38). Decide the epoch first; on reset record 1..evicted-1 in the new epoch.
6. A deferred cold recovery only retries on the next reconnect (runner.py ~186-195). Keep (epoch, due_tick) and fire when a packet tick reaches due_tick while the stream stays up.
Nits if cheap: backoff should not reset to 0.5 s for streams that drop immediately (require N seconds/packets of health); log once on dropped malformed frames.

No real network/Anthropic/Azure calls. Never commit tokens, *.db, .env. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

FINAL message must be plain text: commit SHA, test counts, one line per finding (fixed/how). Under 300 words. Finish within 40 minutes.

### Assistant · 2026-12-12T11:32:07.412Z

Commit: 7802b38
Pushed to origin/main.

Tests: full suite 539 passed, 1 failed. The failure is unrelated and pre-existing: test_kickoff.py::test_missing_credentials_stop_and_dry_run_previews_before_register fails because scripts/kickoff.sh expands an empty HOME_ARGS array under bash 3.2 with set -u. All 61 ingestor tests pass.

1. Same-epoch seq regression: fixed. Store.reset_epoch purges stream_packets, action_receipts, events, dm_received, gaps, state_snapshots and stream_epoch_transitions in one transaction with the cursor reset; a snapshot's paid pull is preserved as an attempt first.

2. Unknown reset tick: fixed. BackfillResult now carries current_tick into the pending cold recovery; an unknown tick defers whenever any snapshot or attempt exists, and only bootstraps when nothing was ever pulled.

3+4. Pull attempts: fixed. state_pull_attempts rows are committed before every GET /v1/company/state; the 32-tick guard reads attempts as well as snapshots, so failed GETs and the GET-to-snapshot crash window cannot be retried for free.

5. Epoch-change eviction gap: fixed. plan_hello decides reset/epoch first; on reset the gap is recorded as 1..evicted-1 against the new epoch.

6. Deferred cold recovery: fixed. Pending state is (epoch, due_tick); a packet reaching due_tick fires the recovery while the stream stays open.

Nits: fixed. Backoff only resets after 8 healthy packets, and ignored frame kinds are logged once.
