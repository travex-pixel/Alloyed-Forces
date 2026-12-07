# Architecture

A single-page Next.js app exported as static files. One persistent WebGL canvas holds the robot across all scenes. HTML scene overlays sit above it, and the camera moves between scene presets instead of reloading the model.

```
app/page.tsx ─ ShowcaseLoader (client only) ─ Showcase
                                               ├─ RobotStage   (react-three-fiber canvas: Rig camera, Robot, ScanRing, grid, shadows)
                                               ├─ SceneView    (HTML overlay for the current scene)
                                               │    ├─ Opening, Challenge
                                               │    ├─ Twin      → PartDetail, parts index, toolbar
                                               │    ├─ Faults    → RadialMap (SVG) + FaultDetail
                                               │    ├─ Workflow  → pipeline, EvidenceView, simulation video
                                               │    └─ Achieved
                                               ├─ top bar, bottom bar, notes drawer, mobile menu sheet
                                               └─ boot loader
```

## Modules

| File | Role |
|---|---|
| `content/story.ts` | All copy, every number's source, the `todo` placeholders, presenter notes, and which beats belong to each track (30 s, 2 min, 5 min) |
| `lib/store.ts` | A small global store (`useSyncExternalStore`): scene, beat, mode, track, selection, twin options, scan progress. `step()` moves by beat in presentation mode and by scene in explore mode |
| `lib/data.ts` | Types for `robot.json` and `failures.json`, status labels, and the helpers `partsForMode`, `relatedModes`, `statusOf`, `worstSeverity` and `partName` |
| `lib/registry.ts` | World positions of each part, written by the robot every frame, so the camera can turn towards a selected failure |
| `components/robot/Robot.tsx` | Rebuilds the URDF tree as nested groups (joint origin → motion → link), one material per mesh. Handles colour, status tints, x-ray, isolate, exploded view, picking and labels |
| `components/robot/RobotStage.tsx` | The canvas, lights and camera rig. `setViewOffset` places the arm at a screen position per scene, with spherical camera presets and optional focus on parts |
| `components/RadialMap.tsx` | The circular failure network rebuilt from the team's `flow-v3.js`: arm window at the centre, five branch hubs, 36 nodes, chains drawn as chords, and a sweep that replays the inspection run |
| `components/Details.tsx` | Failure detail card, status pill, annotated evidence viewer |
| `components/scenes.tsx` | The six scene overlays |
| `components/Showcase.tsx` | Viewport detection, framing per scene and screen size, routing (hash and query), keyboard, swipe, the side effects of each beat, the robot "look", top and bottom bars |

## Data flow

1. `scripts/build_data.py` reads the team repository and its CAD submodule.
2. It writes `public/robot/so101.glb`, `public/data/robot.json`, `public/data/failures.json` and `public/evidence/*.jpg`.
3. At runtime these load with relative `fetch`; nothing is fetched from another origin.

The failure statuses on the map come from inspection run `20261205-032405`:

| Status on the site | Model output |
|---|---|
| Seen in photos | `confirmed` |
| Suspected | `suspected` |
| Can't tell from photos | `inconclusive` |
| Cleared | `not_detected` |
| Potential, not yet checked | Untested |

"Seen in photos" is used instead of "confirmed" because no engineer has reviewed the findings yet.

## Responsive behaviour

`useViewport` sorts the screen into three layouts:

| Layout | When | Panels |
|---|---|---|
| Desktop | Wider than 760 px, not a portrait tablet | Side panels |
| Phone and portrait tablet | Narrower than 760 px, or portrait and narrower than 1000 px | Bottom sheets, scrolling rails, compact ring labels |
| Phone landscape | Height under 520 px | Side-by-side and compact |

The arm's framing (screen position and zoom) is computed per scene for each layout. The zoom is scaled by aspect ratio, because the camera's field of view is vertical. The failure ring and the robot share one geometry function (`ringBox`), so the arm always sits in the ring's centre window.

## Accessibility and fallbacks

- **Reduced motion:** with `prefers-reduced-motion` set, camera moves are instant, auto-rotation and packets stop, and CSS animations are effectively off.
- **Keyboard:** every control is a real button, and failure nodes are focusable with Enter or Space. The full keyboard map is in the README.
- **No WebGL:** a pre-rendered still of the arm replaces the canvas. Every scene still works, and the twin's parts list stays usable.
- **Fonts:** self-hosted, so pages render the same offline.

## Static export details

`next.config.mjs` sets these options:

| Option | Why |
|---|---|
| `output: "export"`, `trailingSlash: true`, `images.unoptimized` | Produce a plain static site |
| `assetPrefix: "."` | Assets resolve relative to the page, so the site runs from any sub-path |

Next writes CSS font URLs relative to the site root, which breaks under a relative prefix. `scripts/postbuild.mjs` rewrites them to be relative to the stylesheet.
