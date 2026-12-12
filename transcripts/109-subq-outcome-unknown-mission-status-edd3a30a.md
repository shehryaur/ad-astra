# SubQ: "outcome unknown" mission status

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aedd3a30a-0c26-4ebd-8fe2-ad52a1966a84`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:10:45.278Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 9

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:10:45.279Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-unknown origin/main` (must include 82c67f6); commit there, `git pull --rebase origin main` (others edit supervisor/ and strategy/ concurrently; keep both on conflict), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ (+ the minimal read-side in spacerace/strategy/__main__.py `proposals` listing and supervisor/status.py mission rendering only if they display mission status) + tests. No docs (put proposed doc text in final message).

Problem: when a batch is abandoned fail-closed (epoch change "stream epoch 0 -> 1; not resubmitting", or the new "server reset" generation path from 82c67f6, or timeout/gap fail-closed) after at least one send attempt was accepted by transport or its outcome is unknown, the mission is marked plain `failed`. A soak showed such a draw_credit had actually executed. Operators may re-approve and double-spend.
Fix: distinguish outcomes. If the batch was never sent (no attempt reached the server: e.g. connection refused before send), status stays `failed`. If any attempt may have reached the server and no receipt resolves it, mark the mission (and the strategy proposal it came from, if linked) as `outcome_unknown` with reason "<cause>; outcome unknown: check whoami cash/debt/inventory before retrying". Make sure: (a) the one-unresolved-batch rule and resource guards treat outcome_unknown as resolved-for-blocking purposes OR as blocking — choose blocking only for the same resource (safer: a same-resource mission cannot start until an operator acks with a new CLI `control ack <mission_id> --executed|--not-executed`); (b) `control status` and /status show outcome_unknown prominently; (c) the strategist executor never auto-retries an outcome_unknown proposal. Tests for each path: never-sent -> failed; sent+reset -> outcome_unknown; ack flows; same-resource blocking until ack; strategy proposal mirrors it.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, behaviour summary, proposed RUNBOOK/CHECKLIST text (<= 5 lines). Under 200 words. Hard stop 35 minutes.

### Assistant · 2026-12-12T12:10:46.249Z

I'll start by reading the skill and exploring the repo.

### Assistant · 2026-12-12T12:14:53.658Z

Now I have the full picture. Let me set up the worktree env while I start editing.

### Assistant · 2026-12-12T12:14:56.357Z

Now editing `control/missions.py`:

### Assistant · 2026-12-12T12:15:07.654Z

The worktree at `origin/main` differs from the main checkout I read first. Let me re-read the actual files.

### Assistant · 2026-12-12T12:15:29.662Z

Now applying the core edits to the worktree's `control/missions.py`:

### Assistant · 2026-12-12T12:15:53.295Z

Now `control/client.py` (uncertainty of an attempt) and `control/ledger.py`:

### Assistant · 2026-12-12T12:16:05.271Z

Now the ledger SQL queries, batch columns, and the ack/mirror methods:

### Assistant · 2026-12-12T12:16:28.493Z

Now `control/loop.py`:
