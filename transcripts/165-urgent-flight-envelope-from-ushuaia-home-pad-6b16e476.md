# URGENT: flight envelope from Ushuaia home pad

- Thread id: `thread:delegated-task:command%3Amcp%3A2e020a4f-4c92-41d9-8006-0c089ea5fbaf%3Adelegate-task%3A6b16e476-9eaa-42d7-b51f-ca9e86d625fb`
- Relationship: subagent of [000-orchestrator-anthropic-hack.md](000-orchestrator-anthropic-hack.md)
- Created: 2026-12-12T18:06:25.869Z
- Provider/model: pi / subq/subq-savant-latest
- Messages: 3

---

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:06:25.870Z

Act as the test sub-agent for this task.

URGENT, report within 20 minutes; speed over polish. Repo: ~/Desktop/anthropic-hack/systems-of-intelligence, package spacerace/ (uv run). Pull origin main first. No network/API calls.

Fact: our live home spaceport is Tierra del Fuego Austral, Ushuaia, at latitude -54.8 deg, allowed launch azimuth 80-200 deg, 70% clear weather, 13% cheaper propellant. All our flight software (flight_sw/ascent.py, ascent_rtls.py, booster_rtls.py, booster_landing.py) and harness/sweep.py were validated only at Cape/Kourou-type latitudes. Look up the exact longitude/altitude in spacerace/docs_snapshot or the catalog fixtures if present (otherwise lon ~ -68.3).

