# SubQ fix I: deploy builds in ACR (with fallbacks)

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3Ada162414-b0c4-4cf3-9b3d-99a27bbff0a6`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T10:41:35.441Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 2

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T10:41:35.442Z

Act as the implementation sub-agent for this task.

Repo: ~/Desktop/anthropic-hack/systems-of-intelligence. Clean worktree: `git fetch && git worktree add /tmp/wt-fixi origin/main`; commit there, `git pull --rebase`, push to origin main, remove the worktree. Scope ONLY spacerace/deploy/azure.sh and the deploy paragraph of spacerace/README.md (and RUNBOOK.md's deploy step at repo root if it describes the build). Make NO Azure calls; verify with `bash -n` and by stubbing `az`/`docker` as shell functions or fake executables on PATH in a scratch run that records their argv.

Change the image build (currently lines ~39-41: local `docker build --platform linux/amd64` + `az acr login` + `docker push`) to a BUILD mode env var:
- BUILD=acr (default): `az acr build -r "$ACR" -g "$RG" -t "ground-segment:$TAG" --platform linux/amd64 .` (cloud build, no local Docker). The team's starter repo (repo root 'Proc3 - Recommended Azure Services.md') warns ACR Tasks are paused for Azure free credits, so if `az acr build` fails, stop with a clear message that lists the alternatives: BUILD=local (needs Docker), or BUILD=image IMAGE=<fully qualified image already pushed to $LOGIN_SERVER> (e.g. built and pushed from a GitHub Codespace, whose devcontainer has Docker-in-Docker: `docker build --platform linux/amd64 -t $LOGIN_SERVER/ground-segment:$TAG spacerace && az acr login -n $ACR && docker push ...`). Print that exact Codespace command in the message.
- BUILD=local: the existing docker build + az acr login + docker push path.
- BUILD=image: skip building; require IMAGE and verify it exists with `az acr repository show-tags -n $ACR --repository ground-segment` containing the tag (or skip verification if IMAGE is not in this ACR, with a warning).
IMAGE must end up as the variable the rest of the script already uses. Keep everything else unchanged (identity/AcrPull, registry, secrets via temp file, YAML patch, probes, rollout wait). Never echo secrets. Commit "feat(deploy): cloud build via az acr build by default, local/prebuilt fallbacks" + blank line + "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", push. Final message plain text (not a tool call): commit hash and the three exact invocation lines for the README.

### Assistant · 2026-12-12T10:45:02.570Z

Commit: b590b06 (b590b063cb179da3ccfada8214e552a0e42cb232), pushed to origin/main.

Three invocation lines for the README:

BUILD=acr bash deploy/azure.sh v1
BUILD=local bash deploy/azure.sh v1
BUILD=image IMAGE=<loginServer>/ground-segment:v1 bash deploy/azure.sh v1
