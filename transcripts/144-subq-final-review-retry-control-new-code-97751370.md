# SubQ FINAL review (retry): control new code

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A97751370-f110-4004-9f28-d4cbbcbb4eaf`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:41:07.771Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:41:07.772Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> worktree remove --force /private/tmp/wt-final-ctl2 2>/dev/null; git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-final-ctl3 origin/main`; remove at the end.

Focused review (limit yourself to the TOP 5 risks below, ~25 minutes of probing) of new control code: 05736f4 (build_assembly), 3b72bd4 (strategy RFP/build approval kinds), 7cf42de (in_flight marker), e0e1673/f84d9ac/231eae1 (compute: blueprint register, build --packed, first-orbit --kit, deploy-kit, qualify --phase site_autonomy, site-autonomy, policy). Docs spacerace/docs_snapshot/actions.txt:126,136-137,151-152,165-168,172,182.
Top 5: (1) every spending command requires --yes/approval with a preview (build, packed build, launch with kits, RFP bond, $750 site-autonomy stand); (2) request bodies match documented field names exactly (kits list shape, packed/label, set_policy, upload_site_autonomy {name, source}, bind_site_autonomy {assembly_id, program_id}, deploy_kit {kit_id}); (3) no double action: kit launched twice, kit deployed twice, same build command building twice, $750 stand paid twice for one hash; (4) the 13.5 t kit preflight fails closed when kit mass is unknown (or requires an explicit flag); (5) in_flight marker interplay with the new missions (crash mid-POST -> outcome_unknown, resource held).
Write throwaway tests to prove violations. Run the full suite once.

IMPORTANT: Write your FINAL message as plain text (not a tool call) BEFORE the time limit, even if incomplete: first line `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 300 words. Hard stop 35 minutes. No network.

### Assistant · 2026-12-12T13:47:32.820Z

VERDICT DEFECTS

1. control/__main__.py:516 - medium. Scenario: `first-orbit --kit` where kit mass is unknown (registered blueprint, or a label the catalog doesn't list) only logs a warning and launches; a kit far over the 13.5 t LEO class is never stopped. Probe: `_kit_mass_preflight(..., ["kit-unknown"])` returns True. Minimal fix: return False for unknown mass unless a new explicit `--allow-unknown-kit-mass` flag is passed.

2. control/__main__.py:770 - medium-low. Scenario: `qualify --phase site_autonomy --seed 7 --yes` sends `dispersion_seed`, but flight-vm.txt 4.2 documents the autonomy stand field as `seed`. The server rejects the unknown field (400, $0), and the kept pending row then blocks a retry without `--requalify`. Probe captures `{'code','scenario','ticks','dispersion_seed'}`. Minimal fix: `body["seed" if phase == AUTONOMY_PHASE else "dispersion_seed"] = args.seed`.

3. control/__main__.py:857 - medium-low. Scenario: the launch listed the kit by label (`compute-kit`) and deploy-kit uses the id (`kit-0001`); the in-transit guard compares the exact string, misses it, and enqueues the deploy while the kit is still on the launch. If the deploy executes before the launch batch, the kit is unpacked at the pad and the launch flies without it (or fails after buying fuel). Probe: deploy-kit accepts `--kit kit-0001` while a first_orbit carries `["compute-kit"]`. Minimal fix: resolve the kit's id/label aliases from the build receipt and refuse if any alias is carried by a non-terminal first_orbit.

Note: first-orbit (with or without kits) still has no `--yes`; that predates these commits.

Checked clean: build/qualify/relocate gate on `--yes` with a cost preview; RFP bond preview is 10%; the $750 pending index is race-safe (COALESCE, IntegrityError handled); crash mid-POST leaves in_flight and resolves to outcome_unknown with the resource held. Full suite: 896 passed, exit 0.
