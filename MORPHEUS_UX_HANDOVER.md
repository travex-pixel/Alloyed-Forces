# MORPHEUS: UX handover, technical discovery and pre-deployment audit

**Status:** discovery and audit only. No application code was changed, nothing was redeployed, and no new design work was started.
**Audited build:** `showcase/` at commit `538d2d1`, branch `claude/laughing-edison-vbuy3y` of `travex-pixel/Alloyed-Forces`, served as the static export (`showcase/out`).
**Audit date:** 7 December 2026.
**Audience for this file:** the independent external reviewer who will set the creative and implementation direction.

---

## How to read this document

Every claim carries one of these markers.

| Marker | Meaning |
|---|---|
| **[Browser]** | Verified by driving the built site in headless Chromium with Playwright (software WebGL, SwiftShader), with a screenshot or log line as evidence |
| **[Source]** | Read in source code or data files but not exercised in a browser |
| **[Record]** | Stated in a committed document, data file or git history |
| **[Unverified]** | Stated by the user or inferred; no record found. Must be confirmed before it is shown to anyone |
| **[Inference]** | The auditor's interpretation of the evidence |

**Paths used below**

| Name in this file | Location |
|---|---|
| Current site | `showcase/` in this repo (`travex-pixel/Alloyed-Forces`) |
| Team repo | `blakeim2000/alloyed-forces` (local clone `/home/user/reference/blakeim2000`, `main` at `4a6b3c9`, plus branches `feature/landingPage` and `feat/alloy-workspaces-deploy`) |
| Team repo, older snapshot | `arfintr/…` (local clone `/home/user/reference/arfintr`, `main` at `b3e1f7c`); a subset of the team repo, nothing unique |
| Simulation work | the root of this repo (`sim/`, `docs/antioch-study/`, `video/`) |
| Organisers' starter kit | `antioch-robotics/alloy-hackathon` (local clone) |

Screenshots are in [`audit-screenshots/`](audit-screenshots/); section 16 indexes them.

---

## 0. Executive summary: the twelve findings that matter most

1. **"Morpheus" is the team's own product name, chosen on hackathon day, and it comes with a strong creative idea the current site does not use.**
   - It appears in the Morpheus style guide and landing page by `one-byte-at-a-time` (branch `feature/landingPage`, commit `fedbcb1`, Sat 5 Dec 16:54 AEDT) and in `arfintr`'s V4 demo (commit `4a6b3c9`, Sun 6 Dec 00:30 AEDT, **after** the hackathon day). [Record]
   - The idea: *"Morpheus — Synchronise with Reality. Blue is what you've been told. Red is what is real."* Blue is the robot as designed (CAD, datasheets, docs); red is the robot as it actually is (photos, detections).
   - The current site is branded "Alloyed Forces" (the team name), never says "Morpheus", and uses a cyan-on-graphite palette that carries no meaning. **This is the single biggest creative opportunity:** the whole story is *as-designed versus as-built*, which is also the most familiar idea in infrastructure asset management.

2. **The competition outcome cannot be verified from any repository.**
   - The brief calls Morpheus the "winning" project. No award, judging note, certificate or announcement exists in any repo, doc or data file I could reach. [Unverified]
   - The current site deliberately shows no award (`AWARD.text` is empty in `content/story.ts`).
   - Before the site claims a win, the team must supply the award name, the category and a source.

3. **There is no official challenge brief in any repository.**
   - The organisers' starter kit is an onboarding kit for the Antioch simulator. It says *"SO-101 is optional. Hardware is not required"* and *"open-source digital twins are welcome."* [Record]
   - The cold-start framing is the team's own. Any "challenge presented to us" chapter must use the team's wording unless the official brief is supplied.

4. **What was genuinely built and run on the day is substantial, and it is real data.**
   - **Failure tree:** 27 failure modes and 9 failure chains for the SO-101 arm.
   - **Photo inspection:** a parallel, AI vision-agent harness ran over phone photos of the real arm. Run `20261205-032405`: 37 photos tagged, 35 assessed, 30 ranked findings (7 seen in photos, 8 suspected, 12 could not tell, 3 cleared).
   - **Annotated evidence:** 45 photos with 123 boxed callouts.
   - **As-built tracing:** 9 cables and 8 extra components traced onto the CAD.
   - **3D failure explorer:** per-part highlighting on the real URDF and STL files.
   - **Simulation:** a recorded study on Antioch: 36 rollouts, then 1 verification rollout. [Record]

5. **A large part of the team's original "demo" content was invented or scripted, and must never reach the new site as fact.** These come from the guided demos V2, V3 and V4. [Source]
   - "112 field reports" and "340 troubleshooting threads".
   - Live Alloy telemetry ("41 °C", "12.1 V", "1.2 k samples/s").
   - A synthetic MCAP file with sine-wave servo temperatures, and an animated "upload to Alloy" that makes no network call.
   - Four invented fleet robots.
   - The current site already excludes all of this; the new design must keep excluding it.

6. **The best original visual asset is missing from the current site: the as-built overlay.**
   - `annotations.json` holds 9 traced cable runs (13 control points for the camera USB cable alone) and 8 added components: driver board, JST junction, putty blobs and clamps.
   - The top-ranked finding, E2-1 (the unclipped camera USB cable), runs along exactly that traced camera cable.
   - This is real, photo-derived geometry. It can carry the "red pill" moment and the "trigger a fault" moment. [Source]

7. **The current site is solid engineering but reads as a polished dashboard, not a launch-grade demonstrator.**
   - At 1920 × 1080 the arm in the fault ring's centre window is about 230 px across (about 2% of the screen area). Ring labels render at about 10 px (about 8 px at 1440 × 900). [Browser + Source geometry]
   - Body text is 15 px and labels are 10–12 px: unreadable from the back of a meeting room. [Browser + Source]
   - Every scene uses the same left-copy, right-panel template.

8. **The camera does not fight the presenter in the twin scene, but the arm cannot be touched in any other scene.**
   - OrbitControls are enabled only in scene 03 (Digital twin). Everywhere else the arm is a non-interactive backdrop with director-driven camera moves. [Source]
   - A director's question during the fault map therefore needs a scene change to answer.

9. **Reliability gaps that could fail live:** [Source + Browser]
   - No error boundary. If the 3D model fails to load, the app does not fall back to the still image; that image appears only when WebGL is missing entirely. Section 12 has the browser result.
   - `?present=` with an unknown value crashes the app.
   - The Space key on a focused fault node both selects it and advances the presentation.
   - The canvas keeps rendering at 60 fps behind the full-screen Inspection scene.

10. **Accuracy issues in the current copy.** [Source]
    - The Outcome stat says "37 photos inspected"; the record says 37 tagged and 35 assessed. One of the 37 is a near-duplicate.
    - The presenter line "had vision models check every one of those photos" is therefore slightly overstated.

11. **Privacy and permission blockers for public deployment.** [Record + Browser]
    - The hero evidence crop (`E2-1_20261205_132719.jpg`) shows two bystanders' torsos, the lower edge of one face, and a third-party logo on a T-shirt.
    - 15 of the 37 source photos are tagged by the team itself as "people in background, crop before sharing".
    - No team repository has a licence, so the team's code, data and photos need each author's permission.
    - Alloy, Antioch and OpenAI names and logos are third-party marks.
    - The organisers' kit says repository access *"does not grant redistribution rights to Antioch platform software or hosted assets."*

12. **The vision models were not OpenAI models, as far as the code shows.**
    - The harness defaults to `gemini-2.5-flash` and runs inside Google's Antigravity agent host (`"flash"` / `"inherit"` model tiers). No OpenAI call exists in any repo. [Source]
    - At an "Alloy × OpenAI" hackathon, the presenter should be ready for this question. The site should name models only after the team confirms them.

**Recommendation in one line.**
- Rebuild the experience around one persistent, always-touchable 3D arm and the Morpheus idea, *"what you were told vs what is real"*.
- Use three signature moments built only from real data:
  1. **Synchronise with reality**: the CAD arm gains its traced cables and real-world additions.
  2. **Trigger a finding**: ring to arm to photo to fix.
  3. **Break the twin, not the robot**: the 36-rollout wall resolving into the one verified recovery.
- Reuse the current site's store, scene engine, data pipeline and radial map rather than starting again.

---

## 1. Project truth

### 1.1 Facts established from records

| Question | Answer | Evidence |
|---|---|---|
| Event | "Alloy Robotics × OpenAI Physical AI Hackathon", Sydney, Saturday 5 December 2026 | Team handover doc `docs/antioch-handover.md`; commit and photo timestamps (5 Dec, AEDT). The organisers' kit itself names only Alloy and Antioch. [Record] Exact official name: [Unverified] |
| Challenge presented | **No brief found.** The organisers' kit is an onboarding kit: develop robot simulations on Antioch (cloud Isaac Sim 6.0.1 / Isaac Lab), with an SO-101 asset catalogue. *"SO-101 is optional."* *"Bring your own robot: open-source digital twins are welcome."* | `antioch-robotics/alloy-hackathon/README.md` [Record] |
| Problem the team chose | The **cold start**: fleet platforms learn what goes wrong from a robot's history; a newly built robot has none, so every fault is found the hard way, on the hardware | `content/story.ts` (team description, 6 Dec); team README [Record] |
| Robot | One SO-101 follower arm (open-source, 3D-printed in turquoise PLA, six Feetech STS3215 bus servos, Waveshare bus-servo adapter, wrist camera) | `docs/ROBOT_AS_BUILT.md`, `docs/PARTS_CATALOG.md` in the team repo [Record] |
| Product name | **Morpheus**, "Synchronise with Reality": robot hardware diagnosis that compares what a robot is *supposed* to be (spec, docs, CAD) with what it *actually* is (photos, video, logs) | `docs/morpheus/MORPHEUS_STYLE_GUIDE.md` on `feature/landingPage` (5 Dec 16:54 AEDT) [Record] |
| Team | GitHub handles: `blakeim2000`, `arfintr`, `one-byte-at-a-time`, `travex-pixel`. Real names and roles are not recorded | git authorship [Record] |
| Competition outcome | Described by the user as "winning". **No record found** | [Unverified] |
| What was shown to judges | **Not recorded.** Candidates by timestamp: guided demo V3 (17:27 AEDT, 5 Dec); the Morpheus landing page (16:54); the Antioch video segment (commits ending 16:21 AEDT). V4 "Morpheus" (00:30, 6 Dec) is after the day | [Unverified] / [Inference] |

### 1.2 How the system works (as built during the hackathon)

```
PUBLIC KNOWLEDGE ("blue": what you've been told)          THE REAL ARM ("red": what is real)
  SO-ARM100 CAD (URDF + STL, Apache-2.0)                    37 phone photos (Galaxy Z Fold5, 13:27–13:57)
  STS3215 servo memory map, build guide                     + traced as-built additions (9 cables, 8 parts)
            │                                                          │
            ▼                                                          ▼
  Failure-mode tree (engineering judgement)            image_tags.json: each photo tagged with view,
  27 part-level modes · 9 system chains ·              parts, servos, components (tagging agents)
  detection methods (D-VIS, D-TEL, D-BUS …)                            │
            └─────────────────────┬──────────────────────────────────┘
                                  ▼
          harness/workflow.py (Antigravity run_workflow):
          1 parse tree → 2 tag photos → 3 one vision agent per photo, in parallel
          → 4 one validator agent cross-checks, filters false positives,
            ranks by severity × time-to-failure → 5 report_builder
                                  ▼
          inspection_report.json (run 20261205-032405): 30 ranked findings
          annotate_workflow.py → photo_annotations.json: 45 photos, 123 boxed callouts
                                  ▼
          viewer/failures.html: 3D failure explorer (URDF/STL, per-part highlight,
          severity and time-to-failure heatmaps, traced cables, evidence drawer)
                                  ▼
   one finding (P-1, a possible crack near the gripper) taken into simulation (travex-pixel):
   sim/outcome.py on Antioch → the moving jaw scaled 10 mm shorter on the stock twin
   → normal 9 mm pinch fails → 36-rollout search over 4 motion parameters
   → reward-weighted fit → verification rollout 37 delivers the part
```
[Source + Record]

**Platform hand-offs**
- **Alloy:** `apps/api/app/integrations/alloy.py` uploads a `twin_artifact.json` plus a metadata sidecar to Alloy Storage. Whether this ran against Alloy on the day is not recorded. The V3 demo's "upload to Alloy" is an animation only. [Source]
- **Antioch:** the simulation study ran on Antioch, with run IDs recorded in `docs/antioch-study/study.json`. [Record]

### 1.3 Breakthrough and opportunity [Inference, grounded in the records above]

- **The opportunity:** most predictive-maintenance tools need operating history. A new or newly assembled machine has none. Morpheus starts from what *is* known on day one: the design (CAD, datasheets, failure physics). It then checks that knowledge against what the actual machine looks like, using nothing but phone photos.
- **The technical idea:** use public design knowledge to build a structured failure-mode tree first. Then run many vision agents in parallel, one per photo, each told which failure modes and parts are visible in its photo. A validator agent reconciles them across photos.
  - The output is ranked by severity × time-to-failure.
  - Every finding is traceable to a photo, a box, a part and a mechanism.
  - The as-built differences (cables routed by hand, putty, clamps) are captured as geometry on the twin.
- **The extension:** one finding was rehearsed in simulation, so a recovery motion could be found without risking the hardware.

### 1.4 What was operational, scripted or conceptual

