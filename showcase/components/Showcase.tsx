"use client";
import { useProgress } from "@react-three/drei";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { EVENT, PROJECT, SCENES, TRACKS } from "@/content/story";
import { TONE_OF, loadJSON, partName, partsForMode, statusOf, type FailureData, type RobotData } from "@/lib/data";
import { getState, goScene, setState, startPresentation, step, stops, useStore } from "@/lib/store";
import { READY, type RobotLook, type Tone } from "./robot/Robot";
import RobotStage, { type CamPreset, type Framing } from "./robot/RobotStage";
import { SceneView } from "./scenes";

/* ---------- viewport ---------- */
export interface VP { w: number; h: number; mobile: boolean; landscape: boolean }
function useViewport(): VP {
  const get = () => {
    const w = window.innerWidth, h = window.innerHeight;
    return { w, h, mobile: w < 760 || (w < 1000 && h > w) || (h < 520 && w < 1000), landscape: w > h && h < 520 };
  };
  const [vp, setVp] = useState<VP>(get);
  useEffect(() => {
    const on = () => setVp(get());
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);
  return vp;
}

/** Where the fault ring sits; shared with the robot framing so the arm lands in the ring's centre. */
export function ringBox(vp: VP) {
  if (vp.mobile && !vp.landscape) {
    const s = Math.min(vp.w - 8, vp.h * 0.5);
    return { s, cx: vp.w / 2, cy: 58 + s * 0.5 };
  }
  if (vp.landscape) {
    const s = Math.min(vp.h - 100, vp.w * 0.45);
    return { s, cx: 24 + s / 2, cy: 48 + (vp.h - 104) / 2 };
  }
  const panel = 420;
  const s = Math.min(vp.h - 150, vp.w - panel - 120);
  return { s, cx: 40 + (vp.w - panel - 40) / 2, cy: 70 + (vp.h - 70 - 84) / 2 };
}

const CAMS: Record<string, CamPreset> = {
  opening: { az: 0.78, el: 0.2, dist: 0.95, target: [0, 0.15, 0] },
  challenge: { az: -0.55, el: 0.28, dist: 1.0, target: [0, 0.15, 0] },
  twin: { az: 0.95, el: 0.3, dist: 0.92, target: [0, 0.14, 0] },
  faults: { az: 0.65, el: 0.3, dist: 0.95, target: [0, 0.15, 0] },
  workflow: { az: 0.3, el: 0.25, dist: 1.0, target: [0, 0.15, 0] },
  achieved: { az: -0.95, el: 0.16, dist: 0.95, target: [0, 0.15, 0] },
};

function framingFor(scene: string, vp: VP): Framing & { dim: number; hidden?: boolean } {
  const f = framingBase(scene, vp);
  // portrait tablets have room for a larger arm than phones
  if (scene === "faults") return f;
  if (vp.mobile && !vp.landscape) return vp.w >= 600 ? { ...f, zoom: f.zoom * 1.35 } : f;
  // the camera's field of view is vertical: on narrower desktop windows pull back so the arm keeps clear of the copy
  const g = { ...f, zoom: f.zoom * Math.min(1, vp.w / vp.h / 1.6) };
  if (scene === "achieved" && vp.w < 1200 && !vp.landscape) g.x = 0.8;
  if (scene === "opening" && vp.w < 1200 && !vp.landscape) g.x = 0.7;
  return g;
}

function framingBase(scene: string, vp: VP): Framing & { dim: number; hidden?: boolean } {
  const m = vp.mobile && !vp.landscape;
  switch (scene) {
    case "opening": return m ? { x: 0.5, y: 0.3, zoom: 0.5, dim: 0 } : vp.landscape ? { x: 0.7, y: 0.52, zoom: 0.85, dim: 0 } : { x: 0.64, y: 0.5, zoom: 1, dim: 0 };
    case "challenge": return m ? { x: 0.5, y: 0.2, zoom: 0.45, dim: 0.35 } : { x: 0.27, y: 0.55, zoom: 0.92, dim: 0.35 };
    case "twin": return m ? { x: 0.5, y: 0.34, zoom: 0.52, dim: 0 } : vp.landscape ? { x: 0.38, y: 0.52, zoom: 0.85, dim: 0 } : { x: 0.4, y: 0.52, zoom: 1.05, dim: 0 };
    case "faults": {
      const r = ringBox(vp);
      const windowFrac = (316 / (vp.mobile ? 960 : 1280)) * (r.s / vp.h); // the ring's centre window as a fraction of screen height
      const visible = 0.36 / (windowFrac * (vp.mobile ? 0.95 : 0.8)); // metres of world height needed
      const zoom = 0.95 / (visible / 0.536);
      return { x: r.cx / vp.w, y: r.cy / vp.h, zoom, dim: 0 };
    }
    case "workflow": return { x: 0.5, y: 0.5, zoom: 1, dim: 1, hidden: true };
    default: return m ? { x: 0.5, y: 0.2, zoom: 0.48, dim: 0 } : vp.landscape ? { x: 0.72, y: 0.52, zoom: 0.85, dim: 0 } : { x: 0.7, y: 0.5, zoom: 0.95, dim: 0 };
  }
}

function hasWebGL() {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch { return false; }
}

/* ---------- icons ---------- */
const I = {
  prev: <svg viewBox="0 0 24 24" aria-hidden><path d="M15 5l-7 7 7 7" /></svg>,
  next: <svg viewBox="0 0 24 24" aria-hidden><path d="M9 5l7 7-7 7" /></svg>,
  full: <svg viewBox="0 0 24 24" aria-hidden><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" /></svg>,
  shot: <svg viewBox="0 0 24 24" aria-hidden><path d="M4 8h3l2-3h6l2 3h3v11H4z" /><circle cx="12" cy="13" r="3.5" /></svg>,
  notes: <svg viewBox="0 0 24 24" aria-hidden><path d="M6 4h12v16H6zM9 9h6M9 13h6M9 17h3" /></svg>,
  menu: <svg viewBox="0 0 24 24" aria-hidden><path d="M4 7h16M4 12h16M4 17h16" /></svg>,
  close: <svg viewBox="0 0 24 24" aria-hidden><path d="M6 6l12 12M18 6L6 18" /></svg>,
};

export default function Showcase() {
  const vp = useViewport();
  const s = useStore((x) => x);
  const [robot, setRobot] = useState<RobotData | null>(null);
  const [data, setData] = useState<FailureData | null>(null);
  const [gl] = useState(hasWebGL);
  const [hovered, setHovered] = useState<string | null>(null);
  const [cycle, setCycle] = useState<string | null>(null);
  const { progress, active } = useProgress();
  const scene = SCENES[s.scene];
  const beatId = scene.beats[s.beat]?.id;

  useEffect(() => {
    loadJSON<RobotData>("data/robot.json").then(setRobot);
    loadJSON<FailureData>("data/failures.json").then(setData);
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const q = new URLSearchParams(location.search);
    const fromHash = SCENES.findIndex((x) => `#${x.id}` === location.hash);
    setState({ reduced, clean: q.get("clean") === "1" });
    if (q.get("present")) startPresentation((q.get("present") as never) || "2min");
    else if (fromHash > 0) goScene(fromHash);
    const onHash = () => {
      const i = SCENES.findIndex((x) => `#${x.id}` === location.hash);
      if (i >= 0 && i !== getState().scene) goScene(i);
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  // keep the address in step so a scene can be linked to directly
  useEffect(() => {
    const id = SCENES[s.scene].id;
    if (location.hash !== `#${id}`) history.replaceState(null, "", s.scene === 0 ? location.pathname + location.search : `#${id}`);
  }, [s.scene]);

  /* ---------- beat side effects: what each presentation stop shows ---------- */
  useEffect(() => {
    const id = `${scene.id}.${beatId}`;
    const present = s.mode === "present";
    if (scene.id === "faults") {
      if (present && id === "faults.potential") setState({ scan: 0, scanRun: -1, fault: null });
      else if (present && id === "faults.scan") setState((x) => ({ scan: 0, scanRun: Math.abs(x.scanRun) + 1, fault: null }));
      else if (present && id === "faults.top") setState({ scan: 1, fault: "E2-1" });
      else if (present && id === "faults.crack") setState({ scan: 1, fault: "P-1" });
      else if (!present) setState((x) => ({ scan: 1, scanRun: x.scanRun < 0 ? 0 : x.scanRun }));
    }
    if (scene.id === "twin" && present) {
      setState((x) => ({ part: id === "twin.jaw" || id === "twin.explode" ? "P10" : null, twin: { ...x.twin, exploded: id === "twin.explode" } }));
    }
    if (scene.id === "workflow" && present) {
      const ev = id === "workflow.evidence" ? "E2-1_20261205_132719" : id === "workflow.crack" ? "P-1_20261205_135650" : null;
      setState({ evidence: ev });
    }
  }, [scene.id, beatId, s.mode]);

  /* ---------- the inspection replay ---------- */
  useEffect(() => {
    if (s.scanRun <= 0) return;
    if (s.reduced) { setState({ scan: 1 }); return; }
    let raf = 0; const t0 = performance.now(); const dur = 7000;
    const tick = () => {
      const p = Math.min(1, (performance.now() - t0) / dur);
      setState({ scan: p });
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [s.scanRun, s.reduced]);

  /* ---------- the challenge: walk through every part ---------- */
  useEffect(() => {
    if (scene.id !== "challenge" || !robot || s.reduced) { setCycle(null); return; }
    const parts = [...new Set(robot.links.flatMap((l) => l.visuals.map((v) => v.part)).filter(Boolean) as string[])];
    let i = 0;
    const t = setInterval(() => { setCycle(parts[i % parts.length]); i++; }, 420);
    return () => clearInterval(t);
  }, [scene.id, robot, s.reduced]);

  /* ---------- keyboard ---------- */
  const toggleFull = useCallback(() => {
    if (document.fullscreenElement) document.exitFullscreen?.();
    else document.documentElement.requestFullscreen?.().catch(() => {});
  }, []);
  useEffect(() => {
    const on = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const t = e.target as HTMLElement;
      if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA")) return;
      const st = getState();
      switch (e.key) {
        case "ArrowRight": case "PageDown": case " ": e.preventDefault(); step(1); break;
        case "ArrowLeft": case "PageUp": e.preventDefault(); step(-1); break;
        case "Escape":
          if (st.clean) setState({ clean: false });
          else if (st.fault || st.part || st.evidence) setState({ fault: null, part: null, evidence: null });
          else if (st.mode === "present") setState({ mode: "explore", notes: false });
          setState({ menu: false });
          break;
        case "p": case "P": st.mode === "present" ? setState({ mode: "explore", notes: false }) : startPresentation(); break;
        case "n": case "N": setState({ notes: !st.notes }); break;
        case "f": case "F": toggleFull(); break;
        case "s": case "S": setState({ clean: !st.clean }); break;
        case "r": case "R": if (SCENES[st.scene].id === "faults") setState({ scan: 0, scanRun: Math.abs(st.scanRun) + 1, fault: null }); break;
        case "x": case "X": if (SCENES[st.scene].id === "twin") setState({ twin: { ...st.twin, xray: !st.twin.xray } }); break;
        case "e": case "E": if (SCENES[st.scene].id === "twin") setState({ twin: { ...st.twin, exploded: !st.twin.exploded } }); break;
        default:
          if (/^[1-6]$/.test(e.key)) goScene(+e.key - 1);
      }
    };
    window.addEventListener("keydown", on);
    return () => window.removeEventListener("keydown", on);
  }, [toggleFull]);

  /* ---------- swipe (outside interactive areas) ---------- */
  const touch = useRef<{ x: number; y: number; ok: boolean } | null>(null);
  const onTouchStart = (e: React.TouchEvent) => {
    const t = e.target as HTMLElement;
    touch.current = { x: e.touches[0].clientX, y: e.touches[0].clientY, ok: !t.closest("[data-noswipe]") && !t.closest("canvas") };
  };
  const onTouchEnd = (e: React.TouchEvent) => {
    const t0 = touch.current; touch.current = null;
    if (!t0?.ok) return;
    const dx = e.changedTouches[0].clientX - t0.x, dy = e.changedTouches[0].clientY - t0.y;
    if (Math.abs(dx) > 70 && Math.abs(dx) > Math.abs(dy) * 1.6) step(dx < 0 ? 1 : -1);
  };

  /* ---------- robot pose and look per scene ---------- */
  const poseRef = useRef<(t: number) => Record<string, number>>(() => READY);
  poseRef.current = useMemo(() => {
    if (s.reduced) return () => READY;
    if (scene.id === "twin" && s.twin.articulate) {
      return (t: number) => ({
        shoulder_pan: READY.shoulder_pan + 0.5 * Math.sin(t * 0.45),
        shoulder_lift: READY.shoulder_lift + 0.3 * Math.sin(t * 0.38 + 1),
        elbow_flex: READY.elbow_flex + 0.35 * Math.sin(t * 0.42 + 2),
        wrist_flex: READY.wrist_flex + 0.45 * Math.sin(t * 0.55 + 0.5),
        wrist_roll: 0.6 * Math.sin(t * 0.3),
        gripper: 0.35 + 0.3 * Math.sin(t * 0.9),
      });
    }
    if (scene.id === "opening" || scene.id === "achieved") {
      return (t: number) => ({
        ...READY,
        shoulder_pan: READY.shoulder_pan + 0.22 * Math.sin(t * 0.32),
        wrist_flex: READY.wrist_flex + 0.14 * Math.sin(t * 0.6),
        gripper: 0.3 + 0.22 * Math.sin(t * 0.85),
      });
    }
    return () => READY;
  }, [scene.id, s.twin.articulate, s.reduced]);
  const pose = useCallback((t: number) => poseRef.current(t), []);

  const look: RobotLook = useMemo(() => {
    const highlight: Record<string, Tone> = {};
    if (data && scene.id === "faults") {
      if (s.fault) {
        const tone = TONE_OF[statusOf(data, s.fault)];
        partsForMode(data, s.fault).forEach((p) => { highlight[p] = tone === "neutral" ? "select" : tone; });
      } else if (s.scan > 0.02) {
        // light up each part the run flagged, in step with the sweep
        for (const [p, st] of Object.entries(data.run.part_statuses)) {
          if (st === "confirmed") highlight[p] = "critical";
          else if (st === "suspected") highlight[p] = "caution";
        }
        if (s.scan < 1) {
          const n = Math.floor(Object.keys(highlight).length * s.scan);
          Object.keys(highlight).slice(n).forEach((k) => delete highlight[k]);
        }
      }
    }
    return {
      highlight,
      selected: scene.id === "twin" ? s.part : scene.id === "challenge" ? cycle : null,
      hovered: scene.id === "twin" ? hovered : null,
      xray: scene.id === "twin" && s.twin.xray,
      isolate: scene.id === "twin" && s.twin.isolate && !!s.part,
      exploded: scene.id === "twin" && s.twin.exploded,
      asBuilt: s.twin.asBuilt,
      dim: framingFor(scene.id, vp).dim,
    };
  }, [data, scene.id, s.fault, s.scan, s.part, s.twin, hovered, cycle, vp]);

  const framing = framingFor(scene.id, vp);
  const cam = useMemo<CamPreset>(() => {
    const c = CAMS[scene.id];
    if (scene.id === "faults" && s.fault && data) return { ...c, focus: partsForMode(data, s.fault) };
    if (scene.id === "twin" && s.part) return { ...c, dist: c.dist * 0.82, focus: [s.part] };
    return c;
  }, [scene.id, s.fault, s.part, data]);
  const camKey = `${scene.id}|${s.fault ?? ""}|${s.part ?? ""}`;
  const labels = useMemo(() => (data ? Object.fromEntries(Object.values(data.parts).map((p) => [p.id, partName(p.name)])) : {}), [data]);

  const list = stops(s.track);
  const stopIdx = list.findIndex(([a, b]) => a === s.scene && b === s.beat);
  const ready = !!robot && !!data;
  const loading = !ready || (gl && (active || progress < 100));

  return (
    <div className={`app scene-${scene.id} ${s.clean ? "clean" : ""} ${vp.mobile ? "is-mobile" : ""} ${vp.landscape ? "is-landscape" : ""} mode-${s.mode}`}
      onTouchStart={onTouchStart} onTouchEnd={onTouchEnd}>
      <div className="backdrop" aria-hidden />
      <div className={`stage ${framing.hidden ? "stage-hidden" : ""}`} data-noswipe={scene.id === "twin" ? "" : undefined}>
        {robot && gl && (
          <RobotStage robot={robot} look={look} pose={pose} framing={framing} cam={cam} camKey={camKey}
            interactive={scene.id === "twin"} autoRotate={scene.id === "achieved" || (scene.id === "faults" && !s.fault)}
            scanning={scene.id === "opening" || (scene.id === "faults" && s.scan > 0 && s.scan < 1)}
            reduced={s.reduced} labels={labels}
            onPick={(p) => setState({ part: p })} onHover={setHovered} />
        )}
        {!gl && (
          <img className="stage-fallback" src="robot/fallback.png" alt="SO-101 robot arm rendered from its CAD"
            style={{ left: `${framing.x * 100}%`, top: `${framing.y * 100}%` }} />
        )}
      </div>

      {ready && <SceneView scene={scene.id} beat={beatId} data={data!} robot={robot!} vp={vp} webgl={gl} />}

      {/* top bar */}
      <header className="topbar">
        <button className="brand" onClick={() => goScene(0)} aria-label="Back to the opening">
          <span className="mark" aria-hidden><i /><i /><i /></span>
          <span className="brand-name">{PROJECT.name}</span>
        </button>
        {!vp.mobile && (
          <nav className="chapters" aria-label="Chapters">
            {SCENES.map((sc, i) => (
              <button key={sc.id} className={i === s.scene ? "on" : ""} onClick={() => goScene(i)} aria-current={i === s.scene ? "step" : undefined}>
                <span className="mono">{sc.num}</span>{sc.nav}
              </button>
            ))}
          </nav>
        )}
        <div className="tools">
          {!vp.mobile && (
            <div className="seg" role="group" aria-label="Mode">
              <button className={s.mode === "explore" ? "on" : ""} onClick={() => setState({ mode: "explore", notes: false })}>Explore</button>
              <button className={s.mode === "present" ? "on" : ""} onClick={() => startPresentation()}>Present</button>
            </div>
          )}
          {s.mode === "present" && !vp.mobile && (
            <div className="seg small" role="group" aria-label="Demo length">
              {TRACKS.map((t) => (
                <button key={t.id} className={s.track === t.id ? "on" : ""} onClick={() => startPresentation(t.id)}>{t.label}</button>
              ))}
            </div>
          )}
          {!vp.mobile && <button className={`icon ${s.notes ? "on" : ""}`} onClick={() => setState({ notes: !s.notes })} aria-label="Presenter notes (N)" title="Presenter notes (N)">{I.notes}</button>}
          {!vp.mobile && <button className="icon" onClick={toggleFull} aria-label="Fullscreen (F)" title="Fullscreen (F)">{I.full}</button>}
          {!vp.mobile && <button className="icon" onClick={() => setState({ clean: true })} aria-label="Screenshot mode (S)" title="Screenshot mode (S)">{I.shot}</button>}
          {vp.mobile && (
            <>
              <button className={`pillbtn ${s.mode === "present" ? "on" : ""}`} onClick={() => (s.mode === "present" ? setState({ mode: "explore", notes: false }) : startPresentation())}>
                {s.mode === "present" ? "Presenting" : "Present"}
              </button>
              <button className="icon" onClick={() => setState({ menu: true })} aria-label="Menu">{I.menu}</button>
            </>
          )}
        </div>
      </header>

      {/* bottom bar */}
      <footer className="bottombar">
        <button className="nav-btn" onClick={() => step(-1)} aria-label="Previous" disabled={s.mode === "present" ? stopIdx <= 0 : s.scene === 0}>{I.prev}</button>
        <div className="where">
          <span className="mono">{scene.num}<span className="dim"> / 0{SCENES.length}</span></span>
          <span className="where-title">{scene.nav}</span>
          {s.mode === "present" && <span className="mono dim stop">Stop {Math.max(1, stopIdx + 1)} of {list.length}</span>}
        </div>
        <div className="progress" aria-hidden>
          {s.mode === "present"
            ? list.map((_, i) => <i key={i} className={i <= stopIdx ? "on" : ""} />)
            : SCENES.map((_, i) => <i key={i} className={i <= s.scene ? "on" : ""} />)}
        </div>
        <button className="nav-btn primary" onClick={() => step(1)} aria-label="Next"
          disabled={s.mode === "present" ? stopIdx >= list.length - 1 : s.scene === SCENES.length - 1}>{I.next}</button>
      </footer>

      {/* presenter notes */}
      {s.notes && !s.clean && (
        <aside className="notes" aria-label="Presenter notes">
          <div className="notes-head">
            <span className="mono">Presenter notes · {scene.num} {scene.nav}</span>
            <button className="icon" onClick={() => setState({ notes: false })} aria-label="Close notes">{I.close}</button>
          </div>
          <ul>{scene.beats[s.beat]?.say.map((l, i) => <li key={i}>{l}</li>)}</ul>
          {s.mode === "present" && list[stopIdx + 1] && (
            <p className="mono dim">Next: {SCENES[list[stopIdx + 1][0]].nav}</p>
          )}
          {s.mode !== "present" && <p className="mono dim">Press P to present. Arrow keys move between stops.</p>}
        </aside>
      )}

      {/* mobile menu */}
      {s.menu && (
        <div className="sheet-backdrop" onClick={() => setState({ menu: false })}>
          <div className="menu-sheet" onClick={(e) => e.stopPropagation()} data-noswipe>
            <div className="notes-head"><span className="mono">{EVENT.short}</span>
              <button className="icon" onClick={() => setState({ menu: false })} aria-label="Close menu">{I.close}</button></div>
            <nav className="menu-chapters">
              {SCENES.map((sc, i) => (
                <button key={sc.id} className={i === s.scene ? "on" : ""} onClick={() => goScene(i)}>
                  <span className="mono">{sc.num}</span>{sc.nav}
                </button>
              ))}
            </nav>
            <p className="mono dim">Guided presentation</p>
            <div className="seg wide">
              {TRACKS.map((t) => <button key={t.id} className={s.mode === "present" && s.track === t.id ? "on" : ""} onClick={() => startPresentation(t.id)}>{t.label}</button>)}
            </div>
            <div className="menu-row">
              <button className={`chip-btn ${s.notes ? "on" : ""}`} onClick={() => setState({ notes: !s.notes, menu: false })}>Presenter notes</button>
              <button className="chip-btn" onClick={() => setState({ clean: true, menu: false })}>Screenshot mode</button>
              <button className="chip-btn" onClick={toggleFull}>Fullscreen</button>
            </div>
          </div>
        </div>
      )}

      {/* screenshot mode keeps attribution only */}
      {s.clean && (
        <button className="watermark" onClick={() => setState({ clean: false })} title="Exit screenshot mode (Esc)">
          <span className="mark" aria-hidden><i /><i /><i /></span>{PROJECT.name}<span className="dim"> · {EVENT.short}</span>
        </button>
      )}

      {loading && (
        <div className="boot" role="status" aria-live="polite">
          <span className="mark" aria-hidden><i /><i /><i /></span>
          <span>{PROJECT.name}</span>
          <div className="boot-bar"><i style={{ width: `${ready ? Math.max(8, progress) : 6}%` }} /></div>
          <span className="mono dim">Loading the SO-101 twin</span>
        </div>
      )}
    </div>
  );
}
