"""Build the showcase's bundled data from the team's source repository.

Reads a local clone of github.com/blakeim2000/alloyed-forces (with the SO-ARM100
submodule) and writes everything the site needs under showcase/public:

  robot/so101.glb        decimated SO-101 meshes (Apache-2.0, TheRobotStudio/SO-ARM100)
  data/robot.json        kinematic tree from so101_new_calib_camera.urdf + part ids
  data/failures.json     27 failure modes, 9 compound chains, 6 joints, 26 parts,
                         the 5 Dec inspection run (30 entries) and evidence crops
  evidence/*.jpg         inspection photos cropped to the model's callout boxes

Usage: python showcase/scripts/build_data.py /path/to/blakeim2000-clone
"""
from __future__ import annotations

import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import fast_simplification
import numpy as np
import trimesh
from PIL import Image, ImageFilter

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/reference/blakeim2000").resolve()
OUT = Path(__file__).resolve().parent.parent / "public"
URDF = SRC / "data/SO-ARM100/Simulation/SO101/so101_new_calib_camera.urdf"

# Part ids by mesh, as in the team's viewer/app.js (PARTS) and docs/PARTS_CATALOG.md
PART_BY_MESH = {
    "base_so101_v2": "P1", "base_motor_holder_so101_v1": "P2", "motor_holder_so101_base_v1": "P3",
    "rotation_pitch_so101_v1": "P4", "upper_arm_so101_v1": "P5", "under_arm_so101_v1": "P6",
    "motor_holder_so101_wrist_v1": "P7", "wrist_roll_pitch_so101_v2": "P8",
    "wrist_roll_follower_so101_v1": "P9", "moving_jaw_so101_v1": "P10",
    "waveshare_mounting_plate_so101_v2": "P11", "wrist_camera_mount_so101_v1": "C1",
    "wrist_camera_so101_v1": "C2",
}
SERVO_BY_LINK = {"base_link": "M1", "shoulder_link": "M2", "upper_arm_link": "M3",
                 "lower_arm_link": "M4", "wrist_link": "M5", "gripper_link": "M6"}
# Parts with no mesh of their own are shown on the meshes they sit on or run along
PROXY = {"E1": ["P11"], "E2": ["C2", "P5", "P6"], "E3": ["P1"], "E4": ["M1", "M2", "M3", "M4", "M5", "M6"],
         "F1": ["M1", "M2", "M3", "M4", "M5", "M6"], "F2": ["P5", "P6", "P8", "C1"], "F3": ["P1"]}
KEEP = 0.6  # fraction of triangles kept per mesh
# Crops where hackathon attendees are visible in the background are left out for privacy
EXCLUDE_EVIDENCE = {"E2-1_20261205_135618", "F1-1_20261205_135407", "F1-1_20261205_135545",
                    "M-4_20261205_135604", "P-3_20261205_135407"}
# Crops kept for their evidence but with a background face: blur these regions (fractions of the crop)
BLUR_EVIDENCE = {"E4-1_20261205_135241": [(0.32, 0.0, 0.52, 0.115)]}


def floats(s, n=3, default=0.0):
    v = [float(x) for x in (s or "").split()]
    return v if len(v) == n else [default] * n


