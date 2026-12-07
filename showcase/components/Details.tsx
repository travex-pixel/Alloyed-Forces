"use client";
/* Detail panels: a failure mode or chain, a part, and the annotated evidence viewer. */
import { useState } from "react";
import {
  CATEGORY, DETECTION, STATUS, findingsFor, relatedModes, statusOf, type Evidence, type FailureData,
} from "@/lib/data";

export function StatusPill({ status }: { status: keyof typeof STATUS }) {
  return <span className={`pill st-${status}`}><i />{STATUS[status].label}</span>;
}

const ttfShort = (s: string) => s.split("(")[0].trim();

export function FaultDetail({
  data, id, onSelect, onEvidence,
}: { data: FailureData; id: string; onSelect: (id: string) => void; onEvidence?: (ev: string) => void }) {
  const mode = data.modes.find((m) => m.id === id);
  const comp = data.compounds.find((c) => c.id === id);
  const st = statusOf(data, id);
  const f = findingsFor(data, id)[0];
  const ev = data.evidence.filter((e) => e.mode === id);
  const rel = relatedModes(data, id).filter((r) => r !== id).slice(0, 8);
  const cs = data.compound_status[id];
  return (
    <div className="detail">
      <div className="detail-head">
        <span className="mono dim">{id} · {CATEGORY[mode?.category ?? "compound"].label}</span>
        <h3>{mode?.title ?? comp?.title}</h3>
        <StatusPill status={st} />
      </div>
      {f && (
        <dl className="facts">
          <div><dt>Severity</dt><dd className={`sev-${f.severity}`}>{f.severity}</dd></div>
          <div><dt>Time to failure</dt><dd>{ttfShort(f.time_to_failure_estimate)}</dd></div>
          <div><dt>Where</dt><dd>{f.parts.join(", ")}</dd></div>
        </dl>
      )}
      {cs && !f && (
        <dl className="facts">
          <div><dt>Chain risk</dt><dd>{cs.risk_level}</dd></div>
          <div><dt>Soonest</dt><dd>~{cs.soonest_ttf_hours} h</dd></div>
        </dl>
      )}
      {f ? (
        <section>
          <h4>What the photos showed</h4>
          <p>{f.summary}</p>
        </section>
      ) : st === "untested" ? (
        <section><p className="dim">Not assessed in the inspection run.</p></section>
      ) : null}
      {mode && (
        <section>
          <h4>How it fails</h4>
          <p>{mode.mechanism}.</p>
        </section>
      )}
      {comp && (
        <section>
          <h4>Why it matters</h4>
          <p>{comp.why}</p>
        </section>
      )}
      {f?.recommended_action && (
        <section className="action">
          <h4>Recommended check or fix</h4>
          <p>{f.recommended_action}</p>
        </section>
      )}
      {(mode ?? comp)?.detections?.length ? (
        <section>
          <h4>How to detect it</h4>
          <ul className="detect">
            {(mode ?? comp)!.detections.slice(0, 4).map((d, i) => (
              <li key={i}><span className="mono">{DETECTION[d.code] ?? d.code}</span>{d.detail}</li>
            ))}
          </ul>
        </section>
      ) : null}
      {ev.length > 0 && onEvidence && (
        <section>
          <h4>Evidence</h4>
          <div className="thumbs">
            {ev.map((e) => (
              <button key={e.id} className="thumb" onClick={() => onEvidence(e.id)} aria-label={`Open evidence photo for ${id}`}>
                <img src={e.image} alt="" loading="lazy" />
              </button>
            ))}
          </div>
        </section>
      )}
      {rel.length > 0 && (
        <section>
          <h4>{comp ? "Fed by" : "Connected through system chains"}</h4>
          <div className="chips">
            {rel.map((r) => (
              <button key={r} className={`chip st-${statusOf(data, r)}`} onClick={() => onSelect(r)}>
                <i />{r}
              </button>
            ))}
          </div>
        </section>
      )}
      <p className="source">Assessed by vision models from photos in run {data.run.run_id}. Not yet reviewed by an engineer.</p>
    </div>
  );
}

export function EvidenceView({ ev, data }: { ev: Evidence; data: FailureData }) {
  const [active, setActive] = useState(0);
  const f = findingsFor(data, ev.mode)[0];
  const mode = data.modes.find((m) => m.id === ev.mode);
  return (
    <div className="evidence">
      <figure className="ev-figure">
        <div className="ev-img" style={{ aspectRatio: `${ev.width} / ${ev.height}` }}>
          <img src={ev.image} alt={`Inspection photo for ${ev.mode}: ${ev.caption}`} />
          <svg viewBox="0 0 1 1" preserveAspectRatio="none" aria-hidden>
            {ev.callouts.map((c, i) => (
              <rect key={i} x={c.box[0]} y={c.box[1]} width={c.box[2] - c.box[0]} height={c.box[3] - c.box[1]}
                className={`ev-box role-${c.role} ${i === active ? "on" : ""}`} vectorEffect="non-scaling-stroke" />
            ))}
          </svg>
          {ev.callouts.map((c, i) => (
            <button key={i} className={`ev-pin role-${c.role} ${i === active ? "on" : ""}`}
              style={{ left: `${c.box[0] * 100}%`, top: `${c.box[1] * 100}%` }} onClick={() => setActive(i)} aria-label={`Callout ${i + 1}: ${c.label}`}>
              {i + 1}
            </button>
          ))}
        </div>
        <figcaption className="mono dim">Phone photo {ev.photo.replace(".jpg", "")} · cropped to the model&apos;s callouts</figcaption>
      </figure>
      <div className="ev-text">
        <div className="detail-head">
          <span className="mono dim">{ev.mode} · {f?.parts.join(", ")}</span>
          <h3>{mode?.title}</h3>
          {f && <StatusPill status={f.status} />}
        </div>
        <ol className="callouts">
          {ev.callouts.map((c, i) => (
            <li key={i} className={i === active ? "on" : ""}>
              <button onClick={() => setActive(i)}>
                <span className="num">{i + 1}</span>
                <span><strong>{c.label}</strong><span className="dim">{c.detail}</span></span>
              </button>
            </li>
          ))}
        </ol>
        {f && (
          <div className="ev-meta">
            <div><span className="mono dim">Time to failure</span>{ttfShort(f.time_to_failure_estimate)}</div>
            <div><span className="mono dim">Confidence</span>{f.confidence}</div>
            <div className="wide"><span className="mono dim">Recommended</span>{f.recommended_action}</div>
          </div>
        )}
      </div>
    </div>
  );
}
