# SubQ re-review: control d7e4169 + 8228db8

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A64d8353d-b8d7-4638-b3ae-82258e71be0b`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T14:03:23.139Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 6

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T14:03:23.139Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-ctl-rr4 origin/main`; remove at the end.

Focused re-review (25 min) of control changes: d7e4169 (kit mass fail-closed + --allow-unknown-kit-mass; site_autonomy stand sends `seed` per flight-vm.txt 4.2 and 4xx resolves pending as not charged; kit id/label alias resolution in deploy-kit and duplicate-launch guards) and 8228db8 (`--ascent-program` on first-orbit and qualify; RTLS pairing ascent_rtls.py + booster_rtls.py). Check: (1) 4xx-as-not-charged is safe: which 4xx can the server return AFTER charging (409 conflict on an executed idempotency key? 429?) — 429 must stay retryable-uncertain, only definite validation rejections (400/404/422) are not-charged; quote docs; (2) the qualification key includes the ascent program hash so qualify/first-orbit with different --ascent-program never match; default paths unchanged so kickoff still works; (3) alias resolution can't wrongly block an unrelated kit or miss a kit after a reset; (4) mass resolution can't read a wrong (lighter) mass from a different kit/blueprint. Throwaway tests to prove issues; full suite once.

IMPORTANT: Write your FINAL message as plain text BEFORE the time limit, even if incomplete: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 250 words. Hard stop 30 minutes. No network.

### Assistant · 2026-12-12T14:03:23.674Z

I'll start by setting up the clean worktree and examining the commits under review.

### Assistant · 2026-12-12T14:03:29.464Z

Worktree ready at `/private/tmp/wt-ctl-rr4` (origin/main = d7e4169). Now let me examine the diffs.

### Assistant · 2026-12-12T14:08:52.914Z

Now let me write throwaway tests to probe the suspicious paths.

### Assistant · 2026-12-12T14:10:21.261Z

All probes confirmed. Now the full suite once (removing the throwaway file first).

### Assistant · 2026-12-12T14:12:44.329Z

VERDICT DEFECTS

1. `spacerace/control/__main__.py:1008` — **high**. Every 4xx resolves the write-ahead qualification row as "not charged". Proven: with a 429, 408, 409 or 402 the pending row is cleared and a plain retry reaches the stand again; only 503 keeps it. flight-vm.txt 4.3 only proves $0 for the listed rejections (400 validation/compile), protocol.txt:49 classes 429 as retryable, and protocol.txt:50 says metered stand POSTs must never be blindly retried (double-charge). A 408/409 can arrive after the server received the request. **Fix:** `if exc.status in (400, 404, 422):` and keep 429/408/409/402 pending.

2. `__main__.py:478-521` (`_kit_alias_groups`/`_kit_aliases`) — **medium**. Groups are merged transitively by shared label, so two distinct kits with the same label become one identity. Proven: kit-0001 in transit blocks launching/deploying kit-0002; `_canonical_kit_id("compute-kit")` returns kit-0001, so deploy-kit can deploy the wrong kit; `_kit_mass_t("kit-0002")` returned 2.0 t from kit-0001's light blueprint instead of its own 40.0 t, so the preflight passes a real overrun. **Fix:** never merge two different kit-* ids; treat an ambiguous alias as an error.

3. `__main__.py:640-646` (`_blueprint_mass_t`) — **medium-low**. When modules exist but cannot all be resolved, their mass is silently dropped while stage mass keeps `known=True`: a kit with 1.0 t stage mass and four unknown engines resolves to 1.0 t and passes the 13.5 t preflight. **Fix:** unresolved modules → return None.

4. `__main__.py:523` / `_mission_rows` — **low-medium**. Missions from before a server reset are not filtered by `view.reset_generation`/`reset_tick`, so a stale in-transit first_orbit blocks a new kit indefinitely after a reset.

Ascent-program keying (item 2) is clean: defaults unchanged, hash is the ledger key, full suite 920 passed.
