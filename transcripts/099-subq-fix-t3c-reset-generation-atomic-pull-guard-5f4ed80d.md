# SubQ fix T3c: reset generation, atomic pull guard

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A5f4ed80d-b66c-4c5c-8762-39898007595f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:56:14.525Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:56:14.526Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t3c origin/main`; commit there, `git pull --rebase origin main` (another delegate is editing control/missions.py for heatshield checks; resolve conflicts keeping both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/ingestor/, spacerace/control/loop.py, spacerace/control/ledger.py, spacerace/control/worldview.py + tests. Do NOT edit docs.

Fix reviewer-verified defects:
1. HIGH ingestor/store.py ~19 EPOCH_PURGE_TABLES + control/loop.py ~264: a same-epoch seq regression (server restart) purges the epoch's rows, but control only checks epoch for staleness, so a pending/retrying batch is re-POSTed with the same idempotency key to a server whose dedup memory may be gone -> double execution; the purge also deletes the batch's receipts/gaps. Fix: persist a reset generation (monotonic counter + tick/time) in the store whenever reset_epoch(..., purge=True) runs (also on epoch change); expose it via worldview; in control _dispatch/_unresolved_batch treat any open batch whose first attempt was before the latest reset generation as stale: mark abandoned, fail its mission with reason "server reset", never resend its key. Spending keys still never rotate automatically (a human/strategist re-plans). Test: batch retrying (429) -> same-epoch seq-regression reset -> no POST with that key afterwards, batch abandoned, mission failed with reason; also the existing epoch-change path still works.
2. MEDIUM store.py ~429,451 + runner.py ~262-280: paid-pull guard is check-then-act across processes. Make it atomic: BEGIN IMMEDIATE; re-read latest pull tick; if allowed insert the attempt row; commit; only the winner performs the GET. Test with two connections/processes racing: exactly one wins.
3. LOW runner.py ~226-236,280: after a same-epoch reset where current_tick moves backwards, cap due at hello_tick+32 (never wait for the old tick). Test.
No real network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, one line per item. Under 200 words. Hard stop 40 minutes.

### Assistant · 2026-12-12T12:10:29.652Z

Commit: 82c67f6

Tests: 706 passed (full suite after final rebase onto origin/main)

1. HIGH: Added a monotonic `stream_resets` generation with tick/timestamp, recorded on every `reset_epoch` (including same-epoch seq-regression purges and epoch changes), exposed through `WorldView`. Control now stores the generation at a batch's first attempt and abandons/fails reset-stale batches as "server reset" without ever resending their idempotency key. Receipts/gaps purged by the reset are no longer relied on.
2. MEDIUM: Made the paid-pull guard atomic with `BEGIN IMMEDIATE`: the latest pull tick is re-read and the attempt row inserted in one transaction, so only one racing process proceeds to the GET. Added a two-connection race test asserting exactly one winner.
3. LOW: Capped cold-recovery due time at `hello_tick + 32` when a same-epoch reset moves the tick backwards, so the old dead tick cannot delay the pull. Added a runner test.
