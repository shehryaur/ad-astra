# SubQ fix K3: teammcp progress steps + 64 KB cap

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A3ff1333a-16f8-46d6-81e6-39e3c4aa3e6e`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:05:13.421Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:05:13.422Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-k3 origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo port flakes under load may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/teammcp/ and spacerace/tests/test_teammcp.py.

Fix: spacerace/teammcp/db.py:48 PROGRESS_STEPS = 10_000 checks the deadline only every 10k opcodes, and quadratic functions (instr, replace) on 256 KB ad-hoc operands make one interval take minutes, pinning the WAL read snapshot. Lower PROGRESS_STEPS to 100 (measure overhead on a normal query; keep if < ~20%), and cap ad-hoc value length (SQLITE_LIMIT_LENGTH for ad-hoc query connections) at 64 KB. Keep named reads' 1 MB behaviour working (substr-capped). Test: the attack `WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c WHERE x<5000) SELECT sum(instr(substr(d.decision_json,1,262144), substr(d.decision_json,1,131072)||'b')) FROM strategy_decisions d, c` with a large decision_json and a 0.5 s deadline aborts within deadline + 1 s, and wal_checkpoint(TRUNCATE) returns busy=0 right after. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, measured abort time and overhead. Under 100 words. Hard stop 20 minutes. No network.

### Assistant · 2026-12-12T12:08:26.565Z

f68c6f2 (pushed to origin/main)

Full suite: 701 passed; teammcp: 54 passed.

Attack abort: 0.000 s (64 KB cap rejects the oversized substr immediately); wal_checkpoint(TRUNCATE) returns busy=0 right after.

PROGRESS_STEPS=100 overhead on a normal 200k-row scan: ~1% (median 17.37 ms vs 17.25 ms), so kept.
