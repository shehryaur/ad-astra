# SubQ docs: REHEARSAL2 doc fixes (good-skiff paused)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Af8108553-b3f1-4983-b349-4740dd63e108`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:35:18.922Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:35:18.923Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docs13 origin/main`; commit there, `git pull --rebase origin main` right before pushing (rebase carefully; docs are edited by others too), run `cd spacerace && uv sync -q && timeout 600 uv run pytest -q tests/test_kickoff.py tests/test_demo.py` (demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope ONLY CHECKLIST.md, RUNBOOK.md, DEMO_SCRIPT.md (repo root). The usual owner (good-skiff) is paused; keep their structure and style, minimal edits.

Apply the doc fixes listed in REHEARSAL2.md "Doc fixes still to apply" (read it), verifying every command/flag against the code (`--help`, scripts/kickoff.sh, control/__main__.py):
1. Real run after a safe dry-run DIFF is `bash scripts/kickoff.sh --accept-diff` (otherwise it registers and stops at step 5).
2. After kickoff: `export SPACERACE_API_TOKEN="$(cat .spacerace_token)"` (and SPACERACE_API_URL if kickoff does not leave it exported; check) before any `uv run python -m control|strategy ...`. Never print the token.
3. A kickoff re-run after first orbit ends with "STOP: first-orbit was not enqueued": expected.
4. Port ids come from runs/catalog.json earth_spaceports[].id.
5. Rehearsal recipe: start the fake, wait > 20 ticks, then run kickoff. Defect A (receipt floor vs pre-connection gap): check `git log origin/main --oneline -15` for a commit fixing it (message mentions receipt floor / pre-connect gap); if present, do NOT add a temporary note; if absent, add a short temporary RUNBOOK note: "if first-orbit-1 fails at await_fuel with 'stream gap after receipt floor', enqueue `control first-orbit --mission-id first-orbit-2` (costs one extra fuel load, ~$196k)".
6. Fold in 9812b4f: outcome_unknown meaning; never retry/re-approve; `uv run python -m control ack <mission_id> --executed|--not-executed` (verify flags); ack needs_ack missions before new work on that assembly; DEMO_SCRIPT says "outcome unknown" instead of "marked it failed and did not resend" (keep spoken length ~2 min).
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, one line per item. Under 120 words. Hard stop 25 minutes. No network.

### Assistant · 2026-12-12T12:38:24.999Z

f3c8894

1. Real run after a safe dry-run DIFF is now `bash scripts/kickoff.sh --accept-diff`; otherwise it registers and stops at step 5.
2. Added `export SPACERACE_API_TOKEN="$(cat .spacerace_token)"` after kickoff in CHECKLIST and RUNBOOK (SPACERACE_API_URL is already exported by the user; kickoff does not export back into the parent shell).
3. Documented that a kickoff re-run after first orbit ends with `STOP: first-orbit was not enqueued` and is expected.
4. Documented that port ids come from `runs/catalog.json` `earth_spaceports[].id`.
5. Rehearsal recipe now starts the fake, waits >20 ticks, then runs kickoff; no defect A fix on origin/main was found in the log, so added the temporary RUNBOOK note with the `first-orbit-2` fallback (~$196k extra fuel load).
6. Folded in 9812b4f: outcome_unknown meaning, never retry/re-approve, `control ack <mission_id> --executed|--not-executed`, ack needs_ack before new work on the assembly; DEMO_SCRIPT now says "outcome unknown".

Tests: 9 passed. Worktree removed.
