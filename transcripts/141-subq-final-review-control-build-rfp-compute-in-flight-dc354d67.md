# SubQ FINAL review: control (build/RFP/compute/in-flight)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Adc354d67-ce14-4503-b057-88c06c1412b1`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T13:33:38.114Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T13:33:38.115Z

Act as the review sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence (Python under spacerace/, uv). Do NOT edit that checkout. Clean worktree: `git -C <repo> fetch -q && git -C <repo> worktree add --detach /private/tmp/wt-final-ctl2 origin/main` (must include 231eae1 and 7cf42de); remove at the end.

Adversarial review of the NEW control-plane code since the last sign-off (8e08c66): 05736f4 (build_assembly + first-orbit --assembly), 3b72bd4 (strategy RFP + build approval kinds), 7cf42de (in_flight marker before POST), e0e1673/f84d9ac/231eae1 (compute station: blueprint register, build --packed, first-orbit --kit, deploy-kit, qualify --phase site_autonomy, site-autonomy upload/bind, policy). Docs: spacerace/docs_snapshot/ (actions.txt:126,136-137,151-152,165-168,172,182).
Money-safety invariants (prove violations with throwaway tests): every spending command (build, packed build, launch with kits, RFP bid bond, site-autonomy HITL $750, refuel) needs --yes/approval and a preview; no idempotency key resent after reset/epoch change; in_flight attempts end outcome_unknown on crash/reset; one unresolved batch company-wide; per-resource guards cover kits and newly built assemblies (no double-deploy, no launching a kit twice, no building twice for one command); the 13.5 t kit preflight cannot be bypassed by unknown mass (fail closed or explicit flag); site autonomy is hash-pinned and the HITL $750 is never paid twice for the same hash; strategist build/RFP kinds are approval-only and validated. Also check request bodies match the documented field names exactly (kits list shape, packed/label, set_policy fields, upload_site_autonomy {name, source}). Run full suite.

IMPORTANT: FINAL message MUST be plain text even if out of time: `VERDICT CLEAN` or `VERDICT DEFECTS`, defects ranked file:line, severity, scenario, minimal fix. Under 400 words. Hard stop 45 minutes. No network.
