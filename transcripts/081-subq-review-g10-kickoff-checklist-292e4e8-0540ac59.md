# SubQ review: G10 kickoff/CHECKLIST (292e4e8)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A0540ac59-823a-49b7-bc0a-5b16c2c35d84`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T11:29:23.122Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T11:29:23.123Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-g10 origin/main` (must include 292e4e8); remove at the end.

Adversarial review of commit 292e4e8 (good-skiff's G10 dress-rehearsal fixes): scripts/kickoff.sh, spacerace/tools/catalog_check.py, RUNBOOK.md, CHECKLIST.md (`git show 292e4e8 --stat` first). This is the operator's script for the 10:30 match start: register (passcode, one-shot, token saved to spacerace/.spacerace_token 0600), catalog + whoami, catalog_check, VM lint, HITL qualify (paid, $750/$2000, needs --yes), first orbit, start supervisor. Exit codes of catalog_check: 0 pass / 1 DIFF / 2 unusable / 3 critical MISSING.

Check: (a) the token-origin guard (runs/token_api_url) cannot be bypassed and never prints the token; mismatch stops at step 1 with a correct fix command; (b) dry run makes no paid or state-changing calls; (c) every paid step requires explicit confirmation and is never re-run on a script re-run (idempotent resume: what happens if the operator re-runs kickoff after a failure at each step?); (d) set -euo pipefail / quoting / paths with spaces; (e) the "How to decide" guidance is correct (max_q DIFF and fairing mass MISSING only safe; stage/propellant/fuel/shell DIFF not); (f) CHECKLIST commands actually exist with the right flags (run each `--help`; verify subcommand names in control/__main__.py, supervisor, strategy); (g) the Azure handover text is consistent with deploy/azure.sh and with the planned `python -m supervisor snapshot` + `deploy/azure.sh seed-db` (may not exist yet; flag placeholders only); (h) RUNBOOK and CHECKLIST don't contradict each other. Run kickoff.sh against the fakeserver in dry-run and a full run in the worktree (no real network). Run the full suite.

FINAL message MUST be plain text: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, then defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Finish within 35 minutes. No real network/Anthropic/Azure; never print tokens.

### Assistant · 2026-12-12T11:38:31.628Z

VERDICT DEFECTS

1. spacerace/scripts/kickoff.sh:141 [HIGH] When no --home is known (dry run before register), HOME_ARGS is empty; on bash 3.2 (macOS default) with set -u, `"${HOME_ARGS[@]}"` aborts with "HOME_ARGS[@]: unbound variable", so the advertised pre-register dry run dies at step 5. Reproduced: full suite 1 failed, 508 passed (test_kickoff.py::test_missing_credentials_stop_and_dry_run_previews_before_register). Fix: if/else the catalog_check call (or use `set --`), never expand an empty array.

2. kickoff.sh:168-177 [HIGH] Step 7 always runs the paid qualify. Re-running kickoff after a failure at step 8 or 9 charges $2,000 again (fakeserver cash 3,998,000 -> 3,996,000 on the rerun; with --yes it is silent, declining exits). Fix: in control/__main__.py:151 skip when ledger.qualified(source_sha, booster_sha, blueprint) is true, or add --skip-qualify.

3. kickoff.sh:63 [MEDIUM] Raw string compare: a trailing slash ("...:18765/" vs stored "...:18765") stops at step 1 and tells the operator to move away a valid token. Reproduced. Fix: normalize `${SPACERACE_API_URL%/}` when writing and comparing. Related: the guard is skipped when SPACERACE_API_TOKEN is exported, so CHECKLIST.md:8 ("A rehearsal token makes kickoff stop") is false in that case (reproduced, rc 0). Fix: apply the check when the env token equals the saved file token, or qualify the claim.

4. RUNBOOK.md:29-36 [MEDIUM] The rehearsal recipe cannot work: fakeserver has no --passcode flag (fakeserver/__main__.py:16-19) and no /v1/register (register returns HTTP 404). Both reproduced. Fix: use `SPACERACE_API_TOKEN=REDACTED` and drop --passcode, or add register to the fake server.

5. RUNBOOK.md:98-100 [MEDIUM] The placeholder commands are hazardous today: `python -m supervisor snapshot` ignores argv and starts a full supervisor (second loop/ingestor), and `deploy/azure.sh seed-db` treats seed-db as an image tag and deploys. Fix: mark them "do not run until they land" and have supervisor reject unknown args.

6. RUNBOOK.md:94 vs CHECKLIST.md:43 [LOW] CHECKLIST points to a RUNBOOK heading "Laptop to Azure handover" that does not exist (it is "Handover from the laptop"). Also RUNBOOK.md:79 says the Azure trial passed while deploy/azure.sh:21 still says "NOT yet run against Azure". Fix: align the heading and the status.

7. CHECKLIST.md:30 [LOW] Expected `added first-orbit-1: ... az=44.96 (Cape Canaveral)`, but control/__main__.py:115-119 never prints "(Cape Canaveral)". Fix: quote the real line.

8. kickoff.sh:65,202 [LOW] Printed fix/stop commands interpolate `$TOKEN_URL_FILE` / `$RUNS_DIR` unquoted; with a runs dir containing a space the suggested `rm`/`kill` break (paths with spaces otherwise work). Fix: quote them in the messages.

The token was not printed in any path I exercised.
