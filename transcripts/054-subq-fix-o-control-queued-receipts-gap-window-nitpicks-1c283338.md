# SubQ fix O: control queued receipts, gap window, nitpicks

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A1c283338-dc84-49f8-87f7-87a6732ccc5e`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:02:09.532Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:02:09.533Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixo origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/control/ (worldview.py, missions.py, economy.py, loop.py, ledger.py, __main__.py) and spacerace/tests/test_control.py, test_economy.py, test_worldview_gaps.py. Others are editing supervisor/, strategy/, deploy/, ingestor/, sim/, flight_sw/ — don't touch those.

Reviewer-verified defects (use the real ControlLoop + Ledger + StoreReader over spacerace/ingestor/schema.sql with an httpx MockTransport client for regression tests, not only FakeEvidence):
1. worldview.receipts_after selects only seq, tick, ok, summary, created_id, so economy.py's `receipt.get("command_id")` guard is dead in production: a store-and-forward (queued, not executed) ok receipt is taken as final -> false success. Fix: also select command_id, queued_for_pass_tick, execute_tick (columns exist in action_receipts) and return them. In missions._batch_status (generic, all mission kinds): a receipt with command_id set or an execute_tick in the future relative to view.tick counts as 'queued', not final: keep waiting (do not count it toward n_actions) until a later execution receipt arrives or the timeout fails the batch closed. Regression test through the real store.
2. Gap window too wide: _batch_status/gaps_after fail a batch on ANY gap after the receipt floor, even far beyond the receipts actually attributed, so one permanent hole stalls every later mission in the epoch. Fix: a gap only matters if it can overlap the attributed window: fail closed when a gap's from_seq <= (seq of the last counted receipt) while the batch still lacks receipts, or when the batch is complete but a gap lies between the floor and its last counted receipt; ignore gaps entirely beyond the last counted receipt. Pass the needed bounds into gaps_after (keep filled_at handling). Tests: hole at 200..210 with receipts 1..4 -> batch ok; hole inside the window -> fail closed.
Nitpicks: _contended: bound a 'sent'-but-incomplete contender by the same grace window as _unresolved_batch; ledger.add_mission: do the resource check and INSERT in one transaction (BEGIN IMMEDIATE); CLI first-orbit: if the mission id exists and is terminal, exit 1 with "mission <id> already <state>; use a new --mission-id"; _unresolved_batch: release an abandoned contender early once all its n receipts arrived; record_batch: don't clear a previous response_json on later writes; ledger.qualified: add a comment that a booster qualification also covers a no-booster launch (intended).
`cd /tmp/wt-fixo/spacerace && uv sync -q && timeout 240 uv run pytest -q` green. Commit "fix(control): queued receipts are not final, gap must overlap the attributed window, guard/CLI nits" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T11:12:45.383Z

4b36389
443 passed
