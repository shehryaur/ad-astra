# SubQ re-review 7: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A8af6a95f-b99e-4913-b424-f314a875fdfa`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:32:50.049Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:32:50.050Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Work in a clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-ctl7 origin/main` (the main checkout has other agents' WIP); remove it at the end (`git worktree remove /tmp/wt-ctl7 --force`). Target: spacerace/control/ (loop.py, ledger.py, missions.py, economy.py, worldview.py, client.py, __main__.py) and tests test_control.py, test_economy.py, test_worldview_gaps.py at origin/main (c02a24f or later). Contract: spacerace/docs_snapshot/ and /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt, docs_actions.body.txt.

Six review rounds ran on the control loop. Latest (c02a24f): abandoned batches stay contenders and block for one late-receipt grace window (abandoned_at); accepted-send tick written atomically with status 'sent'; Ledger.add_mission refuses a second non-terminal mission for the same assembly_id; lock open errors -> LockUnsupported, append mode, no uid. Also new since the last control review: control/economy.py (good-skiff; six single-batch economy missions registered into STEPPERS) and worldview.gaps_after ignoring stream_gaps.filled_at IS NOT NULL (ingestor now sets filled_at).

Sign-off: with repro scripts (real ControlLoop + Ledger + StoreReader over spacerace/ingestor/schema.sql, MockTransport client), verify the c02a24f fixes and check for regressions: (a) can the abandoned-contender blocking stall all missions (e.g. a batch abandoned repeatedly, grace windows chaining)? (b) does the per-assembly guard wrongly block economy missions (they have no assembly) or a legitimate retry after a mission failed? (c) do economy missions obey every invariant (spending keys never rotate, fail closed on timeout/epoch/gap, no re-submit)? (d) any remaining path to double-spend, double-launch, all-mission stall, or false success. Accept as known limits: receipts executing after a batch's accepted send can't be distinguished by tick; a contended batch whose first attempt executed fails closed. Run `cd /tmp/wt-ctl7/spacerace && uv sync -q && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, scenario, consequence, minimal fix); nitpicks. Terse.
