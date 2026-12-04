"""First cloud run: procedural geometry, with no catalog dependencies."""

import antioch


@antioch.scenario(tags=["smoke"], config=antioch.SimulationConfig(physics_dt=1 / 60, render_dt=1 / 60))
def falling_cube(run: antioch.ScenarioRun) -> None:
    import carb
    import numpy as np
    import omni.replicator.core as rep
    from isaacsim.core.api.objects import DynamicCuboid
    from isaacsim.core.utils.viewports import set_camera_view
    from pxr import UsdLux

    world = antioch.world()
    world.scene.add_ground_plane()
    UsdLux.DomeLight.Define(antioch.stage(), "/World/Light").CreateIntensityAttr(1500)
    cube = world.scene.add(
        DynamicCuboid(
            prim_path="/World/Cube",
            name="cube",
            position=np.array([0, 0, 1.0]),
            size=0.1,
            mass=0.1,
            color=np.array([0.2, 0.6, 0.9]),
        )
    )
    world.reset()
    set_camera_view(eye=[1.5, 1.5, 1], target=[0, 0, 0.2])
    carb.settings.get_settings().set("/omni/replicator/captureOnPlay", False)
    camera = rep.AnnotatorRegistry.get_annotator("rgb")
    camera.attach([rep.create.render_product("/OmniverseKit_Persp", (640, 360))])
    heights, frames = [], []
    for step in range(180):
        run.raise_if_cancelled()
        world.step(render=True)
        heights.append(float(cube.get_world_pose()[0][2]))
        if step % 3 == 0:  # 60 Hz physics, keep 20 frames per simulated second
            rep.orchestrator.step(
                rt_subframes=1, delta_time=0.0, pause_timeline=False
            )  # render, no time advance
            frame = np.asarray(camera.get_data())
            if frame.ndim == 3 and frame.size:
                frames.append(frame[:, :, :3].astype(np.uint8))
    _save_video(run, frames, fps=20)
    speed = float(np.linalg.norm(cube.get_linear_velocity()))
    run.add_results({"final_height_m": heights[-1], "final_speed_m_s": speed})
    run.check("cube fell", min(heights) < 0.1)
    run.check("cube rests on ground", abs(heights[-1] - 0.05) < 0.015 and speed < 0.05)


def _save_video(run, frames, fps):
    """Attach the captured frames as an MP4, or as a GIF where ffmpeg is missing."""
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path

    from PIL import Image

    if not frames:
        print("No camera frames were captured; skipping the video")
        return
    folder = Path(tempfile.mkdtemp())
    for index, frame in enumerate(frames):
        Image.fromarray(frame).save(folder / f"frame_{index:04d}.png")
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        video = folder / "video.mp4"
        subprocess.run(
            [
                ffmpeg,
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(folder / "frame_%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(video),
            ],
            check=True,
        )
    else:
        video = folder / "video.gif"
        images = [Image.fromarray(frame) for frame in frames]
        images[0].save(video, save_all=True, append_images=images[1:], duration=int(1000 / fps), loop=0)
    run.add_artifact(video, description="Camera view of the cube falling")
