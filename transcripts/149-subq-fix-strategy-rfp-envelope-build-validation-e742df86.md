# SubQ fix: strategy RFP envelope + build validation

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ae742df86-3c29-4791-a0f1-ab4e5deb7685`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T14:01:38.639Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T14:01:38.640Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-stratfix2 origin/main`; commit, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/strategy/ + tests (+ fakeserver/ only if its /v1/rfps shape differs from the documented one; make it match docs).

Fix final-review findings:
1. HIGH executor.py:186-196 + __main__.py:35: real /v1/rfps body is an envelope {"tick", "rfps": [...]} (check protocol.txt:77 and any documented example; also consortiums/public_utilities keys) but the market view stores it verbatim and find_rfp iterates the envelope, so every bid is rejected. Unwrap robustly (accept both list and envelope), and make the fakeserver + tests use the documented envelope shape.
2. MEDIUM executor.py:260-264: strategist build proposals must not set use_local_fabrication=True (reject: cash builds are Earth-only per actions.txt:151) and node must be a known Earth spaceport from the latest catalog/state; booleans must be parsed strictly (economy._bool semantics: "false"/"0"/false -> False; reject other types) instead of bool() coercion for insured/packed/use_local_fabrication.
3. MEDIUM executor.py:261: validate blueprint_id against known blueprints (catalog blueprints + our registered blueprints from state/ledger); unknown -> reject with reason.
4. LOW executor.py:705-713: at approval, re-validate the RFP against the LATEST /v1/rfps view (status open, ceiling, deadline vs current tick); refuse if settled/expired/ceiling changed below ask.
Nit: credit.py:77 use RFP_BOND_FRACTION.
Tests for each.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, one line per fix. Under 120 words. Hard stop 30 minutes.

### Assistant · 2026-12-12T14:14:51.619Z

65aaa73a8ccc65776d15dd521b68eca71591fc39
930 tests passed.
1. HIGH: find_rfp now unwraps the documented /v1/rfps envelope (tick, rfps, consortiums, public_utilities); list and id-mapped shapes still work. Fakeserver envelope shape covered.
2. MEDIUM: build_assembly rejects use_local_fabrication, requires a known Earth spaceport from catalog/state, and parses insured/packed/use_local_fabrication strictly (no bool() coercion).
3. MEDIUM: blueprint_id must be a catalog blueprint or one returned by a completed register_blueprint ledger mission.
4. LOW: approval re-validates RFP bids against the latest view: open status, ceiling at/above ask, deadline after current tick.
Nit: credit.py bond note now uses RFP_BOND_FRACTION.
