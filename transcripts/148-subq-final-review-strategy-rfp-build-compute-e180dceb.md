# SubQ FINAL review: strategy (RFP/build/compute)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae180dceb-e4d4-48de-8f49-a8eb9ff87919`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:53:22.548Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:53:22.549Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-strat-final origin/main` (must include 1dc7bf7); remove at the end.

Focused final review of spacerace/strategy/ since 24e637c: 3b72bd4 (submit_rfp_bid + build_assembly approval kinds), 1dc7bf7 (compute-stations-first prompt + STRATEGY.md), plus outcome_unknown mirroring (9812b4f). Top risks only (25 min): (1) build_assembly and submit_rfp_bid are APPROVAL-only in every path (no AUTO leak via aliases/case/extra fields); RFP validator enforces 35%..100% of ceiling and deadline from the latest /v1/rfps view, rejects unknown rfp_id; build validator rejects non-Earth nodes and unknown blueprints; (2) output JSON schema still valid for Claude structured outputs (no type arrays, additionalProperties false, full required, no keywords the installed anthropic SDK transform rejects); (3) prompt: untrusted game data still delimited; compute priority text does not instruct anything unsafe (e.g. auto-spending, ignoring cash buffer); numbers consistent with harness/COMPUTE.md; (4) outcome_unknown proposals never re-approved/auto-retried; (5) call cap / sell floor unchanged. Run the full suite.

IMPORTANT: Write your FINAL message as plain text BEFORE the time limit, even if incomplete: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 250 words. Hard stop 30 minutes. No network.

### Assistant · 2026-12-12T13:53:23.633Z

I'll start by setting up the clean worktree and reading the relevant code.

### Assistant · 2026-12-12T14:01:18.403Z

VERDICT DEFECTS

Suite: 899 passed; `tests/test_demo.py` failed twice on fake-server startup timeouts but passed on rerun (flaky, unrelated to strategy).

1. `spacerace/strategy/executor.py:186-196` with `strategy/__main__.py:35` — HIGH (fails closed, feature dead). The real `/v1/rfps` body is `{"tick", "rfps": [...]}` and `_market_fn` stores it verbatim as `market["rfps"]`. `find_rfp` iterates that envelope's items (`tick`, `rfps`), never the row list, so every `submit_rfp_bid` is rejected as "unknown rfp_id". `tests/test_strategy.py:882` passes only the unwrapped shape. Fix: unwrap the envelope in `find_rfp` (descend into `rows[key]`) or store `body.get("rfps", body)`.

2. `spacerace/strategy/executor.py:260-264` — MEDIUM. `use_local_fabrication=True` bypasses the Earth-only check, so any node string builds; also `bool()` coercion turns the model's string `"false"` into `True` for `insured`/`packed`/`use_local_fabrication`, bypassing `economy._bool`. Fix: reject `use_local_fabrication` for strategist proposals (prompt says cash builds are Earth-only) or validate the node against known nodes, and pass raw values to the builder.

3. `spacerace/strategy/executor.py:261` — MEDIUM. Unknown `blueprint_id` is never rejected (`build_assembly_data` only does `_text`), contrary to the stated "unknown blueprints" rejection; the proposal is approval-gated but the operator sees a doomed build. Fix: fetch `/v1/catalog` into `market` and validate the id (or against state assemblies/blueprints).

4. `spacerace/strategy/executor.py:705-713` — LOW. Approval revalidates an RFP bid against the stored ceiling/deadline with status forced `"open"`, not the latest view; a settled RFP or lowered ceiling still enqueues. Fix: re-fetch the latest view at approval.

Nit: `strategy/credit.py:77` hardcodes `0.10` instead of `RFP_BOND_FRACTION`.

No AUTO leak found for `build_assembly`/`submit_rfp_bid`; the decision schema passes the installed SDK's transform; `outcome_unknown` proposals are never re-approved or auto-retried; call cap and sell floor are unchanged.
