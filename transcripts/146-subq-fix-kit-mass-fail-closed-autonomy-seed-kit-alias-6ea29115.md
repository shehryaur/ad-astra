# SubQ fix: kit mass fail-closed, autonomy seed, kit alias

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A6ea29115-9b5a-4d4b-b59d-0836529da093`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:47:48.048Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:47:48.049Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-kitfix origin/main`; commit, `git pull --rebase origin main` (a parallel delegate adds `--ascent-program` to first-orbit/qualify in control/__main__.py; keep both), full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ + tests. No docs (proposed text in final message).

Fix final-review findings:
1. control/__main__.py ~516 _kit_mass_preflight: unknown kit mass only warns and launches. Fail closed: refuse unless a new explicit `--allow-unknown-kit-mass` flag is passed; also resolve mass for kits built from a registered blueprint (sum module masses from catalog if available, or the kit record from state/telemetry if the server reports mass) before declaring it unknown. Tests: unknown -> refuse; flag -> allowed with warning; known over 13.5 t -> refuse.
2. ~770 qualify --phase site_autonomy sends `dispersion_seed`, but flight-vm.txt section 4.2 documents the autonomy stand field as `seed` (verify the exact text and quote it in a comment). Use the documented field per phase. Also: if the stand POST returns a 4xx (definitely not executed / not charged), resolve the pending row as failed-not-charged so a retry does not need --requalify. Tests.
3. ~857 deploy-kit in-transit guard compares exact strings; kit id vs label aliases are missed (launch carried "compute-kit", deploy uses "kit-0001"). Resolve all aliases (id + label from the build receipt/ledger) and refuse deploy if any alias is carried by a non-terminal first_orbit mission; same alias resolution for the "kit launched twice" guard. Tests.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text: commit SHA, test count, one line per fix, proposed doc text (<= 3 lines). Under 150 words. Hard stop 30 minutes.

### Assistant · 2026-12-12T13:59:43.776Z

d7e4169 (920 tests passed after rebase; pushed to origin/main)

Fix 1: unknown kit mass now refuses unless --allow-unknown-kit-mass; mass resolves from catalog/registered blueprints, telemetry and build receipts, and a known overrun over 13.5 t still refuses.
Fix 2: qualify --phase site_autonomy sends the documented `seed` field (flight stand keeps `dispersion_seed`); a 4xx stand response resolves the pending row as failed-not-charged, so retry needs no --requalify.
Fix 3: deploy-kit and the duplicate-launch guard resolve kit id/label aliases from build receipts/ledger and refuse when any alias is carried by a non-terminal first_orbit.

Proposed docs:
- first-orbit: unknown --kit mass is refused; pass --allow-unknown-kit-mass to launch anyway.
- qualify: 4xx stand responses are not charged; retry without --requalify.
- deploy-kit: kit id and build label are interchangeable aliases.
