# SubQ fix: supervisor backup lock, guard, lease read

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ab865a198-93b1-4815-abe7-d825c660f61f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:00:39.055Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:00:39.056Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-supfix2 origin/main` (must include d8ca973); commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/supervisor/ + tests. No docs edits.

Fix reviewer-probed defects (line numbers at fe89fa2; d8ca973 since added SIGTERM handling + restore marker, keep them working):
1. HIGH __main__.py ~786 with ~614-617: BackupAttempts.run() on timeout does `with self._lock: cancel.set()`, but the worker holds that lock across os.replace(tmp, backup_path) on the SMB share; a hanging rename blocks the backup thread forever (probe: timeout_s=0.2, hanging os.replace, run() still blocked after 2 s). Fix: cancel.set() without the lock (Event is thread-safe); hold the lock only to decide commit (check generation/cancel/leadership, mark committed), release it, then rename. Also the SIGTERM graceful shutdown's final backup must stay bounded under a hanging share (test).
2. MEDIUM ~814 with ~702, ~666: after a same-epoch seq-regression purge, restore's _store_has_data(cursor_counts=True) keeps the local store but the backup guard (cursor_counts=False) treats it as empty and refuses to back up forever ("share has data; local store is empty"), so the leader's /readyz eventually fails and the share copy goes stale. Fix: guard compares freshness instead of emptiness: copy the share file to a local temp (never open SQLite on the share), read its stream cursor (epoch, seq) and max packet tick / reset generation if present, compare with local; block only when the share is strictly newer/more advanced; otherwise back up. Use one consistent _store_has_data definition. Tests: purged-but-advanced local store backs up; empty fresh store vs data-bearing share does not.
3. LOW ~245-277: a writable but unreadable lease file can never be stolen (fingerprint None -> never stable). Fix: if unreadable, fall back to stat-only (size+mtime) observation across the window, then steal if expired by mtime. Test.
No real network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, one line per item. Under 150 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T12:05:14.222Z

Now let me make the three fixes.

### Assistant · 2026-12-12T12:12:58.953Z

Commit: `1df8273` (pushed to origin/main). Full suite at that commit: **711 passed**.

1. HIGH backup timeout deadlock: `BackupAttempts.run()` sets `cancel` without taking the commit lock; `backup_once` checks generation/cancel/leadership, marks committed, releases the lock, then renames. Added a hanging-`os.replace` timeout test and a bounded graceful-shutdown final-backup test.
2. MEDIUM stale-share guard: share file is copied to a local temp (SQLite never opens the share) and compared by epoch/reset generation/max tick/cursor seq; only a strictly newer share blocks. `_store_has_data` now has one definition. Tests: purged-but-advanced local backs up; empty fresh store vs data-bearing share does not.
3. LOW lease steal: unreadable lease falls back to stat-only (size+mtime) observation, so an expired writable-but-unreadable lease is stolen. Test added.
