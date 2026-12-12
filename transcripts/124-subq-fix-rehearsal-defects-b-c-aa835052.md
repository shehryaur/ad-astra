# SubQ fix: rehearsal defects B + C

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Aaa835052-959a-4bf2-be17-d90112099cb5`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:44:03.083Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:44:03.084Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-bc origin/main` (must include d7d18cf); commit there, `git pull --rebase origin main`, full suite green (`cd spacerace && uv sync -q && timeout 900 uv run pytest -q`; test_demo startup flake may be rerun once), `git push origin HEAD:main`, remove the worktree. Scope: spacerace/control/ + tests. No docs (proposed doc text in final message).

From the fresh-clone rehearsal (REHEARSAL2.md):
B: a re-planned first-orbit (new mission id after a failed one) re-buys and re-loads the full propellant load (~$196k) even though the assembly's tanks already hold it. Fix: before buying, read the assembly's current propellant per tank (telemetry/state in worldview) and buy/load only the shortfall to the target load (never exceeding documented tank capacities); if already full, skip the buy+load steps. Keep fail-closed semantics; if tank state is unknown/stale, fall back to current behaviour but log it. Tests: full tanks -> zero buys; partial -> shortfall only; unknown -> full buy.
C: `control relocate` preview does not warn when the assembly is not at --from (e.g. in orbit or at another port), and it would enqueue a doomed transfer with --yes. Fix: resolve the assembly's current node; if it differs from --from (or is not an Earth spaceport / is in transit), refuse with a clear message (both preview and --yes). Also the preview showed "distance unknown / fee unknown" on the fake catalog: when unknown, say why and still refuse --yes unless --allow-unknown-fee. Tests for both.
No network. Commit message ends with:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

IMPORTANT: FINAL message MUST be plain text even if out of time: commit SHA, test count, one line per item, proposed doc text (<= 3 lines). Under 150 words. Hard stop 30 minutes.

### Assistant · 2026-12-12T12:58:07.387Z

Commit: 8e08c66813232f65b38a59066e9100affc226775 (pushed to main)
Tests: 820 passed (full suite, post-rebase)

B: first-orbit now reads per-tank propellant from the assembly record and buys/loads only the shortfall, capped at documented tank capacity; full tanks skip buy+load, unknown/stale state keeps the full load and logs why.
C: relocate resolves the assembly node and refuses (preview and --yes) when it is not at --from, not an Earth spaceport, or in transit; unknown distance/fee now says why and --yes refuses unless --allow-unknown-fee.

Proposed doc text:
Re-planning a first-orbit after a failure reuses propellant already in the tanks: it buys and loads only the shortfall, and skips both when full.
`control relocate` refuses when the assembly is not at `--from` (or is in orbit/in transit); an unknown fee needs `--allow-unknown-fee`.
