# Asset inventory and attribution

Everything the site ships is listed here. Nothing is loaded from a CDN at runtime.

## Shipped assets

| Path | What it is | Source | Licence / status |
|---|---|---|---|
| `public/robot/so101.glb` (3.5 MB) | SO-101 follower arm, 197k triangles, one mesh per part | Decimated from the STL files in TheRobotStudio/SO-ARM100 (`Simulation/SO101/assets`) by `scripts/build_data.py` | Apache-2.0, © TheRobotStudio. Credited on the Outcome scene |
| `public/data/robot.json` | Joints and link transforms | `so101_new_calib_camera.urdf`, same repository | Apache-2.0 |
| `public/robot/fallback.png` | Still render of the arm for browsers without WebGL | Rendered from `so101.glb` by this site | Derived from Apache-2.0 CAD |
| `public/data/failures.json` | 26 parts, 27 failure modes, 9 system chains, 30 findings, evidence index | Team repository: `docs/failure_tree.html`, `viewer/inspection_report.json`, `viewer/photo_annotations.json` | Team work. The team repository has no licence file; see below |
| `public/evidence/*.jpg` (40) | Crops of the team's inspection photos around the model's callouts | `viewer/photos/` in the team repository | Photos taken by the team at the event |
| `public/media/antioch-segment.mp4` | 720p, silent video of the simulation study | travex-pixel/Alloyed-Forces, `docs/antioch-study` | Team work, rendered on Antioch |
| `public/media/rollout-37.jpg` | Video poster frame | Same study | Team work |

## Privacy

- The inspection photos were taken in a shared hackathon room. Five photos with other attendees clearly visible were **excluded**: `E2-1_20261205_135618`, `F1-1_20261205_135407`, `F1-1_20261205_135545`, `M-4_20261205_135604` and `P-3_20261205_135407`.
- All 40 remaining crops were checked by eye. One (`E4-1_20261205_135241`) had an out-of-focus face in the background, which is blurred by `scripts/build_data.py` (`BLUR_EVIDENCE`). The others show at most a hand, an arm or clothing.
- No names, emails or other personal details appear on the site. Team members are listed by GitHub handle only, until they confirm the names to use.
- No credentials, API keys, internal documents or `.env` content are bundled.

## Software

| Package | Version | Licence |
|---|---|---|
| next | 15.5 | MIT |
| react / react-dom | 19 | MIT |
| three | 0.187 | MIT |
| @react-three/fiber | 9.8 | MIT |
| @react-three/drei | 10.7 | MIT |
| @fontsource-variable/inter-tight | 5.3 | OFL-1.1 (font) |
| @fontsource/ibm-plex-mono | 5.3 | OFL-1.1 (font) |

The fonts are self-hosted from the build output.

## Names and marks

- **Alloy, Antioch and OpenAI** are named as the event's partners and platforms, in text only. No sponsor logos are used, so their brand assets are not needed. If logos are wanted, take them from each company's press kit and confirm usage with the organisers.
- **SO-101 / SO-ARM100** are named with credit to TheRobotStudio.

## Licence of the team's own work

Neither team repository (`arfintr/alloyed-forces`, `blakeim2000/alloyed-forces`) has a licence file. Before this site, or its data, is published under an open licence, the team should agree one. Until then, treat the team-authored content as all rights reserved by its authors.
