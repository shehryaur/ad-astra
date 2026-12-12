# SubQ build: team read-only MCP server over our SQLite

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A04f2a18c-8299-4271-ab59-fa88f4c2eee6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:43:31.531Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:43:31.532Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-mcp origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope: NEW directory spacerace/teammcp/ and NEW tests spacerace/tests/test_teammcp.py, plus the dependency (spacerace/pyproject.toml + uv.lock via `uv add`) and a short README section. Do not edit any existing module.

Goal (from the official hackathon guidance: "Expose a small team-owned MCP server over SQLite or PostgreSQL so your agents query full match history at $0 DSN cost"): a READ-ONLY MCP server over our ground-segment SQLite store (schema: spacerace/ingestor/schema.sql plus control_* tables in spacerace/control/ledger.py and strategy_decisions in spacerace/strategy/strategist.py), usable from Claude Code via `claude mcp add spacerace-db -- uv run --directory spacerace python -m teammcp`.
Use the official MCP Python SDK (`mcp` package, FastMCP); check its installed API before writing code. Tools: `status()` (reuse supervisor.status.snapshot on a read-only connection), `missions(limit=50)`, `batches(limit=50)`, `receipts(since_tick=0, limit=200)`, `flights(limit=20)` (from stream_packets kind flight_playback, current epoch), `packets(kind, since_tick=0, limit=200)`, `strategy_log(limit=20)`, `query(sql, limit=500)` for ad-hoc SELECTs. Safety: open SQLite with `file:{db}?mode=ro` URI; `query` must accept only a single SELECT/WITH statement (reject ';' chains, PRAGMA, ATTACH, writes) and apply a row limit and a short busy timeout; never expose the API token (it is not in the DB; assert no 'sr-' strings are returned by tools in tests). DB path from SPACERACE_DB_PATH (default spacerace.db). Tests: call the tool functions directly against a seeded temp DB (no network); reject non-SELECT queries; read-only enforcement (a write via query raises). `cd /tmp/wt-mcp/spacerace && uv sync -q && timeout 180 uv run pytest -q` green. Commit "feat(teammcp): read-only MCP server over the ground-segment store" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count, the `claude mcp add` line.

### Assistant · 2026-12-12T10:48:48.348Z

Commit: bd37bfa (pushed to origin/main)
Tests: 380 passed (`uv run pytest -q` in spacerace/), including 26 new teammcp tests

claude mcp add spacerace-db -- uv run --directory spacerace python -m teammcp
