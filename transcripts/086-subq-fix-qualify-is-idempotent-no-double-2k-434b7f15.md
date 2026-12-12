# SubQ fix: qualify is idempotent (no double $2k)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A434b7f15-d352-49aa-acb4-c40d31d21f51`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:38:53.273Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:38:53.273Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-qualidem origin/main`; commit there, `git pull --rebase origin main` (another delegate is concurrently editing control/__main__.py for relocate/first-orbit; resolve conflicts keeping both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree.

Problem (HIGH, real money): scripts/kickoff.sh step 7 (~168-177) always runs `control qualify` (paid HITL stand: $2,000 flight / $750 autonomy). Re-running kickoff after a failure at step 8 or 9 charges again (reproduced on the fake: cash 3,998,000 -> 3,996,000). Fix in spacerace/control/__main__.py (qualify command ~151) + ledger: before any paid call, if the ledger already has a successful qualification for the same (source_sha, booster_sha, blueprint) (ledger.qualified(...) or equivalent; check existing API), print "already qualified at <time>, skipping (use --requalify to pay again)" and exit 0. Add --requalify to force. Also guard against an in-flight/unknown-outcome qualification attempt (write-ahead pending row): if a prior attempt is pending/unknown, refuse and tell the operator how to check, rather than paying twice. Don't change kickoff.sh logic beyond what's needed (it's good-skiff's file; if a flag must be passed, keep it minimal and mention it). Tests: second qualify run makes zero paid calls; --requalify pays; pending attempt refuses; different source_sha pays.
No real network/Anthropic/Azure. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, behavior summary. Under 150 words. Finish within 30 minutes.

### Assistant · 2026-12-12T11:49:20.457Z

Commit: 40e9c08 (pushed to origin/main)

Tests: 642 passed (full suite, final HEAD)

Behavior:
- `control qualify` now reuses an existing successful qualification for the same (source_sha, booster_sha, blueprint): prints "already qualified at <time>, skipping (use --requalify to pay again)" and exits 0 with zero paid calls.
- `--requalify` forces another paid run.
- A write-ahead pending row is recorded before the flight-stand POST, backed by a partial unique index. If a prior attempt is unresolved (crash, transport error, lost response), the next run refuses with instructions on checking the stand history/cash and `runs/hitl_*.json`; `--requalify` explicitly abandons it after review.
- Different source_sha still pays normally.
- `scripts/kickoff.sh` needed no change: its existing qualify step now skips safely on reruns.
