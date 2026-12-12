# SubQ fix L: supervisor backups never open SQLite on the share

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aeb38c050-8194-4631-ad84-c34a60f80c08`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:59:03.689Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:59:03.690Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixl origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/supervisor/__main__.py, spacerace/supervisor/status.py, spacerace/tests/test_supervisor.py.

Real Azure trial result: the backup share is a CIFS/SMB mount (Azure Files, no nobrl). Inside the container `sqlite3.connect('/data/x.db')` + create + commit -> "database is locked". backup_once() hung forever on a 0-byte /data/spacerace.db.tmp-<owner>; /status showed "waiting for first backup" with no error; /readyz stayed 503 (reason backup) so the revision never became ready. The lease file (plain JSON file I/O) works fine on the share.

Decided fix: SQLite must NEVER open a file on the share.
1. backup_once: run the SQLite backup API into a LOCAL temp file next to the live DB (same directory as SPACERACE_DB_PATH, e.g. <db>.backup-<owner>.tmp), PRAGMA journal_mode=DELETE + quick_check on that local copy, fsync it, then copy the bytes to the share with plain file I/O (shutil.copyfile to <backup>.tmp-<owner>, fsync, os.replace onto <backup>), then delete the local temp.
2. Bound each backup with a timeout (default 60 s, env SPACERACE_BACKUP_TIMEOUT_S): run the copy in a worker thread; on timeout or error record last_error (and last_error_at) in the backup component and keep the next attempt scheduled; never hang the backup thread forever (the stuck worker can be abandoned as a daemon thread; don't start a new one while one is still running).
3. restore_from_backup and any quick_check of the backup: first copy the share file to a local temp with plain file I/O, quick_check the LOCAL copy, then use it; never sqlite3.connect a path on the share.
4. Readiness: a backup that has never succeeded must not block /readyz forever: before the first success, /readyz reports backup as not ready only if an attempt FAILED (last_error set) or the first attempt has been pending longer than 2x the backup timeout; /status always shows backup last_ok/last_error/age.
Tests: simulate a share where sqlite3 cannot lock (e.g. monkeypatch sqlite3.connect to raise "database is locked" for paths under the share dir) and assert backup/restore still work via plain copies; a hanging copy (monkeypatch shutil.copyfile to sleep) times out and sets last_error without blocking the thread; readiness rules above. `cd /tmp/wt-fixl/spacerace && uv sync -q && timeout 240 uv run pytest -q` green. Commit "fix(supervisor): never open SQLite on the share; local backup + plain copy, timeouts, visible errors" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T11:02:18.010Z

Now let me implement the changes in the supervisor.

### Assistant · 2026-12-12T11:04:54.612Z

All tests pass. Now commit, rebase, and push.

### Assistant · 2026-12-12T11:05:29.457Z

Commit `18f1abe4ff77b4b2b54b4c592074e62a76c77fb2` pushed to origin main.

Tests: 390 passed (full suite, verified on the pushed commit).
