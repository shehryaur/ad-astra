# SubQ fix: seed-db fail-closed guards

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Adfda084b-624c-4139-ace9-518f843bc467`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:46:14.398Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:46:14.398Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-seedfix origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/deploy/azure.sh and spacerace/tests/test_handover.py. Do NOT edit RUNBOOK.md, CHECKLIST.md (owned by another agent; put proposed doc text in your final message) or spacerace/supervisor/ (another delegate is editing it).

Fix handover review findings on 8347d16:
1. azure.sh ~87, ~97: seed-db guards fail open (`az containerapp revision list ... || true`; empty/absent replicas -> total=0). Make them fail closed: if any az query errors, returns nothing, or cannot be parsed, refuse (exit nonzero, clear message) unless --force. Distinguish "app does not exist" (OK to seed) from "query failed" (refuse).
2. Add `seed-db <file> --scale-to-zero`: sets the app's min/max replicas to 0 (or deactivates active revisions), then polls until running replicas == 0 (timeout ~180 s, fail closed), then seeds. Print the exact command to restore scaling (the deploy subcommand should restore it; verify deploy sets min/max replicas back to 1 explicitly; if not, make it).
3. When the share already has spacerace.db (normal after the earlier trial): with replicas confirmed 0, allow overwrite only with --force OR --scale-to-zero (which implies a deliberate handover); print the existing file's size/mtime before overwriting and keep a server-side copy as spacerace.db.pre-seed-<timestamp> first.
4. Tests (dry-run/mocked az, no network): assert BACKUP_NAME equals the basename of the SPACERACE_BACKUP_PATH value azure.sh configures; refusal paths (az error, empty output, replicas>0); --scale-to-zero sequence; snapshot of a WAL-mode source with uncheckpointed writes includes them.
No real az/network calls. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, exact new operator command sequence, and proposed RUNBOOK/CHECKLIST text (<= 12 lines). Under 300 words. Finish within 30 minutes.
