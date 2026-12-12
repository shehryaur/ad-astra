# SubQ fix: NEV/rank poller robustness

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A05e1993d-4150-4b80-a8b0-a5bf58bf0792`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:22:49.496Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:22:49.497Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add -b econ-fix /private/tmp/econ-fix origin/main`; at the end `git pull --rebase origin main`, full suite (`cd spacerace && uv run pytest -q`), `git push origin HEAD:main`, remove worktree.

Scope: spacerace/supervisor/__main__.py (econ poller, ~720-780) and spacerace/supervisor/status.py (~56-66), plus tests. Fix review findings on 67a3444, with tests:
1. IMPORTANT: `_econ_get` catches only _RetryStopped and ClientError; any other exception from get_json (e.g. httpx.DecodingError on corrupt gzip, LookupError on bogus charset) kills the econ-poller thread permanently and /status freezes with last_error null. Add a catch-all `except Exception as exc` returning an error `f"GET {path}: {type(exc).__name__}"` (type name only, never the token or body). Also wrap the poller loop body so the thread can never die; test that the thread stays alive after such an exception and last_error is set.
2. status.py rank parsing: also accept `{"rankings": [{"rank","company_id",...}]}`; fall back to matching by name if company_id is absent; count only valid dict rows in teams_ranked; validate rank is a positive int else null with a note in last_error/notes.
3. Make single-attempt behavior explicit instead of relying on EconSession.sleep raising (or add a test that pins it).
4. Tests: renamed/missing score keys, rankings shape, non-ClientError exception, loop honors retry_after_until.
No real network/Anthropic/Azure. Never print tokens. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

FINAL message plain text: commit SHA, test counts, one line per item. Under 200 words. Finish within 25 minutes.

### Assistant · 2026-12-12T11:27:10.581Z

a9fb7dc18139c02b5e30276973b81b4b4d708082

Tests: 509 passed (full suite); 25 econ-focused tests passed.

1. IMPORTANT: `_econ_get` now has a catch-all `except Exception` returning `GET {path}: {type(exc).__name__}`; the poller loop body is wrapped so the thread cannot die, with a test proving it stays alive and sets `last_error` after an unexpected exception.
2. status.py rank parsing now accepts both `leaderboard` and `rankings` shapes, falls back to name matching when `company_id` is absent, counts only dict rows in `teams_ranked`, and nulls invalid ranks (non-positive int, bool, string) with a note merged into `last_error`.
3. Single-attempt behavior is now explicit: documented on `EconSession.sleep` and pinned by tests that it raises `_RetryStopped` and that a 429 GET makes exactly one HTTP attempt.
4. Tests added for corrupt-gzip/non-ClientError exceptions, renamed/missing score keys, rankings shape, invalid ranks, and the poller honoring `retry_after_until`. No real network, Anthropic, or Azure calls; tokens never printed.
