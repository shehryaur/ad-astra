# SubQ fix: strategy executor + schema

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A18f8595c-fed8-43b3-a088-050eb4424a52`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:28:20.377Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 6

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:28:20.378Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-strat origin/main`; commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`), `git push origin HEAD:main`, remove the worktree. Scope ONLY spacerace/strategy/ and its tests.

Fix review findings on e050c3c, each with a test:
0. IMPORTANT (treat as top priority): strategy/strategist.py ~82-98 output JSON schema uses `"type": [X, "null"]` for nullable params. Claude structured outputs support a JSON-Schema subset; express nullability with `anyOf: [{type: X}, {type: "null"}]` instead of type arrays. Keep `additionalProperties: false` and full `required` everywhere. Add a test that walks the schema and asserts no `type` value is a list. If the anthropic SDK has a schema transform/validator helper installed locally, run the schema through it in the test (no network).
1. Model-controlled text printed unescaped (executor.py ~221 stores `kind` verbatim; __main__.py ~76 prints; executor.py ~256 logs). Sanitize on record: keep printable chars only, cap 40 chars; also sanitize any other model text printed by the CLI (notes/reason). Test: a kind with "\n", "\r", ANSI escapes renders as one row.
2. AUTO 2/hour cap is check-then-act (executor.py ~211/241/250): wrap count+insert in `BEGIN IMMEDIATE`. Test with two connections.
3. strategist.py ~497,553 call cap: persist call timestamps in the DB (table strategy_calls) so restarts/two leaders share it, and count attempts including the SDK retry (MAX_RETRIES=1 means up to 2 billed per call; count 2 when a retry occurred, or set max_retries=0 and retry yourself counting each). Fix the docstrings to say exactly what is counted. Cap stays STRATEGY_MAX_CALLS_PER_HOUR=40.
4. AUTO window wall-clock (executor.py ~173): use a monotonic-safe approach (store and compare DB timestamps from one clock; ignore rows dated in the future instead of letting a jump age them out).
5. Executor log uses the proposal index within the decision ("proposal 0 (market_order): enqueued") while `python -m strategy proposals/approve` use DB ids. Log the DB id (e.g. "proposal id=12 (market_order): pending — approve with `python -m strategy approve 12`").
Nits: remove unused APPROVAL_KINDS or use it; run_forever must not crash on a non-dict decision (log + continue); per-proposal isolation in execute_decision (one DB error does not lose the rest); approve_proposal refuses proposals from an older epoch or older than N minutes unless --force; system prompt states node_id must be an Earth node and lists valid commodities from the catalog if available.
No real network/Anthropic/Azure calls. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

Your FINAL message MUST be plain text: commit SHA, test count, one line per item. Under 250 words. Finish within 35 minutes.

### Assistant · 2026-12-12T11:31:26.106Z

Now I have the full picture. Let me implement, starting with the schema (item 0).

### Assistant · 2026-12-12T11:31:53.829Z

Now add the call-budget helpers after `_table`:

### Assistant · 2026-12-12T11:32:47.677Z

Now the executor. First schema/constants/sanitize helpers:

### Assistant · 2026-12-12T11:35:19.951Z

Now add tests. First `tests/test_strategy.py`:

### Assistant · 2026-12-12T11:39:49.345Z

Pushed 3742d5d to main. Full suite: 596 passed (64 in the strategy/executor tests).

0. Schema: all nullable params now anyOf [{type X}, {type "null"}]; additionalProperties false and full required kept; test walks the schema for type arrays and runs it through the SDK transform.
1. Sanitized model text: kind (and reason/log text) reduced to one printable row, kind capped at 40 chars; test covers newline, CR and ANSI.
2. AUTO 2/hour cap: count-and-insert now inside BEGIN IMMEDIATE; test races two connections against the cap.
3. Call cap: attempts persisted in strategy_calls shared across restarts/leaders; max_retries=0 so one attempt is one API call, event retries count separately; docstrings updated; cap stays 40.
4. AUTO window: uses wall-clock created_ts and ignores future-dated rows; test covers a clock step back.
5. Logs name the DB proposal id (with approve hint), not the in-decision index.
Nits: APPROVAL_KINDS now used; run_forever guards non-dict decisions; execute_decision isolates per-proposal store errors; approve_proposal checks stream epoch and age with --force (CLI flag added); system prompt states the Earth-node constraint and lists catalog commodities.

Commit: 3742d5d Harden strategy executor and strategist against review findings
