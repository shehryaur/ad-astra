# SubQ re-review 5: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A95097308-9cf3-42b4-b2c3-6f3401c05d78`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:46:40.481Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:46:40.482Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (68593c8 or later): spacerace/control/ + spacerace/tests/test_control.py. Contract (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt and docs_actions.body.txt. Deterministic 1 s control daemon for a hackathon space sim; reads the ingestor's SQLite store (spacerace/ingestor/schema.sql, store.py) and submits idempotent action batches.

Four review rounds already ran. The last (sign-off) found 3 defects, now fixed in 68593c8: receipts matched from the batch's FIRST attempt tick (timeouts still from the accepted send); abandon only at tick start, before any POST, never within 10 s of the last attempt, migrated rows get a first-send stamp; ledger migration retries on lock and tolerates duplicate column. Also: already-sent batches don't consume the tick's send slot; non-object 200 bodies; realpath lock; 'held' launch requires on-pad AND full tanks.

Sign-off job: verify those fixes with repro scripts and look hard for regressions they introduced (e.g. does filtering receipts from the first-attempt tick re-open the late-receipt misattribution that the send-tick filter was closing — think through: batch A times out, grace expires, batch B sent; can A's late receipts (tick >= A.first_tick but < B.first_tick) still reach B? can B's floor exclude them?). Then anything else that can double-spend, double-launch, stall all missions or report false success. Run `cd spacerace && timeout 120 uv run pytest -q` (one known unrelated lint failure).

FINAL message must be plain-text report (not a tool call): first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; then ranked defects (file:line, scenario, consequence, minimal fix); then nitpicks. Terse.

### Assistant · 2026-12-12T09:58:24.947Z

VERDICT: DEFECTS

HEAD is 11ed06c (control/ and tests/test_control.py unchanged since 68593c8). `cd spacerace && timeout 120 uv run pytest -q` -> 224 passed, 0 failed (the earlier lint_vm failure is gone at this HEAD).

DEFECTS

1. spacerace/control/loop.py:63-65 (StoreEvidence.batch -> receipts_after(min_tick=first_tick))
   - Scenario: mission m1's upload batch is first attempted at tick 40 (503), then accepted at tick 60. An older batch O is still open ("sent", grace expired, never resolved); O's actions executed at tick 45 but the ingestor wrote the receipts only after m1's send. m1's floor is still its first attempt's floor, so seq > floor and tick 45 >= first_tick 40: m1 counts O's two receipts as its own and advances "programs bound" -> await_weather although its own upload/bind never ran (reproduced end-to-end with the real loop + SQLite store).
   - Consequence: false success (launch proceeds without bound/fueled software -> RUD), or false failure if O's receipt is ok=false. No double-spend because the key never rotates, but the mission's outcome is decided by another batch's receipts. The hinted case (A's receipts with tick < B.first_tick) is NOT reachable: B's min_tick is B.first_tick, and B's floor covers receipts that arrived before B's send. The hole is only the [B.first_tick, B.sent_tick) window, i.e. exactly the batches that retried.
   - Minimal fix: keep sent_tick as min_tick unless the window cannot belong to anyone else (e.g. no other open batch in the epoch, or dedup=true AND no earlier open batch). At minimum, document the tradeoff; the current commit message presents it as a pure fix.

NITPICKS

- loop.py:173-181: `outcome == "already"` is converted to "sent" and sets `sent_this_tick = True`, so an already-sent batch DOES consume the tick's send slot, contrary to the comment and the commit message. Repro: mission a re-emits a resolved sent launch key, mission b in fuel waits one tick before sending. Harmless one-tick serialization, but the claimed fix is not implemented.
- __main__.py:167: realpath unifies symlinks but not hardlinks to the same DB; two loops could start on two hardlink paths. os.stat st_dev/st_ino would cover both. Also LockUnsupported is not caught in cmd_run, so an unsupported filesystem gives a traceback instead of a message.

Verified clean: abandon timing (start-of-tick, 10 s quiet, migrated-row stamping), migration lock retry, non-object 200 bodies, realpath lock, and held-launch requiring on-pad AND full tanks.
