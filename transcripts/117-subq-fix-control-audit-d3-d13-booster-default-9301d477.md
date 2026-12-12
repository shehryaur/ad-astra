# SubQ fix: control audit D3-D13 + booster default

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A9301d477-e3f3-485b-a901-c3ec180f592c`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:31:07.960Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:31:07.961Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ctlaudit origin/main` (must include 9812b4f); commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ + tests (incl. flipping strict-xfail markers in tests/test_flightsw_integration.py when a defect is fixed). No docs (put proposed doc text in final message). Read FLIGHTSW_AUDIT.md (repo root) first.

Fix:
- D3 MEDIUM control/__main__.py ~361, ~197-201: `control return` uploads flight_sw/reentry.py unqualified. Add a qualification gate: refuse return unless the ledger has a successful qualification for the reentry program's source_sha (extend `qualify` with `--phase atmospheric_reentry` if the stand supports it per docs_snapshot; check /docs for the HITL stand's supported phases and quote it). If the stand cannot qualify reentry, gate with explicit `--unqualified` flag + warning instead.
- D4 MEDIUM ~356 vs ~94,97: qualify plans/flies at HOME while launch uses the assembly's actual port. Qualify must use the same launch-port resolution as first-orbit (assembly node_id), include spaceport_id in the stand body if documented, and the ledger qualification key must include the port; first-orbit only accepts a qualification for its own port.
- D5 MEDIUM ~99,115,128 -> missions.py ~376-382,453-456: program source snapshotted at enqueue, uploaded later. At upload time re-read the file; if its hash differs from the mission snapshot, refuse (mission failed with clear reason "flight_sw changed since enqueue; re-plan"), never upload stale or unqualified bytes.
- D6 LOW: restrict first-orbit --dest to shells matching flight_sw APO_TARGET_M (400 km: leo_return) unless `--allow-dest-mismatch`.
- D8 LOW ~48-49: source_sha = full sha256 of the raw file BYTES (read_bytes), not truncated, not re-encoded. Keep ledger compatibility (old 64-bit keys just won't match -> requalify; acceptable; mention).
- D9 LOW ~97,356: unknown --dest -> clean error, no traceback.
- D13 LOW missions.py ~467-474: return launch_transit sends no tof_hours though physics.txt:68 requires it for orbital launch_transit; send a computed tof_hours (1..200000) for the return.
- DEFAULT: first-orbit uploads flight_sw/booster_landing.py by default (booster recovery saves 62%); add `--no-booster-program` to opt out.
Tests for each; flip the corresponding xfails.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, one line per item, proposed RUNBOOK/CHECKLIST text (<= 6 lines). Under 250 words. Hard stop 45 minutes.

### Assistant · 2026-12-12T12:43:31.958Z

Commit: d7d18cf (rebased onto origin/main, pushed to main)
Tests: 805 passed (full suite after rebase)

D3: `control return` now requires a successful atmospheric_reentry qualification of the exact reentry source; added `qualify --phase atmospheric_reentry`.
D4: `qualify` resolves the assembly's launch port, sends `spaceport_id` and azimuth to the stand, and the ledger key includes the port; `first-orbit` only accepts its own port.
D5: enqueue stores the absolute program path and full hash; upload re-reads and refuses changed files with "flight_sw changed since enqueue; re-plan".
D6: `first-orbit --dest` must match the ascent program's 400 km shell unless `--allow-dest-mismatch`.
D8: `source_sha` is the full SHA-256 of the raw file bytes; old 64-bit keys simply requalify.
D9: unknown `--dest` prints a clean error, no traceback, in first-orbit and qualify.
D13: return `launch_transit` sends computed `tof_hours` within 1..200000.
DEFAULT: first-orbit uploads `flight_sw/booster_landing.py` by default; `--no-booster-program` opts out; demo qualifies the booster it flies.

Proposed RUNBOOK/CHECKLIST:
- Qualify the reentry program with `control qualify --phase atmospheric_reentry --yes` before `control return`.
- Requalify after any program edit or launch-port move: the key is program hash + phase + port.
- `first-orbit --dest` must match ascent.py's 400 km target unless `--allow-dest-mismatch`.
- "flight_sw changed since enqueue; re-plan" means the file changed after enqueue: re-run the mission command.
- first-orbit flies booster_landing.py by default; pass `--no-booster-program` to skip it.
