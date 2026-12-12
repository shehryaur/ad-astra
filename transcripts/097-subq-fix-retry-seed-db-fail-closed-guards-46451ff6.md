# SubQ fix (retry): seed-db fail-closed guards

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A46451ff6-5a0a-46b2-aef1-ad34bebf7088`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:49:16.272Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 4

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:49:16.273Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-seedfix2 origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/deploy/azure.sh and spacerace/tests/test_handover.py. Do NOT edit RUNBOOK.md, CHECKLIST.md or spacerace/supervisor/.

Fix handover review findings on azure.sh seed-db (added in 8347d16):
1. Guards fail open (~87, ~97: `az containerapp revision list ... || true`; empty/absent replicas -> total=0). Fail closed: any az query error, empty output, or unparsable output -> refuse (nonzero, clear message) unless --force. Distinguish "app does not exist" (OK to seed) from "query failed" (refuse).
2. Add `--scale-to-zero`: set the app's min and max replicas to 0 (az containerapp update --min-replicas 0 --max-replicas 0), poll until running replicas == 0 (timeout ~180 s, fail closed), then seed. Make sure the normal deploy subcommand explicitly sets min/max replicas back to 1 (check; fix if not) and print that the next deploy restores scaling.
3. When the share already has spacerace.db (normal after the earlier trial): allow overwrite only with --force or --scale-to-zero; first print the existing file's size/mtime and server-side copy it to spacerace.db.pre-seed-<UTC timestamp>.
4. Tests with a fake `az` on PATH (a small script that logs args and returns canned JSON/exit codes), no network: BACKUP_NAME equals basename of the SPACERACE_BACKUP_PATH azure.sh configures; refusal on az error, empty output, replicas>0; --scale-to-zero sequence order (scale, poll, backup-copy, upload); --force path.
Work in small steps and commit as soon as tests pass. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: your FINAL message MUST be plain text (not a tool call), even if you run out of time: commit SHA (or "not pushed" + why), test count, exact operator command sequence, and proposed RUNBOOK/CHECKLIST text (<= 10 lines). Under 300 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T11:51:04.382Z

Now I'll rewrite `seed_db` with fail-closed guards, `--scale-to-zero`, and pre-seed backup.

### Assistant · 2026-12-12T11:52:08.989Z

Existing tests pass. Now adding fake-`az` tests.

### Assistant · 2026-12-12T11:56:41.927Z

**Commit:** `7435f09` pushed to `origin/main` (`fix(deploy): fail-closed seed-db guards, --scale-to-zero, pre-seed backup`). Worktree removed.

**Tests:** full suite `653 passed`; `tests/test_handover.py` `11 passed` (fake `az` on PATH, no network).

**What changed (only `spacerace/deploy/azure.sh`, `spacerace/tests/test_handover.py`):**
- Fail closed on az errors, empty or unparsable output; `ResourceNotFound` still means "app absent, safe to seed".
- `--scale-to-zero`: `az containerapp update --min-replicas 0 --max-replicas 0`, poll up to 180 s for 0 replicas, then seed; prints that the next deploy restores 1/1 (deploy already sets min=max=1 in create and YAML).
- Existing share copy: prints size/mtime, server-side copies to `spacerace.db.pre-seed-<UTC>` and waits for `success` before overwriting (`--force`/`--scale-to-zero`).
- `BACKUP_NAME` now derives from `SPACERACE_BACKUP_PATH`, which is passed into the deploy YAML.

**Operator commands:**
```
cd spacerace
bash deploy/azure.sh seed-db handover/spacerace.db --scale-to-zero --dry-run   # preview
bash deploy/azure.sh seed-db handover/spacerace.db --scale-to-zero             # app running
bash deploy/azure.sh <tag>                                                     # restore min/max=1
```
(`--force` overwrites without scaling; both still back up an existing copy first.)

**Proposed RUNBOOK text:**
```
Seeding the share (deploy/azure.sh seed-db)
- Dry-run first: seed-db handover/spacerace.db --scale-to-zero --dry-run
- App running? --scale-to-zero sets min/max=0, waits <=180 s for 0 replicas, then seeds.
- Existing share copy? It prints size/mtime and copies it to spacerace.db.pre-seed-<UTC>.
- Any az error/empty output/unknown replica count refuses; --force overrides (backs up first).
- Afterwards redeploy (deploy/azure.sh <tag>) to restore min/max replicas to 1.
- Interrupted seed: the old copy is spacerace.db.pre-seed-<UTC>.
```

**Proposed CHECKLIST text:**
```
[ ] az login; seed-db --scale-to-zero --dry-run looks right
[ ] existing spacerace.db size/mtime noted; pre-seed backup created
[ ] seed-db --scale-to-zero prints "seeded ..."
[ ] redeploy; /readyz 200 and backup mtime advances
```
