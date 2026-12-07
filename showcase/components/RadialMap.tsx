"use client";
/* The radial failure map. Reconstructs the circular network from the team's V3 demo (viewer/flow-v3.js)
 * with the same structure: the arm at the centre, five branches, 27 part-level modes and 9 system
 * chains. Node colours are the real statuses from inspection run 20261205-032405; the sweep is a
 * replay of that run, not live telemetry. */
import { memo, useMemo } from "react";
import { CATEGORY, STATUS, relatedModes, statusOf, worstSeverity, type FailureData } from "@/lib/data";

const C = 500;
const R0 = 158; // the robot window
const R1 = 236; // branch hubs
const R2 = 392; // failure modes

const ORDER = ["servo", "electronics", "fastener", "printed", "compound"] as const;

export interface Node {
  id: string; title: string; cat: string; angle: number; frac: number; x: number; y: number;
}

function polar(r: number, a: number) { return [C + r * Math.cos(a), C + r * Math.sin(a)] as const; }

export function useLayout(data: FailureData) {
  return useMemo(() => {
    const groups = ORDER.map((cat) => ({
      cat,
      items: cat === "compound"
        ? data.compounds.map((c) => ({ id: c.id, title: c.title }))
        : data.modes.filter((m) => m.category === cat).map((m) => ({ id: m.id, title: m.title })),
    }));
    const GAP = 2;
    const slots = groups.reduce((n, g) => n + g.items.length, 0) + GAP * groups.length;
    const step = (Math.PI * 2) / slots;
    let s = GAP / 2;
    const nodes: Node[] = [];
    const hubs: { cat: string; angle: number; x: number; y: number; count: number }[] = [];
    for (const g of groups) {
      const a0 = -Math.PI / 2 + s * step;
      g.items.forEach((it, i) => {
        const angle = a0 + (i + 0.5) * step;
        const [x, y] = polar(R2, angle);
        nodes.push({ ...it, cat: g.cat, angle, frac: (s + i + 0.5) / slots, x, y });
      });
      const mid = a0 + (g.items.length / 2) * step;
      const [hx, hy] = polar(R1, mid);
      hubs.push({ cat: g.cat, angle: mid, x: hx, y: hy, count: g.items.length });
      s += g.items.length + GAP;
    }
    return { nodes, hubs, byId: Object.fromEntries(nodes.map((n) => [n.id, n])) };
  }, [data]);
}

function branchPath(h: { angle: number }, n: Node) {
  const [hx, hy] = polar(R1, h.angle);
  const [c1x, c1y] = polar(R1 + 70, h.angle);
  const [c2x, c2y] = polar(R2 - 80, n.angle);
  return `M${hx},${hy} C${c1x},${c1y} ${c2x},${c2y} ${n.x},${n.y}`;
}
function spokePath(a: number) {
  const [x0, y0] = polar(R0 + 6, a);
  const [x1, y1] = polar(R1, a);
  return `M${x0},${y0} L${x1},${y1}`;
}
function chordPath(a: Node, b: Node) {
  const mid = (a.angle + b.angle) / 2 + (Math.abs(a.angle - b.angle) > Math.PI ? Math.PI : 0);
  const [cx, cy] = polar(R1 - 10, mid);
  return `M${a.x},${a.y} Q${cx},${cy} ${b.x},${b.y}`;
}

const FILL: Record<string, string> = {
  confirmed: "var(--critical)", suspected: "var(--caution)", inconclusive: "#4b5866", not_detected: "var(--ok)", untested: "transparent",
};

