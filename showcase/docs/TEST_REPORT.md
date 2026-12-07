# Test report

**Build tested:** the static export (`npm run build`), served locally.
**Browser:** Playwright Chromium, with software WebGL (SwiftShader).

## Build checks

| Check | Result |
|---|---|
| `tsc --noEmit` | Pass, no type errors |
| `next build` (static export) | Pass, including the lint and type check step |
| Console errors across all scenes, at all sizes | None |
| Failed network requests | None. The CSS font paths were broken by the relative asset prefix; fixed by `scripts/postbuild.mjs` |
| Runtime requests to other origins | None. Fonts, model, data and media are all local |
| Secrets in the bundle | None. There are no environment variables, and no keys are used |

## Screen sizes

Every scene was captured at every size. The captures are in `docs/screenshots/`.

| Size | Layout | Result |
|---|---|---|
| 360 × 740 | Phone | Pass |
| 390 × 844 | Phone (iPhone class) | Pass |
| 430 × 932 | Large phone | Pass |
| 844 × 390 | Phone landscape | Pass |
| 768 × 1024 | Tablet portrait (phone layout, larger type) | Pass |
| 1024 × 768 | Tablet landscape (desktop layout) | Pass |
| 1440 × 900 | Laptop | Pass |

Elements wider than the screen only occur inside deliberate horizontal scrollers (the pipeline and photo rails, and the twin toolbar on phones) and in the decorative outer ticks of the ring. The page itself never scrolls sideways.

## Interactions

| Test | Result |
|---|---|
| Twin: choose a part from the list | Panel shows "Upper arm", and the part is highlighted on the arm |
| Twin: click the arm in 3D | Picks the part under the cursor ("Base") |
| Twin: isolate, exploded (E), x-ray (X), CAD grey, reset | Each works and resets cleanly |
| Failure map: select E2-1 | Detail card "USB cable fault"; the affected parts are tinted on the arm and the camera turns to them |
| Failure map: select a chain (C-2) | Chords to the feeding modes, with packets |
| Failure map: replay the inspection | The sweep reveals statuses node by node; parts light up in step |
| Failure map → evidence thumbnail | Opens Inspection on the right photo ("Layer delamination / crack propagation") |
| Inspection: simulation tab | The video plays muted and in-line; facts and caveat are shown |
| Number keys 1–6, arrows | Navigate as documented |
| `?present=2min` | Runs 8 stops in order, then holds on the last stop |
| Presenter notes (N), screenshot mode (S) | Work; screenshot mode hides the UI and shows a small watermark |
| Phone: tap a failure node, tap the sheet grip, choose a part, open the menu | All work. The twin toolbar moves up when the sheet opens |
| Reduced motion (emulated) | No errors; camera moves are instant and the ambient animations stop |
| No WebGL (`--disable-webgl`) | A pre-rendered still replaces the 3D arm; all scenes and the parts list still work |

## Refinement passes

| Pass | Changes |
|---|---|
| 1 | Fixed an entrance animation that overrode panel positions. Fixed misplaced chain diamonds (CSS transform-origin acting on an SVG transform). Made the ring square so labels are not clipped. Replaced the "M1 M1" servo labels with joint names. Removed the scan ring from the challenge scene |
| 2 | Phone framing, so the arm is no longer cropped. Removed a camera distance clamp that broke the ring framing. Portrait tablets now use the phone layout. Fixed the ring being offset by the top bar. Rebuilt the phone-landscape layout. Made zoom aware of aspect ratio for narrower laptops |
| 3 | Blue as-built finish by default, with tints that stay red and amber on blue. P-1 now highlights only its primary finding's parts. The phone toolbar docks above the sheet. Fixed the data folder being excluded by the repo's `.gitignore`. Blurred a background face. Fixed a last few overlaps at 360 px and 1024 px |

## Download size

| Item | Gzipped |
|---|---|
| Arm model | 1.5 MB |
| JavaScript | About 0.5 MB, most of it three.js and React |
| Evidence photos | 3.6 MB in total, loaded only when viewed |
| Simulation video | 1.6 MB, metadata preloaded only |

## Not tested here

- **Real devices.** Android Chrome and iPhone Safari were emulated, not tested on hardware. Before demo day, open the deployed link on one phone of each kind and step through the 2-minute track.
- **Hardware GPU frame rate.** The tests used software rendering, so frame rate was not measured.
- **Screen readers.** Not tested. Controls have labels and failure nodes are focusable, but a full screen-reader pass has not been done.