Questions to answer with the RK4 twin / harness sweep (add Ushuaia as a site if the sweep has a site list; don't break existing sites):
1. Can the Starter Lifter put the compute kit (harness/blueprints/compute_v1.json, 11.35 t) into the 400 km orbit from Ushuaia at an allowed azimuth (try 80, 90, 100, 110, 180), with RTLS recovery (default) AND with ASDS, 20 seeds each? Report the orbit success rate, min periapsis, Stage-2 propellant left, max Q (limit 54 kPa ascent / 72 kPa booster descent), max g, RTLS pad error and landing fuel.
2. What is the max payload to orbit from Ushuaia for RTLS, for ASDS, and for an expendable booster?
3. Does control's first-orbit / launch path pass an azimuth or inclination that's valid for Ushuaia (80-200)? Check spacerace/control/missions.py and flight_sw for hardcoded azimuth 90 or Cape assumptions, and the dest/inclination checks (--allow-dest-mismatch).
4. Recommendation: which azimuth and recovery mode to fly the kit, and whether we must drop to ASDS or expendable to carry 11.35 t.
If a SMALL change (an azimuth constant, a site table entry) makes it work and the sweep proves it, commit it (explicit paths only: flight_sw/, harness/, control/missions.py and their tests), `git pull --rebase origin main && git push origin HEAD:main`. Otherwise just report.

Your FINAL message MUST be plain text: the numbers table, the recommendation, and the pushed SHA or "no code change". Stop after that.

### Message from an agent (task brief / Murmur / tool) · 2026-12-12T18:08:19.570Z

CORRECTION from the live server: the home spaceport is NOT Ushuaia. whoami says home_spaceport_id = earth_alice_springs. The live catalog says: MacDonnell Arid Spaceport, lat -23.7, lon 133.88, elevation 1240 m, min_azimuth 35, max_azimuth 190, clear weather 0.93, propellant_cost_mult 0.96, manufacturing 0.97. The full live catalog is saved at /private/tmp/claude-501/-Users-user-Desktop-anthropic-hack/82b40bc6-8e8e-4b80-9d06-c61a754bf8be/scratchpad/catalog_live.json (read it for the Starter Lifter stage/fairing data too, and diff those against our constants, e.g. max_q, fairing mass, stage masses/Isp/thrust). Redo the same questions for Alice Springs at az 90 (east, within 35-190): the kit to the 400 km orbit, RTLS and ASDS, 20 seeds. Ushuaia is now low priority, skip it. Report any catalog-vs-constants differences you find.

### Assistant · 2026-12-12T18:15:14.140Z

Alice Springs (MacDonnell Arid Spaceport) results, Starter Lifter, RK4 twin, 20 seeds, az 90. Elevation rows: harness sweep is elev 0; the 1240 m rows add the catalog elevation (the sweep has no elevation input). No network/API calls.

Q1 - compute kit 11.35 t to the 400 km orbit

mode  elev   orbit  booster  zone     min peri  S2 left  Q ascent  Q booster  max g  touchdown  RTLS pad err  RTLS landing fuel
RTLS    0    20/20   20/20   rtls 20   161.0 km   8.61 t   24.8 kPa   66.5 kPa   11.6    1.8 m/s       7 m          3.24 t
ASDS    0    20/20   20/20   asds 20   160.4 km   8.99 t   24.8 kPa   52.1 kPa   11.6    2.7 m/s       n/a          n/a
RTLS  1240   20/20   20/20   rtls 20   162.3 km   8.94 t   21.7 kPa   66.4 kPa   11.6    1.8 m/s       9 m          2.88 t
ASDS  1240   20/20   20/20   asds 20   161.2 km   9.38 t   21.7 kPa   52.1 kPa   11.6    2.7 m/s       n/a          n/a

Limits: ascent 54 kPa (vehicle max_q 52, fairing 50), booster descent 72 kPa. All pass, with booster-descent margin the only tight one for RTLS (66.5/72). The insertion orbit is 400 km apoapsis with ~160 km periapsis, above the 145 km server floor.

Q2 - max payload with 20/20 orbit success

mode        elev 0   elev 1240
RTLS        23.03 t   23.54 t
ASDS        23.71 t   24.18 t
expendable  31.93 t   32.64 t   (booster discarded, Stage 1 reserve 0)

Q3 - azimuth / inclination validity
- flight_sw has no azimuth or inclination input at all; control/missions.py takes launch_azimuth_deg as a parameter and control computes it from the catalog port via astro.choose_azimuth. No hardcoded az 90 or Cape assumption in the launch path.
- Alice Springs corridor is 35-190, so every chosen azimuth is legal: leo_equatorial 90.00, leo_return 42.67, leo_freeflyer 73.69, sso_polar 188.31.
- Inclination: from lat -23.7 the minimum achievable inclination is 23.7 deg. leo_return (51.64) and leo_freeflyer (28.5) and sso_polar (97.6) are reached exactly; leo_equatorial (2.5) is NOT reachable directly (best is az 90 at inc 23.70, ~2821 m/s plane-change penalty).
- --allow-dest-mismatch only bypasses the altitude check against APO_TARGET_M (100 km tolerance); it does not bypass inclination. leo_return/leo_equatorial (407 km) pass it; leo_freeflyer (567 km) and sso_polar (627 km) need the flag.

Q4 - recommendation
Fly the 11.35 t kit with RTLS. It is 20/20, pad error under 10 m, ~3 t landing fuel, and RTLS max payload is 23 t, so there is no reason to drop to ASDS or expendable for 11.35 t. Use az 90 for the tested due-east case, but for the real destination use the planner's pick: 42.67 for leo_return, 73.69 for leo_freeflyer, 188.31 for sso_polar. Do not target leo_equatorial from Alice Springs. ASDS is only the fallback if the 66.5 kPa booster-descent Q (7.6% below the 72 kPa limit) is considered too thin; it gives 52.1 kPa and slightly more Stage-2 margin but loses the booster.

Catalog vs constants
- The live catalog has 50 spaceports; our runs/catalog.json fixture has only Cape Canaveral. Alice Springs: lat -23.7, lon 133.88, elev 1240 m, corridor 35-190, clear 0.93, propellant 0.96, manufacturing 0.97. (Ushuaia is also in the live catalog: -54.801, -68.303, elev 26 m, corridor 80-200; skipped as instructed.)
- No Starter Lifter stage/fairing record is in the live catalog (no "lifter", "fairing", or "max_q" entries), so stage masses, Isp, thrust, fairing mass and max_q cannot be diffed against it; our values still come from the quickstart/PHYSICS_SPEC (Stage 1 410 t methalox, 9x890 kN; Stage 2 110 t hydrolox, 2x580 kN; fairing 0.9 t; max_q 52 kPa).
- Live Earth shell nodes match astro/catalog.py EARTH_SHELLS exactly: 6778/2.5, 6778/51.64, 6938/28.5, 6998/97.6, 26578/55, 42164/0.2.
- Harness site coordinates are slightly rounded vs live: Cape 28.57 vs 28.573, Kourou 5.24 vs 5.236, Vandenberg 34.7 vs 34.742; the harness also ignores elevation (14/14/112 m; Alice Springs 1240 m). Elevation 1240 m lowers ascent Q and improves Stage-2 margin as shown above.
- Vehicle max_q 52 kPa and fairing 50 kPa are conservative against the stated 54 kPa ascent limit.

No code change (nothing needed: the site comes from the live catalog at runtime and the sweep is site-generic).
