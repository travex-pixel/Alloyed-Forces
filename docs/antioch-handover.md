# SO-101 gripper fault: what the Antioch simulations found

For Ethan, who runs this arm. One page. Written 5 December 2026 after the
Alloy Robotics × OpenAI hackathon (team Alloyed Forces).

**The short version:** the arm's moving gripper jaw is cracked. We modelled that
as a jaw 10 mm short on a simulated copy of the SO-101 and tested whether it
can still pick up a 20 mm pipe and drop it in a bin. The normal pinch fails,
but two other ways of gripping work in simulation. None of this has been tried
on the real arm yet.

## What to try on the real arm, simplest first

| # | Try this | What simulation says | Effort |
|---|---|---|---|
| 1 | **Pinch deeper.** Push the fingertips about 12 mm past the centre of the object before closing, instead of the usual 9 mm. | Holds on both the healthy and the faulted arm. At 7 and 9 mm the faulted arm slips. | A one-number change |
| 2 | **Hook and cradle.** Come in from the side, slide the long fixed finger under the object, close the short jaw on top of it *before* lifting, carry it tilted up, pour it out. | Delivers the pipe into the bin on both arms. | A new motion |
| 3 | **The fitted grasp.** Approach 65° from vertical, reach 22 mm past the pipe centre, close the jaw to 0.054 rad, tilt up 13° while carrying. | Delivered the pipe on a fresh run. Found by searching 36 random settings (1 worked, 2 nearly) and averaging the ones that scored. | Numbers for a scripted motion |

Start with 1. It is the least change and the lowest risk.

## Things worth knowing about the arm (from the simulated model)

- **Clamp before you lift.** The top of the fixed finger slopes down toward its
  tip (roughly 15 to 20°). A round object resting on it rolls off unless the
  other jaw is already holding it.
- **Tool length** from the gripper link to the fingertip is about 98.5 mm.
- **Reach limits we measured** (tool angle: 0° is pointing straight down, 90° is horizontal):

  | Tool angle | Where it reaches |
  |---|---|
  | 70° | Everywhere we tested |
  | 90° | Heights of 8 cm and above, 24 to 36 cm out from the base |
  | 110° | Only far out: 33 cm or more at 11 cm high, or 30 cm or more at 14 cm high |
  | 0° (straight down) | Not reachable at 28 cm out and 10 cm high; lean about 35° instead |

- **With the wrist roll at 0 and the tool horizontal**, the long fixed finger is
  underneath and the short moving jaw is on top. That is what makes the hook
  work.

## What is assumed, so check before trusting it

- **The crack was not measured.** "10 mm short" is our model of it. If the real
  jaw is cracked but still full length, or bends under load, the results change.
- **The simulated arm is the stock open-source SO-101 model**, not a scan of
  this arm.
- **Grip strength was capped at 0.6 N·m** in simulation as a stand-in for the
  real servo. The real limit may differ.
- **One object, one position:** a 20 mm, 60 g pipe on two stands, 28 cm from the
  base.
- **Simulation only.** Zero runs on hardware.

## Where everything is

All of it is in the public repo https://github.com/travex-pixel/Alloyed-Forces
on branch `claude/laughing-edison-vbuy3y`, so it survives the hackathon accounts
closing.

| What | Where |
|---|---|
| The simulation code (fault, pinch, hook-and-cradle, 36-run search) | `sim/outcome.py` |
| The averaging step | `sim/fit_policy.py` |
| All numbers in one file | `docs/antioch-study/study.json` |
| Videos of every run, healthy and faulted | `docs/antioch-study/runs/` |
| 46-second summary video | `docs/antioch-study/antioch_segment.mp4` |
| Longer write-up with the measured tables | `docs/outcome.md` |

Outside the repo, and tied to hackathon accounts that may close:
the interactive page https://claude.ai/artifact/He9mJhhbJa1yQtQeF4CdEd and the
Alloy case report https://aus.usealloy.ai/reports/rpt_GGk48DJ3AHLm.

## Running it again

This needs an Antioch account (the simulator runs in their cloud).

```bash
uv run antioch scenario run jaw_outcome --set jaw=sheared --set task=pipe
```

```bash
uv run antioch scenario run jaw_outcome --set jaw=sheared --set task=sweep --set width=640 --set height=360 --set fps=15
```

```bash
uv run python sim/fit_policy.py outputs/<run_id>/sweep.json
```

Change `--set sheared_m=0.01` to the real missing length in metres once someone
has measured the jaw, and `--set jaw=intact` gives the healthy arm for
comparison.

## Sensible next steps

1. Measure the real jaw and rerun with the true number.
2. Try option 1 (deeper pinch) on the real arm with a light object.
3. Replace the jaw. A printed SO-101 jaw is the real fix; everything above is
   for keeping the arm useful until then.
