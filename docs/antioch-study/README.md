# Antioch study bundle

Everything the website needs to show the Antioch fault-injection study. All
numbers were measured in simulation on Antioch (hosted Isaac Sim 6.0.1) by the
`jaw_outcome` scenario in `sim/outcome.py`. Nothing was run on the real robot.

| File | What it is |
|---|---|
| `study.json` | One summary: fault, nominal result, 36-rollout search, fitted policy, verification, run IDs, console links |
| `sweep.json` | Raw rows of the 36 rollouts |
| `policy.json` | The reward-weighted fit (`sim/fit_policy.py`) |
| `verification_rollout.json` / `.mp4` | Rollout 37: the fitted policy delivering the pipe |
| `antioch_segment.mp4` | 46 s edited video of the whole study (`video/make_antioch.py`) |
| `storyboard.png`, `wall.jpg`, `nominal_fails.jpg`, `delivered.jpg` | Stills |
