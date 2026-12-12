# SubQ re-review: supervisor (fe89fa2)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A7f740a6d-7af6-4f23-8bab-a4ec224409ec`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:48:11.112Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:48:11.113Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-sup-rr6 fe89fa2`; remove at the end.

Adversarial re-review of spacerace/supervisor/ at fe89fa2, which claims to fix: (1) renew() conflicting owner + unreadable re-read -> step down without writing; (2) expired lease stolen only after content/mtime unchanged for 2x renew_s on monotonic clock, holder concedes on confirmed other owner; (3) backup workers check generation token, cancel flag and leadership under a lock right before os.replace; (4) schema-only live stores restore; backup thread refuses to overwrite a data-bearing share copy from a store with no packets/missions; (5) control setup failures mark not-alive and retry with backoff; (6) stop_renewal joins; (7) followers mark backup paused, /readyz skips backup freshness when not leader.

Verify each claim with a test, then hunt for regressions the fixes introduced: (a) can leadership now NEVER be acquired (e.g. share mtime granularity on SMB 1-2 s, or a lease file that keeps changing because a dead writer's...); first-boot with no lease file must become leader within a few seconds; (b) failover time after leader crash (should be TTL + observation window, quantify); (c) can a legit new leader be blocked from backing up forever by check (4) (e.g. after handover the local store is restored and data-bearing - fine; after an epoch reset with a purge?); (d) deadlocks between the new backup lock and the lease lock; (e) thread leaks on repeated control-setup retries. Run `cd spacerace && uv sync -q && timeout 900 uv run pytest -q`.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 350 words. Hard stop 35 minutes. No real network.

### Assistant · 2026-12-12T11:54:00.361Z

All 639 tests pass. Now let me probe the fixes adversarially with my own tests outside the checkout.

### Assistant · 2026-12-12T11:57:14.875Z

VERDICT DEFECTS

Suite: 639 passed at fe89fa2 (`uv sync -q && uv run pytest -q`). All seven claims verified by the shipped tests plus my probes. Failover quantified: TTL 30s + poll ≤5s + observation window 10s + confirm 1s + jitter ≤1.5s ≈ 41.5–47.5s after the last renewal (leader flag set at ~40–45s); scaled probe matched exactly (ttl+window+confirm).

1. spacerace/supervisor/__main__.py:786 (with :614-617) — HIGH. `BackupAttempts.run()` times out, then does `with self._lock: cancel.set()`, but the worker holds that same lock across `os.replace(tmp, backup_path)` on the share. If the share rename hangs (the exact SMB failure this code guards against), the backup thread blocks forever and the timeout is defeated; probed with a hanging `os.replace`: `run()` still blocked after 2s despite `timeout_s=0.2`. Minimal fix: `cancel.set()` needs no lock (Event is thread-safe) — drop the `with self._lock` there; or decide commit under the lock and do the rename after releasing it.

2. spacerace/supervisor/__main__.py:814 (with :702 and :666) — MEDIUM. After a same-epoch seq-regression purge (packets/snapshots dropped, cursor reset to epoch N), `_store_has_data(..., cursor_counts=True)` in restore says the store has data (cursor epoch), so restore keeps it, while the backup guard uses `cursor_counts=False` and calls the same store empty, so it refuses to back up forever. Probed: `restore=False, backup_guard_has_data=False`, backup detail stuck at "share has data; local store is empty; not backing up"; leader /readyz then fails after 2× timeout and the share copy is never refreshed. Minimal fix: in the guard, copy the share file locally (never open SQLite on the share) and compare its cursor epoch with the local one; only block when the share is newer, otherwise back up (or restore first).

3. spacerace/supervisor/__main__.py:245-277 — LOW. A writable but unreadable lease file (deny-read ACL/lock) can never be stolen: `_fingerprint()` returns None, so `_stable_across_observation_window()` is always False; before the fix the TTL steal proceeded. Probed: thief never acquires. Minimal fix: when the fingerprint is unreadable but the file is expired by mtime, fall back to stat-only observation (or allow the TTL steal).

No lease/backup lock cycle found (lease lock is a leaf); control setup retries showed no thread leak and correct doubling backoff.
