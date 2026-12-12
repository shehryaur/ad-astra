# SubQ fix: supervisor lease/backup/readiness (7)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A7337b159-3a4b-407d-96ad-0d5025cf735f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:39:18.702Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:39:18.703Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-supfix origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/supervisor/ (+ tests). Note 8347d16 added `supervisor snapshot` (handover); keep it working.

Fix these reviewer-reproduced defects (line numbers as of a9fb7dc), each with a regression test:
1. __main__.py ~314 renew(): if a conflicting live owner was seen and the confirmation re-read returns None (transient share error), it falls through and writes its own expiry -> two leaders. Fix: once a conflicting owner is seen, only write after a successful re-read proves ours wins; on None return without writing (and step down).
2. ~272 clock skew steals a live lease (expiry = writer's wall clock). Fix: before stealing an "expired" lease, require the lease file content/mtime to be unchanged across an observation window > renew interval (e.g. 2x renew_s, measured on local monotonic clock); only then acquire. Holder should also step down if it observes another owner in the file.
3. ~537 a timed-out backup worker still os.replace()s the share copy later and can overwrite a newer leader's snapshot. Fix: right before os.replace, check we are still leader AND a generation/epoch token for this attempt is still current (cancel flag set on timeout); otherwise drop the temp.
4. ~587 restore_from_backup treats a schema-only live DB as non-empty and skips restore; the backup thread then copies the empty store over the good share snapshot. Fix: treat a store with no meaningful rows (no stream_packets, no stream cursor, no missions/ledger rows) as empty -> restore. Additionally, the backup thread must never overwrite a share copy that has more data with an emptier local store (compare a cheap row-count/high-water mark stored alongside, or refuse to back up a store with zero packets/missions when the share file exists).
5. ~969 control thread setup exceptions (StoreReader.open/Ledger/CompanyClient) leave COMPONENTS['control']['alive']=True with no thread -> /readyz lies. Fix: try/except around setup, alive=False with error, and retry setup with backoff.
6. nit ~406 stop_renewal doesn't join; a mid-write renewal recreates the lease after release(). Join before release / check stop flag before write.
7. nit status.py ~194 follower reports /readyz 503 "backup" because backup last_ok stops updating; skip backup freshness on followers (mark paused).
No real network/Anthropic/Azure. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, one line per item. Under 250 words. Finish within 40 minutes.

### Assistant · 2026-12-12T11:47:45.077Z

fe89fa2

Full suite after rebase: 639 passed.

1. renew(): a conflicting owner followed by an unreadable re-read now steps down without writing.
2. try_acquire(): an expired lease is stolen only after its content/mtime stay unchanged for 2x renew_s on the monotonic clock; a holder concedes on a confirmed other owner.
3. Timed-out/superseded backup workers check their generation token, cancel flag, and leadership under a lock right before os.replace; stale temps are dropped.
4. Schema-only live stores (no packets, stream progress, or missions/ledger rows) restore from backup; the backup thread refuses to overwrite a data-bearing share copy from a store with no packets/missions.
5. Control-thread setup failures mark the component not alive with the error and retry with backoff instead of leaving alive=True.
6. stop_renewal() joins the renewal thread, and release() never races an in-flight renewal; writes are skipped once stopped.
7. Followers mark the backup paused, and /readyz skips backup freshness when not leader.
