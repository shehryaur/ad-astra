# SubQ final re-review: teammcp (b2c48de)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A38a8bfae-75d5-4d84-b319-0f463b2663c3`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:56:31.009Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:56:31.010Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-mcp3 b2c48de`; remove at the end.

Final sign-off review of spacerace/teammcp/ (read-only MCP server over a live WAL SQLite store) at b2c48de. Claims: LIKE pattern cap 1k, SQL text cap 100k, ad-hoc value cap 256k (1 MB for named reads), wall-clock check per row, oversized first row -> [] truncated, column count cap 64, budget counts serialized JSON (pydantic_core.to_json ensure_ascii=False), strategy_log substr-capped + fetchmany(1), status uses LIMITed queries + serialized budget.

Quickly try the strongest remaining attacks (20 min max): single expensive opcodes other than LIKE (GLOB, instr/replace on large values, json_* functions, ORDER BY over a big table without index, group_concat building a huge string, printf width, randomblob within 256k repeated in many columns <=64 x rows), any path returning > budget, WAL checkpoint pinned > deadline+1 s, read-only bypass. Run tests/test_teammcp.py and full suite.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 250 words. Hard stop 30 minutes. No network.

### Assistant · 2026-12-12T12:04:57.213Z

VERDICT DEFECTS

1. `spacerace/teammcp/db.py:48` (`PROGRESS_STEPS = 10_000`), with `db.py:294` (`_collect` checks the clock only per output row) — severity: medium/high (WAL pin far past the deadline). The deadline is only checked every 10,000 VM opcodes, and one opcode can be expensive. `instr`/`replace` are quadratic in operand length and are *not* capped like LIKE; ad-hoc operands may be 256 KB each. An aggregate or cross join yielding a single output row multiplies many such opcodes before any check:
   `WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c WHERE x<5000) SELECT sum(instr(substr(d.decision_json,1,262144), substr(d.decision_json,1,131072)||'b')) FROM strategy_decisions d, c`
   Measured with 26 KB operands and a 0.2 s deadline: aborted after 3.8 s (~1500 instr calls per handler interval). At 256 KB each instr is ~0.31 s, so one interval is minutes, pinning the read snapshot and blocking checkpointing long past deadline+1 s.
   Minimal fix: lower `PROGRESS_STEPS` to ~100 (worst-case overshoot then one small opcode batch), and/or cap ad-hoc value length to 64 KB since `instr`/`replace` are quadratic like LIKE.

Checked and clean: GLOB shares the LIKE pattern cap; `printf` width, `group_concat`, `json_group_array`, `randomblob`, `zeroblob`, `hex`/`quote` all hit `SQLITE_LIMIT_LENGTH`; ORDER BY is interruptible; no read-only/authorizer bypass (pragma TVFs denied, `writable_schema` denied); no path returned over budget.

Tests: `tests/test_teammcp.py` 52 passed. Full suite 653 passed; 2 `test_demo.py` failures under parallel load, both pass in isolation.
