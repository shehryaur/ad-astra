# SubQ review: NEV/rank poller (67a3444)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ac8b595fd-5a1c-4d53-a2d1-fc2a4e92977b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:16:51.524Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:16:51.524Z

Act as the review sub-agent for this task.

Review only; do not edit repo files. Clean worktree: `cd ~/Desktop/anthropic-hack/systems-of-intelligence && git fetch && git worktree add /tmp/wt-u origin/main`; remove at the end. Target: commit 67a3444 in spacerace/supervisor/ (econ poller: GET /v1/company/whoami + GET /v1/leaderboard every 15 s, leader only; /status company.net_economic_value, nev_breakdown, rank, teams_ranked, econ.fetched_age_s/last_error) + tests. Contract: spacerace/docs_snapshot/protocol (whoami fields; leaderboard documented only as `{tick, leaderboard: [{rank, score: {...}}]}`, "Bearer unredacts your own row's cash/debt/revenue breakdown" - the score keys are NOT documented). The team's fake server (spacerace/fakeserver/) uses score keys company_id, name, net_economic_value.

Check: (1) tolerance: leaderboard rows with score keys renamed/missing (e.g. 'nev', 'value', no company_id but 'name' only, rank missing, rankings vs leaderboard top-level key as in the docs' second example `{"tick", "rankings": [{"rank","company_id","net_economic_value"}]}`), whoami missing fields, non-numeric values: must never crash, never show a wrong rank (prefer null + a note), never break /status or /healthz; (2) only free endpoints are ever called (never /v1/company/state or /telemetry); 429 handling; leader-only; thread never dies; token never logged; (3) it doesn't slow /status (no network in the request path). Run `cd /tmp/wt-u/spacerace && uv sync -q && timeout 600 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); nitpicks. Terse.

### Assistant · 2026-12-12T11:22:37.466Z

VERDICT: DEFECTS

1. `spacerace/supervisor/__main__.py:765-776` (`_econ_get`) — only `_RetryStopped` and `ClientError` are caught, so any other exception from `get_json` kills the poller thread permanently.
   - Input: HTTP 200 with `Content-Encoding: gzip` and a corrupt body (httpx raises `DecodingError`; verified), or a bogus `charset` (`LookupError`). Not a `TransportError`, so `control/client.py:101` lets it escape.
   - Expected: `last_error` recorded and the poller keeps running (docstring: "Never raises"); actual: exception escapes `poll_econ_once` → `econ-poller` thread dies (`thread.is_alive()` False), `/status` freezes at old values with `last_error: null`, no restart.
   - Minimal fix: after the `ClientError` clause, `except Exception as exc: return None, (f"GET {path}: {type(exc).__name__}", None)` (type name only, never the token).

Nitpicks:
- `supervisor/status.py:56-66`: rank is matched only by `company_id`; the docs' second shape (`{"rankings": [{"rank","company_id",...}]}`) and name-only rows yield silent `rank: null` with `last_error: null` — no note, no `rankings`/name fallback.
- `supervisor/status.py:58-59`: `teams_ranked = len(rows)` counts non-dict/junk rows; count only valid team rows.
- `supervisor/status.py:66`: `rank` is passed through unvalidated (a string/object rank ends up in `/status`).
- `supervisor/__main__.py:756`: single-attempt behavior works only because `EconSession.sleep` raises; `CompanyClient.get_json` ignores `in_call_retries`/`_delays` (`control/client.py:92-115`), so this is fragile.
- `supervisor/__main__.py:721-728`: `_retry_after_s` duplicates `control/client.py`'s helper; HTTP-date `Retry-After` is ignored (intentional but untested).
- Tests: no coverage for renamed/missing score keys, the `rankings` shape, or a non-`ClientError` exception; no test that the loop honors `retry_after_until`.

Verified: 481 tests pass; only `/v1/company/whoami` and `/v1/leaderboard` are called; leader-only gate works; 429 keeps last-good values and honors `Retry-After`; token never appears in `/status` or error text; `_econ_view` does no network I/O. Worktree removed.
