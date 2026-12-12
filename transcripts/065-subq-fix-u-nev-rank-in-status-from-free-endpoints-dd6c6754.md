# SubQ fix U: NEV + rank in /status from free endpoints

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Add6c6754-cea8-4232-8b29-c9937774d347`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:12:10.098Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 5

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:12:10.098Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixu origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/supervisor/__main__.py, spacerace/supervisor/status.py, spacerace/tests/test_supervisor.py.

Goal: judges (and our dashboard, spacerace/dashboard/, which reads /status company.net_economic_value) need live NEV and leaderboard rank. Both come from FREE endpoints (docs_snapshot/protocol: GET /v1/company/whoami is "$0 wait-free" and returns net_economic_value, physical_off_earth_assets_value, beamed_power_revenue_usd, orbital_compute_revenue_usd; GET /v1/leaderboard is public/optional-bearer and returns NEV rankings, with our own row unredacted when the bearer is sent). Never call /v1/company/state or /v1/company/telemetry (metered).
Implement: a small poller thread in the supervisor (only on the LEADER replica, to avoid duplicate load) that every 15 s (env SPACERACE_ECON_POLL_S, min 5) GETs whoami and leaderboard with the team token (reuse control.client.CompanyClient.get_json with a short timeout, single attempt), stores the latest results in memory with a fetched_at, and never raises (errors recorded as last_error). /status then includes company.net_economic_value, company.nev_breakdown (the whoami revenue/asset fields that exist), company.rank and company.teams_ranked (from the leaderboard; find our row by company_id from whoami), and econ.fetched_age_s/last_error. Respect 429 Retry-After (skip a poll). Never log the token. Tests with httpx MockTransport: values appear in /status; a 429 or 500 leaves the last good values plus last_error; follower replica does not poll; no metered endpoints are ever called. `cd /tmp/wt-fixu/spacerace && uv sync -q && timeout 600 uv run pytest -q` green. Commit "feat(supervisor): live NEV + leaderboard rank in /status from free endpoints (leader only)" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T11:15:04.823Z

Now I have the full picture. Let me implement the poller in the supervisor.

### Assistant · 2026-12-12T11:16:25.799Z

All green. Let me review the diff before committing.

### Assistant · 2026-12-12T11:16:32.533Z

Diff looks good. Now commit and push from the worktree.

### Assistant · 2026-12-12T11:16:41.441Z

Commit: 67a34445f5200f32d58fa9f2bfecbed0c6d887e2
Tests: 439 passed (`uv run pytest -q`, 50.41s)
