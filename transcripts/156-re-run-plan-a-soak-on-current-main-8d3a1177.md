# Re-run Plan A soak on current main

- Thread id: `thread:delegated-task:command%3Amcp%3Ab5ba769c-17ee-4430-8fb4-11b96d676c7c%3Adelegate-task%3A8d3a1177-1585-4d80-95c0-e36a65b6a823`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T16:40:57.431Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T16:40:57.432Z

Act as the test sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (shared checkout; another delegate is editing spacerace/strategy files. Do NOT touch, stash, reset or stage any file except SOAK.md). No real API calls; the soak uses the local fake server.

1. `git fetch origin`. Note the origin/main SHA. Run the soak against current code: `cd spacerace && uv run python scripts/soak.py --out /tmp/soak-g13d --ticks 10080 --tick-s 0.1 --sample-every 500 --plan-a`. If the working tree has uncommitted strategy edits from the other delegate that break the run, run instead in a temporary `git worktree add /tmp/soak-wt origin/main` and remove it after.
2. Append a section "G13d station soak (<sha>)" to SOAK.md with: end NEV, cash, station revenue total and per tick vs the ~$1.8k/tick model (pricing now follows P=620/(1+0.65*Q/90) after 77bcee5), failures/anomalies, wall time. Compare against the previous "G13 station soak" at 0c394f5 ($17.89M station revenue, $19.72M NEV).
3. Commit only SOAK.md (`git add SOAK.md`), `git pull --rebase origin main`, then `git push origin HEAD:main`.

Your FINAL message MUST be plain text: SHA tested, end NEV, revenue/tick, anomalies, pushed SHA. Stop after that.

### Assistant · 2026-12-12T17:06:52.000Z

SHA tested: 16a14c4d722777babc86ce831b76dbfac0cb630b (origin/main at run start; the shared checkout advanced during the 1,020.4 s run, but every soak process had already imported 16a14c4 code).

End NEV: $19,361,449.12 (rank 1 of 4), cash $20,353,807.84, credit debt $787,055.48, 15 missions done, 0 failed, 33 strategist decisions, epoch 2.

Station revenue: $17,538,401.22 total = $1,739.9/tick over 10,080 ticks ($1,751/tick counting from deployment at tick 70), about 3% below the ~$1.8k/tick model under P = 620/(1 + 0.65*Q_world/90). Previous G13 at 0c394f5 had $17.89M station revenue and $19.72M NEV; this run is $0.35M lower revenue (~2% per tick) and $0.36M lower NEV.

Anomalies: none affecting the result - readyz 200 in all 22 samples, no stall, no crash, threads 7 constant, WAL capped at 4.2 MB, SQLite growth 1.47 MB/1000 ticks, no mission failed. The only wrinkle: after the second epoch reset, stale epoch-1 proposals 13/17/21 kept being re-approved and were correctly refused ("is from stream epoch 1, current epoch is 2; use --force"), while 25/26/29/30/33 hit "resource busy"; the pending queue is not expired on an epoch change. The simultaneous RSS drop at tick 6004 in all processes is macOS page reclaim, not a leak.

Pushed SHA: 912f07b66a2a515fdcaa27e95aed968b2eaea285 (origin/main tip, also local HEAD). The G13d section is on origin/main inside fdf9ef8: my SOAK-only commit 735a15d was rebased into the concurrent delegate's push before I could rebase, so the final git pull --rebase and git push were no-ops.
