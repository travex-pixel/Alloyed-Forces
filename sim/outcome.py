"""Outcome footage: the twin gets the real arm's injury (moving jaw gone) and looks for what still works.

`jaw="removed"` deactivates the moving-jaw link and its joint before physics starts, so the
arm has one fixed finger and cannot grip. The scenario then records

* a pick attempt (which cannot succeed without a jaw), and
* several one-finger pushing strategies, each scored on where the cube ends up.

`jaw="intact"` records the healthy twin attempting the same pick, for comparison.

Sensing is simulator ground truth (cube and fingertip positions), not a camera. The pusher is
closed-loop: every physics tick it re-reads the cube position and re-aims.
"""

import antioch

ARM = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll")
JAW_LINK = "moving_jaw_so101_v1_link"
TIP_LINK = "gripper_frame_link"
GRIP_LINK = "gripper_link"
DT = 1 / 120
FPS = 30

# Each strategy is one way of pushing the cube to the target with the fixed finger.
STRATEGIES = [
    {"id": "blind_push", "label": "Blind push", "mode": "open", "speed": 0.08, "tip_h": 0.018},
    {"id": "too_high", "label": "Too high", "mode": "closed", "speed": 0.08, "tip_h": 0.058},
    {"id": "too_fast", "label": "Full speed", "mode": "closed", "speed": 0.40, "tip_h": 0.018, "stop": 0.0},
    {"id": "watch_slow", "label": "Slow + watching", "mode": "closed", "speed": 0.04, "tip_h": 0.018},
    {
        "id": "blind_offset",
        "label": "Blind, off-centre",
        "mode": "open",
        "speed": 0.08,
        "tip_h": 0.018,
        "aim": 0.022,
    },
    {"id": "watch_medium", "label": "Medium + watching", "mode": "closed", "speed": 0.09, "tip_h": 0.018},
    {"id": "blind_fast", "label": "Blind + fast", "mode": "open", "speed": 0.25, "tip_h": 0.018},
    {"id": "watch_low", "label": "Low + watching", "mode": "closed", "speed": 0.07, "tip_h": 0.009},
    {
        "id": "watch_brake",
        "label": "Fast, brakes early",
        "mode": "closed",
        "speed": 0.18,
        "tip_h": 0.018,
        "stop": 0.03,
    },
]


