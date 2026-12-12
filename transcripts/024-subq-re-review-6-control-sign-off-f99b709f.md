# SubQ re-review 6: control (sign-off)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Af99b709f-ec43-4e4f-87f7-9ca923ef167f`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:02:26.926Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:02:26.927Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review spacerace/control/ + spacerace/tests/test_control.py at HEAD (9dda2fa or later). Contract (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_protocol.body.txt and docs_actions.body.txt. Deterministic 1 s control daemon for a hackathon space sim; reads the ingestor's SQLite store; submits idempotent action batches; receipts have no idempotency key, so at most one unresolved batch company-wide and each batch owns the next n receipts after its floor with tick >= min_tick.

Five review rounds ran. Latest change (9dda2fa): `contended` flag frozen at a batch's first attempt (1 if another batch in the epoch was still open without all receipts); min_tick = first-attempt tick when uncontended, accepted-send tick when contended; 'already' no longer consumes the tick's send slot; lock keyed on st_dev/st_ino; LockUnsupported handled in cmd_run.

Sign-off: verify with repro scripts (real loop + SQLite store) that (a) the round-5 scenario (older open batch O's late receipts in [B.first_tick, B.sent_tick)) no longer reaches a contended B, (b) an uncontended batch whose first attempt executed behind a 5xx still gets its receipts after a dedup retry, (c) nothing regressed in the earlier guarantees (no automatic re-buy, stale-epoch never resent, abandon timing, settle bound, held-launch requires on-pad + full tanks). Then look for any remaining path to double-spend, double-launch, all-mission stall or false success. Run `cd spacerace && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; then ranked defects (file:line, scenario, consequence, minimal fix); then nitpicks. Terse.

### Assistant · 2026-12-12T10:02:27.734Z

I'll start by pulling the repo and reading the code under review.
