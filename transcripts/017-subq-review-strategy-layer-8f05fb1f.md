# SubQ review: strategy layer

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A8f05fb1f-e428-449f-8c97-2cf0fbc739b7`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:35:25.492Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:35:25.493Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Do NOT make real Anthropic API calls (they are billed); use fakes. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull, review HEAD (bec934d or later): spacerace/strategy/ (strategist.py, __main__.py), its hook in spacerace/supervisor/__main__.py (run_strategy_thread) and supervisor/status.py, tests/test_strategy.py. It is the slow strategic layer for a hackathon space-sim team: Claude Fable 5.2 (model id claude-fable-5-2) reads our SQLite store + free market endpoints, returns a schema-constrained decision, logs inputs->decision in strategy_decisions, shown on /status; it never sends game actions. Hackathon rules (plain text): /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/RULES_DIGEST.md and crawl/v3/cb_hybrid-swarm-architecture.body.txt, resources.body.txt.

Check: (1) the Anthropic SDK call is valid for anthropic==2.20.0 installed in spacerace/.venv (inspect the installed package: client.beta.messages.create params for betas, fallbacks='default', output_config with effort + json_schema format, system with cache_control) and Fable 5.2 rules (no thinking param, no temperature, no forced tool_choice, no assistant prefill, refusal stop_reason handled, max_tokens adequate for non-streaming); does a non-streaming 16000-token request risk the SDK's long-request guard/timeouts for a model whose turns can run minutes? (2) the JSON schema is accepted by structured outputs (strict: additionalProperties false everywhere, required lists, enums, no unsupported keywords like 'description' issues); (3) thread-safety: the strategist thread opens its own sqlite connection; does status.py's import of strategy pull anthropic into the HTTP handler path unnecessarily; (4) prompt quality and whether the inputs (status snapshot JSON) are deterministic enough to keep the cached prefix stable; cost per decision at 60 s intervals over ~4.5 h with Fable 5.2 pricing ($8/$40 per MTok) given ~3-6K input tokens — is the default interval sane against a $500 credit; (5) any way this layer could affect the hot path or leak secrets. Run `cd spacerace && uv run pytest -q tests/test_strategy.py`.

FINAL message must be the report in plain text (not a tool call): "VERDICT: CLEAN" or "VERDICT: DEFECTS", ranked defects (file:line, scenario, consequence, minimal fix), cost estimate, nitpicks. Terse.

### Assistant · 2026-12-12T09:39:46.321Z

VERDICT: DEFECTS

Checks
1. SDK call: valid for anthropic 2.20.0. `client.beta.messages.create` accepts `betas` (goes to the anthropic-beta header), `fallbacks="default"`, `output_config={effort, format:{json_schema}}`, and a system text block with `cache_control`. No thinking, temperature, tool_choice, or assistant prefill; refusal is handled via `stop_reason`/`stop_details`; max_tokens stops are handled. MAX_TOKENS=16000 does not trip the long-request guard (threshold ~21,333 tokens: 3600 s * 16000/128000 = 450 s < 600 s). But it does get the SDK's 10-minute read timeout (D1).
2. Schema: accepted by structured outputs: additionalProperties false at root and in the nested action object, complete required lists, valid enums, no unsupported keywords (description is supported; the SDK keeps it). No maxItems on the arrays.
3. Threads: the strategist connection is created and used only in the strategy thread; the /status handler opens its own read-only connection per request. `status.py` imports `strategy.strategist` lazily; that module never imports anthropic (only `strategy/__main__.py` and `run_strategy_thread` do), so anthropic is not pulled into the HTTP path. WAL lets readers run during writes.
4. Prompt: the domain facts match the rules digest. The cached prefix is stable (constant SYSTEM_PROMPT), but the input JSON is not deterministic (timestamps, latency, trace ids, telemetry age), so inputs_sha changes every call.
5. Hot path/secrets: it never sends game actions; only the free market endpoints are fetched, without the match token; the Anthropic key is never logged; inputs_json and /status carry no secret. Read load on the shared DB is low but not zero.

Tests: `uv run pytest -q tests/test_strategy.py` -> 5 passed.

Ranked defects
1. P1 timeout/retry billing: spacerace/strategy/strategist.py:192-202 with spacerace/supervisor/__main__.py:160. Scenario: one high-effort Fable turn exceeds the SDK's 600 s non-streaming read timeout. Consequence: APITimeoutError; the SDK retries twice by default (up to 30 min blocked, up to three billed generations) and only then is an error row written. Minimal fix: pass an explicit `timeout=httpx.Timeout(900.0, connect=5.0)` (also bypasses the guard) and `max_retries=1` on the client, or stream; consider effort="medium"/lower max_tokens if max_tokens stops appear.
2. P1 a SQLite error kills strategy and loses a paid decision: spacerace/strategy/strategist.py:182 (gather outside the try) and :225-233 (INSERT outside it), propagated through :259-276 and caught only once at spacerace/supervisor/__main__.py:165. Scenario: writer lock >5 s, disk full, or a bad row in json_extract. Consequence: the thread stops for the rest of the match and the billed decision is never logged. Minimal fix: wrap gather+insert in try/except, retry the insert, keep the loop alive.
3. P2 startup race: spacerace/supervisor/__main__.py:157-160 and spacerace/strategy/strategist.py:141. Scenario: the DB file exists while the ingestor is still initializing; the strategy connection runs executescript while the ingestor holds the write lock. Consequence: "database is locked" kills the thread before `_set("strategy", ...)`, so /status shows nothing. Minimal fix: reuse the control thread's read-only schema probe (:117-129) or retry executescript.

Cost estimate (Fable 5.2 $8/$40 per MTok)
- 270 calls over 4.5 h at 60 s (fewer if a call exceeds 60 s; plus event calls; the first call is immediate).
- Input 3-6K: $0.024-0.048/call -> $6-13 total.
- Output (thinking + text) at $40: 2K = $0.08/call -> $22; 4K -> $43; 8K -> $86; 16K cap -> $173.
- Typical total ~$30-60; worst case at the cap ~$185 before event triggers. 60 s is sane against $500, but timeout retries (3 attempts at the cap) could exceed it; 90-120 s or max_retries=1 leaves margin. The system prompt is ~500 tokens, likely below the minimum cacheable prefix, so cache_control probably saves nothing.

Nitpicks
- inputs_json embeds volatile state.strategy fields (at, latency_s, trace_id), and previous_priorities duplicates state.strategy; the sha is useless for dedupe and the input costs extra tokens.
- run_strategy_thread(db_path, api_url) ignores api_url; _market_fn reads SPACERACE_API_URL directly (works today because config is env-only, but is a trap).
- trigger() runs COUNT(*) FROM flight_logs every 2 s (strategist.py:174); MAX(rowid) or a cached count is enough.
- A failed event decision is never retried because the fingerprint is already advanced (strategist.py:176-177).
- `tick = int(... or -1)` logs tick 0 as -1 (strategist.py:185).
- `python -m strategy log` creates an empty DB file and switches it to WAL as a side effect.
- run_forever's docstring says "every interval_s", but the interval is measured after the previous call finishes; with multi-minute calls the real cadence is much slower.
- recommended_actions and risks have no maxItems; the model can spend output tokens freely.
