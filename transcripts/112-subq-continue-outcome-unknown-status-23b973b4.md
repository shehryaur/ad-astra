# SubQ continue: "outcome unknown" status

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A23b973b4-b05b-4426-8632-7173b9a0df48`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:18:13.123Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:18:13.124Z

Act as the implementation sub-agent for this task.

Continue unfinished work. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that main checkout. A previous agent left UNCOMMITTED partial work in the worktree /private/tmp/wt-unknown (detached at 82c67f6; modified: control/client.py, economy.py, ledger.py, loop.py, missions.py). Work in that worktree: first `git -C /private/tmp/wt-unknown diff` to understand it, then finish the task below, commit, `git pull --rebase origin main` (others pushed strategy/ and supervisor/status.py changes; keep both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, then `git -C ~/Desktop/anthropic-hack/systems-of-intelligence worktree remove --force /private/tmp/wt-unknown`. If the partial diff is confused, discard it and implement cleanly.

Task: when a batch is abandoned fail-closed (epoch change "stream epoch 0 -> 1; not resubmitting", the "server reset" generation path from 82c67f6, or timeout/gap fail-closed) after at least one send attempt may have reached the server and no receipt resolves it, mark the mission (and its linked strategy proposal, if any) `outcome_unknown` with reason "<cause>; outcome unknown: check whoami cash/debt/inventory before retrying" instead of plain `failed`. Never-sent batches (no attempt reached the server) stay `failed`. A same-resource mission is blocked until an operator runs new CLI `control ack <mission_id> --executed|--not-executed` (records outcome; --not-executed -> failed, --executed -> done). `control status` and /status (supervisor/status.py mission rendering, read-side only) show outcome_unknown prominently. The strategy executor never auto-retries an outcome_unknown proposal. Tests: never-sent -> failed; sent+reset -> outcome_unknown; ack both ways; same-resource blocked until ack; proposal mirrors status.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: your FINAL message MUST be plain text (not a tool call), even if you run out of time: commit SHA (or "not pushed" + state), test count, behaviour summary, proposed RUNBOOK/CHECKLIST text (<= 5 lines). Under 200 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T12:20:18.445Z

Now implementing the remaining pieces. First, the loop must persist the client's `uncertain` flag:

### Assistant · 2026-12-12T12:30:52.466Z

Pushed to origin/main as 9812b4f. Full suite: 760 passed.

Behaviour: attempts that may have reached the server now mark the mission outcome_unknown with the exact whoami reason, while never-sent batches stay failed. outcome_unknown missions are never stepped or auto-retried and keep their resource until `control ack <mission_id> --executed|--not-executed` resolves them to done/failed and mirrors the linked proposal. `control status` and /status surface needs_ack missions.

Proposed RUNBOOK/CHECKLIST text:
- outcome_unknown means a send may have executed: check whoami cash/debt/inventory first.
- Never retry or re-approve the linked mission/proposal; ack it instead.
- --executed closes the mission done; --not-executed closes it failed and frees the resource.
- Ack every needs_ack mission from control status or /status before new work on that assembly.
- Keep the batch key and control_batches row while resolving an unknown outcome.
