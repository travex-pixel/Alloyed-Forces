/* Types and derived views over the bundled data in public/data.
 * Everything here is computed from files the team produced; nothing is invented. */

export type Vec3 = [number, number, number];

export interface Visual { mesh: string | null; xyz: Vec3; rpy: Vec3; part: string | null; kind: "servo" | "printed" | "camera" }
export interface Link { name: string; visuals: Visual[] }
export interface Joint {
  name: string; type: string; parent: string; child: string;
  xyz: Vec3; rpy: Vec3; axis: Vec3; lower: number | null; upper: number | null;
}
export interface RobotData { source: string; links: Link[]; joints: Joint[] }

export interface Detection { code: string; detail: string }
export interface Mode {
  id: string; category: "servo" | "printed" | "electronics" | "fastener"; title: string; mechanism: string;
  detections: Detection[]; applicable_parts: string[];
}
export interface Compound { id: string; title: string; why: string; from: string[]; referenced_modes: string[]; detections: Detection[] }
export interface Part { id: string; name: string; category: string; link: string; joint: string }
export interface JointInfo { name: string; motor: string; brackets: string[]; bus_position: string }
export type Status = "confirmed" | "suspected" | "inconclusive" | "not_detected";
export interface Finding {
  failure_mode_id: string; failure_mode_title: string; part_name: string; joint: string; status: Status;
  severity: "critical" | "high" | "medium" | "low"; confidence: string; summary: string; recommended_action: string;
  time_to_failure_estimate: string; ttf_bucket: string; ttf_hours_min: number; ttf_rationale: string;
  risk_score: number; likelihood_score: number; severity_score: number; priority_rank: number;
  evidence_photos: string[]; cross_image_notes: string; parts: string[];
}
export interface Callout { label: string; detail: string; role: string; shape: string; box: [number, number, number, number] }
export interface Evidence { id: string; mode: string; image: string; photo: string; caption: string; width: number; height: number; callouts: Callout[] }
export interface FailureData {
  sources: Record<string, string>; tree_note: string;
  modes: Mode[]; compounds: Compound[]; joints: JointInfo[]; parts: Record<string, Part>; proxy_parts: Record<string, string[]>;
  run: { run_id: string; generated_at: string; prompt: string; counts: Record<string, number>; summary: string; part_statuses: Record<string, string> };
  findings: Finding[]; status_by_mode: Record<string, Status>; evidence: Evidence[];
  compound_status: Record<string, { risk_level: string; highest_leaf_status: Status; soonest_ttf_hours: number; max_risk_score: number }>;
}

export const CATEGORY: Record<string, { label: string; short: string }> = {
  servo: { label: "Servo motors", short: "Servos" },
  printed: { label: "Printed structure", short: "Structure" },
  electronics: { label: "Electronics & wiring", short: "Electrical" },
  fastener: { label: "Fasteners & mounting", short: "Fasteners" },
  compound: { label: "System-level chains", short: "System" },
};

/** Plain-language names for the inspection statuses. The model's "confirmed" means seen in photos, not engineer-verified. */
export const STATUS: Record<Status | "untested", { label: string; short: string; tone: string }> = {
  confirmed: { label: "Seen in photos", short: "Seen", tone: "critical" },
  suspected: { label: "Suspected", short: "Suspected", tone: "caution" },
  inconclusive: { label: "Can't tell from photos", short: "Unclear", tone: "neutral" },
  not_detected: { label: "Cleared", short: "Cleared", tone: "ok" },
  untested: { label: "Potential", short: "Potential", tone: "neutral" },
};

export const DETECTION: Record<string, string> = {
  "D-TEL": "Servo telemetry", "D-ACOU": "Listen for noise", "D-MAN": "Hands-on check", "D-VIS": "Visual inspection",
  "D-BUS": "Bus scan", "D-HOST": "Host logs", "D-THERM": "Temperature", "D-ELEC": "Electrical test", "D-PROC": "Setup procedure", "D-TELEOP": "Teleop comparison",
};

const base = () => (typeof window === "undefined" ? "" : "");
export async function loadJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${base()}${path}`);
  if (!res.ok) throw new Error(`${path}: ${res.status}`);
  return res.json() as Promise<T>;
}

/** Expand part ids (including off-model ones like the PSU or cables) to the ids that have meshes. */
export function meshParts(data: FailureData, parts: string[]): string[] {
  const out = new Set<string>();
  for (const p of parts) {
    const proxy = data.proxy_parts[p];
    if (proxy) proxy.forEach((x) => out.add(x));
    else out.add(p);
  }
  return [...out];
}

export function findingsFor(data: FailureData, modeId: string): Finding[] {
  return data.findings.filter((f) => f.failure_mode_id === modeId).sort((a, b) => a.priority_rank - b.priority_rank);
}

/** Parts to highlight for a mode: what the inspection pinned down on this arm, else every part the mode can apply to. */
export function partsForMode(data: FailureData, modeId: string): string[] {
  const f = findingsFor(data, modeId);
  if (f.length) return meshParts(data, f[0].parts); // the primary finding, as shown in the detail panel
  const mode = data.modes.find((m) => m.id === modeId);
  if (mode) return meshParts(data, mode.applicable_parts);
  const c = data.compounds.find((x) => x.id === modeId);
  if (c) return meshParts(data, c.referenced_modes.flatMap((m) => partsForMode(data, m)));
  return [];
}

export function worstSeverity(data: FailureData, modeId: string): Finding["severity"] | null {
  const order = ["low", "medium", "high", "critical"];
  const f = findingsFor(data, modeId);
  if (!f.length) return null;
  return f.map((x) => x.severity).sort((a, b) => order.indexOf(b) - order.indexOf(a))[0];
}

/** Modes that share a compound chain with this one: the "related" set lit up on selection. */
export function relatedModes(data: FailureData, id: string): string[] {
  const c = data.compounds.find((x) => x.id === id);
  if (c) return c.referenced_modes;
  const out = new Set<string>();
  for (const comp of data.compounds) {
    if (comp.referenced_modes.includes(id)) {
      out.add(comp.id);
      comp.referenced_modes.forEach((m) => m !== id && out.add(m));
    }
  }
  return [...out];
}

export function statusOf(data: FailureData, id: string): Status | "untested" {
  return data.status_by_mode[id] ?? data.compound_status[id]?.highest_leaf_status ?? "untested";
}
export const TONE_OF: Record<Status | "untested", "critical" | "caution" | "neutral" | "ok"> = {
  confirmed: "critical", suspected: "caution", inconclusive: "neutral", not_detected: "ok", untested: "neutral",
};

/** A short, readable part name: "Servo M2 (shoulder_lift, STS3215)" becomes "Shoulder lift servo". */
export function partName(name: string) {
  const m = name.match(/^Servo M\d \((\w+)/);
  if (m) { const j = m[1].replace(/_/g, " "); return `${j[0].toUpperCase()}${j.slice(1)} servo`; }
  return name.split(" (")[0];
}
