/* World positions of each part's centre, written by the robot every frame and read by the camera rig
 * (to turn towards a selected component) and by 2D overlays. Plain module state; no React re-renders. */
import * as THREE from "three";
export const partPositions = new Map<string, THREE.Vector3>();
export function centroid(parts: string[]): THREE.Vector3 | null {
  const pts = parts.map((p) => partPositions.get(p)).filter(Boolean) as THREE.Vector3[];
  if (!pts.length) return null;
  const c = new THREE.Vector3();
  pts.forEach((p) => c.add(p));
  return c.multiplyScalar(1 / pts.length);
}
