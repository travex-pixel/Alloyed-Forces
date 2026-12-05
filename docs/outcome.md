# Outcome: simulate the fault (Alloyed Forces)

This is the last step of the Robot Doctor flow. Once the diagnosis agent has found a
fault from a photo, we give the arm's digital twin the same fault on Antioch and find
out what the robot can still do, before anyone touches the damaged arm.

## What it does

| Step | What happens | Where |
| --- | --- | --- |
| Inject the fault | The SO-101 twin's moving jaw is shortened by 1 cm before physics starts | `sim/outcome.py`, `jaw=sheared` |
| Re-run the job | Healthy and injured twins try the same fingertip pinch on a steel pipe | `task=pipe` |
| Try a recovery | Hook-and-cradle: long finger under the pipe, short jaw on top, into the bin | `task=pipe` |
| File the case | Results and run IDs are written up as an Alloy report | Alloy report `rpt_GGk48DJ3AHLm` |
| Tell the story | A 40 second video built from the run footage | `video/make_sample.py` |

## Run it

```bash
uv run antioch scenario run jaw_outcome --set jaw=sheared --set task=pipe --set width=1920 --set height=1080
```

```bash
uv run antioch scenario run jaw_outcome --set jaw=intact --set task=pipe --set width=1920 --set height=1080
```

```bash
uv run antioch scenario download <run_id> --output outputs/<run_id>
```

```bash
uv run python video/make_sample.py --run outputs/<injured_run> --healthy outputs/<healthy_run> --filed
```

## Measured results (Antioch, Isaac Sim 6.0.1, 5 Dec 2026)

| Test | Healthy twin | Injured twin (jaw 1 cm short) |
| --- | --- | --- |
| Pinch, fingertips 5 mm past the pipe centre | Drops | Slips |
| Pinch, 7 mm | Holds | Slips |
| Pinch, 9 mm (the usual pinch) | Holds, lifts 6.5 cm | Slips, pipe stays on its stand |
| Pinch, 12 mm | Holds | Holds |
| Hook-and-cradle into the bin | Delivered | Delivered |

Final takes: injured `18429713cc474a30b1d1d7943c05e48b`, healthy `426dc0dd90ed408a877e77a6c5e7aff3`.

An earlier worst case (`jaw=removed`, `task=box`) is also in the scenario: with the jaw
gone entirely the pick fails, and 1 of 9 one-finger push strategies delivers a cube
within 2 cm of its target.

## What is real and what is assumed

- **Real:** every clip and verdict comes from physics simulated on Antioch. The video
  script reads the verdicts from each run's `outcome.json`; it cannot stamp a result
  the simulation did not measure.
- **Assumed:** the fault model. The real jaw is cracked; we model that as the jaw
  losing its last 1 cm (the jaw mesh is scaled about its pivot). A real crack can also
  flex or snap under load, which is not modelled.
- **Not done yet:** the winning move has not been replayed on the physical arm.
- **Sensing:** simulator ground truth for the pipe and fingertip, not a camera.
- **Added in editing:** captions, the corner HUD, the HAZARD tag, stamps, music and
  sound effects.

## AI tools used for this part

- Claude Code (Anthropic) wrote the scenario, the video script, the slides and the
  Alloy report, working with the Antioch CLI and Alloy's MCP server.
- Antioch (hosted Isaac Sim) ran the simulations.
- Alloy stores the case report.
