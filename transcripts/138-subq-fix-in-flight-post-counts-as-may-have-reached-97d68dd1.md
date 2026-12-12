# SubQ fix: in-flight POST counts as may-have-reached

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A97d68dd1-431c-40e9-97d6-49fe81c856b1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:22:59.181Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:22:59.182Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-inflight origin/main`; commit, `git pull --rebase origin main` (a parallel delegate is adding compute-station commands in control/; keep both on conflict), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/loop.py, ledger.py, missions.py + tests.

Fix (final-review finding): control/loop.py ~343 records the pending/retry row with uncertain=False before every POST, and a prior ConnectError also records uncertain=False. If the process dies while a POST is in flight after the server executed it, the row stays pending/retrying with uncertain=0; a later server reset (purging receipts) or the 600 s giveup abandons it and missions.py ~442 may_have_reached() returns False -> mission FAILED (not outcome_unknown), resource released, and a retry with a new key could double-spend.
Fix: before submit_actions, durably mark the attempt as in flight (uncertain=1 or a 'posting' marker, committed before the POST). Clear it to a definite state only when the response proves the server did NOT receive it (connection refused before send: ConnectError is safe to treat as not-reached ONLY if it occurred before any bytes were sent; httpx.ConnectError qualifies, ReadTimeout/RemoteProtocolError do not). On restart, a row still marked in-flight counts as may-have-reached. Ensure _fail_closed/_terminal_for then produce outcome_unknown + needs ack. Tests: crash after marking in-flight (simulate by raising after commit) then reset -> outcome_unknown; ConnectError before send -> failed; ReadTimeout -> outcome_unknown path; normal success unaffected.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, what changed. Under 100 words. Hard stop 30 minutes.

### Assistant · 2026-12-12T13:32:02.282Z

7cf42de

Full suite: 872 passed (includes 4 new tests).

Added a durable in_flight marker to control_batches, set before every POST (and promoted to uncertain if a dead process left it set). It clears only when a response is recorded, so a crash mid-POST later yields outcome_unknown + operator ack, never a plain failure. ConnectError before send still fails definitely; ReadTimeout stays uncertain. Success is unchanged.