| Capability | Status on the day | Evidence |
|---|---|---|
| Failure-mode tree (27 + 9) | **Real**, engineering judgement (no public SO-101 FMEA exists to check against) | `docs/FAILURE_MODE_TREE.md`, `docs/failure_tree.html` [Record] |
| Photo tagging and parallel vision-agent inspection | **Real**, two recorded runs (`20261205-030520`, `20261205-032405`) | `reports/` [Record] |
| Ranked findings with severity, time-to-failure and fix | **Real model output.** Not reviewed by an engineer. Time-to-failure values are model estimates | `inspection_report.json` [Record] |
| Annotated evidence boxes | **Real model output** | `photo_annotations.json`, `viewer/annotated/` [Record] |
| As-built cable and component tracing | **Real**, hand-placed by the team in the annotation tool (`viewer/index.html`); notes authored "claude" | `annotations.json` [Record] |
| 3D failure explorer | **Real**, working viewer over real data (CDN-dependent) | `viewer/failures.*` [Source]; captured in `audit-screenshots/originals/` [Browser] |
| Guided demos V1 and V1.5 | Real data, scripted pacing | `viewer/flow*.{html,js}` [Source] |
| Guided demo V2 ("cinematic") | **Entirely scripted, no data fetches.** Includes invented counts | `flow-v2.js:14-175` [Source] |
| Guided demo V3 | Real report data **plus synthetic telemetry, invented stats and a fake Alloy upload** | `flow-v3.js:74, 654-770` [Source] |
| Guided demo V4 "Morpheus" | V3 re-themed blue to red; **4 invented fleet robots**; committed after the day | `flow-v4.*` [Source] |
| Web platform (`apps/web`, `apps/api`) | **Skeleton.** The 3D viewer there is boxes only; services return placeholder data | team README: *"Status: skeleton"* [Record] |
| Alloy Storage push | Code exists and is tested with a fake key; live use not recorded | `alloy.py`, `tests/test_alloy.py` [Source] |
| Live servo telemetry | **Not built.** MCAP ingestion is a TODO | [Source] |
| Simulation of the jaw fault | **Real, recorded.** The fault is *modelled*: the stock jaw mesh is scaled about its pivot to be 10 mm shorter. It was not scanned from the real arm. No policy was trained; nothing ran on the real robot (the study's own notes say so) | `docs/antioch-study/study.json` [Record] |
| Simulation numbers | Healthy 9 mm pinch lifts the pipe (0.175 m); faulted pinch does not (0.113 m, `lifted=false`). Search: 36 rollouts, 1 delivered (rollout 22), 2 more lifted but missed. Fit: θ 65.0°, depth 22.4 mm, clamp 0.054 rad, tilt 12.7°. Verification rollout delivers (n = 1) | `study.json`, `verification_rollout.json` [Record] |
| 5 / 7 / 12 mm pinch-depth table in `docs/outcome.md` and a scratch deck | **Narrative only.** These rows are not in a result file | [Record] |

### 1.5 What remains incomplete [Record]

- No engineer has reviewed the 30 findings, so accuracy is unmeasured.
- Live telemetry is not connected.
- No trained policy; the simulated recovery has not been tried on the real arm.
- The multi-robot fleet, the web platform and the Alloy round trip are skeletons or animations.
- The failure tree has no external validation.

### 1.6 How the contributions came together [Record: git authorship only; roles not confirmed]

| Handle | Commits and areas (from git) | Time (AEDT, 5 Dec unless noted) |
|---|---|---|
| `blakeim2000` | Project skeleton (FastAPI + Next.js), workspaces, per-workspace Alloy keys, Alloy Storage integration, Railway deploy | 15:14–16:15 |
| `arfintr` | Failure tree, parts catalogue, as-built docs, photo shot list, inspection harness, prompts, both inspection runs, annotated reports, CAD annotation tool, 3D failure explorer, guided demos V1–V3; V4 "Morpheus" | 15:28 (single large commit), 17:25–17:27; V4 6 Dec 00:30 |
| `one-byte-at-a-time` | Morpheus brand: style guide, design tokens, landing page (unmerged branch) | 16:54 |
| `travex-pixel` | Antioch simulation study (jaw fault model, pinch and hook-and-cradle tasks, 36-rollout search, verification), 46 s Antioch video, handover page; post-event showcase site (7 Dec) | ~10:00–16:21 (UTC commit times converted); showcase 7 Dec |

**Caveats**
- Commit times show when work was *committed*, not who did what. `arfintr`'s 15:28 commit contains several hours of work.
- The commits show that AI coding assistants were used throughout: Claude co-author trailers, and the Antigravity agent host for the harness.
- Anyone who contributed without committing is invisible here.

**Separating hackathon work from later work**
- **Hackathon (5 Dec):** everything above except the V4 Morpheus demo (6 Dec 00:30), the operator handover page (6 Dec 02:44) and the current showcase site (7 Dec). These were built afterwards.
- **The current site** is post-event communication work. It must not present itself, or V4, as something judged on the day.

### 1.7 Three levels of explanation

**15 seconds (non-technical executive)**
> "When a new machine arrives, nobody knows yet how it will fail. Morpheus takes what the manufacturer's drawings say it should be, compares that with phone photos of what's actually in front of you, and gives you a ranked list of what's likely to break first, with the photo to prove each one. We built it in a day on a real robot arm."

**60 seconds (engineer or infrastructure advisor)**
> "Fleet analytics learn failure patterns from history; a newly commissioned asset has none. That's the cold-start problem. We took the open CAD and joint definitions for an SO-101 arm and the servo documentation, and built a failure-mode tree: 27 ways a component can fail, 9 ways failures combine, and how you'd detect each. Then we photographed our actual arm: 37 phone photos. A set of AI vision agents checked every relevant failure mode against every photo in parallel, a validator cross-checked them, and out came 30 findings, ranked by severity and time-to-failure, each with a boxed photo and a recommended fix. The top one wasn't mechanical at all: an unclipped camera cable that could fail in the first few minutes of use. We also traced where the real cabling and add-ons differ from the CAD. Finally, we took one finding, a possible crack at the gripper, into simulation and searched for a grasp that still works with a shortened jaw, without touching the hardware. It's a prototype: no engineer has signed off the findings yet."

**Detailed (robotics specialist)**
> **Platform.** The digital twin is the TheRobotStudio SO-ARM100 `so101_new_calib_camera.urdf` (6 revolute joints, 10 links, 15 STL meshes), rendered with three.js and urdf-loader, with parts mapped to a catalogue (P1–P11 printed, M1–M6 STS3215 servos, C1/C2 camera, E1–E4 electronics, F1–F3 fasteners).
>
> **Failure tree.** The tree is an FMEA-style hierarchy with detection modalities (D-TEL telemetry registers, D-BUS bus errors, D-VIS visual, D-THERM, D-ACOU …), cross-checked against the Waveshare ST servo memory map. Compound modes C-1…C-9 reference their leaf modes.
>
> **Harness.** The harness is an agent workflow: a parser extracts modes and L3 visual criteria from the tree and a 36-node diagnostic prompt hierarchy, and photos are tagged with visible parts and views. One vision agent per photo assesses only the modes whose parts are visible, and returns confirmed / suspected / not-detected with bounding boxes. A validator agent reconciles across images, removes false positives and assigns severity, a likelihood and risk score, and a time-to-failure bucket. An annotation pass localises the best one or two photos per mode.
>
> **As-built tracing.** As-built deviations are traced by hand as link-local polylines (cables) and primitives (board, putty, clamps) in a custom annotation tool.
>
> **Simulation.** One finding (P-1, a possible crack near the gripper horn) was modelled on Antioch (Isaac Sim 6.0.1) by scaling the moving-jaw mesh about its pivot to lose 10 mm of reach. The nominal 9 mm pinch then fails to lift a 20 mm, 60 g pipe. A 36-rollout search over a parameterised hook-and-cradle motion (approach angle, reach past centre, clamp, tilt-up; seed 7) found 1 delivering and 2 lifting rollouts. A reward-weighted mean of the scoring rollouts gave θ ≈ 65°, depth ≈ 22 mm, clamp ≈ 0.054 rad, tilt ≈ 12.7°, which delivered in a single verification rollout. This is parameter fitting of a scripted motion, not a learned policy, and n = 1.
>
> **Not built.** Telemetry fusion, engineer review and real-robot validation.

---

## 2. The original repositories

### 2.1 Where the best original visualisations live

| Rank | Visual | Location | Why it matters |
|---|---|---|---|
| 1 | **3D failure explorer** | `viewer/failures.js` (1,365 lines) + `failures.html`. Scene `:84-120`; finding-to-geometry rules `resolveTargetsForFailure` `:154-217`; traced wires `buildWires` `:244`; added components `buildComponents` `:286`; visual states and heatmaps `applyVisualState` `:379-680`; camera tween `:682-716`; picking `:1046-1081`; `postMessage` API `:1286-1316` | Real geometry, real data, per-part highlight, severity and time-to-failure heatmaps, 3D callout chips on the six hottest findings, traced cables and components. The richest engineering visual the team made |
| 2 | **Circular failure map** | `viewer/flow.js:338-475` `renderRadialTree()` (hub, 5 sectors, 36 nodes, coloured by real status; click a node and the 3D view flashes the parts) | The "signature" the user remembers. Already rebuilt (and extended with chains and scan replay) in `showcase/components/RadialMap.tsx` |
| 3 | **As-built annotation tool** | `viewer/index.html` + `app.js` (980 lines): joint sliders, notes, wire tracing, **layer-line print shader** (`app.js:~38-70`, `onBeforeCompile`) | The layer-line shader makes printed parts read as printed parts, which supports the crack and delamination story. Wire data feeds the as-built overlay |
| 4 | **Morpheus red-pill transition** | `viewer/flow-v4.html:387-448` (themes, pill, `#reality-fx` clip-path circle reveal) + `flow-v4.js:10-28` (`enterReality`) | The brand's key moment. Cheap to port; must be attached to *real* data this time |
| 5 | **V3 forecast columns** | `viewer/flow-v3.js:576-650` (findings bucketed by `ttf_hours_min`: "1–5 hours", "5–50 hours", "50+ hours") | Real data, very legible for executives ("what breaks first"). The maintenance and design-feedback text in it is hand-written |
| 6 | **V2 "knowledge fires into the tree" animation** | `viewer/flow-v2.js:182-300` (`growEdge` stroke-dashoffset, `fire` beam particles) | A good technique to reuse. **Its content is invented** |
| 7 | **Photo shot-list planner** | `viewer/shotlist.json` (5 batches, 20 shots, each with an arm pose and a camera orbit relative to a link), `viewer/shots/*.jpg`, `docs/PHOTO_SHOTLIST.html` | Allows a real "where each photo was taken from" visual: planned viewpoints as camera frusta around the twin. `image_tags.json` maps photos to `shot_id` |
| 8 | Left-to-right collapsible tree | `docs/failure_tree.html:264-371` | A good drill-down for "how would you detect it" (detection nodes) |
| 9 | Morpheus landing page | `feature/landingPage`: `apps/web/app/page.tsx`, `morpheus.css`, `docs/morpheus/*` | Wordmark, split pill "Enter the \| Real World", ring ellipses, Unbounded / Inter / JetBrains Mono |

Original screenshots, captured by serving the team repo locally with the CDN libraries supplied from npm: `audit-screenshots/originals/`. [Browser]

### 2.2 Comparison table

| Component | Original repository | Current implementation | Missing functionality | Reuse opportunity | Visual potential | Technical effort |
|---|---|---|---|---|---|---|
| 3D arm, per-part selectable | `failures.js` (URDF + STL via urdf-loader, CDN three r170) | `components/robot/Robot.tsx`: decimated GLB (60% triangles), URDF tree rebuilt from `robot.json`, per-part pick/hover/isolate/x-ray/explode, blue as-built finish | Heatmap modes (severity, time-to-failure), "flash", 3D callout chips, manual joint sliders | Port the heatmap and chip ideas; keep the GLB pipeline | High | Medium |
| **Traced cables and added components** | `annotations.json` (9 wires, 8 components); `failures.js:233-322` | **None** | All of it | Tubes from link-local points; boxes for board, putty, clamps; parent each to its URDF link so they move with the joints | **Very high** | Medium |
| Finding-to-geometry mapping | `resolveTargetsForFailure` `failures.js:154-217` (parts **plus wires and components**) | `PROXY` in `scripts/build_data.py` maps off-model parts to nearby meshes | Wires and components as targets (for example, E2-1 should light the camera USB cable itself) | Merge the two mappings into the data file | High | Low |
| Circular failure map | `flow.js:338-475` | `components/RadialMap.tsx`: 27 modes + 9 chains, chord links, scan replay, status colours, 3D sync | Expandable categories, readable labels at a distance, directional propagation | Keep as the base | High | Medium (redesign) |
| Collapsible fault tree | `docs/failure_tree.html` | None | Detection-method drill-down | Optional depth layer | Medium | Medium |
| Annotated evidence | `failures.js:926-1020` drawer + lightbox; 45 annotated full frames | `components/Details.tsx` `EvidenceView`: 40 privacy-reviewed **crops** with numbered callouts | Full-frame lightbox, raw/annotated toggle | Keep crops (privacy); improve presentation | Medium | Low |
| Shot list / viewpoints | `shotlist.json`, `shots/` | None | All of it | Camera frusta around the twin showing where photos were taken | High | Medium |
| Forecast | `flow-v3.js:576-650` | Partly: ranking in the fault panel | Time-to-failure timeline | Real `ttf_hours_min`; label as model estimates | High | Low |
| Guided wizard V1–V4 | `flow*.html` | Six-scene story + presentation tracks (`content/story.ts`) | "I have this problem" keyword triage (a lookup table, not AI) | Not recommended | Low | — |
| V2 cinematic tree | `flow-v2.js` | Radial scan sweep | Beam animation | Technique only | Medium | Low |
| Synthetic telemetry / MCAP / Alloy upload | `flow-v3.js:654-770` | None | — | **Do not reuse as fact** | — | — |
| Fleet view | `flow.js:731+`, `flow-v4.js:62-118` | None | — | **Do not reuse**: only one robot is real | — | — |
| Morpheus theme and red pill | `flow-v4.*`, `feature/landingPage` | None (site is cyan "Alloyed Forces") | Brand, palette, meaning of blue/red | **Adopt the concept**; credit `one-byte-at-a-time` | **Very high** | Low–Medium |
| Layer-line print shader | `app.js:38-70` | None | Visible print layers | Port; re-derive print axes for the GLB | Medium | Medium |
| Joint sliders and pose presets | `failures.js:1083-1118` | Scripted poses; "Articulate" runs a sinusoid | Direct manipulation within real URDF limits | Add | Medium | Low |
| Antioch study media | `docs/antioch-study/` (46 s 1080p segment, 8.3 s verification rollout, 6 healthy/faulted clips, **36 sweep clips** 640 × 360, stills) | `public/media/antioch-segment.mp4` (720p, 46 s) in a tab | The 36-clip mosaic; healthy vs faulted side by side | Strong "break the twin" moment | **Very high** | Low–Medium |
| Alloy Storage artifact | `apps/api/app/integrations/alloy.py` | One line of copy | — | Diagram of the `twin_artifact.json` shape, if wanted | Low | Low |
| Reports (HTML/MD) | `reports/20261205-032405/` | None | Printable report | Link or download | Low | Low |

### 2.3 Do the CAD assets support meaningful interaction? [Source]

- **Per-part meshes: yes.**
  - The camera URDF references 15 distinct STL meshes across 10 links (19 visual instances: five servos share one mesh).
  - The showcase GLB keeps one named mesh per STL (`base_so101_v2`, `upper_arm_so101_v1`, `moving_jaw_so101_v1`, `sts3215_03a_v1` …) and re-instances it per URDF visual.
  - Every printed part, servo and the camera is individually selectable.
- **Articulated joints: yes, truthfully.**
  - Six revolute joints (`shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll`, `gripper`) with URDF limits, stored in `public/data/robot.json`.
  - The current code reads the limits but does not enforce them.
  - Posing the arm within those limits is accurate articulation. The current "Articulate" sinusoid is illustrative motion, not a recorded trajectory.
- **Metadata:** part catalogue ids and names, category, link, joint, failure modes that apply, findings per part (`public/data/failures.json`).
- **Not in the CAD:**
  - Cables, driver board, fasteners, putty, clamps. These are in `annotations.json` as traced approximations; label them "traced from photos".
  - Internal servo parts: gears, motor, PCB. A "see inside the servo" interaction would need new geometry and is **not recommended**.
- **Assembly order:** none is defined. An exploded view must be presented as illustrative separation, not an assembly sequence.
- **Joint motion recordings:** none of the real arm. The Antioch rollouts have recorded joint trajectories (`.rrd` files in `docs/antioch-study/`), so a **simulated** trajectory replay on the web twin is feasible if labelled as such.

### 2.4 Provenance, licences and permissions

| Material | Owner / source | Licence | Public deployment needs |
|---|---|---|---|
| SO-101 CAD, URDF, STL (and the decimated GLB derived from it) | TheRobotStudio / SO-ARM100 | **Apache-2.0** (`data/SO-ARM100/LICENSE`, `third_party/SO-ARM100-LICENSE`) | Attribution plus licence notice (already in `showcase/docs/ASSETS_AND_ATTRIBUTION.md`; should also appear on the site) |
| Failure tree, parts catalogue, harness, prompts, inspection reports, annotations, 3D explorer, demos V1–V4 | `arfintr` (team) | **No licence**: all rights reserved by default | Written OK from `arfintr` |
| Platform code, Alloy integration | `blakeim2000` (team) | No licence | OK if used |
| Morpheus name, style guide, tokens, landing page | `one-byte-at-a-time` (team) | No licence | **OK before using the Morpheus brand**, plus credit |
| Simulation code, study data, videos | `travex-pixel` | No licence | Owner's decision |
| Antioch platform output (rendered clips, `.rrd`); `hackathon/so101-workcell` asset in the clips | Antioch / organisers | Kit: *"Repository access does not grant redistribution rights to Antioch platform software or hosted assets."* | **Confirm with Antioch** before public video use |
| 37 phone photos, 45 annotated frames, 40 evidence crops | Team (photographer not recorded); bystanders visible | No licence | Team OK; **privacy review**: 15 photos tagged by the team as showing people; the hero crop shows bystanders' torsos, part of a face and a T-shirt logo |
| Alloy, Antioch, OpenAI names and logos | Third parties | Trademarks | Text mentions are factual; **logos and "× OpenAI" framing need the sponsors' OK** for a public site |
| Fonts (Inter Tight, IBM Plex Mono) | fontsource | OFL | None |
| Morpheus fonts (Unbounded, Inter, JetBrains Mono) | Google Fonts | OFL | Self-host (no CDN) |

---

## 3. Audit of the current website

### 3.1 Global shell (all screens)

| Aspect | Observation |
|---|---|
| Route | Single page `/`; chapters are `#hash` states. No scrolling on any chapter at any tested size: every chapter fits one viewport [Browser: `scrollHeight == innerHeight` at 1920 × 1080, 1440 × 900, 390 × 844, 844 × 390] |
| Top bar (desktop) | Logo mark + **"Alloyed Forces"** · chapter pills "01 Opening · 02 Challenge · 03 Digital twin · 04 Failure map · 05 Inspection · 06 Outcome" · segmented **Explore / Present** · (in present mode) track **30 sec / 2 min / 5 min** · icon buttons: notes, fullscreen, screenshot mode |
| Top bar (phone) | Logo + "Alloyed Forces" · **Present** pill · menu (bottom sheet: chapters, track, notes, fullscreen, screenshot mode) |
| Bottom bar | ‹ prev · "0N / 06" + chapter name · segmented progress bar (one segment per chapter, or per stop when presenting) · › next (primary white circle) |
| Boot | Full-screen "Loading the SO-101 twin" with a progress bar (drei `useProgress`) |
| Background | Graphite gradient, faint 48 px grid, cyan glow; persistent WebGL arm on a reflective-less floor grid with contact shadow |
| Keyboard | ← → Space PageUp/PageDown, 1–6, P, N, F, S, R (map), X/E (twin), Esc |
| Touch | Horizontal swipe outside the canvas and controls steps chapters; one-finger drag on the arm rotates (twin only) |
| Accessibility | Semantic landmarks, labelled icon buttons, focus-visible ring, radial nodes focusable with Enter/Space, reduced-motion support, `aria-live` boot status. Gaps: no scene-change announcement, toggles lack `aria-pressed`, small targets, colour-only status in the ring |

### 3.2 Chapter by chapter

Copy is quoted exactly from `showcase/content/story.ts` and `components/scenes.tsx`.

#### 01 Opening (`#opening`)
- **Purpose:** hero; establish the real arm and the promise.
- **Copy:**
  - kicker "PHYSICAL AI HACKATHON · SYDNEY · DEC 2026";
  - h1 "Understand the machine. *Anticipate the failure.*";
  - lede "Photos of a robot, its public CAD and datasheets in. A 3D twin and a map of everything that can go wrong out, checked against the robot in front of you.";
  - buttons **Explore the solution** · **Start guided presentation**;
  - top-right annotation "SO-101 FOLLOWER / 6 joints · 26 parts · official CAD / 27 failure modes mapped".
- **Layout:** copy bottom-left (desktop) or bottom (phone); the arm right of centre at about 55% viewport height; a cyan scan ring rises around it.
- **Motion:** gentle scripted joint sway, scan ring loop, entrance "rise".
- **Interaction:** none on the arm (non-interactive outside the twin scene).
- **Shortcomings:**
  - the hero is static and small for a launch moment;
  - no product name;
  - the headline is generic;
  - the ring reads as decorative.
- **Screens:** `audit-screenshots/1920x1080/desk-01-opening.jpg`, `1440x900/desk-01-opening.jpg`, `390x844/phone-01-opening.jpg`, `844x390/landscape-01-opening.jpg`.

#### 02 Challenge (`#challenge`)
- **Copy:**
  - kicker "THE CHALLENGE"; h2 "A new robot has no history.";
  - body "Fleet platforms learn what goes wrong from a robot's history. A newly built robot has none. Every fault has to be discovered the hard way, on the hardware.";
  - four stats: **1** "One desktop arm" · **26** "catalogued parts" · **27** "ways a part can fail / plus 9 chains where failures combine" · **0** "hours of history / nothing to learn from yet: the cold start";
  - question "Can a robot start with experience on day one?".
- **Visual:** the arm dimmed on the left; one part at a time is highlighted with a floating label, cycling every 420 ms (hidden on phones).
- **Shortcomings:**
  - text-heavy; the stats are a list, not a visual;
  - the part cycle is fast and hard to read;
  - no infrastructure framing.
- **Screens:** `…/desk-02-challenge.jpg` and the phone and landscape equivalents.

#### 03 Digital twin (`#twin`)
- **Copy:** kicker "THE DIGITAL TWIN"; h2 "Every part, every joint, from the official CAD."; body "Built from the open-source URDF. Select a part to see what it is and how it can fail."; hint "Drag to rotate · Scroll to zoom · X x-ray · E exploded".
- **Right panel:**
  - "Tap a part, or choose one below";
  - chips grouped "Printed structure / Servos / Electronics" with a status dot;
  - "Dot colour: what the photo inspection found on each part of this arm."
- **Toolbar:** **Articulate · Exploded · X-ray · Isolate · CAD grey · Reset**.
- **Part detail panel:** name, status pill, Joint, Bus position, Link, "Flagged on this arm" (findings), "Other ways this part can fail".
- **Interaction:**
  - drag rotate, wheel or pinch zoom (pan off);
  - click a part on the arm or a chip, and the camera eases toward it;
  - isolate ghosts the others;
  - explode separates parts by 35–50 mm;
  - x-ray at 16% opacity;
  - CAD grey swaps the finish;
  - Articulate runs a continuous sinusoidal motion of all six joints. It is illustrative, not recorded: the copy does not call it telemetry, but it is not labelled as illustrative either.
- **Verified [Browser]:**
  - chip "Moving jaw" selects P10 and the panel shows "Moving jaw";
  - isolate, explode, x-ray and CAD grey render as expected;
  - after a mouse drag the camera stays where the user left it (`desk-twin-g-after-drag.jpg`, `desk-twin-h-after-drag-5s-idle.jpg`);
  - wheel zoom works (`desk-twin-i-wheel-zoom.jpg`).
- **Shortcomings:**
  - when a part is selected at 1920 × 1080 the camera zoom crops the top of the arm (`desk-twin-b-part-selected.jpg`);
  - on phones selecting the jaw pushes the arm under the headline (`390x844/phone-twin-part.jpg`);
  - the explode is subtle;
  - no joint control;
  - the toolbar overflows on phones (horizontal scroll, "Reset" clipped);
  - cables and add-ons are missing.

#### 04 Failure map (`#faults`)
- **Copy:**
  - kicker "FAILURE INTELLIGENCE"; h2 "Everything that can go wrong, in one view."; body "27 ways a part can fail and 9 ways failures combine, mapped to the parts they affect.";
  - legend with counts: Seen in photos 6 · Suspected 8 · Can't tell from photos 12 · Cleared 1 · Potential, not yet checked · System chain (failures combining);
  - **Replay the inspection** with "REPLAY OF RUN 20261205-032405 · 37 PHOTOS · NOT LIVE TELEMETRY".
- **Visual:**
  - SVG ring (36 nodes in 5 sectors) with the live arm in the centre window;
  - parts tinted by status;
  - slow auto-orbit of the arm.
- **Interaction [Browser]:**
  - click E2-1: panel "USB cable fault" with status, severity, time to failure, where, mechanism, evidence thumbnails, recommended fix; parts tinted, camera turns;
  - click C-2: "Cascading bus failure" with chords to member modes;
  - click P-1 and its thumbnail: opens Inspection on "Layer delamination / crack propagation";
  - **R** or the button replays the 7 s sweep (`desk-faults-a/b/c`).
- **Shortcomings:** see §7.2:
  - unreadable labels;
  - tiny arm;
  - dense;
  - legend counts per *mode* (6 seen) differ from the headline count of *findings* (7 confirmed). Both are correct but confusing.
- **Screens:** `…/desk-04-faults.jpg`, `desk-faults-*.jpg`, `390x844/phone-04-faults.jpg`, `phone-faults-selected.jpg`.

#### 05 Inspection (`#workflow`)
- **Copy:**
  - kicker "FROM PHOTOS TO FINDINGS"; h2 "Evidence an engineer can check."; body "Each finding points at a photo, a part and a mechanism, with a recommended fix and an honest status.";
  - pipeline of six steps (Public knowledge → Failure-mode tree → Phone photos → Parallel assessment → Ranked findings → Engineer review) plus "Rehearse / one finding, in simulation";
  - tabs **Evidence viewer · Rehearsed in simulation**.
- **Evidence viewer:**
  - a rail of 40 photo crops;
  - the photo with numbered model callouts (box plus pin);
  - finding text, time to failure, confidence, recommended action;
  - caption "PHONE PHOTO 20261205_132719 · CROPPED TO THE MODEL'S CALLOUTS".
- **Simulation tab:**
  - 46 s Antioch video (muted, looping, inline) with "Simulated on Antioch · recorded 5 Dec 2026";
  - title "Rehearse the fix before touching the robot";
  - four facts (Fail / 36 / 37th / 0);
  - caveat "Simulation only. The jaw damage was modelled, not measured."
- **3D:** the arm is faded out (still rendering).
- **Shortcomings:**
  - a dense two-column dashboard;
  - the strongest material (photo, simulation) is small;
  - on phones the pipeline is a horizontal scroller cut at the edge;
  - the evidence photo includes bystanders (see §0 item 11).

#### 06 Outcome (`#achieved`)
- **Copy:** kicker "WHAT WE ACHIEVED"; h2 "A day-one map of what will break."; body "Built in one hackathon day, end to end, on a real robot."
- **Stats:** 27 failure modes mapped · **37 photos inspected** (record: 35 assessed) · 30 ranked findings · 37 simulated rollouts.
- **Tabs:**
  - **What we built** (four cards, "Still a prototype" four bullets);
  - **Where it could go** (next steps; five "potential applications", labelled as such).
- **Buttons:** Explore the twin · Open the failure map.
- **Shortcomings:**
  - an ending without a climax;
  - the team list is not visible on the main tab;
  - no award (by design until it is confirmed).

### 3.3 Journey and verdict

**The journey from first load to the end of the demo:**
1. Boot screen.
2. Hero arm.
3. Next through six chapters, or the 2-minute track (eight stops).
4. The presenter can hop to the twin to rotate the arm, or open any finding.

The experience is coherent, honest and stable.

| Does it feel like… | Verdict | Why |
|---|---|---|
| A hackathon prototype | No | Coherent design, consistent chrome, careful copy |
| A technical dashboard | **Partly yes** | Panels, chips, legends, counts and small mono labels dominate chapters 03–05 |
| A conventional landing page | Partly | Hero and outcome follow landing-page conventions |
| A portfolio piece | Yes | Its strongest identity today |
| An interactive engineering experience | Partly | Real twin and real data, but interaction is confined to one chapter |
| A genuinely premium technology showcase | **Not yet** | Scale, lighting, choreography, signature moments and meeting-room legibility are missing |

### 3.4 Browser-verified behaviour log

All entries are [Browser]. Each was driven by Playwright and logged in `/tmp/…/audit/capture-log.txt`, summarised here.

| Check | Result |
|---|---|
| Console or page errors on every chapter at 1920, 1440, 390, 844 × 390 | None |
| Vertical scroll required | None at any size |
| Twin: chip selects part | "Moving jaw" panel shown |
| Map: E2-1 / C-2 / P-1 → evidence | "USB cable fault" / "Cascading bus failure" / "Layer delamination / crack propagation" |
| After a manual drag in the twin, does the camera snap back while idle? | No: the view held for 5 s (camera does not fight the user) |
| Phone: one-finger horizontal drag on the arm in the twin | Rotated the arm; did **not** change chapter |
| Presentation `?present=2min`: idle 15 s on stop 1 | **No auto-advance** (stayed on "Stop 1 of 8") |
| → through all 8 stops | Stops land on #challenge, #twin, #faults (scan), #faults (E2-1), #workflow (evidence), #workflow (simulation), #achieved; → past the last stop holds on stop 8 |
| Detour while presenting: ← back to stop 3, drag the arm, pick a part | Still in presentation mode ("Stop 3 of 8") |
| Detour: press 4 (jump to the map), select F1-1, then → | Lands on **"Stop 4 of 8"** (the map's first stop, scan restarts); the detour selection is discarded. Works, but there is no explicit Resume to the exact stop the presenter left |
| Invalid `?present=1` | **Crash** (see §12) |
| Space on a focused map node | **Advances the chapter** (see §12) |
| Clean mode (S) | Chrome hidden; watermark shown (`1920x1080/desk-present-clean-mode.jpg`) |
| WebGL disabled | Fallback still image; chapters usable; no errors |
| Tablet 1024 × 768 | All chapters render, no overflow errors |

**Not verified in a browser:**
- frame rate on real GPUs;
- iOS Safari and Android Chrome on hardware;
- the meeting-room display;
- screen readers;
- the hosted Vercel and artifact copies.

**Phone landscape (844 × 390)** [Browser]. All chapters render without page scroll, but content is clipped inside the fixed layout:
- Inspection shows only the thumbnail rail; the evidence photo is below the fold.
- The Failure map panel's replay caption is cut.
- Outcome cards are truncated.

See `844x390/landscape-05-workflow.jpg` and `landscape-06-achieved.jpg`.

---

## 4. Re-imagining the experience around a live presentation

### 4.1 What already exists for presenting [Source; behaviour verified where marked]

- **Tracks:** three presentation tracks (30 s = 3 stops, 2 min = 8 stops, 5 min = 17 stops), built from beats in `content/story.ts`. Each stop drives the visuals: it starts the scan replay, selects E2-1 or P-1, opens an evidence photo, switches to the simulation video.
- **No auto-advance:** verified by idling 15 s on a stop. See §3.4. [Browser]
- **Controls:**
  - Arrow keys, PageUp/PageDown (so a presentation clicker works), Space;
  - number keys 1–6 jump to a chapter;
  - **N** presenter notes, **F** browser fullscreen, **S** clean mode (all chrome hidden, small watermark);
  - `?present=2min` deep link; swipe on touch.
- **Detours keep the presentation running.**
  - Exploring during a presentation (selecting parts, jumping chapters with number keys) does not leave presentation mode.
  - **→** continues from the nearest stop at or after the current chapter (`lib/store.ts` `step()`). The browser result is in §3.4.
- **Gaps:**
  - No explicit "Resume presentation" control, and no memory of the exact stop and camera the presenter left.
  - No presenter view on a second screen.
  - No visible chapter map in presentation mode (only a thin progress bar).
  - No replay button per sequence, except the fault-map scan (R).
  - Typography is sized for a laptop, not a meeting-room screen.

### 4.2 Recommended presenter mode

| Requirement from the brief | Feasibility with current stack | Notes |
|---|---|---|
| Full-screen immersive | Existing (F key, `requestFullscreen`) | Add an on-screen fullscreen prompt at presentation start. iPad Safari supports the Fullscreen API only partially; iPhone Safari not at all (the call silently does nothing). |
| One coherent narrative, zero scroll | Existing: every scene is exactly one viewport (`scrollHeight == innerHeight` at all sizes tested) [Browser] | Keep |
| Meeting-room typography | Needs work | Introduce a `presentation` type scale (see §11.3): headline ≥ 56 px at 1080p, supporting text ≥ 24 px, labels ≥ 16 px |
| Dominant models and diagrams | Needs work | Arm and ring should occupy 60–75% of the viewport height in presentation mode (today about 45–55% for the arm and about 80% for the ring, but the ring's arm window is tiny) |
| Discreet progress, prev/next, keyboard, touch | Existing | Add a chapter strip that appears on mouse move or hover and hides after 2 s |
| Pause and replay sequences | Partly (scan only) | A `sequence` abstraction (see §6) gives every timed sequence play/pause/replay |
| Jump to any chapter | Existing (1–6, chapter nav) | Add a "G" overview grid of chapters |
| Resume after exploring | Partly | Add a presentation bookmark plus "Resume" (see §6) |
| Never auto-advance | Existing | Keep as a hard rule; auto-play only inside a stop (for example the scan sweep), never across stops |
| Optional presenter view | New | A second window via `BroadcastChannel` (same origin, no network): notes, next stop, timer on the laptop; clean view on the room display. Low–medium effort |

### 4.3 Recommended chapter structure

The provisional six chapters in the brief map well. The evidence supports a slightly different spine built on the team's own Morpheus idea: **what you've been told (blue) → what is real (red) → what will break → proof → rehearsal → outcome.** Times are for a four-minute talk.

| # | Chapter | Audience should understand | They see | Presenter can manipulate | Presenter talks about | Intended impact | Time | Transition into next |
|---|---|---|---|---|---|---|---|---|
| 01 | **The machine you were told about** (challenge) | A new machine arrives with drawings and specs, but no history. That's the cold start | The SO-101 arm in "paper" blue: clean CAD, spec annotations drawn from the URDF and datasheet (6 joints, 26 parts) | Rotate, zoom | Cold start; why history-based tools can't help on day one; infrastructure analogy (new asset at handover) | Recognition: "we have that problem too" | 0:40 | "But that's what we were *told*. Here's what was really on the table." The red pill |
| 02 | **Synchronise with reality** | Real machines differ from their drawings | A reality sweep turns the arm into the as-built turquoise; traced cables, driver board, clamps and putty materialise; the 37 photos appear around the arm at their planned viewpoints | Rotate; tap a cable or component to see the photo it was traced from | As-designed vs as-built; 37 phone photos, no special equipment | Surprise: the digital twin changes in front of them | 0:40 | The arm settles into the centre of the failure ring |
| 03 | **Everything that can go wrong** | Morpheus maps every failure mode before looking at the machine, then checks each one against the photos | The ring in a neutral "potential" state; then the inspection replay sweeps round and statuses resolve; parts on the arm light in step | Pause, scrub or replay the sweep; tap any node | 27 modes, 9 chains; vision agents in parallel; seen / suspected / can't tell / cleared | Comprehension of scale and method | 0:45 | Tap the top-ranked node: the camera flies to the arm |
| 04 | **Proof, not opinion** (watch it work) | Every finding is traceable: part, photo, box, mechanism, fix, time-to-failure | E2-1: the traced camera cable on the arm pulses; the real photo appears beside it with the model's box; the fix; then the forecast timeline (what fails first) | Switch findings; open any photo; rotate to see the route | Top risk was a cable, not a motor; time-to-failure estimates; honest status (needs engineer sign-off) | Trust | 0:50 | "One finding we couldn't fix on the day, so we rehearsed it" |
| 05 | **Break the twin, not the robot** | You can test a response to a fault in simulation before touching hardware | Healthy vs faulted jaw side by side; the 36-rollout wall fills; failures dim; one success; fitted grasp verification plays large | Play, pause, scrub; tap any rollout clip | Modelled fault (jaw 10 mm short); 36 rollouts, 1 found; fitted motion verified once; not a trained policy | Curiosity: "what else could you simulate?" | 0:40 | Pull back to the whole arm |
| 06 | **One day, one robot** (outcome) | What was built, what is still prototype, where it could apply | The arm with its findings in a calm "complete" state; four built items; honest limits; applications for infrastructure (labelled potential) | Return to any chapter | Team, partners, next steps; ask for interest | Memorability; open door | 0:25 | End frame (clean mode) |

The free **Explore** mode stays available from every chapter: the arm is always touchable (§6).

### 4.4 Infrastructure framing for ConnellGriffin [Inference; keep labelled as "potential"]

The audience will connect most with:
- **as-designed vs as-built** (design drawings vs what was installed);
- **asset handover and commissioning** (a new asset with no condition history);
- **condition assessment from photos** (walk-downs, drones);
- **FMEA-style failure registers** linked to evidence;
- **maintenance prioritisation by time-to-failure**.

These analogies are fair. Claims of performance on infrastructure assets are not, because nothing was tested outside the robot arm.

---

## 5. The interactive 3D engineering playground

### 5.1 Capability matrix

Categories follow §17: **E** existing and reusable · **E+** existing but needs improvement · **F** feasible with current assets · **N** needs new assets or significant engineering · **✗** not recommended.

| Capability | Today [Source/Browser] | Category | Technical approach | Assets | Performance note |
|---|---|---|---|---|---|
| Drag rotate (mouse) | Twin scene only | E+ | Enable OrbitControls in every chapter (director camera pauses on interaction, §6) | — | — |
| Touch rotate / pinch zoom | Twin scene only; one-finger drag on the arm rotates, swipe elsewhere changes scene | E+ | As above; `touch-action: none` on the canvas; two-finger pan | — | — |
| Mouse-wheel zoom | Twin only, min 0.32 / max ~1.6 m | E | Keep; add "zoom to cursor" | — | — |
| Panning | **Disabled** (`enablePan=false`) | F | Enable with a bounded target (clamp to the arm's bounding box) | — | — |
| Inertia | Damping 0.08 | E | Tune to about 0.06 for a "heavier" feel | — | — |
| Component selection, highlight, hover | Twin only; brute-force raycast over ~243k triangles | E+ | Add `three-mesh-bvh` (small, widely used) or raycast against simplified proxy meshes | — | BVH makes hover cheap on phones |
| Hotspots and annotations | Twin part label only | F | drei `Html` anchors per part and finding; occlusion-aware; max 3 visible | — | Keep DOM count low |
| Reset, preset views (front, side, iso, top) | Reset only | F | Camera presets as data (`{az, el, dist, target}`) | — | — |
| Fullscreen inspection | Browser fullscreen only | F | "Inspect" state hides copy, arm fills the viewport | — | — |
| Idle auto-rotate | Outcome and fault scenes only (0.12 rad/s) | E+ | Resume slow orbit after 8 s idle in non-presentation Explore mode only; never during a stop the presenter is talking over | — | — |
| Exploded view | Radial offset from the arm's centre line, 35–50 mm [Browser] | E+ | Explode along each link's joint axis, staged from base to gripper (reads as mechanical); state that it is illustrative | — | — |
| Animated assembly / disassembly | No | F (illustrative) | Stagger the explode by link depth | — | No real assembly order exists, so do not claim one |
| Isolation, ghosting | Yes (isolate 0.06 opacity, x-ray 0.16) | E | Keep; use ghost material without clearcoat | — | Fix the permanent `transparent: true` (§14) |
| Wireframe | No | F | `wireframe` material toggle or edges overlay (`EdgesGeometry` at 30°) | — | Edges are cheap; full wireframe at 197k triangles is noisy, so prefer edges |
| Solid / diagnostic render modes | Status tint lerp | E+ | Three modes: **Spec** (blue, flat, edges) · **As-built** (turquoise PLA, layer lines) · **Diagnostic** (neutral grey, findings coloured by status or time-to-failure) | Layer-line shader port | Matches Morpheus semantics |
| Joint articulation | Scripted sinusoid ("Articulate") | E+ | Joint sliders and draggable joints within URDF limits; poses from `shotlist.json` (5 real batch poses) and `annotations.json` (as-built pose) | Data exists | — |
| Mechanical motion trajectories | No | F (simulated only) | Replay joint trajectories from the Antioch `.rrd` recordings on the web twin, labelled "simulated trajectory" | Needs export from `.rrd` to JSON (rerun SDK) | Small JSON |
| Fault localisation | Faults scene tints parts | E+ | Light the exact target: part, **traced cable** or **added component** (merge `resolveTargetsForFailure` into data) | `annotations.json` | — |
| Sensor positioning | Wrist camera mesh present | F | Camera frustum from the URDF `wrist_camera_link` | — | — |
| Photo viewpoints | No | F | Frusta from `shotlist.json` camera orbits; photo thumbnails as billboards; label "planned viewpoint" | `shotlist.json`, `image_tags.json` | — |
| Component info panels | Yes (part detail with modes and findings) | E | Restyle; larger type | — | — |
| Inside the servo (gears, PCB) | No | ✗ | Would need invented geometry | — | — |
| A crack drawn on the 3D jaw | No | ✗ | The crack's location and extent on the part are not measured; show the photo instead | — | — |
| Real-time telemetry on the arm | No | ✗ | Not built; would be fake | — | — |

### 5.2 Five verbs

The brief asks for a small, understandable set of actions. Map them onto one floating control (large, thumb-reachable on phones).

| Verb | What it does | Today |
|---|---|---|
| **Rotate** | Implicit: drag anywhere on the arm | Twin only |
| **Inspect** | Tap a part: camera eases to it, panel opens, everything else ghosts | Twin only |
| **Explode** | Staged separation along the joint chain | Exists, weak |
| **Diagnose** | Switch to diagnostic render: findings coloured, cables visible, tap to open evidence | Split across scenes |
| **Reset** | Return to the chapter's directed shot (not to a default) | Resets toggles only |

---

## 6. Presenter-to-sandbox transition

### 6.1 Current architecture: a good base [Source]

- **One persistent canvas.** `RobotStage` is mounted once in `Showcase.tsx` and never unmounts between scenes. Scenes are DOM overlays keyed by `scene`. The arm, its materials and its loaded GLB persist, and only camera framing, pose and look change.
  - Scene changes therefore never reload 3D content, and the "persistent object that transforms" brief is already structurally possible.
- **One global store** (`lib/store.ts`, `useSyncExternalStore`, no dependency) holds scene, beat, mode, track, selection and twin toggles.
- **Camera authority.** The camera rig drives the camera every frame (`RobotStage.tsx:49-73`), but stops while the user has touched the controls (`touched && interactive`). `camKey` changes (scene or selection) hand control back to the director.

### 6.2 Gaps

1. **The arm is only interactive in one scene.** `interactive = scene === "twin"`, and canvas `pointer-events` are off elsewhere.
2. **Unsaved presentation context.** Jumping away with number keys loses the exact stop, and pressing → re-enters at the next stop of the *current* scene, not the one left.
3. **No "Return to shot" affordance.** After manual orbit, the only way back is a scene change or Reset.
4. **Selection resets on scene change** (`goScene` clears part, fault and evidence). That is fine for presenting, but a detour cannot carry a selection back.

### 6.3 Recommended architecture

- **Camera authority as explicit state:** `camera: { authority: "director" | "presenter", shot: ShotId, userPose?: Spherical }`.
  - Any pointer-down, wheel or pinch on the canvas sets `authority = "presenter"` immediately. The director stops issuing camera targets. Inertia continues from the user's motion, never snapping back.
  - A small **"Return to shot"** pill appears (bottom-centre, 44 px+). Pressing it, or the next or previous stop, eases back over 900 ms with `--ease`.
  - The director never moves the camera while `authority = "presenter"`.
- **Interaction in every chapter.** Enable rotate, zoom and pick on the arm in all chapters. Text and panels sit in a safe area so the canvas is never fully covered. For the ring chapter, the ring is SVG over the canvas: dragging the arm window rotates the arm, and tapping nodes selects.
- **Presentation bookmark:** `bookmark = { track, stopIndex, selection snapshot, twin options, camera shot }`, written on every stop change.
  - **Explore** (or any number key or chapter jump) during a presentation keeps the bookmark.
  - A persistent **"Resume · stop 5 of 8"** chip appears.
  - **Resume** (or **R** outside the fault chapter, or Home) restores the bookmark in one eased transition, without reloading.
- **Sequences:** timed sequences (scan sweep, reality sweep, rollout wall, explode) become a `Sequence` with `play / pause / seek / replay`, driven by a single clock in the store.
  - Space pauses or plays the current sequence. → remains "next stop".
  - This also fixes the 60 Hz whole-tree re-render: the clock lives in a ref, and only subscribers to `seq.t` re-render.
- **No new windows or reloads.** Hash links stay for sharing; `pushState` per chapter so the browser Back button walks chapters.
- **Reset Demo:** one command, Shift+0, restores the initial store, the camera and track 2 min, for deterministic repeats.

**Effort:** medium. The store already centralises state; the work is in the rig, the bookmark and `Sequence`.

---

## 7. The fault map as a signature experience

### 7.1 What exists today [Source + Browser]

| Element | Implementation |
|---|---|
| Layout | SVG, centre (500, 500). Inner window R0 = 158 holds the 3D arm, which is the real canvas showing through. Category hubs at R1 = 236 (servo, electronics, fastener, printed, compound). 36 nodes at R2 = 392 in 46 angular slots with 2-slot gaps. Labels radial, truncated at 27 characters |
| Data | 27 modes (servo 9, electronics 9, printed 6, fastener 3) + 9 chains (C-1…C-9, drawn as diamonds); `status_by_mode` from run `20261205-032405` |
| States | Seen in photos (red `#ff5b4d`), suspected (amber `#ffb648`), can't tell (grey `#4b5866`), cleared (green `#58d39a`), untested / potential (dashed outline). Critical severity adds a pulsing ring |
| Interactions | Click or Enter on a node opens the detail panel (mechanism, why it matters, detection methods, evidence thumbnails, recommended fix) and tints affected parts on the arm; the camera turns to their centroid. Chains draw dashed chords to their member modes with travelling dots. "Replay the inspection" (R) sweeps a 7 s radar wedge clockwise; nodes pop as revealed, parts light in step |
| Screens | `audit-screenshots/1920x1080/desk-04-faults.jpg`, `…/desk-faults-a-replay-2s.jpg` … `desk-faults-f-P-1.jpg` |

### 7.2 Weaknesses [Browser + Inference]

1. **Unreadable at distance.**
   - At 1920 × 1080 the labels render at about 10 px (about 8 px at 1440 × 900). On a 390 px phone only ids show, at about 6 px. Measured node hit box is about 33 × 26 px, below the 44 px guideline [Browser].
   - The arm in the centre window is tiny (about 230 px across at 1080p, about 2% of the screen).
2. **Too many equal nodes at once.** 36 nodes with radial text read as "spaghetti" from the back of the room, even though the structure is sound.
3. **Undirected, unexplained propagation.**
   - Chains are drawn as undirected chords from compound to members.
   - The data supports *which modes combine into which chain* (`from[]`, `referenced_modes[]`), not a causal order or timing. So "propagation" must be described as **"these failures combine into this system failure"**, not as a cascade with a direction and speed.
4. **No progressive disclosure.** Categories cannot be expanded or collapsed; everything is visible at all times.
5. **Scan and 3D are not quite in sync.** The 3D arm lights parts in `part_statuses` object order, not in the ring's angular order (`Showcase.tsx`).
6. **No "healthy" baseline state** before the scan in Explore mode. The scan starts complete unless the presenter replays it.

### 7.3 Recommended signature interaction (only defensible behaviour)

| Step | On screen | Data that supports it |
|---|---|---|
| 1 Healthy / potential | Ring at rest: five category arcs with counts, nodes small and neutral, arm large in the centre, labelled "Potential: from public knowledge" | Tree (27 + 9) |
| 2 Inspection replay | Sweep reveals statuses; each reveal flashes the corresponding part, cable or component on the arm (same order) | `status_by_mode`, finding parts |
| 3 Select a scenario | Tap a node (or one of three large "featured findings" cards: **E2-1** cable, **P-1** possible crack, **C-2** bus chain) | `findings[]` |
| 4 Locate | Ring contracts to an arc; the arm grows; camera flies to the target; non-targets ghost | finding-to-target mapping |
| 5 Evidence | The real photo slides in with its model-drawn box animating on; callout text | `photo_annotations` |
| 6 Relationships | Other modes in the same chain highlight, with a short line: "combines into C-2: cascading bus failure" | `compounds[].referenced_modes` |
| 7 Response | Morpheus's recommended action and time-to-failure estimate; for P-1 a link to chapter 05 (simulated recovery) | `recommended_action`, `ttf_*` |
| 8 Reset | "Back to map" restores the ring | — |

**Design changes:**
- Expandable categories: collapsed by default in presentation mode, five large arcs with counts. Tap to expand into nodes.
- Labels only for the expanded category and the selection.
- Node size scaled by risk score.
- Direction-free chain lines.
- Ring rendered at 1.3–1.5× today's size with the arm window doubled.

**Data support:** sufficient for all of the above. One small extension: add wire and component targets per finding to `failures.json` (port `resolveTargetsForFailure`).

**Clearly label:**
- "Statuses are AI vision-model output from photos; not engineer-verified."
- "Time to failure is a model estimate."
- "Chains are engineering judgement."

---

## 8. Showing the intelligence in action

Grounded in recorded data only.

| Visual | What the audience understands | Source data | Real or recreated |
|---|---|---|---|
| **Knowledge to tree** | Public sources become a structured failure tree before anyone looks at the robot | Tree, `sources` in `failures.json`, parts catalogue | Real structure; the animation is illustrative (label "how it works") |
| **Photos to parts** | Each photo is tagged with the parts it shows; agents only check modes for visible parts | `image_tags.json` (37 images: view, parts, servos, components, `shot_id`) | Real |
| **Parallel agents** | 35 photos checked at once; a validator reconciles them | Run counts; per-finding `evidence_photos` and `cross_image_notes` | Real outputs; the parallel timing is not recorded, so do not show durations |
| **Before and after** | "Told" vs "real": spec arm vs traced as-built arm | `annotations.json` | Real (traced by hand) |
| **Ranking** | Findings fall onto a time-to-failure axis (immediate → long-term), sized by severity | `ttf_hours_min`, `severity_score`, `risk_score` | Real model estimates; label them |
| **Rehearsal** | Nominal grasp fails on the faulted twin; 36 tries; one works; fitted grasp verified | `study.json`, 36 sweep clips, verification clip | Real simulation recordings |
| **The comparison** | Without Morpheus: wait for failures to accumulate history. With it: day-one ranked list | — | Conceptual; no benchmark exists. **Do not show numbers** |

**Do not use:**
- live temperatures or voltages;
- "samples/s";
- "112 field reports";
- fleet counts;
- any "accuracy" or "time saved" figure.

None exist.

---

## 9. Cinematic motion and visual direction

### 9.1 Today [Browser]

- Dark graphite background with faint cyan and amber radial glows and a 48 px grid.
- ACES tone mapping, two directional lights (one cyan rim), procedural Lightformer environment, contact shadow, infinite floor grid.
- MeshPhysical clearcoat materials.
- Motion: entrance "rise" (0.8 s), eased camera moves (exponential, about 0.4 s time constant), a scanning ring in the opening, SVG spin and dots.
- Overall: tasteful and coherent, but understated. The arm is lit evenly with no hero lighting, and the panels and ring compete with it for attention.

### 9.2 Direction [Inference: for the reviewer to decide]

- **Identity:** adopt **Morpheus** (credit the team) with its own semantics:
  - **spec blue** `#6f9bff` for paper and CAD;
  - **reality red** `#ff6b76` / `#ff4d5a` for observed evidence;
  - plus the real arm's turquoise for the physical object.
  - Recommend *evolving*, not replacing, the current graphite system: keep the dark neutral, the restraint and the honesty layer; swap cyan for the blue/red meaning; use the Morpheus display face (Unbounded) for chapter titles only.
- **Colour conflict to resolve:** the physical arm is turquoise PLA. In Morpheus semantics blue means "paper".
  - Option A: spec mode renders the arm as a blue wireframe or blueprint (edges plus translucent fill); reality mode renders the real turquoise plastic.
  - The red/blue meaning then lives in light, UI and annotations, not in the plastic.
- **Lighting:** studio three-point setup:
  - a soft key, a cool rim, a warm kicker;
  - a high-contrast "product shot" for the opening;
  - an inspection lighting setup (flat, bright) for evidence;
  - an `AccumulativeShadows` / baked contact shadow (static scenes) instead of the per-frame `ContactShadows`.
- **Materials:** PLA (rough 0.55, subtle subsurface feel via sheen), servo matte black ABS, metallic screw heads only if modelled. Layer-line shader at grazing angles for printed parts.
- **Motion vocabulary:**
  - one easing curve family;
  - camera moves 0.9–1.4 s;
  - UI 0.25–0.45 s;
  - the arm never teleports;
  - the "reality sweep" uses a single plane wipe through the arm (shader clip plane) that converts spec to as-built;
  - the ring sweep is the same gesture in 2D.
- **Continuity:** the arm is the only persistent object. Every chapter is a different shot of it, plus one supporting surface (ring, photo, video wall).
- **Avoid:** particles, neon bloom, fake terminals, glassmorphism stacks (today's `backdrop-filter` blur on every panel is costly on phones and visually busy), dashboard KPI tiles with no meaning.

### 9.3 Asset-led cinematic opportunities

| Moment | Feasible with current assets? |
|---|---|
| Opening reveal: arm emerges from darkness in spec blue, joints settle into the as-built pose | Yes |
| Close-up mechanical inspection of the jaw (P10) with layer lines | Yes (layer-line port) |
| Staged exploded sequence base to gripper | Yes (illustrative) |
| Physical to digital: the reality sweep reveals cables and components, then the arm drops into the ring | Yes, with the as-built overlay |
| Return to full system view at the end | Yes |
| Real photo matched to the 3D view (camera flies to the planned viewpoint, photo cross-fades over the render) | Partly: planned viewpoints exist; matches will be approximate, so label them |

---

## 10. Signature interactions

Prioritised. The first three are recommended; the rest are optional.

| # | Interaction | What happens | Trigger | Audience learns | Assets | Technically accurate? | Complexity | Visual impact | Performance |
|---|---|---|---|---|---|---|---|---|---|
| **1** | **Synchronise with reality** (evolves A + E) | The arm stands in spec blue with CAD annotations. Press the red pill: a red light plane sweeps through the arm, turning it into as-built turquoise; 9 traced cables draw themselves along their routes; driver board, clamps and putty fade in; photo thumbnails fly to their viewpoints | Pill button or → | Real machines differ from their drawings; Morpheus captures the difference from phone photos | GLB, `annotations.json`, `shotlist.json`, `image_tags.json`, photos | Yes, if labelled "cables traced by the team from photos" | Medium | **Very high** | Light: about 20 tubes, a few boxes, 1 clip plane |
| **2** | **Trigger a finding** (B) | Tap E2-1 (or P-1, C-2): the ring collapses to an arc, the camera flies to the camera cable, the cable pulses red along its traced route, the real photo appears with its box drawing on, then the fix and the time-to-failure estimate | Tap a node or card | How a finding is grounded: part, photo, mechanism, fix | Existing data + traced wire | Yes | Medium | **Very high** | Light |
| **3** | **Break the twin, not the robot** (F) | Healthy and faulted pinch side by side; then a 6 × 6 wall of the 36 real rollout clips plays; failures dim; rollout 22 lights; the wall dissolves into the verification rollout at full size | → in chapter 05 | Fault response rehearsed in simulation with zero hardware trials | 36 sweep clips (0.6 MB each, 22 MB total), healthy/faulted clips, verification clip | Yes, with "modelled fault, n = 1, not a trained policy" | Medium (video wall) | **High** | Heavy: use a pre-rendered 6 × 6 mosaic video (about 3–5 MB) instead of 36 decoders |
| 4 | Watch Morpheus think (D) | Photos stream into a grid; each lights the parts it shows on the arm; the validator merges them into ranked findings | → in chapter 03 | Parallel, per-photo checks with cross-checking | `image_tags.json`, findings | Structure yes; timing no (show no durations) | Medium | High | Light |
| 5 | What breaks first | Findings drop onto a time-to-failure axis; the arm tints by urgency | Toggle | Prioritisation | Report data | Yes (model estimates) | Low | Medium–High | Light |
| 6 | The living machine (A) | Opening product shot; first touch hands the camera over | Any touch | It is a real 3D object | Existing | Yes | Low | Medium | — |
| 7 | Explode the assembly (C) | Staged separation | Button | Structure | Existing | Illustrative | Low | Medium | — |
| ✗ | Live telemetry dashboard, fleet roll-up, "Alloy upload" | — | — | — | — | **No**: not built | — | — | — |

---

## 11. Desktop, mobile and meeting-room UX

### 11.1 Three contexts

| Context | Today | What it needs |
|---|---|---|
| **Meeting room** (1920 × 1080 TV or projector, 3–6 m away, one presenter) | Laptop-scale typography (15 px body, 10–12 px labels); arm about 50% of height; ring labels about 10 px; chrome always visible except in clean mode (S) | Presentation type scale; models at 60–75% of height; auto-hiding chrome; large Resume and Return-to-shot controls; clicker support (exists); presenter view on the laptop |
| **Desktop exploration** (mouse, keyboard, 1440–1920) | Good: full panels, keyboard shortcuts, part and fault detail | Interaction in all chapters; findings browser; preset views; hover hints |
| **Mobile** (390 × 844 portrait; 844 × 390 landscape) | Dedicated phone layout: bottom sheet, toolbar above the sheet, swipe between chapters, one-finger rotate in the twin [Browser] | Bigger targets (ring nodes about 26–33 px hit box measured [Browser], toolbar overflow), ring readability, sheet that never covers the arm, adaptive quality |

**Recommendation:** one codebase with **three adaptive layouts** (presentation, desktop, phone) selected by mode and viewport, sharing one scene graph and one store. A single fluid layout cannot satisfy both 4 m reading distance and 390 px thumbs.

### 11.2 Mobile specifics

| Area | Recommendation |
|---|---|
| Gestures | One-finger rotate on the canvas; pinch zoom; two-finger pan. Chapter swipe only on the copy area or chrome. `touch-action: none` on the canvas (verified today: a one-finger drag on the arm does not change chapter) |
| Orientation | Portrait and landscape both supported today; keep |
| Reach | Primary controls in the bottom 30% |
| Hover | No hover-only features (today hover only previews; fine) |
| Quality | DPR cap 1.5; no contact shadow re-render; BVH picking; pause rendering when hidden |
| Hotspots | 44 px minimum; collapsed ring categories |
| Model size | Keep the arm at 45%+ of the viewport height; the sheet should peek, not cover |

### 11.3 Meeting-room type scale (proposal)

| Role | Explore desktop | Presentation 1080p | Presentation 4K |
|---|---|---|---|
| Chapter title | 38–56 px | 64–80 px | ×2 |
| Supporting line | 15–17 px | 26–30 px | ×2 |
| Data label | 11–13 px | 18–20 px | ×2 |
| Ring label | 8–10 px (today) | 20 px (expanded category only) | ×2 |

Use `clamp()` against `vh` in presentation mode so it scales with the display, not the window width.

---

## 12. Reliability and live-demonstration safeguards

### 12.1 Browser checks

All [Browser]: Playwright, Chromium, SwiftShader software WebGL. Results are filled in from `capture-log.txt`.

| Check | Result |
|---|---|
| Console or page errors on every chapter (1920, 1440, 1024, 390, 844 × 390) | **None** |
| First load, unthrottled local server | 18 requests, 5.34 MB uncompressed; largest `robot/so101.glb` 3.55 MB, then JS chunks of 393, 368, 174, 173 and 172 KB |
| First load throttled to 4 Mbps, 150 ms latency | Boot screen still showing at 4.5 s; network idle after **12.0 s** (`states/loading-4mbps-*.jpg`) |
| **3D model request blocked** (simulating a missing or failed `.glb`) | **Whole app replaced by "Application error: a client-side exception has occurred"** on every chapter; the still-image fallback is not used (`states/model-missing-opening.jpg`, `states/model-missing-twin.jpg`). Page errors: "Could not load robot/so101.glb: Failed to fetch". **Highest-priority live-demo risk** |
| WebGL disabled | Still image replaces the arm; chapters and part lists still work (`states/no-webgl-*.jpg`) |
| `?present=1` (invalid track) | **App crashes**: "Application error…"; page error "R is not iterable" (`states/bug-present-param-invalid.jpg`) |
| Space key with a failure node focused | **Advances to the next chapter (`#workflow`) and loses the selection** instead of only selecting the node |
| prefers-reduced-motion | Renders; scan complete immediately; no errors (`states/reduced-motion-faults.jpg`) |
| Frame rate | **Not measured**: software rendering in this environment does not represent a real GPU |
| Real devices (iPhone, Android, meeting-room PC) | **Not tested** |


### 12.2 Risk register

| Risk | Today | Recommendation |
|---|---|---|
| Model fails to load | No error boundary (see §12.1 result) | Error boundary around the canvas; fall back to `fallback.png` plus the full DOM experience; retry button |
| JSON fails to load | Boot screen never clears [Source] | Timeout plus message; bundle the JSON into the JS for the demo build |
| WebGL unavailable | Still image replaces the arm; all chapters still work [Browser] | Keep; add a "3D unavailable" note |
| WebGL context lost (GPU reset, sleep) | No handler [Source] | `webglcontextlost` / `webglcontextrestored` handling; remount the canvas |
| Shader compile stalls | Not measured | `gl.compile(scene, camera)` behind the loader; pre-warm the materials of all render modes |
| Frame rate | Not measurable here (software GL). Continuous rendering, about 243k triangles + shadow pass + clearcoat | `frameloop="demand"` with invalidate on change; meshopt; drop clearcoat; quality tiers (High: DPR 2, shadows, AO · Medium: DPR 1.5 · Low: DPR 1, no shadow) chosen by a 1 s benchmark at load |
| GPU memory | GLB non-indexed after crease normals (about 5× vertex memory) | Bake normals at build time; keep indexed |
| Mobile thermals | Canvas renders behind hidden scenes | Pause when hidden or tab-inactive |
| First load | About 0.6 MB gzip JS + 1.5 MB gzip GLB + 140 KB JSON; see §12.1 for the 4 Mbps timing | Meshopt (under 1 MB GLB); preload the next chapter's media; poster frames |
| Network dependencies | None at runtime (fonts, model, data, media all local) [Source] | Keep. Never add live APIs to the presentation |
| Determinism | Store is deterministic; animations time-based; Articulate sinusoid depends on wall time | Reset Demo command; seedable sequences; presentation always starts at stop 1 |
| State persistence | None (refresh returns to the opening) | Persist the bookmark to `sessionStorage` so an accidental reload resumes |
| Reduced motion | Supported [Browser] | Keep |
| Browser compatibility | Tested Chromium only | Rehearse on the meeting-room browser; Safari (iPad) check; Firefox check |

### 12.3 Preflight

A **Preflight** screen (`?preflight` or a key) before the talk:
- verifies WebGL2, the GPU renderer string and frame time;
- confirms the GLB, JSON, all evidence images and videos load and decode;
- warms the shaders;
- checks fullscreen availability;
- shows a green or red list, and offers the quality tier.

All of this is local and takes under 5 s.

### 12.4 Offline and cached package

- The static export already works from any folder, so a **USB or laptop-local copy** (`npx serve out`, or opening it through a tiny local server) is feasible today.
- Recommend a `demo.zip` build with all media plus a service worker. After one load the hosted version then works without Wi-Fi.

### 12.5 Performance budget (recommendation)

| Item | Budget |
|---|---|
| JS (gzip) | ≤ 600 KB total, ≤ 250 KB before the first frame of the hero |
| GLB | ≤ 1.2 MB (meshopt), ≤ 150k rendered triangles in Explore, ≤ 250k in hero close-ups (LOD) |
| Draw calls | ≤ 60 |
| First interactive frame | ≤ 2.5 s on 50 Mbps; ≤ 6 s on 4 Mbps |
| Frame rate | 60 fps on a 2022+ laptop iGPU at 1080p; ≥ 30 fps on a mid-range phone |
| Video | Pre-encoded at 1080p ≤ 2.5 Mbps for room display; 720p for phones; total ≤ 15 MB per chapter, loaded on approach |
| Memory | ≤ 300 MB GPU |

---


## 13. The existing design system [Source: `showcase/app/globals.css`, components]

### 13.1 Tokens

| Token | Value | Use |
|---|---|---|
| `--bg` | `#0a0c0f` | Page |
| `--panel` | `rgba(15,19,24,0.86)` + `backdrop-filter: blur(16px)` | Side panels |
| `--panel-solid` | `#11151a` | Mobile menu sheet |
| `--line` / `--line-2` | `rgba(170,188,204,0.13)` / `0.22` | Borders |
| `--ink` / `--ink-2` / `--dim` | `#ede9e2` / `#b4bcc4` / `#75818c` | Text tiers (dim 4.9:1 on bg) |
| `--titanium` | `#c9ccd1` | Second line of the hero headline |
| `--accent` / `--accent-ink` | `#5fe0ff` / `#04181f` | Cyan accent, focus, selection |
| `--critical` / `--caution` / `--ok` / `--neutral` | `#ff5b4d` / `#ffb648` / `#58d39a` / `#4b5866` | Status (neutral 2.7:1, fails non-text contrast) |
| `--graphite` | `#12161b` | **Defined, unused** |
| `--ease` | `cubic-bezier(0.22, 1, 0.36, 1)` | The only easing curve |
| Arm material | as-built `#3fb4d4` (rough 0.58, metal 0.02); CAD grey `#cfd3d8`; servo `#23262b`; camera `#1f2b26`; all `MeshPhysicalMaterial` clearcoat 0.25 | 3D |
| Tones on the arm | select `#5fe0ff`, critical `#ff5b4d`, caution `#ffb648`, neutral `#8fd8ff`, ok `#58d39a` | 3D status |

**Backgrounds:**
- `linear-gradient(180deg, #0c0f13, #0a0c0f 60%, #08090b)`;
- radial cyan glow `rgba(95,224,255,.07)` at 68% 45%;
- radial amber `rgba(255,182,72,.035)` bottom-left;
- a 48 px grid at `rgba(170,188,204,.035)` masked by an ellipse.

**Shadows:** notes `0 20px 60px rgba(0,0,0,.5)`; evidence pins `0 2px 10px rgba(0,0,0,.5)`.

### 13.2 Typography

- **Families:** Inter Tight Variable (UI; 400 body, 500/600 emphasis) and IBM Plex Mono 400/500/600 (labels, uppercase, `letter-spacing .06em`). Both self-hosted via fontsource.
- **Sizes:**
  - body 15 px / 1.5;
  - h1 `clamp(34px, 3.7vw, 56px)`;
  - h2 `clamp(26px, 2.6vw, 38px)`;
  - twin h2 `clamp(24px, 2.2vw, 32px)`;
  - **25 distinct fixed font sizes** between 10 px and 46 px, including half-pixel steps: no type scale.
- **Mono label base:** 11.5 px, with overrides at 10–13 px.

### 13.3 Layout, spacing, radii, breakpoints

- **Layout:**
  - fixed top bar 64 px and bottom bar 76 px (phone 56/68, landscape 48/56);
  - the stage is a full-viewport canvas;
  - scenes overlay absolutely positioned copy and a 380 px right panel.
- **Spacing:** no scale (4, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 22, 26, 28 px).
- **Radii:** 999 px pills (16 uses), 22/20/18/16/14/12/10/8/6/4/2 px.
- **Breakpoints:**
  - CSS: `max-width: 1180px`, `1000px`, `760px`, `min-width: 600px`;
  - JS (`useViewport`): `mobile = w < 760 || (w < 1000 && h > w) || (h < 520 && w < 1000)`, `landscape = w > h && h < 520`.
  - The two can diverge, because layouts are class-driven by JS (`.is-mobile`, `.is-landscape`).

### 13.4 Motion

| Name | Duration and easing |
|---|---|
| Scene entrance `rise` | 0.8 s `--ease`; children staggered 0.08 / 0.16 s |
| Camera, framing | exponential ease, `k = min(1, dt·2.6)` (about 0.4 s time constant) |
| Joints | slerp `dt·6` |
| Ring spin | 90 s linear |
| Selected halo / critical pulse | 1.6 s / 2.4 s |
| Node reveal `pop` | 0.6 s |
| Chord dashes, packets | 1.2 s / 1.8–2.6 s |
| Scan replay | 7.0 s linear |
| Challenge part cycle | 420 ms per part |
| UI transitions | 0.2–0.7 s |
| Reduced motion | All CSS transitions to 0.001 ms; camera snaps; no spin, scan or cycle |

### 13.5 Icons and components

- **Icons:** seven inline SVG icons (24 px grid, 1.6 stroke). No icon library, no favicon, no logo asset.
- **Components:**
  - pill buttons (`.btn` primary ink fill, ghost outline);
  - segmented controls;
  - 36 px icon buttons (below 44 px);
  - 44/48 px nav buttons;
  - chips (mono 11.5 px with status dot);
  - status pills;
  - glass side panel (becomes a bottom sheet on phones);
  - floating toolbar;
  - tabs;
  - notes card;
  - bottom menu sheet;
  - boot loader;
  - watermark.

### 13.6 Inconsistencies and weaknesses

- **Duplicated values:**
  - near-duplicate dark fills: 12 variants;
  - cyan `#5fe0ff` hard-coded 14 times in TSX;
  - status colours defined in three places (CSS variables, `Robot.tsx` `TONE`, `RadialMap.tsx` `FILL`).
- **Sizing:** no type scale (25 sizes); magic offsets (`bottom: 124px`, `calc(44% + 8px)`, toolbar `-200px`); duplicate selector blocks for landscape.
- **Contrast and targets:** inconclusive grey fails contrast; touch targets under 44 px (icons 36, chips about 30, evidence pins 24).
- **Brand:** the cyan accent has no meaning, and the site uses the team name, not the product name.

### 13.7 Retain, evolve or replace?

**Evolve.** Keep:
- the dark neutral base and restraint;
- the honest status language and its four tones;
- the single easing family;
- self-hosted fonts.

Replace:
- the meaningless cyan with Morpheus blue (spec) and red (reality) semantics;
- the ad-hoc sizes with a two-mode type scale (*explore* and *presentation*).

Then:
- consolidate colours into one token file shared by CSS and the 3D code;
- remove most `backdrop-filter` use;
- move chapter titles to the Morpheus display face.

---

## 14. Technical handover

### 14.1 Stack [Source: `showcase/package.json`, installed versions]

| Package | Version | Notes |
|---|---|---|
| next | 15.5.29 | App Router, `output: "export"` (static), `trailingSlash`, `assetPrefix: "."`, `images.unoptimized` |
| react / react-dom | 19.3.1 | |
| three | 0.187.0 | |
| @react-three/fiber | 9.8.2 | |
| @react-three/drei | 10.7.9 | useGLTF, OrbitControls, Environment + Lightformer, ContactShadows, Grid, Html, useProgress |
| typescript | 5.8.3 | strict |
| @fontsource-variable/inter-tight, @fontsource/ibm-plex-mono | 5.3.x | self-hosted |
| State | none (hand-rolled `useSyncExternalStore` store, `lib/store.ts`) | zustand is present only transitively |
| Animation | none (CSS, SVG SMIL, `useFrame` damping) | No GSAP, framer-motion or postprocessing |
| Python build | `trimesh`, `fast_simplification`, `numpy`, `Pillow` (`scripts/build_data.py`) | Needs the team repo clone as input |

### 14.2 Repository tree (`showcase/`)

```
app/            layout.tsx (metadata, fonts) · page.tsx (renders ShowcaseLoader) · globals.css (465 lines, the whole design system)
components/     ShowcaseLoader.tsx (dynamic import, ssr:false)
                Showcase.tsx (434: controller: viewport, URL/hash, keys, swipe, beats, scan clock, camera/framing, chrome)
                scenes.tsx (371: the six scene bodies)
                Details.tsx (159: fault detail, evidence viewer)
                RadialMap.tsx (221: SVG ring)
                robot/RobotStage.tsx (144: Canvas, rig, controls, lights, env, shadows, grid, scan ring)
                robot/Robot.tsx (240: URDF tree from GLB + robot.json, materials, highlight, x-ray, explode, isolate, pick)
content/story.ts  all copy, presenter notes, tracks, with `src` and `todo` fields
lib/            store.ts (77) · data.ts (128: types, selectors) · registry.ts (part world positions)
scripts/        build_data.py (206: STL→GLB, failures.json, evidence crops, privacy blur/exclusions) · postbuild.mjs (font URL fix)
public/         robot/so101.glb 3.4 MB (1.5 MB gzip) · robot/fallback.png 596 KB · data/failures.json 140 KB · data/robot.json 8 KB
                evidence/*.jpg 40 files 3.6 MB · media/antioch-segment.mp4 1.6 MB (720p, 46 s) · media/rollout-37.jpg
docs/           ARCHITECTURE, ASSETS_AND_ATTRIBUTION, LIMITATIONS_AND_PLACEHOLDERS, PRESENTER_SCRIPTS, REPO_COMPARISON, TEST_REPORT, screenshots/
```

**Routes:** a single route `/`. Chapters are store state mirrored to `#opening`, `#challenge`, `#twin`, `#faults`, `#workflow`, `#achieved` (via `history.replaceState`, so the Back button leaves the site).

**URL parameters:** `?present=30s|2min|5min`, `?clean=1`.

### 14.3 Rendering

| Area | Configuration |
|---|---|
| Canvas | `dpr [1, 2]`, fov 30, near 0.01, `antialias`, `alpha`, `powerPreference: high-performance`, ACES filmic, exposure 1.05, `frameloop` always (continuous) |
| Lights | ambient 0.18; key directional `[0.6, 1.2, 0.8]` 1.6 `#fff6ea`; rim `[-0.9, 0.5, -0.7]` 1.1 `#5fd4ff`; procedural `Environment` (res 256, 1 frame) with four Lightformers; `ContactShadows` res 512 every frame; infinite `Grid` |
| Camera rig | Spherical az/el/dist around a target, eased each frame. Arm placed on screen with `camera.setViewOffset` from per-scene `framing {x, y, zoom}` (`framingFor` / `framingBase` in `Showcase.tsx`). Presets: opening `{az .78, el .2, dist .95}`, challenge `{-.55, .28, 1.0}`, twin `{.95, .3, .92}`, faults `{.65, .3, .95}`, workflow `{.3, .25, 1.0}`, achieved `{-.95, .16, .95}`. Selection focuses on the centroid of the affected parts (60%) |
| Controls | OrbitControls only in the twin scene; pan off; damping 0.08; distance 0.32 … max(1.6, dist/zoom × 1.25); polar 0.15 … π/2 − 0.04; manual spin 0.12 rad/s in faults and outcome |
| Model | GLB: flat 15 named meshes (one per STL), 197,158 unique triangles, no materials or textures. At runtime a URDF tree (10 links, 9 joints) is rebuilt from `robot.json` and meshes are re-instanced per visual (19 draw calls, about 243k rendered triangles). `toCreasedNormals` at 32° makes geometry non-indexed |
| Materials | One `MeshPhysicalMaterial` per mesh, clearcoat, **always `transparent: true`** |
| Picking | R3F pointer events (default raycaster, no BVH), twin scene only; drags over 6 px ignored |

### 14.4 Fault map data (`public/data/failures.json`) [Source]

```ts
modes[27]:     { id, category: servo|electronics|printed|fastener, title, mechanism,
                 detections[{code, detail}], applicable_parts[], visual_cues, differential, diagnostic_node_ids }
compounds[9]:  { id: C-1…C-9, title, why, from[], referenced_modes[], detections[] }
parts[26]:     { id: P1…P11|C1|C2|M1…M6|E1…E4|F1…F3, name, category, link, joint }
proxy_parts:   { E1:[P11], E2:[C2,P5,P6], E3:[P1], E4:[M1…M6], F1:[M1…M6], F2:[P5,P6,P8,C1], F3:[P1] }
run:           { run_id: "20261205-032405", counts{images_tagged 37, images_assessed 35, entries_total 30,
                 confirmed 7, suspected 8, inconclusive 12, cleared 3, critical 4, …}, part_statuses{26} }
findings[30]:  { priority_rank, failure_mode_id, status, severity, confidence, summary, recommended_action,
                 ttf_bucket, ttf_hours_min, risk_score, evidence_photos[], cross_image_notes, parts[] }
status_by_mode{27}, compound_status{8}  (C-8 untested)
evidence[40]:  { id, mode, image, photo, caption, width, height,
                 callouts[{label, detail, role, shape, box:[x0,y0,x1,y1] normalised}] }
```

**Gaps for the proposed experiences:**
- traced wires and components are absent (add from `annotations.json`);
- finding-to-wire and finding-to-component targets are absent (port from `failures.js:154-217`);
- photo-to-viewpoint links are absent (`image_tags.json` `shot_id` + `shotlist.json`);
- simulation clip index is absent (from `docs/antioch-study/`).

### 14.5 Deployment

- **Build:** static export (`npm run build` = `next build && node scripts/postbuild.mjs`).
  - **Important:** `next build` alone produces broken font URLs.
- **Output:** `out/` (12 MB) works from any folder or sub-path (relative URLs).
- **Vercel:** Root Directory `showcase`, no environment variables, no `vercel.json`. Not yet deployed.
- **Private copy:** a private Claude artifact copy exists (model served from an uploaded asset); not checked in a browser after publication.

### 14.6 Known bugs and technical debt [Source unless marked]

| # | Issue | Where | Severity for a live demo |
|---|---|---|---|
| 1 | Unknown `?present=` value throws and crashes the app | `lib/store.ts:73`, `Showcase.tsx:118` | Medium (only if the link is mistyped). See §12 for the browser result |
| 2 | No error boundary; model or JSON load failure leaves the boot screen or a blank page; the still-image fallback covers only "no WebGL" | `Showcase.tsx:112-113`, `RobotStage.tsx` | **High.** See §12 |
| 3 | Space on a focused fault node selects it **and** advances (global key handler) | `Showcase.tsx:189`, `RadialMap.tsx:200` | Medium |
| 4 | Whole-store subscription plus a per-frame `setState` during the 7 s scan re-renders the whole tree at 60 Hz | `Showcase.tsx:101, 155-166` | Medium (phones) |
| 5 | Canvas renders continuously, including behind the full-screen Inspection scene | `RobotStage.tsx` | Medium (battery, heat) |
| 6 | All materials permanently transparent, plus clearcoat | `Robot.tsx:235-238` | Low–Medium |
| 7 | Brute-force hover raycast (~243k triangles), no BVH | `Robot.tsx:366-372` | Medium (phones) |
| 8 | Per-frame allocations in `useFrame` | `Robot.tsx:306-318`, `RobotStage.tsx:68-69` | Low |
| 9 | `replaceState`: the Back button leaves the site; empty hash does not return to the opening | `Showcase.tsx:120-132` | Low |
| 10 | Reduced-motion preference read once; viewport on `resize` only | `Showcase.tsx:114`, `:13-25` | Low |
| 11 | Hard-coded copy outside `story.ts` ("37 simulated rollouts", "/ 36", legend text) | `scenes.tsx` | Low (drift) |
| 12 | "37 photos inspected" vs 35 assessed | `scenes.tsx` Outcome stats | **Accuracy** |
| 13 | Font-path fix depends on a post-build script | `scripts/postbuild.mjs` | Low |
| 14 | Data pipeline needs the team repo clone and Python libraries; not reproducible from this repo alone | `scripts/build_data.py` | Low |

### 14.7 Is the stack sufficient?

**Yes.** Recommended additions only where they materially help:

| Addition | Why | Size | Verdict |
|---|---|---|---|
| `three-mesh-bvh` | Fast picking and hover on phones | about 50 KB gzip | Recommend |
| `meshoptimizer` / `gltfpack` (build-time) + drei's meshopt decoder | GLB 3.4 MB → under 1 MB, no runtime CDN (drei's Draco default fetches decoders from gstatic, so avoid Draco or self-host it) | build-time | Recommend |
| `@react-three/postprocessing` | Subtle SSAO, vignette and selective bloom on status highlights | about 60 KB | Optional; only with a quality tier |
| GSAP or framer-motion | Timeline choreography | 25–50 KB | **Not needed**: a small `Sequence` clock in the store plus `useFrame` covers it. Reconsider only if chapter choreography becomes complex |
| `@react-three/drei` `AccumulativeShadows` | Higher-quality static shadow | 0 (already installed) | Recommend for still shots |
| Rerun SDK (offline, Python) | Export joint trajectories from `.rrd` for a simulated trajectory replay | build-time | Optional |

---

## 15. Independent scoring of the current implementation

Scores are deliberately unflattering. Evidence references are to sections and screenshots.

| Dimension | Score /10 | Evidence |
|---|---|---|
| Immediate first impression | **6** | Clean dark hero with a real, rotating 3D arm and a confident headline (`desk-01-opening.jpg`). But the arm sits at mid-scale, the headline is generic, there is no product name, and the scan ring reads as decoration |
| Wow factor | **4** | Nothing happens that an executive hasn't seen in a product page. No reveal, no transformation, no moment |
| Cinematic quality | **4** | Even lighting, no hero shots, one easing curve used well but no choreography; transitions are fades and camera eases |
| Visual sophistication | **6** | Consistent, restrained, good typography pairing, careful status colours. Dashboard density in chapters 03–05; 25 font sizes; glass panels |
| Engineering credibility | **8** | Real CAD, real findings, real photos with model boxes, real simulation, explicit caveats and sources (`content/story.ts`). Minus: "37 photos inspected" (35 assessed); the Articulate motion is not labelled illustrative |
| Originality | **5** | Radial map plus twin is distinctive; the overall template (copy left, panel right) is familiar. The team's best idea (Morpheus blue to red) is unused |
| Storytelling | **6** | A clear, honest six-chapter arc with tracks and notes. But chapters explain rather than show; the problem and the payoff lack a visual |
| 3D interaction | **5** | Good in the twin (pick, isolate, explode, x-ray, finish) and the camera never fights the user [Browser]; but the arm is untouchable in five of six chapters; no pan, no joint control, weak explode |
| Fault map experience | **5** | Rich, correct and linked to the 3D arm and evidence; scan replay is a good idea. Unreadable at distance, dense, tiny arm, no progressive disclosure |
| Depth of exploration | **7** | 26 parts, 27 modes, 9 chains, 30 findings, 40 evidence photos with callouts, a simulation video; all reachable |
| Presenter usability | **6** | Tracks, notes, clicker keys, fullscreen, clean mode, no auto-advance. No Resume, no pause per sequence, no presenter view, small type |
| Executive audience appeal | **5** | Honest and clear, but reads as a technical tool; no infrastructure framing; numbers in lists |
| Meeting-room readability | **3** | 15 px body and 8–12 px labels on a 1080p display are unreadable beyond about 2 m |
| Mobile usability | **6** | A dedicated phone layout that works [Browser]; overflowing toolbar, tiny ring targets, the jaw selection pushes the arm under the title (`phone-twin-part.jpg`) |
| Performance | **5** | Works under software rendering; but 3.4 MB GLB, continuous 60 fps rendering even when hidden, about 243k triangles + shadow pass, 60 Hz whole-tree re-render during the scan |
| Reliability | **4** | Static, no runtime network, no console errors. But no error boundary or model fallback (§12.1), `?present=` crash, Space-key double action |
| Memorability | **4** | No single moment people will retell |
| Deployment readiness | **4** | The build is ready for Vercel or offline use. Blocked by unconfirmed award and naming, privacy in evidence photos, unlicensed team material and partner marks |

### 15.1 Ten biggest weaknesses

1. No signature moment; nothing transforms.
2. Meeting-room illegibility (type and ring labels).
3. 3D interaction confined to one chapter.
4. The fault map is dense and small at distance; the arm in it is tiny.
5. The Morpheus idea and brand are absent.
6. The most compelling real assets are missing or buried: traced cables and components; the 36-rollout set; the evidence photos.
7. No Resume or bookmark, and no per-sequence pause or replay.
8. Reliability: no error boundary or model fallback; `?present=` crash; Space-key collision.
9. Dashboard template repeated (copy left, panel right) across chapters.
10. Unverified or slightly inaccurate claims and privacy issues (photo count, bystanders, award).

### 15.2 Five highest-impact opportunities

| Opportunity | Impact (1–5) | Effort (1–5) |
|---|---|---|
| Synchronise with reality (blue to red, as-built overlay) | 5 | 3 |
| Touchable arm in every chapter, with Resume and Return to shot | 5 | 2 |
| Trigger a finding (ring to arm to photo to fix) | 5 | 3 |
| Break the twin (rollout wall to verification) | 4 | 2 |
| Presentation type scale and layout (meeting room) | 4 | 2 |

### 15.3 Protect

- **Honesty and content layer:** `content/story.ts` with `src`/`todo`, the caveats, "replay, not live telemetry".
- **Architecture:** the persistent canvas plus store architecture; the static, offline-capable build with no secrets.
- **3D twin:** the data pipeline (`build_data.py`), part-to-mode linkage, the twin toolbar.
- **Map and evidence:** the radial map's data model and chain chords; the scan replay concept; the evidence viewer and its privacy crops.
- **Presenting:** presentation tracks and notes; keyboard and clicker support; reduced motion; no-WebGL fallback; the phone layout's fundamentals.

### 15.4 Remove or demote

- The challenge-scene 420 ms part cycling.
- The decorative scan ring in the opening.
- The unlabelled "Articulate" sinusoid (replace it with real poses and sliders).
- Pipeline text cards (replace them with the visual sequence).
- Glass blur on every panel.
- The 30-second track can merge into the 2-minute track's first three stops.

### 15.5 Structural versus cosmetic

| Structural | Cosmetic |
|---|---|
| Camera authority and interaction in every chapter | Palette and brand |
| Bookmark and Resume; `Sequence` clock | Type scale |
| As-built overlay data and finding-to-target mapping | Lighting and materials |
| Ring with progressive disclosure | Iconography |
| Presentation layout mode | Transitions |
| Error handling and preflight | Microcopy |
| Render-loop performance | |

### 15.6 What stops it being exceptional

- **It explains instead of demonstrating.** The data is strong and the craft is decent, but the site tells the audience what Morpheus does in panels of text rather than letting them watch the robot's "told" version become its "real" version and then break, safely, in simulation.
- **The best real material sits in the team's original viewers and the simulation bundle, unused.**
- **It is built for a laptop at arm's length, not a room.**

---

## 16. Visual evidence

**How it was captured**
- Playwright (Chromium 1.x bundled) against the static build (`showcase/out`) served locally.
- Software WebGL (SwiftShader). Lighting and anti-aliasing match a GPU; frame rate does not.
- Desktop at device scale 1; phones at device scale 2.
- PNGs were converted to JPEG q85 to keep the repository small.
- Capture scripts: `/tmp/…/scratchpad/qa/audit.js`, `originals.js` and `present-bad.js`. They are in the scratchpad, not committed; available on request.

**Originals**
- The team repo's viewers were served locally.
- The jsDelivr CDN imports (three 0.170.0, urdf-loader 0.12.6) were fulfilled from the identical npm packages, because the CDN is blocked in this environment.
- Google Fonts were blocked, so the originals render in fallback fonts.

**Recordings** (`recordings/*.webm`, 1280 × 720)

| File | Shows |
|---|---|
| `01-opening-load.webm` | First load, boot screen, opening hero |
| `02-failure-map-replay-and-select.webm` | Inspection replay sweep, then E2-1 and C-2 selection |
| `03-twin-rotate-select-explode-xray.webm` | Drag rotate, select the jaw, explode, x-ray |
| `04-presentation-2min-all-stops.webm` | The 2-minute presentation, all eight stops |

The recordings were made under software rendering, so motion is less smooth than on a real GPU. They show choreography, not performance.

**Screenshot index**


#### `1920x1080/` (40 files)

| File | Shows |
|---|---|
| [`1920x1080/desk-01-opening.jpg`](audit-screenshots/1920x1080/desk-01-opening.jpg) | Opening chapter |
| [`1920x1080/desk-02-challenge.jpg`](audit-screenshots/1920x1080/desk-02-challenge.jpg) | Challenge chapter |
| [`1920x1080/desk-03-twin.jpg`](audit-screenshots/1920x1080/desk-03-twin.jpg) | Digital twin chapter |
| [`1920x1080/desk-04-faults.jpg`](audit-screenshots/1920x1080/desk-04-faults.jpg) | Failure map chapter |
| [`1920x1080/desk-05-workflow.jpg`](audit-screenshots/1920x1080/desk-05-workflow.jpg) | Inspection chapter |
| [`1920x1080/desk-06-achieved.jpg`](audit-screenshots/1920x1080/desk-06-achieved.jpg) | Outcome chapter |
| [`1920x1080/desk-achieved-a-built.jpg`](audit-screenshots/1920x1080/desk-achieved-a-built.jpg) | Outcome, "What we built" |
| [`1920x1080/desk-achieved-b-applications.jpg`](audit-screenshots/1920x1080/desk-achieved-b-applications.jpg) | Outcome, "Where it could go" |
| [`1920x1080/desk-explore-topbar.jpg`](audit-screenshots/1920x1080/desk-explore-topbar.jpg) | Explore mode top bar after Esc |
| [`1920x1080/desk-faults-a-replay-2s.jpg`](audit-screenshots/1920x1080/desk-faults-a-replay-2s.jpg) | Map, inspection replay at about 2 s |
| [`1920x1080/desk-faults-b-replay-4.5s.jpg`](audit-screenshots/1920x1080/desk-faults-b-replay-4.5s.jpg) | Map, replay at about 4.5 s |
| [`1920x1080/desk-faults-c-replay-done.jpg`](audit-screenshots/1920x1080/desk-faults-c-replay-done.jpg) | Map, replay complete |
| [`1920x1080/desk-faults-d-E2-1-selected.jpg`](audit-screenshots/1920x1080/desk-faults-d-E2-1-selected.jpg) | Map, E2-1 selected (detail panel, parts tinted, camera turned) |
| [`1920x1080/desk-faults-e-chain-C-2.jpg`](audit-screenshots/1920x1080/desk-faults-e-chain-C-2.jpg) | Map, chain C-2 selected (chords) |
| [`1920x1080/desk-faults-f-P-1.jpg`](audit-screenshots/1920x1080/desk-faults-f-P-1.jpg) | Map, P-1 selected |
| [`1920x1080/desk-present-00-start.jpg`](audit-screenshots/1920x1080/desk-present-00-start.jpg) | Presentation 2 min, stop 1 |
| [`1920x1080/desk-present-01-notes.jpg`](audit-screenshots/1920x1080/desk-present-01-notes.jpg) | Presentation, presenter notes open |
| [`1920x1080/desk-present-02-stop2.jpg`](audit-screenshots/1920x1080/desk-present-02-stop2.jpg) | Presentation 2 min, 2 stop2 |
| [`1920x1080/desk-present-03-stop3.jpg`](audit-screenshots/1920x1080/desk-present-03-stop3.jpg) | Presentation 2 min, 3 stop3 |
| [`1920x1080/desk-present-04-stop4.jpg`](audit-screenshots/1920x1080/desk-present-04-stop4.jpg) | Presentation 2 min, 4 stop4 |
| [`1920x1080/desk-present-05-stop5.jpg`](audit-screenshots/1920x1080/desk-present-05-stop5.jpg) | Presentation 2 min, 5 stop5 |
| [`1920x1080/desk-present-06-stop6.jpg`](audit-screenshots/1920x1080/desk-present-06-stop6.jpg) | Presentation 2 min, 6 stop6 |
| [`1920x1080/desk-present-07-stop7.jpg`](audit-screenshots/1920x1080/desk-present-07-stop7.jpg) | Presentation 2 min, 7 stop7 |
| [`1920x1080/desk-present-08-stop8.jpg`](audit-screenshots/1920x1080/desk-present-08-stop8.jpg) | Presentation 2 min, 8 stop8 |
| [`1920x1080/desk-present-clean-mode.jpg`](audit-screenshots/1920x1080/desk-present-clean-mode.jpg) | Screenshot / clean mode (S) |
| [`1920x1080/desk-present-detour-explore.jpg`](audit-screenshots/1920x1080/desk-present-detour-explore.jpg) | Presentation detour: back at the twin, arm dragged and a part picked |
| [`1920x1080/desk-present-detour-jump-to-map.jpg`](audit-screenshots/1920x1080/desk-present-detour-jump-to-map.jpg) | Presentation detour: jumped to map with 4, F1-1 selected |
| [`1920x1080/desk-present-detour-resume.jpg`](audit-screenshots/1920x1080/desk-present-detour-resume.jpg) | After detour, pressing → (where the presentation resumes) |
| [`1920x1080/desk-twin-a-default.jpg`](audit-screenshots/1920x1080/desk-twin-a-default.jpg) | Twin, default (Articulate motion running) |
| [`1920x1080/desk-twin-b-part-selected.jpg`](audit-screenshots/1920x1080/desk-twin-b-part-selected.jpg) | Twin, "Moving jaw" chip selected (camera crops arm top at 1920) |
| [`1920x1080/desk-twin-c-isolate.jpg`](audit-screenshots/1920x1080/desk-twin-c-isolate.jpg) | Twin, Isolate |
| [`1920x1080/desk-twin-d-exploded.jpg`](audit-screenshots/1920x1080/desk-twin-d-exploded.jpg) | Twin, Exploded (E) |
| [`1920x1080/desk-twin-e-xray.jpg`](audit-screenshots/1920x1080/desk-twin-e-xray.jpg) | Twin, X-ray (X) |
| [`1920x1080/desk-twin-f-cad-grey.jpg`](audit-screenshots/1920x1080/desk-twin-f-cad-grey.jpg) | Twin, CAD grey finish |
| [`1920x1080/desk-twin-g-after-drag.jpg`](audit-screenshots/1920x1080/desk-twin-g-after-drag.jpg) | Twin, immediately after a mouse drag |
| [`1920x1080/desk-twin-h-after-drag-5s-idle.jpg`](audit-screenshots/1920x1080/desk-twin-h-after-drag-5s-idle.jpg) | Twin, 5 s idle after drag (camera holds the user view) |
| [`1920x1080/desk-twin-i-wheel-zoom.jpg`](audit-screenshots/1920x1080/desk-twin-i-wheel-zoom.jpg) | Twin, after mouse-wheel zoom |
| [`1920x1080/desk-workflow-0-pipeline.jpg`](audit-screenshots/1920x1080/desk-workflow-0-pipeline.jpg) | Inspection, pipeline and evidence viewer |
| [`1920x1080/desk-workflow-a-evidence-from-map.jpg`](audit-screenshots/1920x1080/desk-workflow-a-evidence-from-map.jpg) | Inspection, evidence opened from the map thumbnail |
| [`1920x1080/desk-workflow-c-simulation.jpg`](audit-screenshots/1920x1080/desk-workflow-c-simulation.jpg) | Inspection, "Rehearsed in simulation" tab |

#### `1440x900/` (24 files)

| File | Shows |
|---|---|
| [`1440x900/desk-01-opening.jpg`](audit-screenshots/1440x900/desk-01-opening.jpg) | Opening chapter |
| [`1440x900/desk-02-challenge.jpg`](audit-screenshots/1440x900/desk-02-challenge.jpg) | Challenge chapter |
| [`1440x900/desk-03-twin.jpg`](audit-screenshots/1440x900/desk-03-twin.jpg) | Digital twin chapter |
| [`1440x900/desk-04-faults.jpg`](audit-screenshots/1440x900/desk-04-faults.jpg) | Failure map chapter |
| [`1440x900/desk-05-workflow.jpg`](audit-screenshots/1440x900/desk-05-workflow.jpg) | Inspection chapter |
| [`1440x900/desk-06-achieved.jpg`](audit-screenshots/1440x900/desk-06-achieved.jpg) | Outcome chapter |
| [`1440x900/desk-achieved-b-applications.jpg`](audit-screenshots/1440x900/desk-achieved-b-applications.jpg) | Outcome, "Where it could go" |
| [`1440x900/desk-faults-a-replay-2s.jpg`](audit-screenshots/1440x900/desk-faults-a-replay-2s.jpg) | Map, inspection replay at about 2 s |
| [`1440x900/desk-faults-b-replay-4.5s.jpg`](audit-screenshots/1440x900/desk-faults-b-replay-4.5s.jpg) | Map, replay at about 4.5 s |
| [`1440x900/desk-faults-c-replay-done.jpg`](audit-screenshots/1440x900/desk-faults-c-replay-done.jpg) | Map, replay complete |
| [`1440x900/desk-faults-d-E2-1-selected.jpg`](audit-screenshots/1440x900/desk-faults-d-E2-1-selected.jpg) | Map, E2-1 selected (detail panel, parts tinted, camera turned) |
| [`1440x900/desk-faults-e-chain-C-2.jpg`](audit-screenshots/1440x900/desk-faults-e-chain-C-2.jpg) | Map, chain C-2 selected (chords) |
| [`1440x900/desk-faults-f-P-1.jpg`](audit-screenshots/1440x900/desk-faults-f-P-1.jpg) | Map, P-1 selected |
| [`1440x900/desk-twin-a-default.jpg`](audit-screenshots/1440x900/desk-twin-a-default.jpg) | Twin, default (Articulate motion running) |
| [`1440x900/desk-twin-b-part-selected.jpg`](audit-screenshots/1440x900/desk-twin-b-part-selected.jpg) | Twin, "Moving jaw" chip selected (camera crops arm top at 1920) |
| [`1440x900/desk-twin-c-isolate.jpg`](audit-screenshots/1440x900/desk-twin-c-isolate.jpg) | Twin, Isolate |
| [`1440x900/desk-twin-d-exploded.jpg`](audit-screenshots/1440x900/desk-twin-d-exploded.jpg) | Twin, Exploded (E) |
| [`1440x900/desk-twin-e-xray.jpg`](audit-screenshots/1440x900/desk-twin-e-xray.jpg) | Twin, X-ray (X) |
| [`1440x900/desk-twin-f-cad-grey.jpg`](audit-screenshots/1440x900/desk-twin-f-cad-grey.jpg) | Twin, CAD grey finish |
| [`1440x900/desk-twin-g-after-drag.jpg`](audit-screenshots/1440x900/desk-twin-g-after-drag.jpg) | Twin, immediately after a mouse drag |
| [`1440x900/desk-twin-h-after-drag-5s-idle.jpg`](audit-screenshots/1440x900/desk-twin-h-after-drag-5s-idle.jpg) | Twin, 5 s idle after drag (camera holds the user view) |
| [`1440x900/desk-twin-i-wheel-zoom.jpg`](audit-screenshots/1440x900/desk-twin-i-wheel-zoom.jpg) | Twin, after mouse-wheel zoom |
| [`1440x900/desk-workflow-a-evidence-from-map.jpg`](audit-screenshots/1440x900/desk-workflow-a-evidence-from-map.jpg) | Inspection, evidence opened from the map thumbnail |
| [`1440x900/desk-workflow-c-simulation.jpg`](audit-screenshots/1440x900/desk-workflow-c-simulation.jpg) | Inspection, "Rehearsed in simulation" tab |

#### `390x844/` (12 files)

| File | Shows |
|---|---|
| [`390x844/phone-01-opening.jpg`](audit-screenshots/390x844/phone-01-opening.jpg) | Opening chapter |
| [`390x844/phone-02-challenge.jpg`](audit-screenshots/390x844/phone-02-challenge.jpg) | Challenge chapter |
| [`390x844/phone-03-twin.jpg`](audit-screenshots/390x844/phone-03-twin.jpg) | Digital twin chapter |
| [`390x844/phone-04-faults.jpg`](audit-screenshots/390x844/phone-04-faults.jpg) | Failure map chapter |
| [`390x844/phone-05-workflow.jpg`](audit-screenshots/390x844/phone-05-workflow.jpg) | Inspection chapter |
| [`390x844/phone-06-achieved.jpg`](audit-screenshots/390x844/phone-06-achieved.jpg) | Outcome chapter |
| [`390x844/phone-faults-selected.jpg`](audit-screenshots/390x844/phone-faults-selected.jpg) | Phone, E2-1 tapped |
| [`390x844/phone-menu.jpg`](audit-screenshots/390x844/phone-menu.jpg) | Phone, menu sheet |
| [`390x844/phone-twin-after-drag.jpg`](audit-screenshots/390x844/phone-twin-after-drag.jpg) | Phone, after one-finger drag on the arm |
| [`390x844/phone-twin-part.jpg`](audit-screenshots/390x844/phone-twin-part.jpg) | Phone, jaw selected (arm pushed under the headline) |
| [`390x844/phone-twin-sheet-open.jpg`](audit-screenshots/390x844/phone-twin-sheet-open.jpg) | Phone, twin sheet expanded |
| [`390x844/phone-workflow-evidence.jpg`](audit-screenshots/390x844/phone-workflow-evidence.jpg) | Phone, evidence opened |

#### `844x390/` (6 files)

| File | Shows |
|---|---|
| [`844x390/landscape-01-opening.jpg`](audit-screenshots/844x390/landscape-01-opening.jpg) | Opening chapter |
| [`844x390/landscape-02-challenge.jpg`](audit-screenshots/844x390/landscape-02-challenge.jpg) | Challenge chapter |
| [`844x390/landscape-03-twin.jpg`](audit-screenshots/844x390/landscape-03-twin.jpg) | Digital twin chapter |
| [`844x390/landscape-04-faults.jpg`](audit-screenshots/844x390/landscape-04-faults.jpg) | Failure map chapter |
| [`844x390/landscape-05-workflow.jpg`](audit-screenshots/844x390/landscape-05-workflow.jpg) | Inspection chapter |
| [`844x390/landscape-06-achieved.jpg`](audit-screenshots/844x390/landscape-06-achieved.jpg) | Outcome chapter |

#### `states/` (16 files)

| File | Shows |
|---|---|
| [`states/bug-present-param-invalid.jpg`](audit-screenshots/states/bug-present-param-invalid.jpg) | BUG: ?present=1 crashes the app |
| [`states/loading-4mbps-1.5s.jpg`](audit-screenshots/states/loading-4mbps-1.5s.jpg) | First load at 4 Mbps, 1.5 s |
| [`states/loading-4mbps-4.5s.jpg`](audit-screenshots/states/loading-4mbps-4.5s.jpg) | First load at 4 Mbps, 4.5 s |
| [`states/loading-4mbps-done.jpg`](audit-screenshots/states/loading-4mbps-done.jpg) | First load at 4 Mbps, complete |
| [`states/model-missing-opening.jpg`](audit-screenshots/states/model-missing-opening.jpg) | Model (.glb) blocked: opening |
| [`states/model-missing-twin.jpg`](audit-screenshots/states/model-missing-twin.jpg) | Model blocked: twin |
| [`states/no-webgl-faults.jpg`](audit-screenshots/states/no-webgl-faults.jpg) | WebGL disabled: map |
| [`states/no-webgl-opening.jpg`](audit-screenshots/states/no-webgl-opening.jpg) | WebGL disabled: opening (still image fallback) |
| [`states/no-webgl-twin.jpg`](audit-screenshots/states/no-webgl-twin.jpg) | WebGL disabled: twin |
| [`states/reduced-motion-faults.jpg`](audit-screenshots/states/reduced-motion-faults.jpg) | prefers-reduced-motion, map |
| [`states/tablet-1024x768-01-opening.jpg`](audit-screenshots/states/tablet-1024x768-01-opening.jpg) | Opening chapter |
| [`states/tablet-1024x768-02-challenge.jpg`](audit-screenshots/states/tablet-1024x768-02-challenge.jpg) | Challenge chapter |
| [`states/tablet-1024x768-03-twin.jpg`](audit-screenshots/states/tablet-1024x768-03-twin.jpg) | Digital twin chapter |
| [`states/tablet-1024x768-04-faults.jpg`](audit-screenshots/states/tablet-1024x768-04-faults.jpg) | Failure map chapter |
| [`states/tablet-1024x768-05-workflow.jpg`](audit-screenshots/states/tablet-1024x768-05-workflow.jpg) | Inspection chapter |
| [`states/tablet-1024x768-06-achieved.jpg`](audit-screenshots/states/tablet-1024x768-06-achieved.jpg) | Outcome chapter |

#### `recordings/` (4 files)

| File | Shows |
|---|---|
| [`recordings/01-opening-load.webm`](audit-screenshots/recordings/01-opening-load.webm) | 01 opening load |
| [`recordings/02-failure-map-replay-and-select.webm`](audit-screenshots/recordings/02-failure-map-replay-and-select.webm) | 02 failure map replay and select |
| [`recordings/03-twin-rotate-select-explode-xray.webm`](audit-screenshots/recordings/03-twin-rotate-select-explode-xray.webm) | 03 twin rotate select explode xray |
| [`recordings/04-presentation-2min-all-stops.webm`](audit-screenshots/recordings/04-presentation-2min-all-stops.webm) | 04 presentation 2min all stops |

#### `originals/` (31 files)

| File | Shows |
|---|---|
| [`originals/docs-failure-tree.jpg`](audit-screenshots/originals/docs-failure-tree.jpg) | docs failure tree |
| [`originals/flow-00-load.jpg`](audit-screenshots/originals/flow-00-load.jpg) | flow 00 load |
| [`originals/flow-step1.jpg`](audit-screenshots/originals/flow-step1.jpg) | flow step1 |
| [`originals/flow-step2.jpg`](audit-screenshots/originals/flow-step2.jpg) | flow step2 |
| [`originals/flow-step3.jpg`](audit-screenshots/originals/flow-step3.jpg) | flow step3 |
| [`originals/flow-step4.jpg`](audit-screenshots/originals/flow-step4.jpg) | flow step4 |
| [`originals/flow-step5.jpg`](audit-screenshots/originals/flow-step5.jpg) | flow step5 |
| [`originals/flow-step6.jpg`](audit-screenshots/originals/flow-step6.jpg) | flow step6 |
| [`originals/flow-step7.jpg`](audit-screenshots/originals/flow-step7.jpg) | flow step7 |
| [`originals/flow-v2-00-load.jpg`](audit-screenshots/originals/flow-v2-00-load.jpg) | flow v2 00 load |
| [`originals/flow-v3-00-load.jpg`](audit-screenshots/originals/flow-v3-00-load.jpg) | flow v3 00 load |
| [`originals/flow-v3-01-after-start.jpg`](audit-screenshots/originals/flow-v3-01-after-start.jpg) | flow v3 01 after start |
| [`originals/flow-v3-step1.jpg`](audit-screenshots/originals/flow-v3-step1.jpg) | flow v3 step1 |
| [`originals/flow-v3-step2.jpg`](audit-screenshots/originals/flow-v3-step2.jpg) | flow v3 step2 |
| [`originals/flow-v3-step3.jpg`](audit-screenshots/originals/flow-v3-step3.jpg) | flow v3 step3 |
| [`originals/flow-v3-step4.jpg`](audit-screenshots/originals/flow-v3-step4.jpg) | flow v3 step4 |
| [`originals/flow-v3-step5.jpg`](audit-screenshots/originals/flow-v3-step5.jpg) | flow v3 step5 |
| [`originals/flow-v3-step6.jpg`](audit-screenshots/originals/flow-v3-step6.jpg) | flow v3 step6 |
| [`originals/flow-v3-step7.jpg`](audit-screenshots/originals/flow-v3-step7.jpg) | flow v3 step7 |
| [`originals/flow-v4-00-load.jpg`](audit-screenshots/originals/flow-v4-00-load.jpg) | flow v4 00 load |
| [`originals/flow-v4-01-after-start.jpg`](audit-screenshots/originals/flow-v4-01-after-start.jpg) | flow v4 01 after start |
| [`originals/flow-v4-step1.jpg`](audit-screenshots/originals/flow-v4-step1.jpg) | flow v4 step1 |
| [`originals/flow-v4-step2.jpg`](audit-screenshots/originals/flow-v4-step2.jpg) | flow v4 step2 |
| [`originals/flow-v4-step3.jpg`](audit-screenshots/originals/flow-v4-step3.jpg) | flow v4 step3 |
| [`originals/flow-v4-step4.jpg`](audit-screenshots/originals/flow-v4-step4.jpg) | flow v4 step4 |
| [`originals/flow-v4-step5.jpg`](audit-screenshots/originals/flow-v4-step5.jpg) | flow v4 step5 |
| [`originals/flow-v4-step6.jpg`](audit-screenshots/originals/flow-v4-step6.jpg) | flow v4 step6 |
| [`originals/flow-v4-step7.jpg`](audit-screenshots/originals/flow-v4-step7.jpg) | flow v4 step7 |
| [`originals/reports-latest-report.jpg`](audit-screenshots/originals/reports-latest-report.jpg) | reports latest report |
| [`originals/viewer-failures-3d-explorer.jpg`](audit-screenshots/originals/viewer-failures-3d-explorer.jpg) | viewer failures 3d explorer |
| [`originals/viewer-index-cad-cable-viewer.jpg`](audit-screenshots/originals/viewer-index-cad-cable-viewer.jpg) | viewer index cad cable viewer |


---

## 17. Proposed experience blueprint (for review; not implemented)

### 17.1 Recommended overall narrative

> **"Every machine arrives with a story about what it is. Morpheus checks that story against reality, and tells you what will break first."**

**Spine:** told (blue) → real (red) → what can go wrong → proof → rehearsal → outcome.

One physical object, the SO-101 arm, persists and transforms through every chapter. Every number on screen comes from a recorded file.

### 17.2 Chapter structure

See §4.3:
1. The machine you were told about.
2. Synchronise with reality.
3. Everything that can go wrong.
4. Proof, not opinion.
5. Break the twin, not the robot.
6. One day, one robot.

### 17.3 Opening hero

- Black stage. The SO-101 resolves out of darkness as a spec-blue blueprint: edges, translucent fill, joint axes drawn, URDF facts ghosted beside it ("6 joints · 26 parts · from the official CAD").
- A slow, restrained orbit; the headline in the Morpheus display face: *"Synchronise with reality."*
- On first pointer or touch contact, a hint dissolves and the arm is the presenter's to rotate.
- **→** brings in the red pill.

### 17.4 Model interaction capabilities

Priority order:
1. rotate, zoom, inspect in every chapter;
2. bounded pan;
3. Return to shot;
4. spec / as-built / diagnostic render modes;
5. as-built overlay (cables, components);
6. staged explode;
7. joint sliders within URDF limits plus real poses;
8. preset views;
9. photo viewpoints;
10. simulated trajectory replay (labelled).

### 17.5 Presenter Mode architecture

- Single persistent canvas and store (existing).
- Add:
  - `camera.authority`;
  - the bookmark plus Resume chip;
  - the `Sequence` clock (play / pause / replay);
  - presentation type scale;
  - auto-hiding chapter strip;
  - optional `BroadcastChannel` presenter window;
  - Reset Demo;
  - preflight (§12).
- No auto-advance across stops, ever.

### 17.6 Sandbox Mode architecture

- The same app and state, with `mode = "explore"`:
  - chapters become free tabs;
  - the five verbs dock bottom-centre;
  - an evidence browser and findings list (sort by time-to-failure or severity) sit in a sheet.
- Entering Explore from a presentation keeps the bookmark.

### 17.7 Fault map improvements

See §7.3:
- collapsed category arcs;
- three featured findings;
- the ring grows and the arm window doubles;
- sweep synced to the 3D reveal;
- finding-to-target mapping including wires and components;
- photo-with-box reveal;
- chain lines described as "combine into", not as a cascade;
- labels in the presentation type scale.

### 17.8 Cinematic transitions

| From → to | Transition |
|---|---|
| Opening → Reality | Red light-plane sweep through the arm (clip-plane shader) |
| Reality → Map | Arm scales down into the ring centre while the ring draws outward from it |
| Map → Proof | Ring collapses to an arc; camera dolly to the target |
| Proof → Rehearsal | Arm cross-fades into the simulation clip from a matched camera angle (Antioch clips are front three-quarter; match the az and el) |
| Rehearsal → Outcome | Pull back to the full arm in neutral light |

### 17.9 Visual direction

See §9.2: evolve the graphite base, add Morpheus blue/red semantics, studio lighting, PLA materials with layer lines, one motion family, no glass stacks.

### 17.10 Performance strategy

See §12.3 and §12.4:
- meshopt GLB;
- BVH picking;
- demand frameloop;
- quality tiers;
- pre-rendered rollout mosaic;
- shader warm-up;
- preflight;
- offline package.

### 17.11 Prioritised roadmap

| Phase | Work | Impact | Effort |
|---|---|---|---|
| **0 · Blockers** (before any external showing) | Confirm the award, event name, team names and roles, vision model names, Morpheus brand permission; privacy re-crop and blur of evidence; fix the "37 photos inspected" copy; error boundary plus model fallback; `?present=` validation; Space-key fix | Trust and safety | S |
| **1 · Foundations** | Camera authority, interaction in all chapters, Return to shot, bookmark and Resume, `Sequence` clock, presentation type scale, demand frameloop, meshopt GLB, BVH | **Very high** | M |
| **2 · Signature moments** | As-built overlay (cables, components) + Synchronise with reality; Trigger a finding (wire and component targets, photo reveal); ring redesign | **Very high** | M–L |
| **3 · Rehearsal** | Healthy vs faulted comparison; 36-rollout mosaic; verification hero | High | M |
| **4 · Polish** | Morpheus identity, lighting and materials, layer-line shader, render modes, transitions, presenter window, preflight, offline package | High | M |
| **5 · Depth** | Forecast timeline, photo viewpoints, joint sliders, findings browser, detection drill-down | Medium | M |

### 17.12 Major technical risks

| Risk | Mitigation |
|---|---|
| Meeting-room GPU or browser unknown | Preflight, quality tiers, offline package, rehearse on the actual machine |
| Venue Wi-Fi | Offline package; no runtime network |
| 36-video wall decoding | Single pre-rendered mosaic |
| Shader compile hitches at chapter changes | `gl.compile` warm-up behind the loader |
| Traced cable coordinates are link-local and approximate | Label "traced from photos"; test alignment on the decimated GLB |
| Brand or partner permission declined | Keep the "Alloyed Forces" fallback copy; logos as text |
| Over-claiming creeps back in | Keep the `src` and `todo` discipline in `content/story.ts`; reviewer sign-off on every number |

### 17.13 Asset and permission requirements

- **From the team:**
  - award confirmation;
  - names and roles;
  - Morpheus brand OK (`one-byte-at-a-time`);
  - photo and data OK (`arfintr`);
  - model names;
  - the official brief if one exists;
  - the photographer;
  - a bystander consent decision.
- **From partners:** Alloy, Antioch and OpenAI name and logo use on a public page; Antioch clip redistribution.
- **New assets:**
  - the 6 × 6 rollout mosaic (rendered from existing clips);
  - optional higher-poly jaw for close-ups (from the original STL);
  - optional trajectory JSON from `.rrd`.

### 17.14 Feature categorisation

| Feature | Category |
|---|---|
| Persistent canvas, store, tracks, notes, clean mode, keyboard, fullscreen | Existing and reusable |
| Radial map, scan replay, part tinting, evidence viewer, explode, x-ray, isolate, presenter scripts | Existing but needs improvement |
| Interaction in all chapters, Return to shot, Resume, Sequence clock, as-built overlay, render modes, staged explode, joint sliders, viewpoints, forecast, rollout mosaic, presenter window, preflight, offline package, Morpheus identity | Feasible with current assets |
| Simulated trajectory replay, high-poly close-ups, photo-matched camera alignment | Needs new assets or significant engineering |
| Live telemetry, fleet view, Alloy upload animation, servo internals, a drawn crack on the jaw, accuracy or time-saved metrics | Not recommended |

### 17.15 Recommended three-minute live demonstration

The script is written to be spoken, not read. On-screen actions are what the presenter does.

| Time | On screen and action | Say (natural) |
|---|---|---|
| 0:00 | Opening: blue blueprint arm. Presenter drags it round once | "This is a robot arm, an SO-101. What you're looking at is everything we were *told* about it: the manufacturer's CAD, the joint definitions, the datasheets. That's all you've got when a new machine turns up: drawings and no history." |
| 0:20 | → Chapter 1 copy appears | "And that's the problem. All the clever predictive-maintenance tools learn from history. A brand-new asset has none, so you find out how it fails the hard way. We called it the cold start." |
| 0:35 | → **Red pill.** Reality sweep; cables draw on; board and clamps appear | "So on Saturday we took a phone and photographed our actual arm. Watch what changes. These cables, this driver board, these clamps and putty: none of that is in the drawings. It's how the thing was really built." |
| 0:55 | → Ring appears around the arm in "potential" state | "Before looking at any photo, Morpheus maps every way each part could fail: 27 of them, plus 9 ways failures combine." |
| 1:10 | Scan sweep plays; presenter lets it run | "Then a set of AI vision agents check every one of those against the photos, in parallel, and a final agent cross-checks them. Red: seen in the photos. Amber: suspected. Grey: can't tell from a photo." |
| 1:35 | Presenter taps E2-1. Camera flies in; cable pulses; photo with box appears | "Number one on the list wasn't a motor or a gear. It's this: the camera cable, running unclipped through the arm. Here's the photo, here's the box it drew, here's the fix. Estimated to fail within the first few minutes of use." |
| 2:00 | Presenter rotates the arm to follow the cable (sandbox); then → | "And every finding is like that: a part, a photo, a reason and a fix. None of it's been signed off by an engineer yet; that's the next step." |
| 2:15 | → Rehearsal: healthy vs faulted grasp, then the rollout wall | "One finding was a possible crack at the gripper. We can't fix that in a day, so we broke the *twin* instead: made the jaw 10 mm short in simulation. The normal grasp fails. Then we let it try 36 variations…" |
| 2:35 | Wall resolves to one; verification plays large | "…found one that works, fitted it, and verified it in simulation. Zero hardware trials. It's not a trained AI yet, but it's a recovery you can try before you touch the machine." |
| 2:50 | → Outcome; arm settles | "That's one day, one robot. The same idea applies to anything that arrives with drawings and no history: as-designed against as-built, ranked by what breaks first. Happy to show you any part of it." |
| 3:00 | Presenter offers the arm to the room: "Ask me about any part" | (Q&A in sandbox; Resume when done) |

**Lines to keep honest**
- "AI vision agents" (do not name a model until confirmed).
- "Seen in photos", not "confirmed".
- "Estimated" time to failure.
- "Modelled" fault.
- "Verified in simulation, once".
- Say "we won" only once the award is confirmed.

---

## 18. Open questions for the team (blocking items in bold)

1. **Award:** which award, from whom, and is there a public announcement?
2. **Official event name, the challenge brief if any, and sponsors' permission** to show their names and logos publicly.
3. **Team names and roles**; anyone who contributed without committing.
4. **Morpheus brand:** does the team (and `one-byte-at-a-time`) agree to use it publicly? Is "Alloyed Forces" the team name and "Morpheus" the product name?
5. **Vision models actually used** for run `20261205-032405` (code defaults are Gemini; Antigravity host).
6. **What exactly was shown to the judges:** V3 demo, landing page, Antioch video, or something else?
7. **Photos:** who took them, and should bystanders be blurred or cropped out entirely?
8. **Deployment audience:** public URL, unlisted, or ConnellGriffin-internal only? Internal-only removes most permission risk.
9. **Meeting-room hardware:** the laptop GPU, browser and display resolution to target and rehearse on.

---

## Appendix A. Key source excerpts (current site)

**Camera rig.** The director drives the camera unless the user has touched the controls (`showcase/components/robot/RobotStage.tsx`):
```ts
34:function Rig({ framing, cam, camKey, interactive, autoRotate, reduced }: Pick<Props, "framing" | "cam" | "camKey" | "interactive" | "autoRotate" | "reduced">) {
35-  const { camera, size } = useThree();
36-  const controls = useRef<OrbitImpl>(null);
37-  const touched = useRef(false);
38-  const cur = useRef({ az: cam.az, el: cam.el, dist: cam.dist, tx: cam.target[0], ty: cam.target[1], tz: cam.target[2], ox: 0, oy: 0, spin: 0 });
39-  useEffect(() => { touched.current = false; cur.current.spin = 0; }, [camKey]);
40-
41-  useEffect(() => {
42-    const c = controls.current;
43-    if (!c) return;
44-    const start = () => { touched.current = true; };
45-    c.addEventListener("start", start);
46-    return () => c.removeEventListener("start", start);
47-  }, [interactive]);
48-
49-  useFrame((_, dt) => {
50-    const k = reduced ? 1 : Math.min(1, dt * 2.6);
51-    const s = cur.current;
52-    const cam3 = camera as THREE.PerspectiveCamera;
53-    const wantOx = size.width / 2 - framing.x * size.width;
54-    const wantOy = size.height / 2 - framing.y * size.height;
55-    s.ox += (wantOx - s.ox) * k;
56-    s.oy += (wantOy - s.oy) * k;
57-    cam3.setViewOffset(size.width, size.height, s.ox, s.oy, size.width, size.height);
58-    if (touched.current && interactive) return;
59-    if (autoRotate && !reduced) s.spin += dt * 0.12;
60-    s.az += (cam.az + s.spin - s.az) * k;
```

**Ring layout constants** (`showcase/components/RadialMap.tsx`):
```ts
10:const R0 = 158; // the robot window
11:const R1 = 236; // branch hubs
12:const R2 = 392; // failure modes
22:export function useLayout(data: FailureData) {
30:    const GAP = 2;
31:    const slots = groups.reduce((n, g) => n + g.items.length, 0) + GAP * groups.length;
32:    const step = (Math.PI * 2) / slots;
33:    let s = GAP / 2;
41:        nodes.push({ ...it, cat: g.cat, angle, frac: (s + i + 0.5) / slots, x, y });
46:      s += g.items.length + GAP;
```

**Presentation stop logic** (`showcase/lib/store.ts`): `step()` walks the track's `[scene, beat]` stops. After a detour it resumes from the first stop at or after the current scene. `goScene()` clears part, fault and evidence selection and resets explode, isolate and x-ray.

**Beat side effects** (`showcase/components/Showcase.tsx`, effect on `[scene.id, beatId, s.mode]`):
- `faults.potential` sets scan 0 (all untested);
- `faults.scan` restarts the 7 s replay;
- `faults.top` selects E2-1; `faults.crack` selects P-1;
- `twin.jaw` / `twin.explode` select P10 (and explode);
- `workflow.evidence` and `workflow.crack` open the evidence photos for E2-1 and P-1.

## Appendix B. Source documents consulted

| Source | Path |
|---|---|
| Delegated inventories (raw notes, not committed) | `/tmp/…/scratchpad/audit/A_original_repos.md` (original repos), `B_sim_and_challenge.md` (simulation and starter kit), `C_showcase_code.md` (current site) |
| Team repo | `README.md`, `docs/*.md`, `docs/failure_tree.html`, `viewer/*`, `harness/*`, `prompts/*`, `reports/*`, `apps/*`, branch `feature/landingPage` (`docs/morpheus/MORPHEUS_STYLE_GUIDE.md`, `morpheus-tokens.css`) |
| Simulation | `docs/antioch-study/study.json`, `README.md`, `docs/outcome.md`, `docs/antioch-handover.md`, `sim/outcome.py`, `video/make_antioch.py`, `UPSTREAM.md` |
| Starter kit | `antioch-robotics/alloy-hackathon/README.md`, `docs/onboarding.md`, `docs/assets.md`, `UPSTREAM.md` |
| Current site | `showcase/**`, `showcase/docs/*.md` (earlier test report, limitations, attribution) |

*End of handover. Stop for independent review.*
