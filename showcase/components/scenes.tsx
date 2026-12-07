"use client";
import { useEffect, useMemo, useState } from "react";
import { ACHIEVED, AWARD, CHALLENGE, EVENT, PIPELINE, PROJECT, SCENES, SIMULATION, TEAM } from "@/content/story";
import { CATEGORY, STATUS, meshParts, partName, statusOf, type FailureData, type RobotData, type Status } from "@/lib/data";
import { goScene, setState, startPresentation, useStore } from "@/lib/store";
import { EvidenceView, FaultDetail, StatusPill } from "./Details";
import { RadialMap } from "./RadialMap";
import { ringBox, type VP } from "./Showcase";

interface P { scene: string; beat?: string; data: FailureData; robot: RobotData; vp: VP; webgl: boolean }

export function SceneView(p: P) {
  return (
    <main className="scenes">
      {/* key forces the entrance animation on every scene change */}
      <div key={p.scene} className={`scene scene-in s-${p.scene}`}>
        {p.scene === "opening" && <Opening />}
        {p.scene === "challenge" && <Challenge beat={p.beat} />}
        {p.scene === "twin" && <Twin data={p.data} vp={p.vp} webgl={p.webgl} />}
        {p.scene === "faults" && <Faults data={p.data} vp={p.vp} />}
        {p.scene === "workflow" && <Workflow data={p.data} beat={p.beat} />}
        {p.scene === "achieved" && <Achieved data={p.data} beat={p.beat} />}
      </div>
    </main>
  );
}

function Head({ id }: { id: string }) {
  const sc = SCENES.find((x) => x.id === id)!;
  return (
    <div className="scene-head">
      <span className="kicker"><span className="mono">{sc.num}</span>{sc.kicker}</span>
      <h2>{sc.title}</h2>
      {sc.body && <p className="lede">{sc.body}</p>}
    </div>
  );
}

/* ---------- 01 ---------- */
function Opening() {
  return (
    <>
      <div className="hero-copy">
        <span className="kicker"><span className="dot" />{EVENT.short}</span>
        <h1>{PROJECT.headline[0]}<br /><em>{PROJECT.headline[1]}</em></h1>
        <p className="lede">{PROJECT.lede}</p>
        <div className="actions">
          <button className="btn primary" onClick={() => goScene(1)}>Explore the solution</button>
          <button className="btn ghost" onClick={() => startPresentation()}>Start guided presentation</button>
        </div>
        {AWARD.text && <p className="award mono">{AWARD.text}</p>}
      </div>
      <div className="hero-annot" aria-hidden>
        <span className="mono">SO-101 FOLLOWER</span>
        <span className="mono dim">6 joints · 26 parts · official CAD</span>
        <span className="mono dim">27 failure modes mapped</span>
      </div>
    </>
  );
}

/* ---------- 02 ---------- */
function Challenge({ beat }: { beat?: string }) {
  const mode = useStore((s) => s.mode);
  const active = mode === "present" ? ({ arm: 0, count: 1, cold: 3 } as Record<string, number>)[beat ?? ""] ?? 3 : 3;
  return (
    <div className="challenge">
      <Head id="challenge" />
      <ol className="steps">
        {CHALLENGE.steps.map((st, i) => (
          <li key={st.k} className={i <= active ? "on" : ""} style={{ transitionDelay: `${i * 90}ms` }}>
            <span className={`big ${i === 3 ? "zero" : ""}`}>{st.k}</span>
            <span><strong>{st.label}</strong><span className="dim">{st.sub}</span></span>
          </li>
        ))}
      </ol>
      <p className={`question ${active >= 3 ? "on" : ""}`}>{CHALLENGE.question}</p>
    </div>
  );
}

