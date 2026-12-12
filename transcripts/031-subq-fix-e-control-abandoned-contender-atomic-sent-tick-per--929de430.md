# SubQ fix E: control abandoned-contender, atomic sent_tick, per-assemb...

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A929de430-9168-4792-9f7e-d07a6c7e318c`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:23:59.561Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:23:59.562Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; git pull --rebase before starting and before pushing; push to origin main when green). Scope ONLY: spacerace/control/loop.py, spacerace/control/ledger.py, spacerace/control/__main__.py, spacerace/tests/test_control.py. Do NOT edit control/missions.py (another agent adds one line there) or anything outside control/. Never commit secrets or *.db.

Context: deterministic control daemon; receipts carry no idempotency key; at most one unresolved batch company-wide; a batch owns the next n receipts after its floor with tick >= min_tick; `contended` (frozen at first attempt) chooses min_tick = first-attempt tick (0) or accepted-send tick (1).

Reviewer-verified defects to fix (decided approach):
1. Abandoned batches must count as contenders. Add `abandoned_at REAL NOT NULL DEFAULT 0` (schema + migration + Ledger.batch), set it in Ledger.abandon. In ControlLoop._contended and in _unresolved_batch's blocking logic, treat a batch with status 'abandoned' and now - abandoned_at <= LATE_RECEIPT_GRACE * RECEIPT_TIMEOUT_S as still open (it may still produce late receipts): it blocks new sends during that window like a sent-but-incomplete batch, and any batch first attempted while it is in that window gets contended = 1.
2. Make the accepted send atomic: record_batch(..., status="sent", send_tick=view.tick) writes sent_tick in the SAME upsert (excluded.sent_tick = real tick for 'sent'; keep the previous value for other statuses instead of resetting to -1). Remove the separate mark_sent call (keep the method as a no-op or delete it and its uses).
3. Per-assembly uniqueness: Ledger.add_mission(...) must refuse (return False and not insert) when another non-terminal mission (state not in done/failed) has the same data['assembly_id'] (when the new data has one). control/__main__.py first-orbit must log a clear message and exit 1 in that case. This prevents two fuel purchases for one rocket.
4. Lock: in _single_instance_lock convert any OSError from opening the lock file into LockUnsupported (exit 5 path), open with mode "a" not "w", and drop os.getuid() from the lock name so different users exclude each other.
Nitpicks: remove the dead `sent_tick is not None` check.

Tests (real ControlLoop + Ledger + StoreReader over spacerace/ingestor/schema.sql in SQLite, MockTransport client, like existing tests): abandoned batch's late receipts not attributed to the next batch and it blocks sends during the grace window; crash between record and mark no longer possible (single write) and a lock error after a successful send does not leave sent_tick -1; second first_orbit for the same assembly refused (ledger + CLI); lock open failure -> LockUnsupported. Keep every existing test passing. `cd spacerace && timeout 180 uv run pytest -q` green. Commit "fix(control): abandoned batches stay contenders, atomic accepted-send tick, one active mission per assembly, lock hardening" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, summary.

### Assistant · 2026-12-12T10:32:33.774Z

Commit c02a24f is on origin/main. Full suite green: 323 passed (72 in test_control.py).

Summary of the scoped changes:
- control/ledger.py: added `abandoned_at` (schema + migration + batch row), stamped by `abandon()`; `open_batches` now exposes abandoned rows; `record_batch` writes `sent_tick` in the same upsert as the `sent` status (and preserves it for other statuses); `add_mission` refuses a second non-terminal mission for an assembly already in use.
- control/loop.py: abandoned batches count as contenders for one late-receipt grace window in `_unresolved_batch` and `_contended`; `_dispatch` records the accepted send tick atomically (no separate `mark_sent`); removed the dead `sent_tick is not None` check.
- control/__main__.py: first-orbit logs a clear refusal and exits 1 on an assembly conflict; lock opens in append mode, maps open errors to `LockUnsupported` (exit 5), and no longer includes the uid in the lock name.
- tests/test_control.py: new coverage for abandoned-batch blocking/attribution and contended freezing, atomic sent tick under a simulated lock error, per-assembly uniqueness (ledger + CLI), lock hardening, and the `abandoned_at` migration.
