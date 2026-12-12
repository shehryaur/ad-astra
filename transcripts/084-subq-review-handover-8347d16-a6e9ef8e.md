# SubQ review: handover (8347d16)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aa6e9ef8e-de46-4b4c-8d21-cdba8bb56dee`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:36:06.327Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:36:06.328Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ho-rr origin/main` (must include 8347d16); remove at the end.

Adversarial review of commit 8347d16 (laptop->Azure SQLite handover): `python -m supervisor snapshot`, `deploy/azure.sh seed-db`, RUNBOOK section, tests/test_handover.py. Intended operator flow at match: laptop flies HITL + first orbit; stop the local supervisor; snapshot; seed-db uploads to the Azure Files share as the file the app restores from (SPACERACE_BACKUP_PATH); deploy; app boots with empty local store and restore_from_backup restores it; ledger keys, missions, cursor, pull-attempt history carry over.

Check: (1) Is the uploaded path EXACTLY the app's SPACERACE_BACKUP_PATH (trace azure.sh env/volume mounts; the summary mentions /data/spacerace.db)? (2) Race: if an app revision is already running (e.g. from the earlier trial) its backup thread overwrites the seeded file every 30 s, or its local store is non-empty so restore_from_backup skips restore (restore only happens when live db is empty/corrupt!). Does the flow force a fresh replica/empty local store (scale to 0, new revision, emptyDir)? Is the documented order safe? (3) The command `bash deploy/azure.sh v2` in the summary: does that subcommand exist and deploy with the right env? (4) snapshot refuses while the local supervisor runs; but is the kill in the flow graceful (SIGTERM -> lease released, WAL checkpointed)? Does snapshot include WAL content (backup API does) and run when a stale lock file remains after kill -9? (5) Dry-run prints no secrets (storage keys/connection strings redacted). (6) Lease: after handover, the Azure leader must acquire the lease even though the laptop's lease file may still be on the... laptop (separate dir) — any cross-dependency? (7) Tests actually prove the planner won't re-fly first orbit and no key is resent. Run full suite `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`. Do not call az or any network; use dry-run and code reading.

FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:36:06.944Z

I'll start by setting up the clean worktree and examining the commit.

### Assistant · 2026-12-12T11:38:53.109Z

Now let me run the test suite in the clean worktree.

### Assistant · 2026-12-12T11:45:54.262Z

VERDICT DEFECTS

1. RUNBOOK.md:97-99 (HIGH) — seed-db refuses whenever the share already holds spacerace.db, which any earlier trial/deploy leaves behind (the share outlives the deleted app). The documented command has no --force, and the error's only suggested remedy (--force) is unsafe while replicas run. Fix: after confirming 0 replicas, document `seed-db ... --force` (or delete the share file first).

2. spacerace/deploy/azure.sh:97 (also :87) (MEDIUM) — the guards fail open. `az containerapp revision list ... || true` plus an empty/absent properties.replicas yields total=0, so a running replica's 30 s backup thread silently overwrites the seed. Fix: refuse unless --force when the az call errors or prints nothing.

3. RUNBOOK.md:103 (MEDIUM) — restore_from_backup restores only when the live store is empty or corrupt (supervisor/__main__.py:582); nothing forces or verifies an empty store, and step 5's /status check cannot prove restore ran. A --force seed over a live replica keeps the old store and clobbers the seed. Fix: require scale-to-0 before --force and check the "restored store from backup" log line after deploy.

4. RUNBOOK.md:86-91 (LOW-MEDIUM) — `kill` sends SIGTERM, but supervisor/main only catches KeyboardInterrupt (supervisor/__main__.py:1274), so the lease is never released; step 2 then refuses for up to the 30 s TTL with the misleading "stop that supervisor first". Fix: use Ctrl-C or wait 30 s; better, install a SIGTERM handler that runs the finally block.

5. tests/test_handover.py:177 (LOW) — seed-db is proven only by dry-run: no assertion that BACKUP_NAME equals the basename of the SPACERACE_BACKUP_PATH literal, no refusal-path test, and the snapshot source is not WAL-mode. Fix: assert the two names match in azure.sh; snapshot a WAL source.

6. RUNBOOK.md:62 (LOW) — unrelated regression: the commit reverts "trial passed" to "trial run pending" and deletes rehearsal/strategist sections that still match the tree (strategy/, CHECKLIST.md). Fix: rebase the handover edit onto the current RUNBOOK.

Verified clean: the share path exactly matches /data/spacerace.db (mount /data + BACKUP_NAME), dry-run prints only <account-key> placeholders, snapshot copies WAL content after kill -9 and works with a stale lock file, laptop and Azure lease directories are independent, and the full suite passes (566 passed).
