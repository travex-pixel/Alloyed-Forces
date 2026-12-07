# Repository comparison and source of truth

Both repositories were cloned read-only for this work. Nothing was changed in or pushed to either of them.

| | arfintr/alloyed-forces | blakeim2000/alloyed-forces |
|---|---|---|
| Commits | 2 | 13 |
| Latest commit | 5 Dec 2026: *Add SO-101 failure-mode inspection harness, 3D failure explorer, and annotated IRL reports* | 6 Dec 2026: *Add V4 Morpheus demo: blue simulation theme, red-pill Real-Sync…* |
| Tracked files | 233 | 266 |
| Commit authors | arfintr, blakeim2000 | blakeim2000 (9), arfintr (4), one-byte-at-a-time (1) |
| CAD submodule | `data/SO-ARM100` | `data/SO-ARM100` (TheRobotStudio/SO-ARM100) |
| Licence file | None | None |

## How they relate

arfintr's repository is an earlier snapshot of the same project: every file in it also exists in blakeim2000's repository. blakeim2000's repository adds:

- the deployment setup: Dockerfiles, Railway config, `deploy/`, `docs/DEPLOY.md`;
- settings and workspaces in the API and web app, plus Alloy integration tests;
- the agent pipeline prompts (`prompts/AGENT_PIPELINE.md`, `prompts/agent_pipeline_prompts.yaml`);
- the guided demo viewers `viewer/flow*.html/js` (V1 to V4), including **the circular fault network** (`viewer/flow-v3.js`) that this site's failure map rebuilds.

## Source of truth used by this site

| Content | Taken from | Notes |
|---|---|---|
| Robot geometry and joints | `data/SO-ARM100/Simulation/SO101/so101_new_calib_camera.urdf` and its STL meshes | Apache-2.0, TheRobotStudio |
| Parts catalogue (26 parts) | `docs/PARTS_CATALOG.md` | |
| Failure modes (27) and system chains (9) | `docs/failure_tree.html` (parsed with `harness/failure_tree_parser.py`), `docs/FAILURE_MODE_TREE.md` | |
| Inspection findings (30) and statuses | `viewer/inspection_report.json`, run `20261205-032405` | Vision-model assessment of 37 photos |
| Evidence boxes and callouts | `viewer/photo_annotations.json` and `viewer/photos/` | Cropped to the callouts; 5 photos excluded for privacy |
| Circular network layout | `viewer/flow-v3.js` | Same structure: arm at centre, five branches, chains on the outer ring |
| Simulation segment | travex-pixel/Alloyed-Forces `docs/antioch-study/` | Team's own Antioch run and video |

## Not used, and why

- **Scripted numbers in `viewer/flow-v2.js` to `flow-v4.js`** (servo temperatures, loads, "Real-Sync" readings). These are presentation animation, not measurements, so the site does not present them as data.
- **The live Antioch API stub in `apps/api`.** The showcase must run with no keys or server.
- **The web app (`apps/web`) and API.** These are the team's product surface; the showcase is a separate, static demo of the results.