@antioch.scenario(
    tags=["outcome"],
    capture=False,
    config=antioch.SimulationConfig(physics_dt=DT, render_dt=DT),
)
def jaw_outcome(
    run: antioch.ScenarioRun,
    jaw: str = "removed",
    attempts: int = antioch.param(9, ge=0, le=9),
    seed: int = 7,
    width: int = 1280,
    height: int = 720,
    record: bool = True,
    ground: float = 0.05,
    dome: float = 420.0,
    sun_light: float = 1600.0,
) -> None:
    import json
    import math
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path

    import carb
    import numpy as np
    import omni.replicator.core as rep
    from isaacsim.core.api.objects import DynamicCuboid
    from isaacsim.core.experimental.prims import Articulation, RigidPrim
    from isaacsim.core.utils.viewports import set_camera_view
    from pxr import Gf, Usd, UsdGeom, UsdLux, UsdPhysics

    if jaw not in {"removed", "intact"}:
        raise ValueError("jaw must be 'removed' or 'intact'")
    rng = np.random.default_rng(seed)
    out = Path(tempfile.mkdtemp(prefix="outcome-"))

    # ── Scene ────────────────────────────────────────────────────────────────
    world = antioch.world()
    stage = antioch.stage()
    try:
        world.scene.add_ground_plane(color=np.array([ground, ground * 1.08, ground * 1.2]))
    except TypeError:  # older engines take no colour
        world.scene.add_ground_plane()
    UsdLux.DomeLight.Define(stage, "/World/Light").CreateIntensityAttr(dome)
    sun = UsdLux.DistantLight.Define(stage, "/World/Sun")
    sun.CreateIntensityAttr(sun_light)
    sun.CreateAngleAttr(2.0)
    UsdGeom.Xformable(sun.GetPrim()).AddRotateXYZOp().Set(Gf.Vec3f(38, 22, 0))
    antioch.load_asset("robots/so101-follower", prim_path="/World/so101", version="v2")
    paths = {p.GetName(): str(p.GetPath()) for p in Usd.PrimRange(stage.GetPrimAtPath("/World/so101"))}
    if jaw == "removed":
        # The injury: no moving jaw. Deactivate the link and the joint that drove it.
        stage.GetPrimAtPath(paths[JAW_LINK]).SetActive(False)
        stage.GetPrimAtPath("/World/so101/Physics/gripper").SetActive(False)

    start_xy = np.array([0.22, -0.02])
    target_xy = np.array([0.31, 0.03])
    cube_size = 0.04
    cube = world.scene.add(
        DynamicCuboid(
            prim_path="/World/cube",
            name="cube",
            position=np.array([start_xy[0], start_xy[1], cube_size / 2]),
            size=cube_size,
            mass=0.04,
            color=np.array([1.0, 0.42, 0.08]),
        )
    )
    marker = UsdGeom.Cylinder.Define(stage, "/World/target")
    marker.CreateRadiusAttr(0.034)
    marker.CreateHeightAttr(0.0012)
    marker.CreateAxisAttr("Z")
    marker.CreateDisplayColorAttr([Gf.Vec3f(0.10, 0.78, 0.36)])
    UsdGeom.Xformable(marker.GetPrim()).AddTranslateOp().Set(
        Gf.Vec3d(float(target_xy[0]), float(target_xy[1]), 0.0008)
    )
    world.reset()

    roots = [
        str(p.GetPath())
        for p in Usd.PrimRange(stage.GetPrimAtPath("/World/so101"))
        if p.HasAPI(UsdPhysics.ArticulationRootAPI)
    ]
    if len(roots) != 1:
        raise ValueError(f"expected one articulation root, found {roots}")
    robot = Articulation(roots[0])
    names = list(robot.dof_names)
    arm = [names.index(n) for n in ARM]
    jaw_dof = names.index("gripper") if "gripper" in names else None
    links = list(robot.link_names)
    lower, upper = (a.numpy()[0] for a in robot.get_dof_limits())
    tip_prim = RigidPrim(paths[TIP_LINK])
    grip_prim = RigidPrim(paths[GRIP_LINK])
    print(f"OUTCOME jaw={jaw} dofs={names} links={links}")

    def q_now():
        return robot.get_dof_positions().numpy()[0].astype(float)

    def tip_pos():
        return tip_prim.get_world_poses()[0].numpy()[0].astype(float)

    def grip_pos():
        return grip_prim.get_world_poses()[0].numpy()[0].astype(float)

    def cube_pos():
        return np.asarray(cube.get_world_pose()[0], dtype=float)

    def jacobians():
        return robot.get_jacobian_matrices().numpy()[0].astype(float)

    # ── Recording (frames follow simulation time, not wall-clock time) ─────────
    set_camera_view(eye=[0.60, -0.50, 0.42], target=[0.19, 0.0, 0.09])
    camera = None
    if record:
        carb.settings.get_settings().set("/omni/replicator/captureOnPlay", False)
        camera = rep.AnnotatorRegistry.get_annotator("rgb")
        camera.attach([rep.create.render_product("/OmniverseKit_Persp", (width, height))])
    ffmpeg = shutil.which("ffmpeg")
    state = {"tick": 0, "frames": None, "log": None, "phase": "idle"}
    q_cmd = q_now()

    def step():
        run.raise_if_cancelled()
        capture = state["frames"] is not None and state["tick"] % round(1 / (DT * FPS)) == 0
        world.step(render=capture)
        if capture:
            rep.orchestrator.step(rt_subframes=1, delta_time=0.0, pause_timeline=False)
            frame = np.asarray(camera.get_data())
            if frame.ndim == 3 and frame.size:
                state["frames"].append(frame[:, :, :3].astype(np.uint8))
        if state["log"] is not None and state["tick"] % 4 == 0:
            state["log"].append(
                {
                    "t": round(state["tick"] * DT, 4),
                    "phase": state["phase"],
                    "tip": [round(v, 5) for v in tip_pos()],
                    "cube": [round(v, 5) for v in cube_pos()],
                    "q": [round(v, 5) for v in q_now()],
                    "q_cmd": [round(float(v), 5) for v in q_cmd],
                }
            )
        state["tick"] += 1

    def start_clip():
        state["tick"] = 0
        state["log"] = []
        state["frames"] = [] if record else None

    def end_clip(name: str, description: str):
        frames, log = state["frames"], state["log"]
        state["frames"], state["log"] = None, None
        if frames:
            path = out / f"{name}.mp4"
            if not ffmpeg:
                raise RuntimeError("ffmpeg is required to write clips")
            h, w = frames[0].shape[:2]
            command = [ffmpeg, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24"]
            command += ["-s", f"{w}x{h}", "-framerate", str(FPS), "-i", "pipe:0", "-c:v", "libx264"]
            command += ["-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
            subprocess.run(command, input=b"".join(f.tobytes() for f in frames), check=True)
            run.add_artifact(path, description=description)
        return log

    # ── Which Jacobian rows move the fingertip? Measure it instead of assuming. ──
    q0, p0, j0 = q_now(), tip_pos(), jacobians()
    probe = q0.copy()
    probe[arm[1]] -= 0.10
    probe[arm[2]] += 0.14
    probe[arm[0]] += 0.08
    robot.set_dof_position_targets([probe.tolist()])
    for _ in range(120):
        step()
    dq, dp = q_now() - q0, tip_pos() - p0
    best = None
    for k in range(j0.shape[0]):
        for rows in ((0, 3), (3, 6)):
            residual = float(np.linalg.norm(j0[k, rows[0] : rows[1], :] @ dq - dp))
            if best is None or residual < best[0]:
                best = (residual, k, rows)
    residual, tip_k, lin_rows = best
    ang_rows = (3, 6) if lin_rows == (0, 3) else (0, 3)
    print(
        f"OUTCOME jacobian link={tip_k} lin_rows={lin_rows} residual={residual:.4f} moved={np.linalg.norm(dp):.4f}"
    )
    run.check("fingertip Jacobian identified", residual < 0.25 * float(np.linalg.norm(dp)))
    q_cmd = q_now()

    pan_axis = np.array([0.039, 0.0])

    def tool_direction(xy, tilt_deg: float):
        radial = np.asarray(xy, dtype=float) - pan_axis
        radial = radial / max(np.linalg.norm(radial), 1e-6)
        tilt = math.radians(tilt_deg)
        return np.array([math.sin(tilt) * radial[0], math.sin(tilt) * radial[1], -math.cos(tilt)])

    def control(p_des, d_des, v_max: float):
        """One closed-loop tick: sense fingertip, solve damped least squares, command joints."""
        nonlocal q_cmd
        q, p = q_now(), tip_pos()
        approach = p - grip_pos()
        approach = approach / max(np.linalg.norm(approach), 1e-6)
        jac = jacobians()[tip_k]
        j_lin = jac[lin_rows[0] : lin_rows[1], :][:, arm]
        j_ang = jac[ang_rows[0] : ang_rows[1], :][:, arm]
        error = np.asarray(p_des, dtype=float) - p
        distance = float(np.linalg.norm(error))
        velocity = error * min(8.0, v_max / max(distance, 1e-6))
        spin = 3.0 * np.cross(approach, d_des)
        weight = 0.12
        a = np.vstack([j_lin, weight * j_ang])
        b = np.concatenate([velocity, weight * spin])
        dq_arm = a.T @ np.linalg.solve(a @ a.T + 0.02**2 * np.eye(6), b)
        dq_arm = np.clip(dq_arm, -3.0, 3.0)
        q_cmd[arm] = np.clip(q_cmd[arm] + dq_arm * DT, q[arm] - 0.4, q[arm] + 0.4)
        q_cmd[arm] = np.clip(q_cmd[arm], lower[arm] + 0.02, upper[arm] - 0.02)
        robot.set_dof_position_targets([q_cmd.tolist()])
        return distance

    def move_to(p_des, tilt: float, v_max: float, seconds: float, tol: float = 0.004, hold: bool = False):
        d_des = tool_direction(p_des[:2], tilt)
        distance = 1.0
        for _ in range(int(seconds / DT)):
            distance = control(p_des, d_des, v_max)
            step()
            if distance < tol and not hold:
                break
        return distance

    def set_jaw(angle: float):
        if jaw_dof is not None:
            q_cmd[jaw_dof] = float(np.clip(angle, lower[jaw_dof], upper[jaw_dof]))

    def place_cube(xy, yaw: float = 0.0):
        cube.set_world_pose(
            position=np.array([xy[0], xy[1], cube_size / 2 + 0.001]),
            orientation=np.array([math.cos(yaw / 2), 0.0, 0.0, math.sin(yaw / 2)]),
        )
        cube.set_linear_velocity(np.zeros(3))
        cube.set_angular_velocity(np.zeros(3))

    # ── Ready pose ───────────────────────────────────────────────────────────
    tilt = 28.0
    ready = np.array([0.20, 0.0, 0.14])
    set_jaw(0.0)
    reach_error = move_to(ready, tilt, 0.25, 4.0)
    for _ in range(60):
        control(ready, tool_direction(ready[:2], tilt), 0.1)
        step()
    q_ready = q_now()
    print(
        f"OUTCOME ready error={reach_error:.4f} q={np.round(q_ready, 3).tolist()} tip={np.round(tip_pos(), 3).tolist()}"
    )
    run.check("arm reached its ready pose", reach_error < 0.01)

    def reset_arm():
        nonlocal q_cmd
        robot.set_dof_positions([q_ready.tolist()])
        robot.set_dof_velocities([np.zeros(len(names)).tolist()])
        q_cmd = q_ready.copy()
        robot.set_dof_position_targets([q_cmd.tolist()])

    results: dict = {"jaw": jaw, "seed": seed}

    # ── Clip: try to pick up the cube ─────────────────────────────────────────
    reset_arm()
    place_cube(start_xy)
    for _ in range(60):
        step()
    start_clip()
    state["phase"] = "ready"
    if jaw_dof is not None:  # show the healthy jaw working
        for angle in (1.1, 0.0, 1.1):
            set_jaw(angle)
            move_to(ready, tilt, 0.1, 0.45, hold=True)
    else:
        move_to(ready, tilt, 0.1, 1.35, hold=True)
    radial = (start_xy - pan_axis) / np.linalg.norm(start_xy - pan_axis)
    grasp_xy = start_xy - radial * (cube_size / 2 + 0.006)
    state["phase"] = "approach"
    move_to(np.array([grasp_xy[0], grasp_xy[1], 0.10]), tilt, 0.20, 2.0)
    state["phase"] = "descend"
    move_to(np.array([grasp_xy[0], grasp_xy[1], 0.024]), tilt, 0.10, 2.0)
    state["phase"] = "close"
    set_jaw(0.0)
    move_to(np.array([grasp_xy[0], grasp_xy[1], 0.024]), tilt, 0.05, 0.9, hold=True)
    state["phase"] = "lift"
    move_to(np.array([grasp_xy[0], grasp_xy[1], 0.13]), tilt, 0.12, 1.6, hold=True)
    state["phase"] = "hold"
    move_to(np.array([grasp_xy[0], grasp_xy[1], 0.13]), tilt, 0.05, 0.7, hold=True)
    lifted = float(cube_pos()[2])
    pick_log = end_clip(f"pick_{jaw}", f"Pick attempt with the jaw {jaw}")
    results["pick"] = {"cube_height_m": round(lifted, 4), "picked": bool(lifted > 0.06)}
    (out / f"pick_{jaw}.json").write_text(json.dumps({"result": results["pick"], "samples": pick_log}))
    run.add_artifact(out / f"pick_{jaw}.json", description="Pick attempt telemetry")
    print(f"OUTCOME pick jaw={jaw} cube_height={lifted:.4f}")
    if jaw == "removed":
        run.check("without a jaw the cube cannot be picked up", lifted < 0.04)

    # ── Clips: one-finger pushing strategies ─────────────────────────────────
    scored = []
    for index, strategy in enumerate(STRATEGIES[:attempts]):
        reset_arm()
        jitter = rng.uniform(-1, 1, size=2) * np.array([0.006, 0.012])
        cube_start = start_xy + jitter
        place_cube(cube_start, yaw=float(rng.uniform(-0.35, 0.35)))
        for _ in range(60):
            step()
        start_clip()
        speed, tip_h = strategy["speed"], strategy["tip_h"]
        stop_margin = strategy.get("stop", 0.008)
        # A blind push plans once from where the cube was expected to be; a watching push re-reads it.
        planned = start_xy + np.array([0.0, strategy.get("aim", 0.0)])
        seen = cube_pos()[:2] if strategy["mode"] == "closed" else planned
        heading = (target_xy - seen) / np.linalg.norm(target_xy - seen)
        behind = seen - heading * 0.062
        state["phase"] = "approach"
        move_to(np.array([behind[0], behind[1], 0.09]), tilt, 0.22, 1.6)
        state["phase"] = "descend"
        move_to(np.array([behind[0], behind[1], tip_h]), tilt, 0.12, 1.2)
        state["phase"] = "push"
        travelled = 0.0
        blind_length = float(np.linalg.norm(target_xy - planned)) + 0.062 - cube_size / 2 - 0.004
        for _ in range(int(5.0 / DT)):
            cube_xy = cube_pos()[:2]
            if strategy["mode"] == "closed":
                gap = target_xy - cube_xy
                if np.linalg.norm(gap) < stop_margin + 0.004:
                    break
                heading = gap / np.linalg.norm(gap)
                aim = cube_xy - heading * 0.004
            else:
                travelled += speed * DT
                if travelled >= blind_length:
                    break
                aim = behind + heading * (travelled + 0.03)
            control(np.array([aim[0], aim[1], tip_h]), tool_direction(aim, tilt), speed)
            step()
        state["phase"] = "retreat"
        here = tip_pos()
        move_to(np.array([here[0], here[1], 0.10]), tilt, 0.25, 0.9, hold=True)
        state["phase"] = "settle"
        for _ in range(int(0.5 / DT)):
            control(np.array([here[0], here[1], 0.10]), tool_direction(here[:2], tilt), 0.1)
            step()
        final = cube_pos()
        miss = float(np.linalg.norm(final[:2] - target_xy))
        success = bool(miss < 0.02 and final[2] < cube_size)
        name = f"attempt_{index + 1:02d}_{strategy['id']}"
        log = end_clip(name, f"Push strategy: {strategy['label']}")
        entry = {
            "index": index + 1,
            **strategy,
            "cube_start": [round(float(v), 4) for v in cube_start],
            "miss_m": round(miss, 4),
            "success": success,
            "seconds": round(len(log) * 4 * DT, 2),
        }
        scored.append(entry)
        (out / f"{name}.json").write_text(json.dumps({"result": entry, "samples": log}))
        run.add_artifact(out / f"{name}.json", description=f"Telemetry: {strategy['label']}")
        print(f"OUTCOME attempt {json.dumps(entry)}")

    results["attempts"] = scored
    results["target_xy"] = target_xy.tolist()
    (out / "outcome.json").write_text(json.dumps(results, indent=2))
    run.add_artifact(out / "outcome.json", description="Scores for the pick attempt and every push strategy")
    wins = [s for s in scored if s["success"]]
    run.add_results(
        {
            "jaw": jaw,
            "picked": results["pick"]["picked"],
            "push_attempts": len(scored),
            "push_successes": len(wins),
            "best_strategy": min(wins, key=lambda s: s["miss_m"])["id"] if wins else "none",
        }
    )
    if jaw == "removed" and scored:
        run.check("at least one one-finger strategy delivers the cube", bool(wins))