def build_robot():
    root = ET.parse(URDF).getroot()
    links, meshes = [], {}
    for link in root.findall("link"):
        name = link.get("name")
        visuals = []
        for vis in link.findall("visual"):
            mesh = vis.find("geometry/mesh")
            if mesh is None:
                box = vis.find("geometry/box")
                if box is None:
                    continue
                stem, scale = None, None
            else:
                stem = Path(mesh.get("filename")).stem
                scale = floats(mesh.get("scale"), 3, 1.0)
                meshes.setdefault(stem, scale)
            o = vis.find("origin")
            part = PART_BY_MESH.get(stem) if stem else None
            if stem and stem.startswith("sts3215"):
                part = SERVO_BY_LINK.get(name)
            visuals.append({"mesh": stem, "xyz": floats(o.get("xyz") if o is not None else None),
                            "rpy": floats(o.get("rpy") if o is not None else None), "part": part,
                            "kind": "servo" if stem and stem.startswith("sts3215") else
                                    ("camera" if part == "C2" else "printed")})
        links.append({"name": name, "visuals": visuals})
    joints = []
    for j in root.findall("joint"):
        o, ax, lim = j.find("origin"), j.find("axis"), j.find("limit")
        joints.append({"name": j.get("name"), "type": j.get("type"), "parent": j.find("parent").get("link"),
                       "child": j.find("child").get("link"),
                       "xyz": floats(o.get("xyz") if o is not None else None),
                       "rpy": floats(o.get("rpy") if o is not None else None),
                       "axis": floats(ax.get("xyz") if ax is not None else None, 3, 0.0),
                       "lower": float(lim.get("lower")) if lim is not None and lim.get("lower") else None,
                       "upper": float(lim.get("upper")) if lim is not None and lim.get("upper") else None})
    scene, tris = trimesh.Scene(), 0
    for stem, scale in meshes.items():
        m = trimesh.load(URDF.parent / "assets" / f"{stem}.stl", force="mesh")
        m.apply_scale(scale)
        v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), 1 - KEEP)
        small = trimesh.Trimesh(v, f, process=True)
        tris += len(small.faces)
        scene.add_geometry(small, geom_name=stem, node_name=stem)
    (OUT / "robot").mkdir(parents=True, exist_ok=True)
    scene.export(OUT / "robot/so101.glb")
    robot = {"source": "TheRobotStudio/SO-ARM100 · Simulation/SO101/so101_new_calib_camera.urdf (Apache-2.0)",
             "links": links, "joints": joints}
    (OUT / "data/robot.json").write_text(json.dumps(robot, indent=1))
    print(f"robot: {len(links)} links, {len(joints)} joints, {len(meshes)} meshes, {tris} triangles, "
          f"{(OUT / 'robot/so101.glb').stat().st_size // 1024} KB")


STATUS_RANK = {"confirmed": 4, "suspected": 3, "inconclusive": 2, "not_detected": 1, "not_visible": 0}


def crop_evidence(entries):
    out_dir = OUT / "evidence"
    out_dir.mkdir(parents=True, exist_ok=True)
    evidence = []
    for e in entries:
        for shot in e.get("annotated_photos", [])[:2]:
            src = SRC / "viewer/photos" / shot["photo"]
            if not src.exists() or not shot.get("callouts"):
                continue
            im = Image.open(src).convert("RGB")
            W, H = im.size
            boxes = [[c["bbox"][1] / 1000 * W, c["bbox"][0] / 1000 * H, c["bbox"][3] / 1000 * W, c["bbox"][2] / 1000 * H]
                     for c in shot["callouts"] if c.get("bbox")]
            x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
            x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
            pad = 0.18 * max(x1 - x0, y1 - y0) + 40
            x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
            # aim for a 4:5 to 5:4 crop around the callouts
            cw, ch = x1 - x0, y1 - y0
            if cw / ch < 0.8:
                grow = 0.8 * ch - cw; x0, x1 = max(0, x0 - grow / 2), min(W, x1 + grow / 2)
            elif cw / ch > 1.25:
                grow = cw / 1.25 - ch; y0, y1 = max(0, y0 - grow / 2), min(H, y1 + grow / 2)
            crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
            crop.thumbnail((1100, 1100))
            name = f"{e['failure_mode_id']}_{Path(shot['photo']).stem}.jpg"
            if Path(name).stem in EXCLUDE_EVIDENCE:
                continue
            for fx0, fy0, fx1, fy1 in BLUR_EVIDENCE.get(Path(name).stem, []):
                cw2, ch2 = crop.size
                box = (int(fx0 * cw2), int(fy0 * ch2), int(fx1 * cw2), int(fy1 * ch2))
                crop.paste(crop.crop(box).filter(ImageFilter.GaussianBlur(28)), box)
            crop.save(out_dir / name, quality=80, optimize=True, progressive=True)
            cw, ch = x1 - x0, y1 - y0
            evidence.append({
                "id": Path(name).stem, "mode": e["failure_mode_id"], "image": f"evidence/{name}",
                "photo": shot["photo"], "caption": shot.get("caption", ""),
                "width": crop.size[0], "height": crop.size[1],
                "callouts": [{"label": c["label"], "detail": c.get("detail", ""), "role": c.get("color_role", ""),
                              "shape": c.get("shape", "box"),
                              "box": [round((b[0] - x0) / cw, 4), round((b[1] - y0) / ch, 4),
                                      round((b[2] - x0) / cw, 4), round((b[3] - y0) / ch, 4)]}
                             for c, b in zip([c for c in shot["callouts"] if c.get("bbox")], boxes)],
            })
    return evidence


