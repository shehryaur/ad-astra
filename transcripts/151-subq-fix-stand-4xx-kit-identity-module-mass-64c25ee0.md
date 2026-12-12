# SubQ fix: stand 4xx, kit identity, module mass

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A64c25ee0-baf6-4d7f-8f0f-490e22492219`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T14:13:06.991Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T14:13:06.993Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ctlfix5 origin/main`; commit, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ + tests.

Fix reviewer-proven defects (line numbers approx at origin/main):
1. HIGH control/__main__.py ~1008: every 4xx on a HITL stand POST resolves the write-ahead qualification row as "not charged", but protocol.txt:49 classes 429 as retryable and protocol.txt:50 says metered stand POSTs must never be blindly retried (double-charge); 408/409/402 may arrive after receipt. Only definite validation rejections are $0 per flight-vm.txt 4.3: treat ONLY 400, 404, 422 as not-charged; keep 402/408/409/429/5xx pending/unknown (refuse retry without --requalify, with guidance). Quote the doc lines in a comment. Tests for each status.
2. MEDIUM ~478-521 _kit_alias_groups/_kit_aliases: groups merge transitively by shared label, so two different kits with the same label become one identity (wrong deploy, wrong mass -> preflight passes a 40 t kit as 2 t). Never merge two distinct kit-* ids; a label shared by >1 kit is ambiguous -> error requiring the kit id. Tests.
3. MEDIUM-LOW ~640-646 _blueprint_mass_t: unresolved modules are silently dropped while known=True. Any unresolved module -> mass unknown (None) -> preflight refuses unless --allow-unknown-kit-mass. Test.
4. LOW ~523 _mission_rows: ignore first_orbit missions from before the latest reset generation (view.reset_generation / reset_tick) when computing "kit in transit"/duplicate-launch guards, unless they are outcome_unknown (those still block until ack). Test.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, one line per fix. Under 120 words. Hard stop 30 minutes.

### Assistant · 2026-12-12T14:21:55.567Z

474a86cf22867c696471b954e9d730a9da6da7d3
944 tests passed.

Qualification rows resolve as not charged only for 400/404/422; 402/408/409/429/5xx stay pending and require --requalify.
Shared kit labels no longer merge distinct kit ids; ambiguous labels raise an error requiring the kit id.
Any unresolved blueprint module makes kit mass unknown, so preflight refuses unless --allow-unknown-kit-mass.
Pre-reset first_orbit missions are ignored by transit/duplicate-launch guards unless outcome_unknown, which blocks until ack.
