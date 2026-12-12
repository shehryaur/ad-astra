# SubQ re-review 7b: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A012d76da-6235-45ab-bb3b-200d02ab1826`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:52:23.113Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:52:23.114Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-ctl7b origin/main`; remove it at the end. Target: spacerace/control/ at origin/main and its tests (test_control.py, test_economy.py, test_worldview_gaps.py). Keep it to ~30 minutes.

Recent changes to verify (each with a small repro using the real ControlLoop + Ledger + StoreReader over spacerace/ingestor/schema.sql and an httpx MockTransport client):
- c02a24f: abandoned batches stay contenders for one late-receipt grace window (abandoned_at); accepted-send tick written atomically; one non-terminal mission per assembly; lock hardening.
- 8e437d5: _batch_status checks a stream gap BEFORE 'all receipts arrived'; generalized per-resource guard (data['resource'], e.g. 'credit'); economy: missing created_id -> FAILED, Earth-only node_id, finite numbers.
- 5236e0c: worldview re-checks stream_gaps.filled_at until the column exists; filled gaps are ignored.
Then look for: an all-mission stall (grace windows chaining, a resource key never released), the guard blocking a legitimate retry after failure, any spending key that can rotate, any false success. Known limits (accepted): receipts executing after a batch's accepted send can't be told apart by tick; a contended batch whose first attempt executed fails closed.
Run `cd /tmp/wt-ctl7b/spacerace && uv sync -q && timeout 240 uv run pytest -q`.

IMPORTANT: your FINAL message must be the written report in plain text (not a tool call, not a plan). First line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; then ranked defects (file:line, scenario, consequence, minimal fix); then nitpicks. If time runs short, stop investigating and write the report.

### Assistant · 2026-12-12T10:52:23.670Z

I'll start by setting up the clean worktree and running the test suite.

### Assistant · 2026-12-12T11:01:35.544Z

VERDICT: DEFECTS

Reviewed spacerace/control/ at origin/main (d254940) plus test_control.py, test_economy.py, test_worldview_gaps.py in a clean worktree (`/tmp/wt-ctl7b`, removed after the review). Test run: `uv sync -q && timeout 240 uv run pytest -q` -> **381 passed in 11.16 s**. Repros used the real ControlLoop + Ledger + StoreReader over ingestor/schema.sql and a MockTransport client (/tmp/repros_ctl7b.py).

What I verified as correct for the three recent changes
- c02a24f: abandoned batches stay contenders for one grace window in both `_unresolved_batch` and `_contended`; the accepted-send tick is written in the same upsert as `status='sent'` (no second write to lock-fail), and a later non-sent write never resets it; `add_mission` refuses a second non-terminal mission on the same resource; the lock path no longer depends on the uid.
- 8e437d5: gap is checked before "all receipts arrived", and a failed receipt is still reported as failed; `resource` from data drives the guard ('credit' shared by draw/repay); missing created_id for order/listing fails; node_id limited to Earth; non-finite/NaN/inf and bool rejected by the numeric builders.
- 5236e0c: `_columns(expect=...)` re-reads PRAGMA until `filled_at` exists and then caches; filled gaps are ignored (the ingestor only sets filled_at when every seq in the hole is stored, so ignoring them is sound).

Defects

1. control/worldview.py:100-110 (`receipts_after`) + control/economy.py:181
   Scenario: an ok receipt that carries `command_id` (store-and-forward: queued, not executed) is treated as a final execution. `step_single_batch` does check `receipt.get("command_id")`, but `receipts_after` only selects seq, tick, ok, summary, created_id, so in production that key is always absent. The FakeEvidence tests inject command_id and pass, so the guard looks covered while it is dead in the real path.
   Repro: insert a receipt with created_id='ord-0007', command_id='cmd-1' for a sent market_order batch, then one `loop.tick_once()`: the mission becomes `done` with `result={'created_id': 'ord-0007', 'summary': 'queued for pass'}`, and `reader.receipts_after(1, 0, 1)` shows no command_id.
   Consequence: a false success. The order/listing (or cancel) is believed to exist before it executed; a later `cancel_market_order` mission can be built on an id that does not exist yet, and a credit draw can be believed done while it is still queued. `_earth_node` masks this today only for node-bound actions; `cancel_market_order` and any future off-Earth or queued action are not protected.
   Minimal fix: select `command_id` (and `queued_for_pass_tick`/`execute_tick`) in `receipts_after` and return them; or fail any receipt whose execute_tick/queued_for_pass_tick is set and in the future, regardless of kind.

2. control/missions.py:140-145 (`_batch_status`), with control/worldview.py:126-137 (`gaps_after`)
   Scenario: the gap guard considers every gap after the receipt floor, not just gaps that can overlap the receipts being attributed. A batch that already has all n of its receipts fails because of a hole recorded far beyond them, and the next batch fails the same way because the floor (max receipt seq) has not passed the hole.
   Repro: m1:fuel:0 sent at floor 0, its 4 receipts arrive, then `stream_gaps(1, 200, 210, 'ws_seq_jump')`: m1 -> failed "stream gap after receipt floor (200..210 ws_seq_jump)". m2 is sent (floor 4) and, after its own 4/4 receipts, also fails with the same gap.
   Consequence: after one permanent hole anywhere ahead of the floor, every mission in that epoch fails closed until receipts beyond the hole arrive, i.e. the control plane churns missions without ever succeeding (a liveness stall, not a safety one).
   Minimal fix: fail only when the gap can overlap the window that was actually attributed, e.g. `gap.from_seq <= receipts[-1]["seq"]` (or `<= floor_seq + n_actions`), or pass the counted receipt window into `gaps_after` instead of the bare floor.

Nitpicks
- control/loop.py:149-166 (`_contended`): no time bound for a 'sent' batch that never completes. One lost receipt marks every later batch in the epoch contended, so a retried batch's first-attempt receipts (min_tick = accepted send) are dropped and more missions fail closed. Bounding it like `_unresolved_batch` (grace window) would reduce churn without weakening the documented tradeoff.
- control/ledger.py:126-146 (`add_mission`): the resource check is a SELECT outside the transaction that does the INSERT, and `control first-orbit` never takes the single-instance lock, so two concurrent CLI runs can both pass and insert. Move the check into the same `with self.conn` block (or take the lock in the CLI).
- control/__main__.py:101-105: when the mission id already exists but is `failed`, the CLI prints "exists ... nothing changed" and exits 0; the operator may believe a retry was queued. Distinguish terminal from active rows (e.g. exit 1 with "mission already failed; use a new id").
- control/loop.py:115-120 (`_unresolved_batch`): an abandoned batch stays a contender for the full 90 s even after all its late receipts arrived; pure delay (test_control.py:1040 asserts it), but a receipt-count check would release it earlier.
- control/ledger.py:243 (`record_batch`): a retry write passes response=None, clearing the previous response_json; keeping it (like first_sent_at) would preserve the accepted response for status/audit.
- control/ledger.py:265-270 (`qualified`): with booster_sha=None the `? IS NULL` clause matches a qualification that was flown with a booster, so a no-booster launch is qualified by a booster run. Probably intended; worth a comment either way.
