# SubQ re-review 2: integration + flight_sw

- Thread id: `thread:delegated-task:command%3Amcp%3Afbb3f261-1204-4767-bf1a-ffe38a8a318e%3Adelegate-task%3A6edc1749-aa28-40fa-bf9c-9136329cbd19`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T09:02:15.218Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 1

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T09:02:15.219Z

Act as the review sub-agent for this task.

Review only; do not edit repo files (scratch in /tmp is fine). Repo: ~/Desktop/anthropic-hack/systems-of-intelligence at commit fc4ffe1 or later (git pull first if newer exists). Match day is today; the server goes live at 10:30. Official specs as plain text in /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/crawl/new/ : docs_flight-vm.body.txt, docs_actions.body.txt, docs_protocol.body.txt, quickstart.body.txt, docs_physics.body.txt (read fully).

A prior review flagged, and the owners say they fixed in 3cc786a: flight programs using math.sqrt/math.atan2 instead of the bare VM builtins, tuple returns/unpacking, websockets max_size, a weak lint_vm.py, SECO latch/apo bound. Verify each fix in spacerace/flight_sw/ascent.py, spacerace/flight_sw/booster_landing.py, spacerace/tools/lint_vm.py and spacerace/ingestor/transport.py against the VM grammar (only the listed builtins, types and statements; 4,000 ops/step; 24,576 B; mem 65,536 B; 'is' forbidden; augmented //= %= **= forbidden). Write adversarial snippets and confirm lint_vm rejects them. Then re-verify end to end that every action spacerace/control/ sends matches docs_actions field names exactly (deny_unknown_fields), that control's telemetry/receipt/flight_playback reads match docs_protocol, and that `python -m control first-orbit` would produce a corridor-valid azimuth from a realistic /v1/catalog shape. Also check booster_landing.py command keys/ranges for phase booster_landing (pitch -180..180, throttle 0 or 0.32..1, explicit retrograde pitch).

Report: ranked concrete mismatches (file:line, doc quote, fix), anything still likely to fail on first contact with the live server, and what was verified clean. Terse.
