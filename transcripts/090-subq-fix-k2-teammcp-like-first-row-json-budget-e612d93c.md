# SubQ fix K2: teammcp LIKE/first-row/JSON budget

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae612d93c-b936-4614-bee6-c47d4b80d239`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:40:41.603Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 7

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:40:41.604Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-fixk3 origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/teammcp/ and spacerace/tests/test_teammcp.py. Do NOT edit spacerace/supervisor/ (another delegate is editing it); if teammcp's status tool calls supervisor/status.py snapshot(), stop calling it unbounded: write teammcp's own LIMITed queries instead.

Fix re-review findings on 575b936, each with a test:
1. HIGH db.py ~105-130: the progress-handler deadline counts VM opcodes, so one expensive opcode evades it (LIKE '%aaaa…10k' over a 1 MB column ran 11.9 s with a 3 s deadline, pinning the WAL snapshot). Fix: conn.setlimit(SQLITE_LIMIT_LIKE_PATTERN_LENGTH, 1000) and a modest SQLITE_LIMIT_SQL_LENGTH (e.g. 100 kB) and SQLITE_LIMIT_FUNCTION_ARG if useful; check the wall clock per row in _collect. Reduce the value cap (SQLITE_LIMIT_LENGTH) if it helps bound per-opcode cost (e.g. 256 kB) - justify. Test: the LIKE attack returns an error/finishes within ~deadline+1 s; checkpoint(TRUNCATE) succeeds right after.
2. HIGH db.py ~250 `if rows and used + size > budget`: first row always admitted (one row of 20-100 printf('%.*c',900000,65) columns -> 18-90 MB). Drop `rows and`: oversized first row -> [], truncated=True. Also cap number of columns per row bytes before materializing if possible.
3. MEDIUM db.py ~226-236: budget counts raw bytes, not serialized JSON (NUL -> \u0000 is 6 bytes; non-ASCII 3x). Count len(json.dumps(value)) with the same ensure_ascii as the MCP serializer.
4. MEDIUM server.py ~238 strategy_log: recent_decisions materializes up to 1000 rows x 1 MB decision_json before budgeting. Stream with fetchmany and budget per row (or substr() in SQL).
5. LOW server.py ~121-128 status: row cap applied after materializing; push LIMITs into SQL and budget the serialized snapshot.
No real network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, one line per item. Under 200 words. Finish within 30 minutes.

### Assistant · 2026-12-12T11:47:43.121Z

Now I have the full picture. Let me implement the `db.py` fixes first.

### Assistant · 2026-12-12T11:49:08.487Z

Now the `server.py` changes: bounded status and streamed strategy log.

### Assistant · 2026-12-12T11:52:34.199Z

The 1 MB column can't be read through `substr` once `SQLITE_LIMIT_LENGTH` is lowered, which would break strategy rows. I'll apply the tighter cap only to the untrusted ad-hoc query path and keep 1 MB for named reads.

### Assistant · 2026-12-12T11:53:28.475Z

All 52 teammcp tests pass. Now the full suite.

### Assistant · 2026-12-12T11:54:32.864Z

Full suite green (605 passed). Let me review the diff before committing.

### Assistant · 2026-12-12T11:56:18.079Z

b2c48de

Tests: 655 passed (full suite after rebase; 52 in test_teammcp.py).

1. HIGH deadline/opcode: capped LIKE pattern (1k), SQL text (100k) and ad-hoc values (256k), kept 1 MB for named reads because substr() must load the source value; _collect now checks wall clock per row. Tests: long LIKE rejected fast; 1 MB LIKE attack errors within deadline+1 s and wal_checkpoint(TRUNCATE) returns busy=0.
2. HIGH first row: dropped `rows and`; oversized first row returns [], truncated=True; result column count capped at 64 before materialising. Tests cover both.
3. MEDIUM budget: now counts serialized JSON with the SDK's ensure_ascii=False (pydantic_core.to_json). Test: 100 NULs exceed a 200-byte budget.
4. MEDIUM strategy_log: substr()-capped decision_json, fetchmany(1), per-row budget; no longer calls recent_decisions(). Tests: 900k decision stays readable but capped; tiny budget drops first row.
5. LOW status: no longer calls supervisor snapshot(); each section is a LIMITed query and the snapshot is trimmed to the serialized budget. Tests: section caps and budget trimming.