def build_failures():
    sys.path.insert(0, str(SRC / "harness"))
    import failure_tree_parser as ftp  # the team's parser: single source of truth for the tree
    tree = ftp.parse_failure_tree(SRC / "docs/failure_tree.html")
    report = json.loads((SRC / "viewer/inspection_report.json").read_text())
    photos = json.loads((SRC / "viewer/photo_annotations.json").read_text())
    findings = []
    for v in report["validated_failure_modes"]:
        parts = [p.strip() for p in str(v.get("part_id", "")).split(",") if p.strip()]
        findings.append({k: v.get(k) for k in (
            "failure_mode_id", "failure_mode_title", "part_name", "joint", "status", "severity", "confidence",
            "assessment_basis", "summary", "recommended_action", "time_to_failure_estimate", "ttf_bucket",
            "ttf_hours_min", "ttf_rationale", "risk_score", "likelihood_score", "severity_score", "priority_rank",
            "evidence_photos", "cross_image_notes")} | {"parts": parts})
    status_by_mode = {}
    for f in findings:
        cur = status_by_mode.get(f["failure_mode_id"])
        if cur is None or STATUS_RANK.get(f["status"], 0) > STATUS_RANK.get(cur, 0):
            status_by_mode[f["failure_mode_id"]] = f["status"]
    evidence = crop_evidence(photos["entries"])
    data = {
        "sources": {
            "tree": "blakeim2000/alloyed-forces · docs/failure_tree.html via harness/failure_tree_parser.py",
            "inspection": f"blakeim2000/alloyed-forces · viewer/inspection_report.json (run {report['run_id']})",
            "evidence": "blakeim2000/alloyed-forces · viewer/photo_annotations.json + viewer/photos/",
        },
        "tree_note": ("Failure modes are standard FMEA engineering judgment for FDM-printed, serial-bus-servo arms, "
                      "built for this arm from the official CAD, URDF and STS3215 datasheet; no public SO-101 FMEA was found."),
        "modes": tree["modes"], "compounds": tree["compounds"], "joints": tree["joints"],
        "parts": tree["parts_catalog"], "proxy_parts": PROXY,
        "run": {"run_id": report["run_id"], "generated_at": report["generated_at"], "prompt": report["prompt"],
                "counts": report["counts"], "summary": report["executive_summary"],
                "part_statuses": report["part_statuses"], "coverage_gaps": report.get("coverage_gaps")},
        "findings": findings, "status_by_mode": status_by_mode, "evidence": evidence,
        "compound_status": {c["compound_id"]: {k: c.get(k) for k in ("risk_level", "highest_leaf_status", "soonest_ttf_hours", "max_risk_score")}
                            for c in report.get("compound_rollups", [])},
    }
    (OUT / "data/failures.json").write_text(json.dumps(data, indent=1))
    print(f"failures: {len(tree['modes'])} modes, {len(tree['compounds'])} compounds, {len(findings)} findings, "
          f"{len(evidence)} evidence crops")


if __name__ == "__main__":
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    build_robot()
    build_failures()
