# SubQ final review: supervisor + handover e2e

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Afcf4cb49-ad07-4cbd-8fce-8afbbe662e5e`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T12:13:11.777Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T12:13:11.778Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-final-sup origin/main` (must include 1df8273); remove at the end.

Final sign-off review of spacerace/supervisor/ AND the laptop->Azure handover flow, as an operator would run it (RUNBOOK.md "Laptop→Azure handover" + CHECKLIST.md). Recent commits: fe89fa2 (lease/backup/readiness), d8ca973 (SIGTERM graceful shutdown + restored_from_backup marker in /status), 1df8273 (backup lock, freshness guard, unreadable lease), 8347d16 + 7435f09 (snapshot + deploy/azure.sh seed-db --scale-to-zero, fail-closed).

Do an END-TO-END simulation locally (no Azure, no network beyond localhost): run fakeserver; run supervisor (laptop role) with a lease dir; fly first-orbit (control) on the fake; SIGTERM the supervisor; `python -m supervisor snapshot`; simulate the share as a local dir: place the snapshot as the backup file the app would restore from (mimic seed-db with a fake `az` that copies files, or copy manually following exactly what azure.sh does); start a second supervisor ("Azure role") with an EMPTY local db path and SPACERACE_BACKUP_PATH pointing at the fake share + its own lease dir on the share; verify: /status components.store.restored_from_backup shows a restore, same stream epoch and mission count, first-orbit not re-flown, no key resent (fakeserver action log), leader acquired within the documented time, backups resume to the share and never overwrite with an emptier store, /readyz 200. Then kill -9 the Azure supervisor and start a third: it must restore from the latest backup and continue. Report timings.
Also check the RUNBOOK/CHECKLIST commands match the real flags (`--help`).
Run the full suite.

IMPORTANT: FINAL message MUST be plain text even if out of time: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, e2e step table with timings, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Hard stop 45 minutes.

### Assistant · 2026-12-12T12:28:41.833Z

VERDICT DEFECTS

E2E handover simulation (real fakeserver, supervisor, control CLI, azure.sh + fake az; no Azure/network):
step                                             result   time
laptop supervisor up / telemetry                 pass      0.3s
qualify (HITL)                                   pass      0.1s
first-orbit enqueue                              pass      0.1s
first orbit flown (mission done)                  pass      8.6s
SIGTERM graceful stop (lease released, rc=0)      pass      0.5s
python -m supervisor snapshot (epoch 0, seq 44)  pass      0.1s
azure.sh seed-db --scale-to-zero (pre-seed kept)  pass      0.3s
Azure-role supervisor leader                     pass      2.3s
Azure /readyz 200                                pass      0.0s
restore marker: missions 1, epoch 0, seq 44      pass
no action re-sent, no launch re-flown             pass
backups resume to share                          pass      5.2s
kill -9                                          pass      0.0s
third supervisor leader (lease TTL wait)          pass     40.0s
third /readyz 200, restore, same epoch/missions   pass      0.0s
third backups resume, share counts never drop     pass
third SIGTERM                                    pass      0.4s
40s is expected after kill -9: expired lease (~28s left) + 10s stability window + 1s confirm + jitter; RUNBOOK only promises no 30s wait after SIGTERM.

DEFECT 1 (Medium) spacerace/supervisor/__main__.py:1556 (final_backup), called at :1596
Scenario: a leader has a stale local store while the share is newer. The periodic path correctly refuses (line 918, detail "share has newer data; not backing up"), but on graceful SIGTERM final_backup bypasses that guard and overwrites the newer share. Demonstrated: share (epoch 0, seq 255, 255 packets) became (0, 44, 44 packets) after SIGTERM. Silent loss of stream/ledger rows.
Minimal fix: in final_backup, after the _store_has_data check, return early when os.path.exists(backup_path) and _share_ahead_of(backup_path, db_path) (log "final backup skipped: share has newer data").

Suite: 711 passed in 84.9s (uv, detached origin/main worktree).
RUNBOOK/CHECKLIST flags match --help: snapshot --db/--out/--lease-dir; seed-db --force/--scale-to-zero/--dry-run; first-orbit --dest; qualify --yes. runs/supervisor.pid is written by scripts/kickoff.sh.
