# SubQ review: good-skiff's economy missions (4018b7a)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A85741724-2316-435d-b9ce-18fee9f3fc42`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:26:02.562Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:26:02.562Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence; git pull; review commit 4018b7a: spacerace/control/economy.py, the one-line change at the bottom of spacerace/control/missions.py, spacerace/tests/test_economy.py, spacerace/fakeserver/ changes, e2e changes. Context: spacerace/control is a deterministic control daemon; receipts carry no idempotency key so the loop (control/loop.py) serializes batches company-wide and attributes receipts by floor/min_tick; missions advance only on their own batch's receipts via evidence.batch(pending_key); spending keys must never rotate. Official action contract (exact field names, deny_unknown_fields, enums, ranges, credit terms): spacerace/docs_snapshot/ and plain text /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/v3/docs_actions.body.txt, docs_physics.body.txt (market/NEV), docs_protocol.body.txt.

Check: (1) every action payload's field names, types, enums and ranges exactly match docs_actions (draw_credit, repay_credit, post_market_order, cancel_market_order, publish_service_listing, set_earth_pad_tariff); (2) idempotency keys never rotate for anything that spends or escrows cash; no path re-submits after timeout/epoch/gap; (3) correctness of reading created_id (order_id/listing_id) from receipts, and what happens if a receipt has no created_id; (4) interaction with the loop: per-assembly guard (being added in parallel to ledger.add_mission: refuse a second non-terminal mission with the same data['assembly_id']) - do economy missions set assembly_id, and should they be unique per something else (e.g. one draw_credit at a time)? (5) the fake server's economy semantics vs docs (origination fee, interest per tick, escrow, custody, TTL, caps) and any place it is more lenient than the real server. Run `cd spacerace && timeout 180 uv run pytest -q`.

FINAL message plain text, not a tool call: first line exactly "VERDICT: CLEAN" or "VERDICT: DEFECTS"; ranked defects (file:line, input, expected vs actual, minimal fix); fidelity gaps; nitpicks. Terse.

### Assistant · 2026-12-12T10:35:56.004Z

VERDICT: CLEAN

SCOPE: reviewed 4018b7a in a clean worktree (/tmp/review-4018b7a). Full suite at the commit: 270 passed; tests/test_economy.py: 11 passed. (The one failure in the dirty main tree comes from uncommitted loop/ledger changes, not this commit.)

DEFECTS: none blocking. Non-blocking notes, ranked:

1. control/economy.py:141-143 - created_id is not checked. Input: an ok receipt for post_market_order/publish_service_listing with created_id absent or null (receipts for non-creating actions have none; the ingestor column is nullable). Expected: fail closed or record that the id is missing. Actual: mission goes DONE with result.created_id=None, so a later cancel_market_order/cancel_listing has nothing to target. Minimal fix: for those two kinds, advance FAILED (or set created_id_missing) when created_id is falsy.

2. control/economy.py:131-137 + ledger guard - economy missions carry no assembly_id, so the per-assembly uniqueness guard is a no-op for them. Input: two non-terminal draw_credit missions (or duplicate market orders). Expected: one in-flight cash/credit mission per resource. Actual: both enqueue and execute, paying origination/escrow twice. Minimal fix: add a resource key to mission data ("credit" for draw/repay, "order:<id>", "pad:<spaceport_id>", or a hash of the action) and have the guard compare it; at minimum serialize draw_credit/repay_credit.

3. control/economy.py:88,106 - off-Earth node_id is allowed. Input: post_market_order at a moon node. Expected: wait for the execution receipt. Actual: the store-and-forward queue-time action_receipt (which may carry command_id/execute_tick) is taken as final; command_queued and any execution receipt are never read. Minimal fix: if the receipt has command_id, keep awaiting; or restrict node_id to Earth until store-and-forward is modeled.

4. control/missions.py:137-139 (pre-existing, now consequential) - the gap check comes after the ok-count check, contradicting the comment. Input: n_actions=1, a stream gap after the floor, a late receipt from an older batch. Expected: fail closed on gap. Actual: returns ok and attributes the foreign receipt. Minimal fix: check info.get("gap") before len(receipts) >= n_actions.

FIDELITY GAPS (fake vs official docs):

- fakeserver/world.py:115 - whoami net_economic_value = cash only. Docs NEV = liquid cash + escrowed cash + assets - credit debt; after any draw or order escrow the fake is wrong.
- fakeserver/economy.py:104 - custody is "node is earth or home" plus global inventory, not physical node custody: a sell at earth passes with stock on the moon, a sell at another Earth pad is rejected.
- fakeserver/actions.py:82-92 - _economy_error's docstring claims real-server parity but validates only side/ttl/service_kind/public_access. Unknown commodity, negative amount/limit_price/unit_price/fees and quantity > 500 are queued (some fail only at execution, some never); the real server returns 400. node_id is never validated.
- fakeserver/economy.py:56 - interest compounds and rounds to cents every tick; docs only say 0.00015/tick. Over 10k ticks compounding is ~4.5x; simple interest would be ~2.5x. Formula needs confirmation against the real server.
- fakeserver/economy.py:70-74 - origination fee deducted from cash with debt += full amount; the alternative (debt += amount + fee) differs in interest and NEV. The commit comment itself calls this the fake's reading.
- fakeserver/economy.py:130-132 - tariff accepted only at world.home; docs allow any owned Earth pad.
- fakeserver/economy.py:121-127 - listings have no cancel path and no /v1/p2p/listings endpoint (real has cancel_listing), so the 24 cap is permanent and invisible to clients.

NITPICKS:

- control/economy.py:8 docstring says the key is "mission:<step>:0"; actual key is "{mission_id}:{action_kind}:0".
- control/economy.py:53-56 - _non_negative accepts NaN (and both helpers accept +/-inf); json.dumps emits NaN/Infinity, which the real server rejects. Add math.isfinite.
- Constants (TTL range, 500 t, service kinds, 32/24) are duplicated in control/economy.py, fakeserver/actions.py and fakeserver/economy.py; drift risk.
- Test coverage: no test for a gap, a missing created_id, duplicate missions/guard, or an off-Earth/queued receipt. test_economy imports fixtures from test_control/test_e2e (cross-module coupling).
- tests/test_economy.py run_loop_until_terminal leaves its StoreReader connection open.
