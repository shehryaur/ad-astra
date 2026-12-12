# SubQ fix: control receipt window + nitpicks

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A8641e090-8254-4d12-9e7b-d77546d7bfeb`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:58:49.162Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:58:49.164Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull first; push to origin main when green). Scope: ONLY spacerace/control/ and spacerace/tests/test_control.py. Never commit secrets or *.db.

Context: spacerace/control is a deterministic 1 s control daemon. Action receipts carry no idempotency key, so the loop keeps at most one unresolved batch company-wide; a batch owns the next n_actions receipts after its receipt floor (control_batches.receipt_floor_seq, recorded at the FIRST attempt) with receipt tick >= a min_tick. Currently StoreEvidence.batch (control/loop.py ~lines 55-75) and ControlLoop._unresolved_batch use min_tick = the batch's first-attempt tick (control_batches.tick).

Defect to fix (reproduced by a reviewer): mission m1's batch is first attempted at tick 40 (503), accepted at tick 60. An older batch O was still open in the same epoch (status 'sent', grace expired, never fully resolved) when m1 first attempted; O's actions executed at tick 45 and its receipts landed after m1's send. They have seq > m1's floor and tick >= 40, so m1 counts O's receipts as its own -> false success (or false failure).

Decided fix (implement exactly this): at the FIRST attempt of a batch (where the 'pending' write-ahead row is created in ControlLoop._dispatch), record a new column `contended INTEGER NOT NULL DEFAULT 0` = 1 if any OTHER batch in the same epoch is in status pending/sent/retrying and does not yet have all its receipts (use the same receipt check as _unresolved_batch, ignoring the grace window), else 0. Add it to ledger SCHEMA, MIGRATIONS (ALTER for existing DBs) and Ledger.batch(). Then min_tick for receipt matching = first-attempt tick when contended == 0, and = sent_tick (the accepted send) when contended == 1 (fall back to first tick if sent_tick < 0). Apply the same rule in both StoreEvidence.batch and _unresolved_batch. Never move floor/tick/first_sent_at on retry (existing invariant). Add a short comment explaining the tradeoff.

Nitpicks to fix too:
- In ControlLoop.tick_once, an `_dispatch` outcome of "already" (batch was already sent, no POST this tick) must NOT set sent_this_tick; currently it is converted to "sent" and consumes the tick's single send slot.
- control/__main__.py `_single_instance_lock`: key the lock file on the real file identity so symlinks AND hardlinks to the same DB share one lock (e.g. lock file name from os.stat(db) st_dev/st_ino when the DB exists, else realpath); and catch LockUnsupported in cmd_run with a clear log line and a nonzero exit (no traceback).

Tests (add to spacerace/tests/test_control.py, reuse its Store/make_loop/make_client helpers): (a) the reviewer's scenario: contended retry does NOT count the older batch's receipts; (b) uncontended 503-then-dedup retry still counts receipts executed before the accepted send (existing test test_receipts_of_an_executed_first_attempt_count_after_a_dedup_retry must keep passing); (c) "already" does not block another mission's send in the same tick; (d) hardlink to the DB shares the lock; (e) migration adds `contended` to an old control_batches table.

Run `cd spacerace && timeout 180 uv run pytest -q` until fully green. Commit with message "fix(control): contended-aware receipt window; already-sent keeps the send slot; inode lock" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message (plain text, not a tool call): commit hash, test count, and a 3-line summary of the change.

### Assistant · 2026-12-12T10:02:17.199Z

9dda2fabf407cba4e027ee61a1830ba6642988ec

228 passed

- Added `control_batches.contended`, frozen at first attempt (schema, migration, ledger), and match receipts from the accepted send tick when contended, in both `StoreEvidence.batch` and `_unresolved_batch`.
- An `_dispatch` outcome of `already` no longer consumes the tick's single send slot.
- The daemon lock is keyed on the DB's `st_dev`/`st_ino` (symlinks and hardlinks share it), and `cmd_run` reports `LockUnsupported` cleanly with exit code 5.
