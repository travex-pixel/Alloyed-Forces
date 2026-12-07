# Limitations and placeholders

## Needs the team's input before sharing publicly

All of these live in `content/story.ts`, marked `todo`.

| Item | Current state | What is needed |
|---|---|---|
| Event name and sponsors | "Alloy Robotics × OpenAI Physical AI Hackathon", Sydney, 5 December 2026. Partners named in text: Alloy, Antioch, OpenAI | Check against the official brief |
| Official challenge wording | The team's own description of the cold-start problem | Paste the brief's wording if it should be quoted |
| Award or judging outcome | Blank, so nothing is shown | Add it only if there is a record of it |
| Team names and roles | GitHub handles, with roles inferred from commit history | Real names, if wanted, and confirmed roles. Anyone who contributed without committing is missing |
| Vision models used | Described generically as "vision models" | Model names, if they should be stated |
| Licence for the team's work | No licence in either team repository | Agree one before publishing the data openly |

## What the site does not claim

- **Statuses come from vision models**, not engineers. "Seen in photos" is the model's `confirmed`; no finding has been signed off.
- **The scan is a replay** of inspection run `20261205-032405`, not live telemetry. The site says so wherever the scan appears.
- **The simulation modelled the jaw damage.** It shortened the stock jaw by 10 mm; it did not measure this arm.
- **Older demo numbers are not used.** The servo temperatures, loads and "Real-Sync" readings in the team's `flow-v2` to `flow-v4` demos were presentation animation, so the site does not use them.
- **Applications are potential uses**, and are labelled that way on the page.

## Technical limitations

- **Robot geometry.** The arm is the official CAD, decimated to 60% of its triangles. It is close to, but not exactly, the arm the team built. The wrist camera has its own model; cables and the driver board do not.
- **Cables and fasteners on the arm.** The cable, power and fastener failure modes have no mesh of their own. Selecting them tints the parts they run through or attach to; the mapping is in `PROXY` in `scripts/build_data.py`.
- **Colour.** The blue is matched by eye to the team's photos. The bare CAD finish is one tap away (*CAD grey*).
- **Real devices.** These were not tested on hardware; see the test report.
- **Old browsers.** WebGL 2 is assumed. Without WebGL, the still-image fallback is shown.
