# SubQ fix: final_backup respects newer share

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A3a686baa-932f-4543-8015-0ffbaaabc3b7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:28:54.532Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:28:54.533Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-finalbk origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; if test_flightsw_integration has a strict-xfail D1 test that now XPASSes because c490728 fixed D1, remove that xfail marker), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/supervisor/ + tests (and that one xfail marker).

Fix: spacerace/supervisor/__main__.py ~1556 final_backup (called ~1596 on graceful SIGTERM) bypasses the freshness guard the periodic path uses (~918 "share has newer data; not backing up"), so a stale leader overwrites a newer share copy on shutdown (demonstrated: share epoch 0 seq 255 -> seq 44). Make final_backup use the exact same guard function as the periodic path (single code path ideally: final_backup should call the same decision helper + backup_once with the same generation/cancel/leadership checks); return early with a log line when the share is ahead. Also confirm final_backup only runs if we are (still) the leader. Test: stale leader + newer share + SIGTERM -> share unchanged; normal leader -> final backup written.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, what changed. Under 100 words. Hard stop 20 minutes.

### Assistant · 2026-12-12T12:30:24.082Z

Now let me make the fix in the worktree.

### Assistant · 2026-12-12T12:35:24.886Z

Commit: 168b5cd00aa0e28e974cf3e7ac97e09b9118052d
Tests: 784 passed (full suite, rebased on origin/main)

What changed: extracted the periodic backup freshness decision into `_backup_blocked_reason`, used by both the periodic loop and `final_backup`. A final backup now returns early with a log line when the share is strictly newer, and passes the lease's `is_leader` check into `BackupAttempts.run`, so generation/cancel/leadership are re-checked before the share rename. Added tests for stale leader + newer share, normal leader, and non-leader. Scope: `spacerace/supervisor/__main__.py` and `tests/test_supervisor.py`.