function RadialMapInner({
  data, selected, onSelect, scan, resolved, compact, reduced,
}: {
  data: FailureData; selected: string | null; onSelect: (id: string | null) => void;
  scan: number; resolved: boolean; compact: boolean; reduced: boolean;
}) {
  const { nodes, hubs, byId } = useLayout(data);
  const related = useMemo(() => new Set(selected ? relatedModes(data, selected) : []), [data, selected]);
  const sel = selected ? byId[selected] : null;
  const selHub = sel ? hubs.find((h) => h.cat === sel.cat) : null;
  const sweeping = resolved && scan < 1;
  const sweepAngle = -90 + scan * 360;
  const chords = useMemo(() => {
    if (!sel) return [];
    const out: [Node, Node][] = [];
    const comps = sel.cat === "compound" ? [sel.id] : data.compounds.filter((c) => c.referenced_modes.includes(sel.id)).map((c) => c.id);
    for (const cid of comps) {
      const c = data.compounds.find((x) => x.id === cid)!;
      for (const m of c.referenced_modes) if (byId[m] && byId[cid]) out.push([byId[cid], byId[m]]);
    }
    return out;
  }, [sel, data, byId]);

  return (
    <svg className={`radial ${selected ? "has-sel" : ""}`} viewBox={compact ? "20 20 960 960" : "-140 -140 1280 1280"} role="group" aria-label="Failure map: 27 part-level failure modes and 9 system chains around the SO-101">
      <defs>
        <radialGradient id="rg-core" cx="50%" cy="50%" r="50%">
          <stop offset="0.72" stopColor="#5fe0ff" stopOpacity="0" />
          <stop offset="1" stopColor="#5fe0ff" stopOpacity="0.10" />
        </radialGradient>
        <linearGradient id="rg-sweep" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#5fe0ff" stopOpacity="0" />
          <stop offset="1" stopColor="#5fe0ff" stopOpacity="0.22" />
        </linearGradient>
      </defs>

      {/* orbital structure */}
      <circle cx={C} cy={C} r={R0} fill="url(#rg-core)" stroke="#5fe0ff" strokeOpacity="0.28" strokeWidth="1" />
      <g className={reduced ? "" : "spin-slow"}>
        <circle cx={C} cy={C} r={R1} fill="none" stroke="#9fb3c4" strokeOpacity="0.16" strokeDasharray="2 7" />
        <circle cx={C} cy={C} r={R0 + 22} fill="none" stroke="#5fe0ff" strokeOpacity="0.12" strokeDasharray="40 14 4 14" />
      </g>
      <circle cx={C} cy={C} r={R2} fill="none" stroke="#9fb3c4" strokeOpacity="0.10" />
      <g className="ticks">
        {Array.from({ length: 120 }, (_, i) => {
          const a = (i / 120) * Math.PI * 2;
          const [x0, y0] = polar(R2 + 120, a);
          const [x1, y1] = polar(R2 + (i % 10 === 0 ? 132 : 126), a);
          return <line key={i} x1={x0} y1={y0} x2={x1} y2={y1} stroke="#9fb3c4" strokeOpacity={i % 10 === 0 ? 0.35 : 0.14} />;
        })}
      </g>

      {/* sweep: a replay of the inspection run */}
      {sweeping && (
        <g transform={`rotate(${sweepAngle} ${C} ${C})`}>
          <path d={`M${C},${C} L${C + R2 + 30},${C} A${R2 + 30},${R2 + 30} 0 0 0 ${C + (R2 + 30) * Math.cos(-0.5)},${C + (R2 + 30) * Math.sin(-0.5)} Z`} fill="url(#rg-sweep)" />
          <line x1={C + R0} y1={C} x2={C + R2 + 30} y2={C} stroke="#5fe0ff" strokeOpacity="0.8" strokeWidth="1.5" />
        </g>
      )}

      {/* spokes and branches */}
      {hubs.map((h) => {
        const on = !sel || sel.cat === h.cat;
        return (
          <g key={h.cat} className="branch" opacity={on ? 1 : 0.28}>
            <path id={`spoke-${h.cat}`} d={spokePath(h.angle)} stroke="#9fb3c4" strokeOpacity="0.35" fill="none" />
            {nodes.filter((n) => n.cat === h.cat).map((n) => (
              <path key={n.id} id={`br-${n.id}`} d={branchPath(h, n)} fill="none"
                stroke={sel?.id === n.id ? "#5fe0ff" : "#9fb3c4"} strokeOpacity={sel?.id === n.id ? 0.95 : 0.18}
                strokeWidth={sel?.id === n.id ? 2 : 1} />
            ))}
            {!reduced && (
              <circle r="2.6" fill="#5fe0ff" opacity="0.9">
                <animateMotion dur={`${2.4 + ORDER.indexOf(h.cat as never) * 0.37}s`} repeatCount="indefinite" path={spokePath(h.angle)} />
              </circle>
            )}
          </g>
        );
      })}

      {/* relationships: system chains and the modes that feed them */}
      {chords.map(([a, b], i) => (
        <g key={`${a.id}-${b.id}`}>
          <path d={chordPath(a, b)} fill="none" stroke="#5fe0ff" strokeOpacity="0.55" strokeWidth="1.2" className="chord" />
          {!reduced && (
            <circle r="2.4" fill="#ffffff">
              <animateMotion dur="1.8s" begin={`${(i % 5) * 0.3}s`} repeatCount="indefinite" path={chordPath(a, b)} />
            </circle>
          )}
        </g>
      ))}
      {sel && selHub && !reduced && (
        <circle r="3.2" fill="#5fe0ff">
          <animateMotion dur="1.2s" repeatCount="indefinite" path={`${spokePath(selHub.angle)} ${branchPath(selHub, sel).replace("M", "L")}`} />
        </circle>
      )}

      {/* hubs */}
      {hubs.map((h) => {
        const [lx, ly] = polar(R1 - 34, h.angle);
        return (
          <g key={`hub-${h.cat}`} opacity={!sel || sel.cat === h.cat ? 1 : 0.4}>
            <circle cx={h.x} cy={h.y} r="9" fill="#0b0d10" stroke="#cfd8e0" strokeOpacity="0.7" strokeWidth="1.5" />
            <circle cx={h.x} cy={h.y} r="3" fill="#cfd8e0" />
            <text x={lx} y={ly} className="hub-label" textAnchor="middle" dominantBaseline="middle">
              {CATEGORY[h.cat].short.toUpperCase()} · {h.count}
            </text>
          </g>
        );
      })}

      {/* failure modes and chains */}
      {nodes.map((n) => {
        const revealed = resolved && scan >= n.frac;
        const st = revealed ? statusOf(data, n.id) : "untested";
        const sev = revealed && n.cat !== "compound" ? worstSeverity(data, n.id) : null;
        const isSel = selected === n.id;
        const dim = !!selected && !isSel && !related.has(n.id);
        const left = Math.cos(n.angle) < -0.01;
        const deg = (n.angle * 180) / Math.PI + (left ? 180 : 0);
        const [tx, ty] = polar(R2 + 16, n.angle);
        const title = n.title.length > 27 ? n.title.slice(0, 26).trimEnd() + "…" : n.title;
        const label = `${n.id} ${n.title}. ${STATUS[st].label}${sev ? `, ${sev} severity` : ""}`;
        return (
          <g key={n.id} className={`node st-${st} ${isSel ? "sel" : ""} ${revealed ? "revealed" : ""}`} opacity={dim ? 0.28 : 1}
            role="button" tabIndex={0} aria-label={label} aria-pressed={isSel}
            onClick={(e) => { e.stopPropagation(); onSelect(isSel ? null : n.id); }}
            onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect(isSel ? null : n.id); } }}>
            <circle cx={n.x} cy={n.y} r="22" fill="transparent" />
            {isSel && <circle cx={n.x} cy={n.y} r="19" className="halo" />}
            {sev === "critical" && <circle cx={n.x} cy={n.y} r="14" className="crit-ring" />}
            {n.cat === "compound" ? (
              <polygon points={`${n.x},${n.y - 10} ${n.x + 10},${n.y} ${n.x},${n.y + 10} ${n.x - 10},${n.y}`}
                fill={FILL[st]} stroke={st === "untested" ? "#6b7c8c" : FILL[st]} strokeDasharray={st === "untested" ? "3 2" : undefined} strokeWidth="1.4" />
            ) : (
              <circle cx={n.x} cy={n.y} r={isSel ? 10 : 8.5} fill={FILL[st]} stroke={st === "untested" ? "#6b7c8c" : FILL[st]}
                strokeDasharray={st === "untested" ? "3 2" : undefined} strokeWidth="1.4" />
            )}
            <text x={tx} y={ty} transform={`rotate(${deg} ${tx} ${ty})`} textAnchor={left ? "end" : "start"} dominantBaseline="middle" className="node-label">
              <tspan className="nid">{n.id}</tspan>{!compact && <tspan className="ntitle" dx="8">{title}</tspan>}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export const RadialMap = memo(RadialMapInner);
