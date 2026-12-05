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
    body: str = "0.05,0.36,0.60",
    grasp_tilt: float = -14.0,
    grasp_back: float = 0.012,
    grasp_low: float = 0.010,
    grasp_close: float = 0.50,
    payloads: str = "20,50,100,200,400",
    grip_limit: str = "0.05",
    task: str = "box",
    sheared_m: float = 0.01,
    pipe_r: float = 0.28,
    pipe_phi: float = -35.0,
    bin_r: float = 0.31,
    bin_phi: float = 35.0,
    finger_z: float = 0.085,
    scoop_tilt: float = 106.0,
    cradle_close: float = 0.2,
    pinch_tilt: float = 35.0,
    pinch_deep: float = 0.009,
    candidates: int = 36,
    fps: int = 30,
    c_theta: float = -1.0,
    c_deep: float = 0.03,
    c_clamp: float = 0.2,
    c_tilt: float = 0.0,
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
    from isaacsim.core.api.objects import DynamicCuboid, DynamicCylinder, FixedCuboid
    from isaacsim.core.experimental.prims import Articulation, RigidPrim
    from isaacsim.core.utils.viewports import set_camera_view
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdPhysics, UsdShade

    if jaw not in {"removed", "intact", "cracked", "sheared"}:
        raise ValueError("jaw must be 'removed', 'intact', 'cracked' or 'sheared'")
    if task not in {"box", "pipe", "probe", "sweep"}:
        raise ValueError("task must be 'box', 'pipe', 'probe' or 'sweep'")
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
    if body:
        # Match the real arm: repaint the twin's 3D-printed parts, leave the black servos alone.
        root = stage.GetPrimAtPath("/World/so101")
        for _ in range(6):  # printed parts are instanced; make them editable, nested ones included
            instances = [prim for prim in Usd.PrimRange(root) if prim.IsInstance()]
            if not instances:
                break
            for prim in instances:
                prim.SetInstanceable(False)
        paint = UsdShade.Material.Define(stage, "/World/Looks/TwinBody")
        surface = UsdShade.Shader.Define(stage, "/World/Looks/TwinBody/Surface")
        surface.CreateIdAttr("UsdPreviewSurface")
        surface.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
            Gf.Vec3f(*[float(c) for c in body.split(",")])
        )
        surface.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.5)
        surface.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(0.0)
        paint.CreateSurfaceOutput().ConnectToSource(surface.ConnectableAPI(), "surface")
        painted = 0
        for prim in Usd.PrimRange(root):
            if not prim.IsA(UsdGeom.Gprim):
                continue
            bound = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0]
            if bound and "3d_printed" in bound.GetPath().name:
                UsdShade.MaterialBindingAPI.Apply(prim).Bind(paint, UsdShade.Tokens.strongerThanDescendants)
                painted += 1
        print(f"OUTCOME paint painted={painted}")
    if jaw == "removed":
        # The injury: no moving jaw. Deactivate the link and the joint that drove it.
        stage.GetPrimAtPath(paths[JAW_LINK]).SetActive(False)
        stage.GetPrimAtPath("/World/so101/Physics/gripper").SetActive(False)

    if jaw == "sheared":
        # The injury: the tip of the moving jaw has broken off. Shorten the jaw about its pivot.
        link = stage.GetPrimAtPath(paths[JAW_LINK])
        cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_, UsdGeom.Tokens.render])
        parts = [c for c in link.GetChildren() if c.IsA(UsdGeom.Xformable)]
        reach = 0.0
        for part in parts:
            box = cache.ComputeRelativeBound(part, link).ComputeAlignedRange()
            if not box.IsEmpty():
                reach = max(reach, *[abs(float(v)) for v in (*box.GetMin(), *box.GetMax())])
        factor = max(0.3, 1.0 - sheared_m / max(reach, 1e-6))
        for part in parts:
            xform = UsdGeom.Xformable(part)
            local = xform.GetLocalTransformation()
            xform.MakeMatrixXform().Set(local * Gf.Matrix4d().SetScale(factor))
        print(
            f"OUTCOME sheared jaw_reach={reach:.4f} factor={factor:.3f} parts={[c.GetName() for c in parts]}"
        )

    pan_axis = np.array([0.039, 0.0])

    def cyl(r: float, phi_deg: float, z: float):
        """A point given as distance from the arm's pan axis, azimuth and height."""
        a = math.radians(phi_deg)
        return np.array([pan_axis[0] + r * math.cos(a), pan_axis[1] + r * math.sin(a), z])

    def yaw_quat(phi_deg: float):
        return np.array([math.cos(math.radians(phi_deg) / 2), 0.0, 0.0, math.sin(math.radians(phi_deg) / 2)])

    def block(name: str, centre, phi_deg: float, dims, colour):
        return world.scene.add(
            FixedCuboid(
                prim_path=f"/World/{name}",
                name=name,
                position=np.asarray(centre, dtype=float),
                orientation=yaw_quat(phi_deg),
                scale=np.asarray(dims, dtype=float),
                size=1.0,
                color=np.asarray(colour, dtype=float),
            )
        )

    start_xy = np.array([0.22, -0.02])
    target_xy = np.array([0.31, 0.03])
    cube_size = 0.04
    pipe_radius, pipe_length, stand_h = 0.010, 0.13, 0.10
    pipe_z = stand_h + pipe_radius
    if task in ("pipe", "sweep"):
        a = math.radians(pipe_phi)
        e_r, e_t = np.array([math.cos(a), math.sin(a), 0.0]), np.array([-math.sin(a), math.cos(a), 0.0])
        pipe_xyz = cyl(pipe_r, pipe_phi, pipe_z)
        pipe_quat = np.array([math.sqrt(0.5), math.sqrt(0.5) * e_r[0], math.sqrt(0.5) * e_r[1], 0.0])
        cube = world.scene.add(
            DynamicCylinder(
                prim_path="/World/pipe",
                name="pipe",
                position=pipe_xyz,
                orientation=pipe_quat,
                radius=pipe_radius,
                height=pipe_length,
                mass=0.06,
                color=np.array([0.62, 0.65, 0.70]),
            )
        )
        wood = [0.50, 0.33, 0.16]
        for side, sign in (("a", 1.0), ("b", -1.0)):
            foot = cyl(pipe_r, pipe_phi, 0.0) + sign * 0.052 * e_t
            block(f"stand_{side}", foot + [0, 0, stand_h / 2], pipe_phi, [0.034, 0.012, stand_h], wood)
            for nub, off in (("in", -0.014), ("out", 0.014)):
                block(
                    f"stand_{side}_{nub}",
                    foot + off * e_r + [0, 0, stand_h + 0.003],
                    pipe_phi,
                    [0.006, 0.012, 0.006],
                    wood,
                )
        b = math.radians(bin_phi)
        b_r, b_t = np.array([math.cos(b), math.sin(b), 0.0]), np.array([-math.sin(b), math.cos(b), 0.0])
        bin_centre = cyl(bin_r, bin_phi, 0.0)
        bin_half_r, bin_half_t = 0.07, 0.095
        red = [0.80, 0.05, 0.04]
        block("bin_base", bin_centre + [0, 0, 0.003], bin_phi, [2 * bin_half_r, 2 * bin_half_t, 0.006], red)
        for side, sign in (("near", -1.0), ("far", 1.0)):
            block(
                f"bin_{side}",
                bin_centre + sign * bin_half_r * b_r + [0, 0, 0.025],
                bin_phi,
                [0.006, 2 * bin_half_t + 0.006, 0.05],
                red,
            )
        for side, sign in (("left", -1.0), ("right", 1.0)):
            block(
                f"bin_{side}",
                bin_centre + sign * bin_half_t * b_t + [0, 0, 0.025],
                bin_phi,
                [2 * bin_half_r, 0.006, 0.05],
                red,
            )
    else:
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
    cam_eye, cam_target = [0.60, -0.50, 0.42], [0.19, 0.0, 0.09]
    if task in ("pipe", "sweep"):  # same view, pushed in a little
        cam_eye, cam_target = [0.528, -0.40, 0.354], [0.20, 0.0, 0.09]
    set_camera_view(eye=cam_eye, target=cam_target)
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
        capture = state["frames"] is not None and state["tick"] % round(1 / (DT * fps)) == 0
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
            command += ["-s", f"{w}x{h}", "-framerate", str(fps), "-i", "pipe:0", "-c:v", "libx264"]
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

    results: dict = {"jaw": jaw, "seed": seed, "task": task}

    if task == "probe":
        # Reachability map: how closely can the fingertip hit a pose at each radius, height and tilt?
        print(f"OUTCOME tool tip_minus_grip={np.round(tip_pos() - grip_pos(), 4).tolist()}")
        for lean in (70.0, 90.0, 110.0):
            for z in (0.05, 0.08, 0.11, 0.14):
                row = []
                for r in (0.24, 0.27, 0.30, 0.33, 0.36):
                    reset_arm()
                    p = cyl(r, -35.0, z)
                    d = tool_direction(p[:2], lean)
                    for _ in range(int(1.6 / DT)):
                        control(p, d, 0.5)
                        step()
                    a = tip_pos() - grip_pos()
                    a = a / np.linalg.norm(a)
                    miss = np.linalg.norm(p - tip_pos()) * 1000
                    off = math.degrees(math.acos(float(np.clip(a @ d, -1, 1))))
                    row.append(f"{miss:.0f}mm/{off:.0f}deg")
                print(f"OUTCOME probe tilt={lean} z={z} " + " ".join(row))
        return

    if task in ("pipe", "sweep"):
        # ── Construction recovery: a round pipe on dunnage, a HAZARD bin to put it in ──

        def glide(a, b, seconds: float, v_max: float = 0.6):
            """Move the fingertip smoothly between two (radius, azimuth, height, tilt) poses."""
            n = max(1, int(seconds / DT))
            for i in range(1, n + 1):
                u = i / n
                u = u * u * (3 - 2 * u)
                r, phi, z, lean = (a[k] + (b[k] - a[k]) * u for k in range(4))
                p = cyl(r, phi, z)
                control(p, tool_direction(p[:2], lean), v_max)
                step()

        def miss_mm(pose):
            return round(float(np.linalg.norm(cyl(*pose[:3]) - tip_pos())) * 1000, 1)

        def pipe_home():
            cube.set_world_pose(position=pipe_xyz, orientation=pipe_quat)
            cube.set_linear_velocity(np.zeros(3))
            cube.set_angular_velocity(np.zeros(3))

        def freeze(seconds: float):
            for _ in range(int(seconds / DT)):
                robot.set_dof_position_targets([q_cmd.tolist()])
                step()

        def save(name: str, key: str, log, description: str):
            (out / f"{name}.json").write_text(json.dumps({"result": results[key], "samples": log}))
            run.add_artifact(out / f"{name}.json", description=description)
            print(f"OUTCOME {key} {json.dumps(results[key])}")

        if jaw_dof is not None:  # the same gentle grip limit for the healthy and the injured jaw
            efforts = robot.get_dof_max_efforts().numpy().astype(float)
            efforts[0, jaw_dof] = 0.6
            robot.set_dof_max_efforts(efforts.tolist())
        home = (float(np.linalg.norm(ready[:2] - pan_axis)), 0.0, float(ready[2]), tilt)

        if task == "sweep":
            # ── Policy search: one grasp-and-carry motion with four dials, scored on "pipe in the bin" ──
            # dials: approach angle (deg from straight down), reach past the pipe centre (m),
            # jaw target after closing (rad), extra tilt-up for the carry (deg)
            lo = np.array([30.0, 0.003, 0.0, 0.0])
            hi = np.array([92.0, 0.050, 0.6, 16.0])
            explicit = c_theta >= 0
            if explicit:
                cands = [np.array([c_theta, c_deep, c_clamp, c_tilt])]
            else:
                cands = [lo + (hi - lo) * rng.random(4) for _ in range(candidates)]
            rows = []
            for k, (theta, deep, clamp_to, tilt_up) in enumerate(cands):
                reset_arm()
                pipe_home()
                set_jaw(1.0)
                freeze(0.4)
                start_clip()
                lean = math.radians(theta)
                blend = min(1.0, max(0.0, (theta - 60.0) / 30.0))
                off = pipe_radius + 0.004 + 0.011 * blend  # side approaches pass further under the pipe
                g_r = pipe_r - math.cos(lean) * off + math.sin(lean) * deep
                g_z = pipe_z - math.sin(lean) * off - math.cos(lean) * deep
                grasp = (g_r, pipe_phi, g_z, theta)
                pre = (g_r - math.sin(lean) * 0.08, pipe_phi, g_z + math.cos(lean) * 0.08, theta)
                carry_tilt = theta + tilt_up
                lifted = (g_r + 0.005, pipe_phi, 0.16, carry_tilt)
                r_c = bin_r + math.sin(math.radians(carry_tilt)) * deep
                over = (r_c, bin_phi, 0.16, carry_tilt)
                low = (r_c, bin_phi, 0.10, carry_tilt)
                drop = (r_c - 0.02, bin_phi, 0.09, max(5.0, carry_tilt - 35.0))
                up = (r_c - 0.06, bin_phi, 0.18, max(20.0, carry_tilt - 20.0))
                state["phase"] = "approach"
                glide(home, pre, 1.4)
                state["phase"] = "reach"
                glide(pre, grasp, 1.0)
                state["phase"] = "close"
                set_jaw(clamp_to)
                glide(grasp, grasp, 0.6)
                state["phase"] = "lift"
                glide(grasp, lifted, 0.9)
                height = float(cube_pos()[2])
                state["phase"] = "carry"
                glide(lifted, over, 1.8)
                state["phase"] = "lower"
                glide(over, low, 0.7)
                state["phase"] = "release"
                set_jaw(1.1)
                glide(low, drop, 0.9)
                glide(drop, drop, 0.5)
                state["phase"] = "retreat"
                glide(drop, up, 0.5)
                final = cube_pos()
                offset = final - bin_centre
                inside = bool(
                    abs(float(offset @ b_r)) < bin_half_r
                    and abs(float(offset @ b_t)) < bin_half_t
                    and final[2] < 0.06
                )
                name = "sweep_hero" if explicit else f"sweep_{k:02d}"
                log = end_clip(name, f"Candidate {k}: angle {theta:.0f} deg, reach {deep * 1000:.0f} mm")
                lift = min(1.0, max(0.0, (height - pipe_z) / 0.05))
                row = {
                    "index": k,
                    "theta_deg": round(float(theta), 2),
                    "deep_m": round(float(deep), 4),
                    "clamp_rad": round(float(clamp_to), 3),
                    "tilt_up_deg": round(float(tilt_up), 2),
                    "lifted_height_m": round(height, 4),
                    "final_xyz": [round(float(v), 4) for v in final],
                    "delivered": inside,
                    "score": round((1.0 if inside else 0.0) + 0.5 * lift, 3),
                }
                rows.append(row)
                print(f"OUTCOME cand {json.dumps(row)}")
                if explicit:
                    (out / "sweep_hero.json").write_text(json.dumps({"result": row, "samples": log}))
                    run.add_artifact(
                        out / "sweep_hero.json", description="Telemetry of the fitted policy's rollout"
                    )
            delivered = sum(1 for r in rows if r["delivered"])
            summary = {
                "jaw": jaw,
                "seed": seed,
                "dials": ["theta_deg", "deep_m", "clamp_rad", "tilt_up_deg"],
                "low": lo.tolist(),
                "high": hi.tolist(),
                "delivered": delivered,
                "rows": rows,
            }
            (out / "sweep.json").write_text(json.dumps(summary, indent=1))
            run.add_artifact(out / "sweep.json", description="Every candidate's dials and result")
            run.add_results({"jaw": jaw, "candidates": len(rows), "delivered": delivered})
            run.check("at least one candidate delivers the pipe", delivered > 0)
            return

        # Clip 0: a close look at the jaws opening and closing.
        if jaw_dof is not None:
            reset_arm()
            pipe_home()
            freeze(0.3)
            set_camera_view(eye=[0.37, -0.27, 0.22], target=[0.17, 0.0, 0.15])
            for _ in range(10):
                world.step(render=True)
            start_clip()
            state["phase"] = "showcase"
            for angle, seconds in ((1.1, 0.8), (0.0, 1.0), (1.1, 0.9), (0.0, 1.0), (1.1, 0.6)):
                set_jaw(angle)
                freeze(seconds)
            end_clip(f"jaw_{jaw}", f"Close-up of the jaws opening and closing, jaw {jaw}")
            set_camera_view(eye=cam_eye, target=cam_target)
            for _ in range(10):
                world.step(render=True)

        # Clip 1: the standard pinch from above, fingertips either side of the pipe.
        if jaw_dof is not None:
            reset_arm()
            pipe_home()
            set_jaw(1.0)
            freeze(0.5)
            start_clip()
            lean = math.radians(pinch_tilt)
            off, deep = pipe_radius + 0.004, pinch_deep
            down = (
                pipe_r - math.cos(lean) * off + math.sin(lean) * deep,
                pipe_phi,
                pipe_z - math.sin(lean) * off - math.cos(lean) * deep,
                pinch_tilt,
            )
            above = (down[0] - math.sin(lean) * 0.07, pipe_phi, down[2] + math.cos(lean) * 0.07, pinch_tilt)
            state["phase"] = "approach"
            glide(home, above, 1.6)
            state["phase"] = "descend"
            glide(above, down, 1.0)
            glide(down, down, 0.3)
            pinch_miss = miss_mm(down)
            state["phase"] = "close"
            keep = tip_pos() - grip_pos()
            keep = keep / max(np.linalg.norm(keep), 1e-6)
            set_jaw(0.0)
            freeze(0.9)
            state["phase"] = "lift"
            top = cyl(down[0], pipe_phi, down[2] + 0.07)
            for _ in range(int(1.4 / DT)):
                control(top, keep, 0.12)
                step()
            state["phase"] = "hold"
            for _ in range(int(1.0 / DT)):
                control(top, keep, 0.05)
                step()
            height = float(cube_pos()[2])
            log = end_clip(f"pipe_pinch_{jaw}", f"Pinch from above on the pipe, jaw {jaw}")
            results["pinch"] = {
                "pipe_height_m": round(height, 4),
                "lifted": bool(height > pipe_z + 0.03),
                "reach_miss_mm": pinch_miss,
            }
            save(f"pipe_pinch_{jaw}", "pinch", log, "Pinch attempt telemetry")

        # Clip 2: hook and cradle. Slide the long finger under the pipe like a forklift tine.
        reset_arm()
        pipe_home()
        set_jaw(1.0)
        freeze(0.5)
        start_clip()
        pre = (pipe_r - 0.045, pipe_phi, finger_z, 90.0)
        under = (pipe_r + 0.045, pipe_phi, finger_z, 90.0)
        raised = (pipe_r + 0.045, pipe_phi, finger_z + 0.04, 92.0)
        scoop = (pipe_r + 0.05, pipe_phi, 0.16, scoop_tilt)
        over_bin = (bin_r + 0.04, bin_phi, 0.16, scoop_tilt)
        lowered = (bin_r, bin_phi, 0.095, 85.0)
        pour = (bin_r - 0.02, bin_phi, 0.085, 60.0)
        away = (bin_r - 0.08, bin_phi, 0.18, 80.0)
        state["phase"] = "approach"
        glide(home, pre, 2.0)
        miss = {"pre": miss_mm(pre)}
        state["phase"] = "slide"
        glide(pre, under, 1.4)
        miss["under"] = miss_mm(under)
        state["phase"] = "cradle"  # the short jaw comes down on top; the pipe is still on its stands
        set_jaw(cradle_close)
        glide(under, under, 0.8)
        state["phase"] = "raise"
        glide(under, raised, 1.0)
        glide(raised, scoop, 1.2)
        miss["scoop"] = miss_mm(scoop)
        carried = float(cube_pos()[2])
        state["phase"] = "carry"
        glide(scoop, over_bin, 2.2)
        miss["over_bin"] = miss_mm(over_bin)
        carried_over_bin = float(cube_pos()[2])
        state["phase"] = "lower"
        glide(over_bin, lowered, 1.2)
        state["phase"] = "release"
        set_jaw(1.1)
        glide(lowered, pour, 1.0)
        glide(pour, pour, 0.9)
        state["phase"] = "retreat"
        glide(pour, away, 0.9)
        glide(away, away, 0.7)
        final = cube_pos()
        offset = final - bin_centre
        inside = bool(
            abs(float(offset @ b_r)) < bin_half_r
            and abs(float(offset @ b_t)) < bin_half_t
            and final[2] < 0.06
        )
        log = end_clip(f"pipe_cradle_{jaw}", f"Hook and cradle the pipe into the bin, jaw {jaw}")
        results["cradle"] = {
            "carried_height_m": round(carried, 4),
            "height_over_bin_m": round(carried_over_bin, 4),
            "final_xyz": [round(float(v), 4) for v in final],
            "in_bin": inside,
            "reach_miss_mm": miss,
        }
        save(f"pipe_cradle_{jaw}", "cradle", log, "Hook and cradle telemetry")
        (out / "outcome.json").write_text(json.dumps(results, indent=2))
        run.add_artifact(
            out / "outcome.json", description="Results of the pipe pinch and the hook-and-cradle"
        )
        run.add_results(
            {
                "jaw": jaw,
                "pinch_lifted": results.get("pinch", {}).get("lifted", False),
                "cradle_in_bin": inside,
            }
        )
        run.check("hook and cradle delivers the pipe to the bin", inside)
        return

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

    def grasp_and_lift(hold_s: float):
        """Two-jaw grasp: straddle the cube, freeze the arm, squeeze, then lift straight up."""
        grasp_xy = start_xy - radial * (cube_size / 2 + grasp_back)
        state["phase"] = "approach"
        move_to(np.array([grasp_xy[0], grasp_xy[1], 0.10]), grasp_tilt, 0.20, 2.0)
        state["phase"] = "descend"
        move_to(np.array([grasp_xy[0], grasp_xy[1], grasp_low]), grasp_tilt, 0.10, 2.0)
        state["phase"] = "close"
        keep = tip_pos() - grip_pos()
        keep = keep / max(np.linalg.norm(keep), 1e-6)
        set_jaw(grasp_close)
        for _ in range(int(0.9 / DT)):
            robot.set_dof_position_targets([q_cmd.tolist()])
            step()
        top = np.array([grasp_xy[0], grasp_xy[1], 0.13])
        state["phase"] = "lift"
        for _ in range(int(1.6 / DT)):
            control(top, keep, 0.12)
            step()
        state["phase"] = "hold"
        for _ in range(int(hold_s / DT)):
            control(top, keep, 0.05)
            step()

    if jaw_dof is not None:
        grasp_and_lift(0.7)
    else:
        grasp_xy = start_xy - radial * (cube_size / 2 + 0.006)
        state["phase"] = "approach"
        move_to(np.array([grasp_xy[0], grasp_xy[1], 0.10]), tilt, 0.20, 2.0)
        state["phase"] = "descend"
        move_to(np.array([grasp_xy[0], grasp_xy[1], 0.024]), tilt, 0.10, 2.0)
        state["phase"] = "close"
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

    # ── Clips: what can the jaw still lift? ──────────────────────────────────
    # A cracked jaw is modelled as a jaw that may only squeeze with a fraction of its normal torque.
    lifts = []
    if jaw_dof is not None and payloads:
        limits = [float(v) for v in grip_limit.split(",")] if jaw == "cracked" else [None]
        for k, limit in enumerate(limits):
            if limit is not None:
                efforts = robot.get_dof_max_efforts().numpy().astype(float)
                efforts[0, jaw_dof] = limit
                robot.set_dof_max_efforts(efforts.tolist())
            for grams in [float(g) for g in payloads.split(",")]:
                reset_arm()
                set_jaw(1.1)
                move_to(ready, tilt, 0.1, 0.5, hold=True)
                cube.set_mass(grams / 1000.0)
                place_cube(start_xy)
                for _ in range(40):
                    step()
                start_clip()
                grasp_and_lift(1.0)
                height = float(cube_pos()[2])
                name = f"lift_{jaw}_{k}_{int(grams):03d}g"
                log = end_clip(name, f"Lift test, {grams:.0f} g, jaw {jaw}")
                entry = {
                    "grams": grams,
                    "grip_limit_nm": limit,
                    "cube_height_m": round(height, 4),
                    "success": bool(height > 0.08),
                    "clip": name,
                }
                (out / f"{name}.json").write_text(json.dumps({"result": entry, "samples": log}))
                run.add_artifact(out / f"{name}.json", description=f"Telemetry for {name}")
                print(f"OUTCOME lift {json.dumps(entry)}")
                lifts.append(entry)
        cube.set_mass(0.04)
    results["lifts"] = lifts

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
