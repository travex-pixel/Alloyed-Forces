"""Temporary API probe: what the SO-101 articulation exposes. Not part of the project."""

import antioch

from so101.recording import dof_indices


@antioch.scenario(
    tags=["probe"], capture=False, config=antioch.SimulationConfig(physics_dt=1 / 120, render_dt=1 / 120)
)
def so101_probe(run: antioch.ScenarioRun) -> None:
    import inspect
    import json

    from isaacsim.core.experimental.prims import Articulation
    from pxr import Usd, UsdGeom, UsdPhysics

    world = antioch.world()
    stage = antioch.stage()
    world.scene.add_ground_plane()
    antioch.load_asset("robots/so101-follower", prim_path="/World/so101", version="v2")
    # USD structure before physics starts: links, joints and which bodies each joint connects.
    for prim in Usd.PrimRange(stage.GetPrimAtPath("/World/so101")):
        path = str(prim.GetPath())
        if prim.IsA(UsdPhysics.Joint):
            joint = UsdPhysics.Joint(prim)
            b0 = [str(t) for t in joint.GetBody0Rel().GetTargets()]
            b1 = [str(t) for t in joint.GetBody1Rel().GetTargets()]
            print(f"PROBE joint {path} type={prim.GetTypeName()} body0={b0} body1={b1}")
        elif prim.HasAPI(UsdPhysics.RigidBodyAPI):
            mass = UsdPhysics.MassAPI(prim).GetMassAttr().Get() if prim.HasAPI(UsdPhysics.MassAPI) else None
            print(f"PROBE body {path} mass={mass}")
        elif prim.HasAPI(UsdPhysics.CollisionAPI):
            print(f"PROBE collider {path} type={prim.GetTypeName()}")
    world.reset()
    roots = [
        str(p.GetPath())
        for p in Usd.PrimRange(stage.GetPrimAtPath("/World/so101"))
        if p.HasAPI(UsdPhysics.ArticulationRootAPI)
    ]
    print("PROBE roots " + json.dumps(roots))
    robot = Articulation(roots[0])
    indices = dof_indices(list(robot.dof_names))
    names = [n for n in dir(robot) if not n.startswith("_")]
    print("PROBE methods " + json.dumps(names))
    print("PROBE dof_names " + json.dumps(list(robot.dof_names)) + " indices " + json.dumps(indices))
    for getter in (
        "get_dof_gains",
        "get_dof_max_efforts",
        "get_dof_max_velocities",
        "get_dof_limits",
        "get_dof_positions",
        "get_dof_efforts",
        "get_dof_projected_joint_forces",
        "get_link_masses",
    ):
        fn = getattr(robot, getter, None)
        if fn is None:
            print(f"PROBE {getter} MISSING")
            continue
        try:
            value = fn()
            parts = value if isinstance(value, (tuple, list)) else (value,)
            shown = [p.numpy().tolist() if hasattr(p, "numpy") else p for p in parts]
            print(f"PROBE {getter} " + json.dumps(shown, default=str))
        except Exception as exc:  # noqa: BLE001 - probe reports every failure
            print(f"PROBE {getter} ERROR {type(exc).__name__}: {exc}")
    for attr in ("link_names", "link_paths", "num_dofs", "num_links", "jacobian_matrix_shape"):
        print(f"PROBE {attr} " + json.dumps(getattr(robot, attr, "MISSING"), default=str))
    for name in (
        "set_dof_gains",
        "set_dof_max_efforts",
        "set_dof_position_targets",
        "get_jacobian_matrices",
        "get_link_coms",
        "get_world_poses",
    ):
        fn = getattr(robot, name, None)
        print(f"PROBE sig {name} " + (str(inspect.signature(fn)) if fn else "MISSING"))
    # World poses of every link's xform, to find the gripper tip.
    cache = UsdGeom.XformCache()
    for prim in Usd.PrimRange(stage.GetPrimAtPath("/World/so101")):
        if prim.HasAPI(UsdPhysics.RigidBodyAPI):
            t = cache.GetLocalToWorldTransform(prim).ExtractTranslation()
            box = (
                UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render"])
                .ComputeWorldBound(prim)
                .ComputeAlignedRange()
            )
            lo, hi = box.GetMin(), box.GetMax()
            print(
                f"PROBE pose {prim.GetPath()} origin=({t[0]:.3f},{t[1]:.3f},{t[2]:.3f}) "
                f"bbox=({lo[0]:.3f},{lo[1]:.3f},{lo[2]:.3f})..({hi[0]:.3f},{hi[1]:.3f},{hi[2]:.3f})"
            )
    run.check("probe ran", True)