/* ---------- 03 ---------- */
function PartDetail({ data, id }: { data: FailureData; id: string }) {
  const part = data.parts[id];
  const st = (data.run.part_statuses[id] ?? "untested") as Status | "untested";
  const flagged = data.findings.filter((f) => meshParts(data, f.parts).includes(id) && f.status !== "not_detected")
    .sort((a, b) => a.priority_rank - b.priority_rank);
  const generic = data.modes.filter((m) => meshParts(data, m.applicable_parts).includes(id) && !flagged.some((f) => f.failure_mode_id === m.id));
  const joint = data.joints.find((j) => j.name === part?.joint);
  const open = (fault: string) => { goScene(3); setState({ fault }); };
  return (
    <div className="detail">
      <div className="detail-head">
        <span className="mono dim">{id} · {CATEGORY[part?.category === "electronics" ? "electronics" : part?.category ?? "printed"]?.label}</span>
        <h3>{part ? partName(part.name) : ""}</h3>
        <StatusPill status={st === ("not_visible" as never) ? "untested" : st} />
      </div>
      <dl className="facts">
        <div><dt>Joint</dt><dd>{part?.joint?.replace("_", " ")}</dd></div>
        {joint && <div><dt>Bus position</dt><dd>{joint.bus_position.split(" (")[0]}</dd></div>}
        <div><dt>Link</dt><dd className="mono">{part?.link}</dd></div>
      </dl>
      {flagged.length > 0 && (
        <section>
          <h4>Flagged on this arm</h4>
          <ul className="flag-list">
            {flagged.slice(0, 5).map((f) => (
              <li key={f.failure_mode_id + f.priority_rank}>
                <button onClick={() => open(f.failure_mode_id)}>
                  <span className={`dotst st-${f.status}`} /><span className="mono">{f.failure_mode_id}</span>
                  <span>{f.failure_mode_title.split(" (")[0]}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}
      <section>
        <h4>Other ways this part can fail</h4>
        <div className="chips">
          {generic.slice(0, 10).map((m) => (
            <button key={m.id} className={`chip st-${statusOf(data, m.id)}`} onClick={() => open(m.id)} title={m.title}><i />{m.id}</button>
          ))}
        </div>
      </section>
    </div>
  );
}

function Twin({ data, vp, webgl }: { data: FailureData; vp: VP; webgl: boolean }) {
  const part = useStore((s) => s.part);
  const twin = useStore((s) => s.twin);
  const groups = useMemo(() => {
    const ids = Object.keys(data.parts).filter((k) => /^(P\d+|C\d|M\d)$/.test(k));
    return [
      { label: "Printed structure", ids: ids.filter((k) => k.startsWith("P") || k === "C1") },
      { label: "Servos", ids: ids.filter((k) => k.startsWith("M")) },
      { label: "Electronics", ids: ids.filter((k) => k === "C2") },
    ];
  }, [data]);
  const set = (k: keyof typeof twin) => setState({ twin: { ...twin, [k]: !twin[k] } });
  const [open, setOpen] = useState(!vp.mobile);
  useEffect(() => { if (part) setOpen(true); }, [part]);
  return (
    <>
      <div className="twin-head"><Head id="twin" />{webgl && !vp.mobile && <p className="hint mono dim">Drag to rotate · Scroll to zoom · X x-ray · E exploded</p>}</div>
      <aside className={`panel side ${open ? "open" : ""}`} data-noswipe>
        {vp.mobile && <button className="sheet-grip" onClick={() => setOpen(!open)} aria-label={open ? "Collapse" : "Expand"}><i /></button>}
        {part ? (
          <>
            <button className="back mono" onClick={() => setState({ part: null })}>All parts</button>
            <PartDetail data={data} id={part} />
          </>
        ) : (
          <div className="parts-index">
            <p className="mono dim">{webgl ? (vp.mobile ? "Tap a part, or choose one below" : "Click a part on the arm, or choose one") : "Choose a part"}</p>
            {groups.map((g) => (
              <div key={g.label}>
                <h4>{g.label}</h4>
                <div className="chips">
                  {g.ids.map((id) => {
                    const st = (data.run.part_statuses[id] ?? "untested") as string;
                    return (
                      <button key={id} className={`chip part st-${st}`} onClick={() => setState({ part: id })} title={data.parts[id].name}>
                        <i />{id}<span>{partName(data.parts[id].name)}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
            <p className="source">Dot colour: what the photo inspection found on each part of this arm.</p>
          </div>
        )}
      </aside>
      {webgl && (
        <div className="toolbar" role="toolbar" aria-label="Twin controls" data-noswipe>
          <button className={twin.articulate ? "on" : ""} onClick={() => set("articulate")}>Articulate</button>
          <button className={twin.exploded ? "on" : ""} onClick={() => set("exploded")}>Exploded</button>
          <button className={twin.xray ? "on" : ""} onClick={() => set("xray")}>X-ray</button>
          <button className={twin.isolate ? "on" : ""} onClick={() => set("isolate")} disabled={!part}>Isolate</button>
          <button className={twin.asBuilt ? "" : "on"} onClick={() => set("asBuilt")} title="Switch between the team's blue print and the bare CAD finish">CAD grey</button>
          <button onClick={() => setState({ part: null, twin: { xray: false, exploded: false, isolate: false, asBuilt: true, articulate: true } })}>Reset</button>
        </div>
      )}
    </>
  );
}

/* ---------- 04 ---------- */
function Faults({ data, vp }: { data: FailureData; vp: VP }) {
  const fault = useStore((s) => s.fault);
  const scan = useStore((s) => s.scan);
  const scanRun = useStore((s) => s.scanRun);
  const reduced = useStore((s) => s.reduced);
  const r = ringBox(vp);
  const resolved = scanRun >= 0;
  const counts = useMemo(() => {
    const c: Record<string, number> = { confirmed: 0, suspected: 0, inconclusive: 0, not_detected: 0 };
    Object.values(data.status_by_mode).forEach((s) => (c[s] = (c[s] ?? 0) + 1));
    return c;
  }, [data]);
  const scanned = Math.round(scan * 36);
  const select = (id: string | null) => setState({ fault: id });
  const openEvidence = (ev: string) => { goScene(4); setState({ evidence: ev }); };
  const replay = () => setState((s) => ({ scan: 0, scanRun: Math.abs(s.scanRun) + 1, fault: null }));
  return (
    <>
      <div className="ring-layer">
        <div className="ring" data-noswipe style={{ width: r.s, height: r.s, left: r.cx - r.s / 2, top: r.cy - r.s / 2 }}
          onClick={() => select(null)}>
          <RadialMap data={data} selected={fault} onSelect={select} scan={resolved ? scan : 0} resolved={resolved}
            compact={vp.mobile} reduced={reduced} />
        </div>
      </div>
      <aside className={`panel side faults-panel ${fault ? "open" : ""}`} data-noswipe>
        {fault ? (
          <>
            <button className="back mono" onClick={() => select(null)}>Overview</button>
            <FaultDetail data={data} id={fault} onSelect={select} onEvidence={openEvidence} />
          </>
        ) : (
          <div className="overview">
            <Head id="faults" />
            <div className="legend">
              {(["confirmed", "suspected", "inconclusive", "not_detected"] as const).map((k) => (
                <div key={k} className={`lg st-${k}`}><i /><span>{STATUS[k].label}</span><b className="mono">{resolved ? counts[k] : "–"}</b></div>
              ))}
              <div className="lg st-untested"><i /><span>Potential, not yet checked</span></div>
              <div className="lg compound"><i /><span>System chain (failures combining)</span></div>
            </div>
            <div className="replay">
              <button className="btn ghost small" onClick={replay}>{scan < 1 && resolved ? `Scanning ${scanned} / 36` : "Replay the inspection"}</button>
              <span className="mono dim">Replay of run {data.run.run_id} · {data.run.counts.images_tagged} photos · not live telemetry</span>
            </div>
            <p className="source">{vp.mobile ? "Tap" : "Select"} any node to see the failure, its evidence and which parts it touches on the arm.</p>
          </div>
        )}
      </aside>
    </>
  );
}

/* ---------- 05 ---------- */
function Workflow({ data, beat }: { data: FailureData; beat?: string }) {
  const mode = useStore((s) => s.mode);
  const evidenceId = useStore((s) => s.evidence);
  const reduced = useStore((s) => s.reduced);
  const [tab, setTab] = useState<"evidence" | "sim">("evidence");
  const shownTab = mode === "present" ? (beat === "sim" ? "sim" : "evidence") : tab;
  const activeStage = mode === "present" ? (beat === "pipeline" ? -1 : beat === "sim" ? 6 : 5) : -1;
  const rail = useMemo(() => {
    const seen = new Set<string>();
    return data.findings
      .filter((f) => f.status !== "not_detected")
      .sort((a, b) => a.priority_rank - b.priority_rank)
      .map((f) => data.evidence.find((e) => e.mode === f.failure_mode_id && !seen.has(e.mode) && (seen.add(e.mode), true)))
      .filter(Boolean)
      .slice(0, 10) as FailureData["evidence"];
  }, [data]);
  const ev = data.evidence.find((e) => e.id === evidenceId) ?? rail[0];
  return (
    <div className="workflow">
      <Head id="workflow" />
      <ol className={`pipeline ${reduced ? "" : "flowing"}`} aria-label="How the inspection works">
        {PIPELINE.map((st, i) => (
          <li key={st.id} className={activeStage === -1 || i <= activeStage ? "on" : ""} style={{ animationDelay: `${i * 120}ms` }}>
            <span className="mono dim">{String(i + 1).padStart(2, "0")}</span>
            <strong>{st.label}</strong>
            <span className="dim">{st.sub}</span>
          </li>
        ))}
        <li className={`sim-stage ${shownTab === "sim" ? "on" : ""}`}>
          <span className="mono dim">07</span><strong>Rehearse</strong><span className="dim">one finding, in simulation</span>
        </li>
      </ol>
      <div className="tabs" role="tablist" data-noswipe>
        <button role="tab" aria-selected={shownTab === "evidence"} className={shownTab === "evidence" ? "on" : ""} onClick={() => setTab("evidence")}>Evidence viewer</button>
        <button role="tab" aria-selected={shownTab === "sim"} className={shownTab === "sim" ? "on" : ""} onClick={() => setTab("sim")}>Rehearsed in simulation</button>
      </div>
      {shownTab === "evidence" && ev ? (
        <div className="ev-wrap" data-noswipe>
          <div className="rail" role="listbox" aria-label="Findings with photo evidence">
            {rail.map((e) => (
              <button key={e.id} role="option" aria-selected={e.id === ev.id} className={e.id === ev.id ? "on" : ""} onClick={() => setState({ evidence: e.id })}>
                <img src={e.image} alt="" loading="lazy" />
                <span className={`dotst st-${statusOf(data, e.mode)}`} />
                <span className="mono">{e.mode}</span>
              </button>
            ))}
          </div>
          <EvidenceView key={ev.id} ev={ev} data={data} />
        </div>
      ) : (
        <div className="sim" data-noswipe>
          <div className="sim-video">
            <video src="media/antioch-segment.mp4" poster="media/rollout-37.jpg" muted loop playsInline autoPlay={!reduced} controls preload="metadata" />
            <span className="mono dim">Simulated on Antioch · recorded 5 Dec 2026</span>
          </div>
          <div className="sim-text">
            <h3>{SIMULATION.title}</h3>
            <p>{SIMULATION.body}</p>
            <ul className="sim-facts">
              {SIMULATION.facts.map((f) => <li key={f.k}><b>{f.k}</b><span>{f.v}</span></li>)}
            </ul>
            <p className="source">{SIMULATION.caveat}</p>
          </div>
        </div>
      )}
    </div>
  );
}

/* ---------- 06 ---------- */
function Achieved({ data, beat }: { data: FailureData; beat?: string }) {
  const mode = useStore((s) => s.mode);
  const [tab, setTab] = useState<"built" | "next">("built");
  const shown = mode === "present" ? (beat === "next" ? "next" : "built") : tab;
  const c = data.run.counts;
  const stats = [
    { k: String(data.modes.length), v: "failure modes mapped" },
    { k: String(c.images_tagged), v: "photos inspected" },
    { k: String(c.entries_total), v: "ranked findings" },
    { k: "37", v: "simulated rollouts" },
  ];
  return (
    <div className="achieved">
      <Head id="achieved" />
      <div className="stats">
        {stats.map((s) => <div key={s.v}><b>{s.k}</b><span>{s.v}</span></div>)}
      </div>
      <div className="tabs" role="tablist" data-noswipe>
        <button role="tab" aria-selected={shown === "built"} className={shown === "built" ? "on" : ""} onClick={() => setTab("built")}>What we built</button>
        <button role="tab" aria-selected={shown === "next"} className={shown === "next" ? "on" : ""} onClick={() => setTab("next")}>Where it could go</button>
      </div>
      <div className="ach-body" data-noswipe>
        {shown === "built" ? (
          <>
            <div className="cards">
              {ACHIEVED.built.map((b) => <article key={b.title}><h4>{b.title}</h4><p>{b.body}</p></article>)}
            </div>
            <div className="honest">
              <h4 className="mono">Still a prototype</h4>
              <ul>{ACHIEVED.prototype.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
          </>
        ) : (
          <>
            <div className="apps">
              {ACHIEVED.applications.map((a) => <div key={a.label}><strong>{a.label}</strong><span>{a.body}</span></div>)}
            </div>
            <p className="source">{ACHIEVED.applicationsNote}</p>
            <div className="honest">
              <h4 className="mono">Next steps</h4>
              <ul>{ACHIEVED.next.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
            <div className="team">
              <h4 className="mono">Team {TEAM.name}</h4>
              <ul>{TEAM.members.map((m) => <li key={m.handle}><span className="mono">@{m.handle}</span>{m.name && <b>{m.name}</b>}<span className="dim">{m.role}</span></li>)}</ul>
              <p className="source">{TEAM.thanks} {TEAM.cad}</p>
            </div>
          </>
        )}
      </div>
      <div className="actions">
        <button className="btn primary" onClick={() => goScene(2)}>Explore the twin</button>
        <button className="btn ghost" onClick={() => goScene(3)}>Open the failure map</button>
      </div>
    </div>
  );
}
