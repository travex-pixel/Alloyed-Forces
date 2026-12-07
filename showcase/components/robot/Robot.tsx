"use client";
/* The SO-101, rebuilt from its URDF: links and joints become nested groups, so joints articulate
 * about their real axes and each mesh carries its part id from the team's parts catalogue. */
import { useGLTF, Html } from "@react-three/drei";
import { useFrame, type ThreeEvent } from "@react-three/fiber";
import { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { toCreasedNormals } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import type { Joint, RobotData } from "@/lib/data";
import { partPositions } from "@/lib/registry";

export type Tone = "select" | "critical" | "caution" | "neutral" | "ok";
export interface RobotLook {
  /** part id -> tone; parts not listed are drawn normally */
  highlight: Record<string, Tone>;
  selected: string | null;
  hovered: string | null;
  xray: boolean;
  isolate: boolean;
  exploded: boolean;
  asBuilt: boolean;
  dim: number; // 0..1, fades the whole arm for background use
}

export const TONE: Record<Tone, string> = {
  select: "#5fe0ff", critical: "#ff5b4d", caution: "#ffb648", neutral: "#8fd8ff", ok: "#58d39a",
};

const MAT = {
  printed: { color: "#cfd3d8", metal: 0.55, rough: 0.34 }, // bare CAD grey
  printedBuilt: { color: "#3fb4d4", metal: 0.02, rough: 0.58 }, // the team's turquoise PLA, matched to the photos
  servo: { color: "#23262b", metal: 0.35, rough: 0.42 },
  camera: { color: "#1f2b26", metal: 0.2, rough: 0.5 },
};

/** A ready pose: arm raised and slightly turned, so the silhouette reads at a glance. */
export const READY: Record<string, number> = {
  shoulder_pan: -0.25, shoulder_lift: -0.55, elbow_flex: 0.75, wrist_flex: 0.55, wrist_roll: 0, gripper: 0.35,
};

interface MeshRef {
  mesh: THREE.Mesh; mat: THREE.MeshPhysicalMaterial; part: string | null; kind: string;
  explodeDir: THREE.Vector3; home: THREE.Vector3;
}

const euler = (rpy: number[]) => new THREE.Euler(rpy[0], rpy[1], rpy[2], "ZYX");

export function Robot({
  data, look, pose, onPick, onHover, labels,
}: {
  data: RobotData;
  look: RobotLook;
  pose: (t: number) => Record<string, number>;
  onPick?: (part: string | null) => void;
  onHover?: (part: string | null) => void;
  labels?: Record<string, string>;
}) {
  const gltf = useGLTF("robot/so101.glb");
  const meshes = useRef<MeshRef[]>([]);
  const joints = useRef<Record<string, { group: THREE.Group; joint: Joint }>>({});
  const root = useRef<THREE.Group>(null);
  const labelAnchors = useRef<Record<string, THREE.Object3D>>({});
  const labelRef = useRef<THREE.Group>(null);

  const geometries = useMemo(() => {
    const out: Record<string, THREE.BufferGeometry> = {};
    gltf.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh && !out[m.name]) {
        const g = toCreasedNormals(m.geometry.clone(), THREE.MathUtils.degToRad(32));
        g.computeBoundingBox();
        out[m.name] = g;
      }
    });
    return out;
  }, [gltf]);

  /** Build the kinematic tree once. */
  const tree = useMemo(() => {
    const byName = Object.fromEntries(data.links.map((l) => [l.name, l]));
    const childJoints = (link: string) => data.joints.filter((j) => j.parent === link);
    const list: MeshRef[] = [];
    const jointMap: Record<string, { group: THREE.Group; joint: Joint }> = {};
    const anchors: Record<string, THREE.Object3D> = {};
    const build = (linkName: string): THREE.Group => {
      const g = new THREE.Group();
      g.name = linkName;
      for (const v of byName[linkName]?.visuals ?? []) {
        if (!v.mesh || !geometries[v.mesh]) continue;
        const m = MAT[v.kind === "servo" ? "servo" : v.kind === "camera" ? "camera" : "printedBuilt"];
        const mat = new THREE.MeshPhysicalMaterial({
          color: m.color, metalness: m.metal, roughness: m.rough, clearcoat: 0.25, clearcoatRoughness: 0.4,
          emissive: "#000000", transparent: true,
        });
        const mesh = new THREE.Mesh(geometries[v.mesh], mat);
        mesh.position.set(...v.xyz);
        mesh.rotation.copy(euler(v.rpy));
        mesh.userData = { part: v.part, kind: v.kind };
        g.add(mesh);
        list.push({ mesh, mat, part: v.part, kind: v.kind, explodeDir: new THREE.Vector3(), home: mesh.position.clone() });
        if (v.part && !anchors[v.part]) {
          const a = new THREE.Object3D();
          geometries[v.mesh].boundingBox!.getCenter(a.position);
          mesh.add(a);
          anchors[v.part] = a;
        }
      }
      for (const j of childJoints(linkName)) {
        const origin = new THREE.Group();
        origin.position.set(...j.xyz);
        origin.rotation.copy(euler(j.rpy));
        const motion = new THREE.Group();
        origin.add(motion);
        motion.add(build(j.child));
        g.add(origin);
        jointMap[j.name] = { group: motion, joint: j };
      }
      return g;
    };
    const base = data.links.find((l) => !data.joints.some((j) => j.child === l.name))!;
    const top = new THREE.Group();
    top.rotation.x = -Math.PI / 2; // URDF is Z-up
    top.add(build(base.name));
    return { top, list, jointMap, anchors };
  }, [data, geometries]);

  useLayoutEffect(() => {
    meshes.current = tree.list;
    joints.current = tree.jointMap;
    labelAnchors.current = tree.anchors;
    // Explode directions: each mesh moves away from the arm's centre line, computed in its parent's frame.
    const p0 = pose(0);
    for (const [name, { group, joint }] of Object.entries(tree.jointMap)) {
      group.quaternion.setFromAxisAngle(new THREE.Vector3(...joint.axis).normalize(), p0[name] ?? 0);
    }
    tree.top.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(tree.top);
    const centre = box.getCenter(new THREE.Vector3());
    for (const r of tree.list) {
      const wc = r.mesh.geometry.boundingBox!.getCenter(new THREE.Vector3()).applyMatrix4(r.mesh.matrixWorld);
      const out = wc.clone().sub(new THREE.Vector3(centre.x, wc.y, centre.z));
      out.y += (wc.y - centre.y) * 0.6;
      if (out.lengthSq() < 1e-6) out.set(0, 1, 0);
      out.normalize().multiplyScalar(r.kind === "servo" ? 0.05 : 0.035);
      const parent = r.mesh.parent!;
      const a = parent.worldToLocal(wc.clone());
      const b = parent.worldToLocal(wc.clone().add(out));
      r.explodeDir.copy(b.sub(a));
    }
    // Sit the arm on the floor, centred.
    tree.top.position.set(-centre.x, -box.min.y, -centre.z);
  }, [tree, pose]);

  const explodeAmt = useRef(0);
  const tmpColor = useMemo(() => new THREE.Color(), []);
  const tmpTone = useMemo(() => new THREE.Color(), []);
  useFrame((state, dt) => {
    const t = state.clock.elapsedTime;
    const angles = pose(t);
    for (const [name, { group, joint }] of Object.entries(joints.current)) {
      const a = angles[name];
      if (a === undefined) continue;
      const axis = new THREE.Vector3(...joint.axis).normalize();
      const target = new THREE.Quaternion().setFromAxisAngle(axis, a);
      group.quaternion.slerp(target, Math.min(1, dt * 6));
    }
    for (const [pid, a] of Object.entries(labelAnchors.current)) {
      const v = partPositions.get(pid) ?? new THREE.Vector3();
      a.getWorldPosition(v);
      partPositions.set(pid, v);
    }
    const anchor = look.selected ? labelAnchors.current[look.selected] : null;
    if (anchor && labelRef.current && root.current) {
      const w = anchor.getWorldPosition(new THREE.Vector3());
      labelRef.current.position.copy(root.current.worldToLocal(w));
      labelRef.current.position.y += 0.035;
    }
    explodeAmt.current = THREE.MathUtils.damp(explodeAmt.current, look.exploded ? 1 : 0, 5, dt);
    const pulse = 0.55 + 0.45 * Math.sin(t * 3.2);
    const anyHi = Object.keys(look.highlight).length > 0 || !!look.selected;
    for (const r of meshes.current) {
      r.mesh.position.copy(r.home).addScaledVector(r.explodeDir, explodeAmt.current);
      const tone: Tone | undefined = r.part && look.selected === r.part ? "select" : r.part ? look.highlight[r.part] : undefined;
      const hovered = r.part && look.hovered === r.part;
      const base = r.kind === "servo" ? MAT.servo : r.kind === "camera" ? MAT.camera : look.asBuilt ? MAT.printedBuilt : MAT.printed;
      // status tones tint the part itself (an emissive red on blue plastic would read as purple)
      tmpColor.set(base.color);
      if (tone && tone !== "select") tmpColor.lerp(tmpTone.set(TONE[tone]), 0.8 + 0.15 * pulse);
      else if (tone === "select") tmpColor.lerp(tmpTone.set("#ffffff"), 0.35);
      r.mat.color.lerp(tmpColor, Math.min(1, dt * 8));
      r.mat.metalness = THREE.MathUtils.damp(r.mat.metalness, base.metal, 6, dt);
      r.mat.roughness = THREE.MathUtils.damp(r.mat.roughness, base.rough, 6, dt);
      const em = tone ? TONE[tone] : hovered ? "#bff4ff" : "#000000";
      const emInt = tone ? (tone === "select" ? 0.45 : 0.1 + 0.18 * pulse) : hovered ? 0.22 : 0;
      tmpColor.set(em);
      r.mat.emissive.lerp(tmpColor, Math.min(1, dt * 10));
      r.mat.emissiveIntensity = THREE.MathUtils.damp(r.mat.emissiveIntensity, emInt, 10, dt);
      const ghost = (look.xray && !tone) || (anyHi && look.isolate && !tone);
      const targetOpacity = (look.isolate && anyHi && !tone ? 0.06 : ghost ? 0.16 : 1) * (1 - look.dim * 0.75);
      r.mat.opacity = THREE.MathUtils.damp(r.mat.opacity, targetOpacity, 8, dt);
      r.mat.depthWrite = r.mat.opacity > 0.95;
      r.mesh.renderOrder = r.mat.opacity > 0.95 ? 0 : 1;
    }
  });

  const pick = (e: ThreeEvent<MouseEvent>) => {
    if (!onPick) return;
    if (e.delta > 6) return; // a drag, not a click
    e.stopPropagation();
    onPick((e.object.userData.part as string) ?? null);
  };
  const hover = (e: ThreeEvent<PointerEvent>, on: boolean) => {
    if (!onHover) return;
    e.stopPropagation();
    onHover(on ? (e.object.userData.part as string) ?? null : null);
  };

  const showLabel = !!(look.selected && labels?.[look.selected] && tree.anchors[look.selected]);

  return (
    <group ref={root}>
      <primitive
        object={tree.top}
        onClick={onPick ? pick : undefined}
        onPointerMissed={onPick ? () => onPick(null) : undefined}
        onPointerOver={onHover ? (e: ThreeEvent<PointerEvent>) => hover(e, true) : undefined}
        onPointerOut={onHover ? (e: ThreeEvent<PointerEvent>) => hover(e, false) : undefined}
      />
      <group ref={labelRef}>
        {showLabel && (
          <Html center zIndexRange={[20, 0]} style={{ pointerEvents: "none" }}>
            <div className="part-tag"><span>{look.selected}</span>{labels![look.selected!]}</div>
          </Html>
        )}
      </group>
    </group>
  );
}

useGLTF.preload("robot/so101.glb");
