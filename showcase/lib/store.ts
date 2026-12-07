"use client";
/* One small global store (no extra dependency): scene navigation, presentation state and selection. */
import { useSyncExternalStore } from "react";
import { SCENES, type Track } from "@/content/story";

export type Mode = "explore" | "present";
export interface TwinOptions { xray: boolean; exploded: boolean; isolate: boolean; asBuilt: boolean; articulate: boolean }
export interface State {
  scene: number;
  beat: number;
  mode: Mode;
  track: Track;
  notes: boolean;
  clean: boolean; // screenshot mode
  part: string | null; // selected part id (P10, M6...)
  fault: string | null; // selected failure mode or compound id
  evidence: string | null; // selected evidence id
  twin: TwinOptions;
  scan: number; // 0..1 progress of the inspection replay
  scanRun: number; // increments to restart the replay
  reduced: boolean;
  menu: boolean;
}

const initial: State = {
  scene: 0, beat: 0, mode: "explore", track: "2min", notes: false, clean: false,
  part: null, fault: null, evidence: null,
  twin: { xray: false, exploded: false, isolate: false, asBuilt: true, articulate: true },
  scan: 1, scanRun: 0, reduced: false, menu: false,
};

let state = initial;
const subs = new Set<() => void>();
export function getState() { return state; }
export function setState(patch: Partial<State> | ((s: State) => Partial<State>)) {
  const p = typeof patch === "function" ? patch(state) : patch;
  state = { ...state, ...p };
  subs.forEach((f) => f());
}
export function subscribe(f: () => void) { subs.add(f); return () => { subs.delete(f); }; }
export function useStore<T>(sel: (s: State) => T): T {
  return useSyncExternalStore(subscribe, () => sel(state), () => sel(initial));
}

/** The ordered list of stops for the current track: [sceneIndex, beatIndex]. */
export function stops(track: Track): [number, number][] {
  const out: [number, number][] = [];
  SCENES.forEach((sc, si) => sc.beats.forEach((b, bi) => { if (b.tracks.includes(track)) out.push([si, bi]); }));
  return out;
}

export function goScene(scene: number, beat = 0) {
  const n = SCENES.length;
  const s = Math.max(0, Math.min(n - 1, scene));
  setState({ scene: s, beat, part: null, fault: null, evidence: null, menu: false,
    twin: { ...state.twin, exploded: false, isolate: false, xray: false } });
}

/** Next/previous: through beats in presentation mode, through scenes when exploring. */
export function step(dir: 1 | -1) {
  if (state.mode === "present") {
    const list = stops(state.track);
    let i = list.findIndex(([s, b]) => s === state.scene && b === state.beat);
    if (i < 0) i = list.findIndex(([s]) => s >= state.scene) - (dir > 0 ? 1 : 0);
    const next = list[Math.max(0, Math.min(list.length - 1, i + dir))];
    if (next) { if (next[0] !== state.scene) goScene(next[0], next[1]); else setState({ beat: next[1] }); }
  } else {
    goScene(state.scene + dir);
  }
}

export function startPresentation(track?: Track) {
  const t = track ?? state.track;
  const [s, b] = stops(t)[0];
  setState({ mode: "present", track: t, notes: state.notes });
  goScene(s, b);
}
