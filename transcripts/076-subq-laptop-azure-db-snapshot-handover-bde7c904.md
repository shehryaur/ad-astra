# SubQ: laptop→Azure DB snapshot handover

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Abde7c904-5a5a-4949-bb5b-b7b8abef8c3e`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:26:54.114Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:26:54.115Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv; deploy script spacerace/deploy/azure.sh or find via git ls-files). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-handover origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 600 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree.

Goal (decision made): at match start the laptop runs HITL qualify + first orbit against the real server, then we stop the laptop supervisor and hand its SQLite store to the Azure Container App, so the ledger (spending keys, batches), missions, stream cursor/epoch and state-snapshot/pull history carry over (no re-run of first orbit, no double paid pull, no resent keys). Azure boots with an empty local store and supervisor/__main__.py restore_from_backup(db_path, SPACERACE_BACKUP_PATH) restores from the share copy. Build the handover:
1. `python -m supervisor snapshot --db <path> --out <file>`: refuse if a local supervisor/control process holds the single-instance lock or the leader lease is held by a live owner (reuse existing lock/lease helpers; print why); otherwise make a consistent copy via the SQLite backup API (reuse backup_once's local logic: journal_mode=DELETE, quick_check, fsync); print row counts for key tables (missions, ledger/batches, action_receipts, state_snapshots, stream cursor epoch/seq). Never print tokens.
2. deploy/azure.sh `seed-db <file>`: upload the file to the Azure Files share at the exact path the app uses as SPACERACE_BACKUP_PATH (read how azure.sh configures it), via `az storage file upload` to a temp name then a server-side rename/copy if possible (or upload directly with a clear note); refuse if a backup already exists unless `--force`; refuse if the container app has a running revision with replicas > 0 unless `--force` (the running leader would overwrite it on its next backup). Do not actually run az in tests; make the script's command construction testable (dry-run flag printing commands) and add a shell-level or Python test of the dry run.
3. Python test (no Azure): create a store with the fake/production schema, insert a completed first-orbit mission, a sent ledger batch with a spending key, receipts, a state snapshot, a stream cursor; run snapshot; place the file as the backup path in a fresh temp dir; call restore_from_backup on a non-existent db_path; assert all rows present, quick_check ok, and that the control loop/mission planner, given this restored store, does NOT plan first-orbit again and does NOT re-send the old key (use existing control test helpers/fakeserver as appropriate).
4. Add a short "Laptop→Azure handover" section to RUNBOOK.md (exact commands: stop local, snapshot, `deploy/azure.sh seed-db`, deploy, verify /status shows restored mission count and same epoch).
No real network/Anthropic/Azure calls. Never commit tokens, *.db, .env. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, exact operator commands. Under 250 words. Finish within 40 minutes.

### Assistant · 2026-12-12T11:35:46.139Z

Handover is committed and pushed to main.

Commit: 8347d1681279531e8bbaec8dd1095fca6612df2c
Tests: 566 passed (full suite; 4 new in spacerace/tests/test_handover.py)

What landed:
- supervisor snapshot --db/--out/--lease-dir: refuses while the control single-instance lock is held or a live leader lease owns the share; copies via backup_once's local logic (SQLite backup API, journal_mode=DELETE, quick_check, fsync); prints missions, batches, qualifications, receipts, snapshots and stream cursor epoch/seq; never tokens.
- deploy/azure.sh seed-db <file> [--force] [--dry-run]: uploads to a temp name, server-side copies over spacerace.db (the app's /data/spacerace.db), falls back to a direct upload with a warning; refuses an existing backup or a running revision with replicas unless --force; dry run prints every az command without calling az.
- End-to-end test: seeds a store with a finished first orbit, a sent fuel batch with its spending key and receipts, a state snapshot and cursor; snapshots, restores into an empty dir via restore_from_backup; asserts quick_check ok, rows present, the control loop sends nothing and the planner refuses first orbit again.

Operator commands:
  kill "$(cat runs/supervisor.pid)"
  uv run python -m supervisor snapshot --db spacerace.db --out handover/spacerace.db
  bash deploy/azure.sh seed-db handover/spacerace.db --dry-run
  bash deploy/azure.sh seed-db handover/spacerace.db
  bash deploy/azure.sh v2
  curl -s https://<app-fqdn>/status | uv run python -m json.tool

Check the /status stream epoch and mission count against the snapshot output. RUNBOOK.md has the same steps, plus scaling the app to zero before seeding.
