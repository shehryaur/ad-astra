# SubQ docs: control audit changes (d7d18cf)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A3d55f3aa-29f9-46a0-9992-b9576870a12d`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:44:09.732Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:44:09.733Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-docsd7 origin/main` (must include d7d18cf); commit, `git pull --rebase origin main`, run `cd spacerace && uv sync -q && timeout 600 uv run pytest -q tests/test_kickoff.py`, `git push origin HEAD:main`, remove worktree. Scope ONLY RUNBOOK.md, CHECKLIST.md, DEMO_SCRIPT.md (repo root) and, only if a command it prints is now wrong, scripts/kickoff.sh echo text (no logic changes). The doc owner (good-skiff) is paused; minimal edits, keep their structure.

Fold in d7d18cf, verifying every flag with `uv run python -m control <cmd> --help`:
- Qualify the reentry program with `control qualify --phase atmospheric_reentry --yes` before `control return`.
- Requalify after any flight_sw edit or launch-port move: the qualification key is program hash + phase + port (+ booster program when flown).
- first-orbit flies flight_sw/booster_landing.py by default (booster recovery saves 62%); `--no-booster-program` skips it. Check that kickoff's qualify step qualifies the same ascent+booster pair first-orbit will fly; if kickoff and first-orbit disagree (first-orbit would refuse), report it in your final message (do not change kickoff logic).
- `first-orbit --dest` must match ascent.py's 400 km shell unless `--allow-dest-mismatch`.
- "flight_sw changed since enqueue; re-plan" means a flight_sw file changed after enqueue: re-run the mission command (and requalify).
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, lines changed, and whether kickoff's qualify matches first-orbit's default (yes/no + evidence). Under 100 words. Hard stop 20 minutes. No network.

### Assistant · 2026-12-12T12:45:24.541Z

Now I have the facts. Let me edit the three docs minimally.

### Assistant · 2026-12-12T12:46:01.554Z

d625445 (pushed to origin/main). 2 files, +11/−8: RUNBOOK.md and CHECKLIST.md. tests/test_kickoff.py: 7 passed.

Kickoff qualify matches first-orbit default: yes. Kickoff qualifies flight_sw/ascent.py + flight_sw/booster_landing.py, the same files first-orbit defaults to (identical full SHA-256 and resolved paths), at the same port via _latest_view, same phase/blueprint; leo_return is within 400 km of ascent.py's target. No disagreement, so kickoff logic unchanged.
