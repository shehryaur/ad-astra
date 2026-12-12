# SubQ fix H: gap-check order, resource guard, economy hardening

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Af60c55a6-ec51-4cb4-96ce-97fa1758cc44`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:36:20.499Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:36:20.499Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (main; work in a clean worktree: `git fetch && git worktree add /tmp/wt-fixh origin/main`, commit there, `git pull --rebase` then push to origin main, then remove the worktree). Scope ONLY: spacerace/control/missions.py (the _batch_status function), spacerace/control/ledger.py (add_mission guard), spacerace/control/economy.py, spacerace/tests/test_control.py, spacerace/tests/test_economy.py. Do not edit fakeserver/, supervisor/, strategy/, deploy/, ingestor/. Never commit secrets.

Fixes (decided):
1. control/missions.py _batch_status: check the stream gap BEFORE the "all receipts arrived -> ok" check, so a gap after the floor always fails closed (currently with n_actions=1 a late foreign receipt + a gap returns ok). Keep 'failed receipt' detection first (a failed receipt is still reported as failed). Add a test.
2. Resource uniqueness guard: Ledger.add_mission currently refuses a second non-terminal mission with the same data['assembly_id']. Generalize to a `resource` key: if data has 'resource' (string), refuse when another non-terminal mission has the same resource; keep assembly_id behavior (treat assembly_id as resource 'assembly:<id>' when no explicit resource). In control/economy.py data builders set resource: 'credit' for draw_credit and repay_credit (one credit operation at a time), 'order:<node>:<commodity>:<side>' for post_market_order, 'order-cancel:<order_id>' for cancel_market_order, 'listing:<service_kind>:<node>' for publish_service_listing, 'pad:<spaceport_id>' for set_earth_pad_tariff. Tests: a second draw_credit while one is active is refused; after it is done/failed a new one is allowed; first_orbit behavior unchanged.
3. control/economy.py: for post_market_order and publish_service_listing an ok receipt with a missing/empty created_id -> mission FAILED with note "ok receipt without created_id; cannot cancel later" (do not resubmit). If a receipt carries command_id (store-and-forward, off-Earth), do not treat it as final: restrict node_id to Earth nodes for now (node_id == 'earth' or startswith 'earth_') and raise ValueError in the builders otherwise, with a comment that off-Earth needs execution-receipt tracking. Reject NaN/inf in all numeric builders (math.isfinite). Fix the docstring key format to "{mission_id}:{action_kind}:0".
`cd spacerace && uv sync -q && timeout 180 uv run pytest -q` green in the worktree. Commit "fix(control): gap fails closed before ok, per-resource mission guard, economy receipt/node/finite checks" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash, test count.

### Assistant · 2026-12-12T10:39:07.350Z

8e437d5

353 tests passed (`cd spacerace && uv run pytest -q`).
