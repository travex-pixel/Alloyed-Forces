"use client";
/* The single, persistent 3D stage behind every scene. Scenes move the robot around the screen with a
 * camera view offset (so overlays never fight the canvas for layout) and animate the camera between
 * presets; in interactive scenes the visitor can orbit and pick parts. */
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { ContactShadows, Environment, Grid, Lightformer, OrbitControls } from "@react-three/drei";
import { Suspense, useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import type { OrbitControls as OrbitImpl } from "three-stdlib";
import type { RobotData } from "@/lib/data";
import { Robot, type RobotLook } from "./Robot";
import { centroid } from "@/lib/registry";

export interface Framing { x: number; y: number; zoom: number }
export interface CamPreset { az: number; el: number; dist: number; target: [number, number, number]; focus?: string[] }

interface Props {
  robot: RobotData;
  look: RobotLook;
  pose: (t: number) => Record<string, number>;
  framing: Framing;
  cam: CamPreset;
  camKey: string;
  interactive: boolean;
  autoRotate: boolean;
  scanning: boolean;
  reduced: boolean;
  labels?: Record<string, string>;
  onPick?: (p: string | null) => void;
  onHover?: (p: string | null) => void;
  onReady?: () => void;
}

function Rig({ framing, cam, camKey, interactive, autoRotate, reduced }: Pick<Props, "framing" | "cam" | "camKey" | "interactive" | "autoRotate" | "reduced">) {
  const { camera, size } = useThree();
  const controls = useRef<OrbitImpl>(null);
  const touched = useRef(false);
  const cur = useRef({ az: cam.az, el: cam.el, dist: cam.dist, tx: cam.target[0], ty: cam.target[1], tz: cam.target[2], ox: 0, oy: 0, spin: 0 });
  useEffect(() => { touched.current = false; cur.current.spin = 0; }, [camKey]);

  useEffect(() => {
    const c = controls.current;
    if (!c) return;
    const start = () => { touched.current = true; };
    c.addEventListener("start", start);
    return () => c.removeEventListener("start", start);
  }, [interactive]);

  useFrame((_, dt) => {
    const k = reduced ? 1 : Math.min(1, dt * 2.6);
    const s = cur.current;
    const cam3 = camera as THREE.PerspectiveCamera;
    const wantOx = size.width / 2 - framing.x * size.width;
    const wantOy = size.height / 2 - framing.y * size.height;
    s.ox += (wantOx - s.ox) * k;
    s.oy += (wantOy - s.oy) * k;
    cam3.setViewOffset(size.width, size.height, s.ox, s.oy, size.width, size.height);
    if (touched.current && interactive) return;
    if (autoRotate && !reduced) s.spin += dt * 0.12;
    s.az += (cam.az + s.spin - s.az) * k;
    s.el += (cam.el - s.el) * k;
    s.dist += (cam.dist / framing.zoom - s.dist) * k;
    const f = cam.focus?.length ? centroid(cam.focus) : null;
    const want = f ? [cam.target[0] * 0.4 + f.x * 0.6, cam.target[1] * 0.4 + f.y * 0.6, cam.target[2] * 0.4 + f.z * 0.6] : cam.target;
    s.tx += (want[0] - s.tx) * k;
    s.ty += (want[1] - s.ty) * k;
    s.tz += (want[2] - s.tz) * k;
    const target = new THREE.Vector3(s.tx, s.ty, s.tz);
    const pos = new THREE.Vector3().setFromSphericalCoords(s.dist, Math.PI / 2 - s.el, s.az).add(target);
    camera.position.copy(pos);
    camera.lookAt(target);
    if (controls.current) { controls.current.target.copy(target); controls.current.update(); }
  });

  return (
    <OrbitControls
      ref={controls as never}
      makeDefault
      enabled={interactive}
      enablePan={false}
      enableDamping
      dampingFactor={0.08}
      minDistance={0.32}
      maxDistance={Math.max(1.6, (cam.dist / framing.zoom) * 1.25)}
      minPolarAngle={0.15}
      maxPolarAngle={Math.PI / 2 - 0.04}
      rotateSpeed={0.7}
    />
  );
}

function ScanRing({ active, reduced }: { active: boolean; reduced: boolean }) {
  const ring = useRef<THREE.Mesh>(null);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#5fe0ff", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }), []);
  const fade = useRef(0);
  useFrame((state, dt) => {
    fade.current = THREE.MathUtils.damp(fade.current, active && !reduced ? 1 : 0, 3, dt);
    if (!ring.current) return;
    const p = (state.clock.elapsedTime * 0.28) % 1;
    ring.current.position.y = 0.005 + p * 0.46;
    const s = 0.16 + Math.sin(p * Math.PI) * 0.03;
    ring.current.scale.set(s, s, s);
    mat.opacity = fade.current * Math.sin(p * Math.PI) * 0.55;
  });
  return (
    <mesh ref={ring} rotation-x={-Math.PI / 2} material={mat}>
      <ringGeometry args={[0.96, 1, 96]} />
    </mesh>
  );
}

export default function RobotStage(p: Props) {
  return (
    <Canvas
      className="stage-canvas"
      dpr={[1, 2]}
      camera={{ fov: 30, near: 0.01, far: 20, position: [0.9, 0.4, 0.9] }}
      gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
      onCreated={({ gl }) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; p.onReady?.(); }}
      style={{ pointerEvents: p.interactive ? "auto" : "none" }}
    >
      <Rig framing={p.framing} cam={p.cam} camKey={p.camKey} interactive={p.interactive} autoRotate={p.autoRotate} reduced={p.reduced} />
      <ambientLight intensity={0.18} />
      <directionalLight position={[0.6, 1.2, 0.8]} intensity={1.6} color="#fff6ea" />
      <directionalLight position={[-0.9, 0.5, -0.7]} intensity={1.1} color="#5fd4ff" />
      <Environment resolution={256} frames={1}>
        <Lightformer form="rect" intensity={2.2} position={[0, 2, 0]} rotation-x={Math.PI / 2} scale={[3, 1.2, 1]} color="#ffffff" />
        <Lightformer form="rect" intensity={1.4} position={[-2, 0.6, 1]} rotation-y={Math.PI / 2} scale={[2, 0.4, 1]} color="#bfe8ff" />
        <Lightformer form="rect" intensity={0.9} position={[2, 0.4, -1]} rotation-y={-Math.PI / 2} scale={[2, 0.5, 1]} color="#ffd9a8" />
        <Lightformer form="ring" intensity={0.6} position={[0, 0.5, -2.5]} scale={1.5} color="#5fe0ff" />
      </Environment>
      <Suspense fallback={null}>
        <Robot data={p.robot} look={p.look} pose={p.pose} labels={p.labels}
          onPick={p.interactive ? p.onPick : undefined} onHover={p.interactive ? p.onHover : undefined} />
      </Suspense>
      <ScanRing active={p.scanning} reduced={p.reduced} />
      <ContactShadows position={[0, 0.0005, 0]} opacity={0.55} scale={1.2} blur={2.4} far={0.5} resolution={512} color="#000000" />
      <Grid
        position={[0, 0, 0]} infiniteGrid cellSize={0.025} sectionSize={0.1} fadeDistance={2.4} fadeStrength={1.6}
        cellThickness={0.6} sectionThickness={0.9} cellColor="#17212b" sectionColor="#1f4253" followCamera={false}
      />
    </Canvas>
  );
}
