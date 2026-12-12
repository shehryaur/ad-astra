# SubQ feat: build_assembly + RFP bids

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae6c083e2-0cd1-444c-8825-195ccdad02c0`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:58:56.241Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:58:56.242Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-build origin/main`; commit in small steps; at the end `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/, spacerace/strategy/ (executor kinds + prompt kind list + schema), spacerace/fakeserver/ (minimal support for tests; owner is paused), tests. No docs (proposed doc text in final message).

Context: after first orbit our starter assembly is consumed; every later launch needs a new assembly. Docs: spacerace/docs_snapshot/actions.txt:151 build_assembly {blueprint_id, node_id; use_local_fabrication? (false), label? (<=64), packed? (false), insured? (false; +8% premium, 45% RUD payout)}; cash builds only at Earth spaceports, scaled by manufacturing_cost_mult; a matching stored RecoveredBoosterCore gives -62% on Stage 1's share. actions.txt:182 submit_rfp_bid {rfp_id, ask_payout}: sealed reverse auction, 35%..100% of ceiling, before bid_deadline_tick, escrows a 10% performance bond. protocol.txt:77 GET /v1/rfps. Read all relevant docs sections first and follow the existing mission/ledger patterns exactly (fixed idempotency keys, write-ahead, one unresolved batch, fail closed, outcome_unknown, per-resource guard, receipt floor).

Build:
1. `control build --blueprint <id> --node <spaceport_id> [--label L] [--insured] --yes`: a build_assembly mission. Without --yes: preview (estimated cost from catalog if available x manufacturing_cost_mult, RecoveredBoosterCore discount if one is stored at that node per state) and exit 2. Spending action: --yes required. On success records the new assembly_id; `control first-orbit` gains `--assembly <id>` (default stays the starter) so the new assembly can fly (launch-port resolution, qualification key and propellant logic must use that assembly). Tests: preview, build success, receipt attribution, outcome_unknown path, first-orbit on the built assembly in the fake.
2. Strategy: add `submit_rfp_bid` as an APPROVAL kind (it escrows a 10% bond = spending): validate rfp_id exists in the latest /v1/rfps view, ask_payout within 35%..100% of ceiling and before bid_deadline_tick (refuse otherwise); `strategy proposals` shows ceiling, ask %, bond and deadline; executor enqueues on approve. Update the strategist prompt kind list + schema (anyOf nullability, additionalProperties false, full required; schema test). Add `build_assembly` as an APPROVAL kind too (same validator as the CLI).
3. Fakeserver: implement build_assembly (cash build at an Earth spaceport, cost from fake catalog, returns assembly id in receipt) and GET /v1/rfps + submit_rfp_bid (one canned RFP; bond escrow) sufficiently for tests.
No real network. Commit messages end with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA(s), test count, what works end-to-end, proposed doc text (<= 6 lines). Under 250 words. Hard stop 60 minutes.

### Assistant · 2026-12-12T13:18:10.438Z

Implemented and pushed to origin/main.

Commits:
05736f4 feat(control): build_assembly missions and first-orbit --assembly
3b72bd4 feat(strategy): approval-gated RFP bids and assembly builds

Tests: 832 passed (full suite after rebasing on origin/main).

What works end-to-end:
- control build previews cost from the catalog x manufacturing multiplier, applies the recovered-core Stage 1 discount and insurance premium, exits 2 without --yes, and enqueues a receipt-safe build_assembly mission with --yes.
- control first-orbit --assembly resolves the launch port, qualification key and propellant profile from the chosen assembly.
- The fake server builds any catalog blueprint at an Earth spaceport, exposes GET /v1/rfps, and escrows the 10% RFP bond.
- submit_rfp_bid and build_assembly are APPROVAL kinds; RFP bids validate the rfp_id from the latest /v1/rfps view, 35%..100% of ceiling, and a live deadline. Proposals show ceiling, ask %, bond and deadline.
- An e2e test builds an assembly in the fake, qualifies it, flies first-orbit on it, and confirms the starter stays on the pad.

Proposed doc text:
control build --blueprint <id> --node <earth_spaceport> [--label L] [--insured] [--yes]
previews catalog price x manufacturing multiplier, -62% of Stage 1 with a stored
RecoveredBoosterCore at that node, +8% insured; exits 2 without --yes.
control first-orbit --assembly <id> launches the built assembly (port, qualification
key and propellant come from it). Strategy submit_rfp_bid and build_assembly are
approval-only; RFP asks must be 35%..100% of ceiling before bid_deadline_tick.
