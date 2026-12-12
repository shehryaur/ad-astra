# SubQ T10b: RTLS ascent variant

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A209b16ca-95ed-4a60-a4b4-a73d03f161ec`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:43:27.428Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:43:27.429Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-t10b origin/main` (includes 8531cb2 t10-rtls merge); commit, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo flake may be rerun once), `git push origin HEAD:main`, remove worktree. Scope: spacerace/flight_sw/ascent_rtls.py (new), spacerace/harness/ (sweep pairing + RTLS.md), spacerace/control/ ONLY to add a `--ascent-program <path>` option to first-orbit and qualify (default flight_sw/ascent.py; qualification key already includes program hash), tests. Do NOT change flight_sw/ascent.py, booster_landing.py, booster_rtls.py.

Context: flight_sw/booster_rtls.py (boostback to the pad) needs >= 60 t S1 propellant at separation; the shipped ascent separates at 53.9-55.0 t, so RTLS lands 0/20 at Cape 0 t and Kourou 0/8 t. With 60 t seeded, all of Cape/Kourou 0/8/13.5 t are 20/20 orbit AND landing (S2 margin ~0.5 t lower).
Build flight_sw/ascent_rtls.py = ascent.py with the staging reserve set to 60 t (same logic otherwise). Make `uv run python -m harness.sweep --recovery rtls` pair ascent_rtls.py automatically. Verify 20 seeds Cape + Kourou az90 at 0/8/13.5 t: orbit 20/20 AND RTLS 20/20 (pad <= 1.5 km, TD <= 3.5 m/s, Q <= 72 kPa, <= 14.5 g); report min S2 at SECO. lint_vm + vm_budget + return-key contract for the new file. Add control `first-orbit --ascent-program` / `qualify --ascent-program` (both must use the same file for the qualification key to match) + a test that RTLS pairing (ascent_rtls + booster_rtls) qualifies and flies on the fake. Update harness/RTLS.md with the operator command line.
Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, the 6-row RTLS table, operator command. Under 200 words. Hard stop 45 minutes. No network.

### Assistant · 2026-12-12T13:54:50.179Z

Commit: 8228db8 (pushed to origin/main, worktree removed)

Tests: 910 passed (full suite, after rebase)

RTLS verification, 20 seeds, Cape/Kourou az 90 (orbit and landing both 20/20; pad <= 1.5 km, TD <= 3.5 m/s, Q <= 72 kPa, load <= 14.5 g all hold):

| Site | Payload | Orbit | RTLS | Max Q kPa | Max g | TD m/s | Min S2 t |
|---|---|---|---|---|---|---|---|
| Cape | 0 t | 20/20 | 20/20 | 51.9 | 11.6 | 2.4 | 16.7 |
| Cape | 8 t | 20/20 | 20/20 | 51.9 | 11.6 | 2.5 | 10.6 |
| Cape | 13.5 t | 20/20 | 20/20 | 51.9 | 11.6 | 2.4 | 6.6 |
| Kourou | 0 t | 20/20 | 20/20 | 51.9 | 11.6 | 2.5 | 17.9 |
| Kourou | 8 t | 20/20 | 20/20 | 51.9 | 11.5 | 2.4 | 11.8 |
| Kourou | 13.5 t | 20/20 | 20/20 | 51.9 | 10.9 | 2.3 | 7.8 |

Operator command (same ascent file in both, so the qualification key matches):

uv run python -m control qualify --yes --ascent-program flight_sw/ascent_rtls.py --booster-program flight_sw/booster_rtls.py

uv run python -m control first-orbit --ascent-program flight_sw/ascent_rtls.py --booster-program flight_sw/booster_rtls.py --booster-program-name booster_rtls_v1
