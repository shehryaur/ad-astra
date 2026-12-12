# SubQ fix: supervisor SIGTERM + restore marker

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae759fe5f-3435-4d79-ae3d-a5902313d700`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:48:04.195Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:48:04.196Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-sigterm origin/main` (must include fe89fa2); commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/supervisor/ + tests. Do NOT edit RUNBOOK.md/CHECKLIST.md (put proposed doc text in your final message).

1. supervisor main only catches KeyboardInterrupt (~line 1274 at 8347d16), so `kill <pid>` (SIGTERM; also what Azure sends on revision stop) skips the finally: the leader lease is not released and `supervisor snapshot` then refuses for up to the 30 s TTL. Install a SIGTERM (and SIGHUP) handler that triggers the same graceful shutdown as Ctrl-C: stop control loop cleanly (no half-sent batch: let the in-flight send finish or rely on the ledger's write-ahead), stop backup thread (a FINAL backup on graceful leader shutdown is desirable if quick and the store is data-bearing; bounded by the backup timeout), release lease, close DB (checkpoint WAL). Bound total shutdown to ~20 s. Test: spawn the supervisor against the fakeserver (existing e2e helpers), SIGTERM it, assert exit within 20 s, lease file released/absent, and `supervisor snapshot` succeeds immediately after.
2. Restore marker: when restore_from_backup restores at boot, record it in /status (e.g. status["store"]["restored_from_backup"] = {"at": ts, "backup": path, "bytes": n, "missions": n, "stream_epoch": e, "seq": s}) and log a clear line; when it skips because the live store is data-bearing, record {"skipped": "live store has data"}; when no backup exists, record that. Test all three.
No real network/Anthropic/Azure. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, one line per item, proposed RUNBOOK text (<= 6 lines). Under 200 words. Finish within 30 minutes.

### Assistant · 2026-12-12T12:00:22.534Z

d8ca973

677 passed (full suite on the final pushed commit).

SIGTERM/SIGHUP: graceful shutdown in supervisor/__main__.py, bounded to 20 s: backup thread stopped, final backup when quick, leader lease released, WAL checkpointed; e2e test asserts exit within 20 s, lease absent, and immediate snapshot success.
Restore marker: restore_from_backup records restored_from_backup under /status components.store for restored, live-store skip, and no-backup cases; all three tested.

Proposed RUNBOOK text:
Stopping: SIGTERM/SIGHUP (kill, Azure revision stop) shut down like Ctrl-C within ~20 s; the final backup runs when quick, the leader lease is released, and WAL is checkpointed.
After a stop, `python -m supervisor snapshot` succeeds immediately; there is no 30 s lease wait.
On boot, /status components.store.restored_from_backup shows what was restored, or why not (e.g. {"skipped": "live store has data"}, {"skipped": "no backup"}).
