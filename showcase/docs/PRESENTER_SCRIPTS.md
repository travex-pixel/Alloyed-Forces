# Presenter scripts

These are the same lines as the in-app presenter notes (press **N**). To change them, edit `content/story.ts`; this file is a printable copy.

Start a track from the top bar (**Present**, then choose 30 sec, 2 min or 5 min), or open the site with `?present=2min`. Use → or the next button to advance. Each press moves one stop, and the site sets up what that stop shows: the scan replay, the selected finding, the evidence photo or the video.

## 30 seconds (3 stops)

| # | Screen | Say |
|---|---|---|
| 1 | Opening: the arm | This is a real robot arm, the SO-101, built from its open-source CAD. At the hackathon we asked: can a brand-new robot start with experience instead of a blank page? |
| 2 | Failure map: inspection replay | Then we photographed our arm, 37 phone photos, and had vision models check every one of those failure modes against them. This is a replay of that run. Red was seen in the photos, amber suspected, grey could not be told. |
| 3 | Outcome | In one day: a failure map for the arm, a 3D twin, a photo inspection harness that produced 30 ranked findings, and a simulated fix. It is a prototype: the findings still need an engineer's sign-off. |

## 2 minutes (8 stops)

| # | Screen | Say |
|---|---|---|
| 1 | Opening | This is a real robot arm, the SO-101, built from its open-source CAD. At the hackathon we asked: can a brand-new robot start with experience instead of a blank page? |
| 2 | Challenge | Fleet platforms learn from history. A new robot has none, so every fault is found the hard way. That is the cold-start problem we set out to solve. |
| 3 | Digital twin | This is the arm's digital twin, built from the manufacturer's open CAD and joint definitions. Drag to turn it. Every part is selectable and linked to the failure map. |
| 4 | Failure map: replay | Then we photographed our arm, 37 phone photos, and had vision models check every one of those failure modes against them. This is a replay of that run. Red was seen in the photos, amber suspected, grey could not be told. |
| 5 | Failure map: E2-1 selected | The top risk was not mechanical at all: an unclipped camera cable rubbing through the upper arm. It was ranked first because it can fail in the first few minutes of use. |
| 6 | Inspection: evidence | Here is the evidence for the top finding: the model marked exactly where the cable runs unclipped. Every finding is like this: a box on a photo, a reason, and a fix. |
| 7 | Inspection: simulation | Then we took one finding, the possible crack at the gripper, into simulation on Antioch: jaw 10 mm short, normal grasp fails. 36 rollouts later, a fitted grasp delivers the part. Zero hardware trials. |
| 8 | Outcome | In one day: a failure map for the arm, a 3D twin, a photo inspection harness that produced 30 ranked findings, and a simulated fix. It is a prototype: the findings still need an engineer's sign-off. |

## 5 minutes (17 stops)

| # | Screen | Say |
|---|---|---|
| 1 | Opening | This is a real robot arm, the SO-101, built from its open-source CAD. At the hackathon we asked: can a brand-new robot start with experience instead of a blank page? |
| 2 | Challenge: 1 | One desktop arm. Six servos, a dozen printed parts, a driver board, cables. |
| 3 | Challenge: 26 | Catalogue every part and there are 26 of them, each with its own ways to fail. |
| 4 | Challenge: 0 | Fleet platforms learn from history. A new robot has none, so every fault is found the hard way. That is the cold-start problem we set out to solve. |
| 5 | Twin | This is the arm's digital twin, built from the manufacturer's open CAD and joint definitions. Drag to turn it. Every part is selectable and linked to the failure map. |
| 6 | Twin: moving jaw | Take the moving jaw: a printed part, driven by the sixth servo. It matters later. |
| 7 | Twin: exploded | Pull it apart and you can see how the parts stack along the arm. |
| 8 | Failure map: potential | Before looking at the robot, we built this from public knowledge: every way each part can fail, and how you would detect it. Nothing here is specific to our arm yet. It is all potential. |
| 9 | Failure map: replay | Then we photographed our arm, 37 phone photos, and had vision models check every one of those failure modes against them. This is a replay of that run. Red was seen in the photos, amber suspected, grey could not be told. |
| 10 | Failure map: E2-1 | The top risk was not mechanical at all: an unclipped camera cable rubbing through the upper arm. It was ranked first because it can fail in the first few minutes of use. |
| 11 | Failure map: P-1 | It also flagged a possible crack line by the gripper horn. Hold that thought. |
| 12 | Inspection: pipeline | Public knowledge becomes a failure tree. Photos are checked against it in parallel. Findings come out ranked, with evidence. |
| 13 | Inspection: E2-1 evidence | Here is the evidence for the top finding: the model marked exactly where the cable runs unclipped. Every finding is like this: a box on a photo, a reason, and a fix. |
| 14 | Inspection: P-1 evidence | And the suspected crack at the jaw. Not certain, so it is marked suspected, not confirmed. |
| 15 | Inspection: simulation | Then we took one finding, the possible crack at the gripper, into simulation on Antioch: jaw 10 mm short, normal grasp fails. 36 rollouts later, a fitted grasp delivers the part. Zero hardware trials. |
| 16 | Outcome | In one day: a failure map for the arm, a 3D twin, a photo inspection harness that produced 30 ranked findings, and a simulated fix. It is a prototype: the findings still need an engineer's sign-off. |
| 17 | Outcome: where next | The same approach applies anywhere a new asset arrives without history: commissioning, maintenance planning, inspection. Happy to send you the link. |

## Lines to keep honest

- Say "seen in photos" or "flagged", not "confirmed": no engineer has reviewed the findings yet.
- The scan is a **replay** of the inspection run, not live telemetry.
- The simulation modelled the jaw damage; it did not measure it on this arm.
- Do not quote servo temperatures or loads from the older guided demos (`flow-v2` to `flow-v4`). Those numbers were illustrative.

## Q&A crib

| Question | Answer |
|---|---|
| Which models did the inspection? | Vision models via the team's harness (`harness/`). *Confirm the model names before quoting them.* |
| How accurate is it? | Not measured yet. The next step is an engineer reviewing all 30 findings and recording which were right. |
| Does it need the robot online? | No. Photos, public CAD and datasheets only. Live telemetry is the next step. |
| How long does an inspection take? | *Confirm from the run log before quoting.* |
