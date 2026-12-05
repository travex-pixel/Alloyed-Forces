"""Build the Antioch segment: "Graceful degradation, verified in simulation" (about 45 seconds).

Usage:
    uv run python video/make_antioch.py --sweep outputs/<sweep_run> --hero outputs/<hero_run> \\
        --injured outputs/<injured_pipe_run> --healthy outputs/<healthy_pipe_run>

Story: a hardware fault normally takes the robot out of commission. We inject the fault
into the twin, show the nominal grasp failing, roll out 36 candidates, fit the motion's
parameters to the ones that scored, and verify the fit in one more rollout.

Every count and verdict on screen is read from the runs' JSON files.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import make_sample as ms
from make_sample import (
    ACCENT,
    FPS,
    GREEN,
    INK,
    PAPER,
    RED,
    SOFT,
    H,
    W,
    appear,
    clamp,
    clip_frame,
    ease,
    font,
    rgba,
    text,
)

T_STOP, T_FAULT, T_NOMINAL, T_WALL, T_FIT, T_HERO, T_END, T_TOTAL = (
    0.0,
    4.0,
    8.5,
    13.0,
    25.0,
    29.5,
    39.5,
    46.0,
)
COLS, ROWS = 6, 6
CELL_W, CELL_H, GAP = 262, 147, 8
GRID_X, GRID_Y = 44, 116
CELL_CROP = (0.50, 0.52, 0.84)
CHART = (300, 190, 1320, 900)  # left, top, right, bottom of the dial chart
PANEL = (17, 23, 31)
AMBER = (255, 190, 70)


def mono(d, xy, s, size, color, alpha=1.0, anchor="la"):
    d.text(xy, s, font=font("mono", size), fill=rgba(color, alpha), anchor=anchor)


def status_tag(d, cy, label, color, a, sub=None):
    """The fleet status line that opens and closes the segment."""
    if a <= 0:
        return
    f = font("mono", 46)
    w = d.textlength(label, font=f) + 150
    s = 1.0 + 0.12 * (1 - a)
    x0, x1 = W / 2 - w * s / 2, W / 2 + w * s / 2
    d.rounded_rectangle([x0, cy - 62 * s, x1, cy + 62 * s], radius=14, fill=(10, 13, 17, int(235 * a)))
    d.rounded_rectangle([x0, cy - 62 * s, x1, cy + 62 * s], radius=14, outline=rgba(color, a), width=5)
    d.ellipse([x0 + 40, cy - 16, x0 + 72, cy + 16], fill=rgba(color, a))
    d.text((x0 + 100, cy), label, font=f, fill=rgba(color, a), anchor="lm")
    if sub:
        text(d, (W / 2, cy + 130), sub, "medium", 44, SOFT, a, anchor="mm")


def header(frame, d, ctx, step, label):
    ms.chip(frame, d, step, label, 1.0)
    ms.antioch_badge(frame, d, ctx["logos"])


def caption(d, t, line, sub=None, at=0.3):
    a = appear(t, at)
    text(d, (W / 2, 952), line, "bold", 56, PAPER, a, anchor="mm", rise=a)
    if sub:
        mono(d, (W / 2, 1022), sub, 28, SOFT, appear(t, at + 0.7), anchor="mm")


# ---------------------------------------------------------------- scenes


def scene_stop(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    status_tag(d, 440, "SO-101 · GRIPPER FAULT · OUT OF COMMISSION", RED, appear(t, 0.15, 0.3))
    a = appear(t, 1.1)
    text(d, (W / 2, 640), "Normally, a hardware fault takes", "bold", 64, PAPER, a, anchor="mm", rise=a)
    text(d, (W / 2, 722), "the robot out of commission.", "bold", 64, PAPER, a, anchor="mm", rise=a)
    return frame


def scene_fault(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    header(frame, d, ctx, "01", "INJECT")
    hold = ctx["jaw_hold_s"]
    shown = min(t * 1.25, hold)
    for x, title, color, clip in (
        (ms.PANEL_X[0], "HEALTHY TWIN", GREEN, ctx["jaw_healthy"]),
        (ms.PANEL_X[1], "FAULTED TWIN", ACCENT, ctx["jaw_injured"]),
    ):
        ms.panel(frame, d, ctx, clip_frame(clip, shown), x, title, color)
    a = appear(t, hold / 1.25 + 0.1, 0.3)
    if a > 0:
        cx, cy = ms.PANEL_X[1] + ms.SHORT_TIP[0], ms.PANEL_Y + ms.SHORT_TIP[1]
        r = 58 + 26 * (1 - a)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(ACCENT, a), width=7)
        d.rounded_rectangle(
            [cx - 190, cy + r + 44, cx + 110, cy + r + 112], radius=12, fill=(15, 19, 24, int(225 * a))
        )
        mono(d, (cx - 40, cy + r + 78), "jaw: -10 mm", 36, ACCENT, a, anchor="mm")
    caption(
        d,
        t,
        "Fault injected into the twin: moving jaw, −10 mm.",
        "same robot model · same controller · one changed part",
    )
    return frame


def scene_nominal(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    header(frame, d, ctx, "02", "TEST")
    dur = T_WALL - T_NOMINAL
    injured, healthy = ctx["pinch_injured"], ctx["pinch_healthy"]
    speed = max(1.0, (len(injured["clip"]) / FPS) / (dur - 0.8))
    verdict_t = ms.phase_time(injured["samples"], ("lift",), speed, after=0.8) or dur * 0.7
    a = appear(t, verdict_t, 0.25)
    for x, title, color, side in (
        (ms.PANEL_X[0], "HEALTHY TWIN", GREEN, healthy),
        (ms.PANEL_X[1], "FAULTED TWIN", ACCENT, injured),
    ):
        ms.panel(frame, d, ctx, clip_frame(side["clip"], t, speed), x, title, color)
        ok = side["result"]["lifted"]
        ms.stamp(
            d,
            x + ms.PANEL_W / 2,
            ms.PANEL_Y + ms.PANEL_H - 96,
            "PASS" if ok else "FAIL",
            GREEN if ok else RED,
            a,
            width=320,
        )
    caption(d, t, "The nominal grasp fails on the faulted twin.", "same grasp · same grip torque limit")
    return frame


def cell_xy(i):
    return GRID_X + (i % COLS) * (CELL_W + GAP), GRID_Y + (i // COLS) * (CELL_H + GAP)


def cell_times(i, cand):
    start = 0.5 + 0.07 * i
    return start, start + len(cand["clip"]) / FPS  # clips are recorded at half rate, so this plays at 2x


def draw_cell(frame, d, ctx, cand, i, t, x, y, w, h, alpha=1.0):
    start, end = cell_times(i, cand)
    img = Image.fromarray(clip_frame(cand["clip"], max(0.0, t - start)))
    if (w, h) != (CELL_W, CELL_H):
        img = img.resize((max(2, int(w)), max(2, int(h))), Image.BILINEAR)
        mask = ms.rounded_mask(img.size, 8)
    else:
        mask = ctx["cell_mask"]
    done = appear(t, end, 0.25)
    ok = cand["delivered"]
    if done > 0 and not ok:
        img = Image.blend(img, Image.new("RGB", img.size, INK), 0.55 * done)
    if alpha < 1:
        mask = mask.point(lambda v: int(v * alpha))
    frame.paste(img, (int(x), int(y)), mask)
    color = GREEN if ok else RED
    if done > 0:
        d.rounded_rectangle(
            [x, y, x + w, y + h], radius=10, outline=rgba(color, done * alpha), width=4 if ok else 2
        )
        if w > 120:
            mono(d, (x + w - 10, y + h - 8), "PASS" if ok else "FAIL", 22, color, done * alpha, anchor="rd")
    if w > 120:
        mono(d, (x + 8, y + 6), f"{i + 1:02d}", 20, PAPER, 0.85 * alpha)


def side_panel(d, ctx, t, a=1.0):
    cands = ctx["cands"]
    finished = [c for i, c in enumerate(cands) if t >= cell_times(i, c)[1]]
    passed = sum(1 for c in finished if c["delivered"])
    x = GRID_X + COLS * (CELL_W + GAP) + 26
    d.rounded_rectangle(
        [x, GRID_Y, W - 44, GRID_Y + ROWS * (CELL_H + GAP) - GAP], radius=14, fill=rgba(PANEL, a)
    )
    rows = [
        ("ROLLOUTS", f"{len(finished):02d}/{len(cands)}", PAPER),
        ("PASS", f"{passed:02d}", GREEN),
        ("FAIL", f"{len(finished) - passed:02d}", RED),
    ]
    y = GRID_Y + 34
    for label, value, color in rows:
        mono(d, (x + 24, y), label, 24, SOFT, a)
        mono(d, (x + 24, y + 38), value, 62, color, a)
        y += 150
    mono(d, (x + 24, y + 10), "PASS IF", 24, SOFT, a)
    mono(d, (x + 24, y + 46), "pipe in", 26, PAPER, a)
    mono(d, (x + 24, y + 80), "the bin", 26, PAPER, a)
    mono(d, (x + 24, y + 150), "4 DIALS", 24, SOFT, a)
    for k, name in enumerate(("angle", "reach", "clamp", "tilt")):
        mono(d, (x + 24, y + 186 + 34 * k), name, 26, PAPER, a)


def scene_wall(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    header(frame, d, ctx, "03", "ROLL OUT")
    line = f"{len(ctx['cands'])} rollouts on the faulted twin. Every one is labelled data."
    text(d, (350, 68), line, "bold", 36, PAPER, appear(t, 0.2), anchor="lm")
    for i, cand in enumerate(ctx["cands"]):
        x, y = cell_xy(i)
        draw_cell(frame, d, ctx, cand, i, t, x, y, CELL_W, CELL_H, appear(t, 0.1 + 0.02 * i, 0.3))
    side_panel(d, ctx, t)
    note = "runs executed one at a time on Antioch, replayed side by side at 2x"
    mono(d, (GRID_X, H - 20), note, 20, SOFT, 0.8, anchor="lm")
    return frame


def chart_xy(ctx, cand):
    lo, hi = ctx["low"], ctx["high"]
    u = (cand["theta_deg"] - lo[0]) / (hi[0] - lo[0])
    v = (cand["deep_m"] - lo[1]) / (hi[1] - lo[1])
    return CHART[0] + u * (CHART[2] - CHART[0]), CHART[3] - v * (CHART[3] - CHART[1])


def draw_chart(d, ctx, a):
    x0, y0, x1, y1 = CHART
    d.rounded_rectangle([x0 - 40, y0 - 40, x1 + 40, y1 + 40], radius=16, fill=rgba(PANEL, a))
    for k in range(5):
        gx = x0 + (x1 - x0) * k / 4
        gy = y0 + (y1 - y0) * k / 4
        d.line([(gx, y0), (gx, y1)], fill=rgba((44, 54, 68), a), width=2)
        d.line([(x0, gy), (x1, gy)], fill=rgba((44, 54, 68), a), width=2)
    lo, hi = ctx["low"], ctx["high"]
    mono(d, (x0, y1 + 62), f"{lo[0]:.0f}° from above", 24, SOFT, a, anchor="lm")
    mono(d, (x1, y1 + 62), f"{hi[0]:.0f}° from the side", 24, SOFT, a, anchor="rm")
    mono(d, ((x0 + x1) / 2, y1 + 62), "APPROACH ANGLE", 24, PAPER, a, anchor="mm")
    mono(d, (x0 - 56, y1), f"{lo[1] * 1000:.0f} mm", 24, SOFT, a, anchor="rm")
    mono(d, (x0 - 56, y0), f"{hi[1] * 1000:.0f} mm", 24, SOFT, a, anchor="rm")
    mono(d, (x0 - 56, (y0 + y1) / 2), "REACH", 24, PAPER, a, anchor="rm")


def scene_fit(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    header(frame, d, ctx, "04", "FIT")
    move = ease(t / 1.1)
    draw_chart(d, ctx, appear(t, 0.2, 0.6))
    big = 10.0  # a time after every cell has finished, so each shows its verdict
    for i, cand in enumerate(ctx["cands"]):
        gx, gy = cell_xy(i)
        cx, cy = chart_xy(ctx, cand)
        w = CELL_W + (22 - CELL_W) * move
        h = CELL_H + (22 - CELL_H) * move
        x = gx + (cx - w / 2 - gx) * move
        y = gy + (cy - h / 2 - gy) * move
        if move < 0.85:
            draw_cell(frame, d, ctx, cand, i, big, x, y, w, h)
        else:
            lifted = cand["score"] >= 0.5
            color = GREEN if cand["delivered"] else AMBER if lifted else RED
            r = 15 if cand["delivered"] else 12 if lifted else 8
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(color, 1.0 if lifted else 0.7))
    policy = ctx["policy"]
    a = appear(t, 1.5, 0.5)
    if a > 0:  # the fitted policy: mean of the passing rollouts, one standard deviation around it
        mean = {"theta_deg": policy["mean"][0], "deep_m": policy["mean"][1]}
        mx, my = chart_xy(ctx, mean)
        lo, hi = ctx["low"], ctx["high"]
        sx = policy["std"][0] / (hi[0] - lo[0]) * (CHART[2] - CHART[0])
        sy = policy["std"][1] / (hi[1] - lo[1]) * (CHART[3] - CHART[1])
        grow = 3.0 - 2.0 * a
        d.ellipse(
            [mx - sx * grow, my - sy * grow, mx + sx * grow, my + sy * grow], outline=rgba(ACCENT, a), width=5
        )
        d.line([(mx - 22, my), (mx + 22, my)], fill=rgba(ACCENT, a), width=6)
        d.line([(mx, my - 22), (mx, my + 22)], fill=rgba(ACCENT, a), width=6)
        ctx["policy_xy"] = (mx, my)
    x = CHART[2] + 90
    a = appear(t, 0.6)
    text(d, (x, 250), "Fit the motion", "bold", 58, PAPER, a, rise=a)
    text(d, (x, 322), "to what worked.", "bold", 58, ACCENT, a, rise=a)
    a = appear(t, 1.7)
    cands = ctx["cands"]
    passed = sum(1 for c in cands if c["delivered"])
    lifted = sum(1 for c in cands if c["score"] >= 0.5 and not c["delivered"])
    mono(d, (x, 430), f"delivered  {passed}/{len(cands)}", 30, GREEN, a)
    mono(d, (x, 474), f"lifted     {lifted}/{len(cands)}", 30, AMBER, a)
    mono(d, (x, 518), "update     reward-weighted", 30, PAPER, a)
    names = ("angle", "reach", "clamp", "tilt ")
    units = ("deg", "mm", "rad", "deg")
    scale = (1, 1000, 1, 1)
    for k in range(4):
        value = policy["mean"][k] * scale[k]
        mono(
            d,
            (x, 590 + 46 * k),
            f"{names[k]}    {value:6.2f} {units[k]}",
            30,
            PAPER,
            appear(t, 2.0 + 0.15 * k),
        )
    return frame


def scene_hero(t, ctx):
    dur = T_END - T_HERO
    hero = ctx["hero"]
    speed = max(1.0, (len(hero["clip"]) / FPS) / (dur - 1.4))
    frame = Image.fromarray(clip_frame(hero["clip"], max(0.0, t - 0.5), speed))
    frame.paste(ctx["shade"], (0, 0), ctx["shade"])
    d = ImageDraw.Draw(frame, "RGBA")
    ms.antioch_badge(frame, d, ctx["logos"])
    ms.hud(d, t - 0.5)
    x0, y0, x1, _ = ctx["bin_box"]
    a = appear(t, 1.2)
    if a > 0:
        cx, top = (x0 + x1) / 2, y0 - 96
        d.line([(cx, top + 56), (cx, y0 + 26)], fill=rgba(PAPER, 0.9 * a), width=4)
        d.rounded_rectangle([cx - 122, top, cx + 122, top + 58], radius=8, fill=rgba((214, 28, 28), a))
        text(d, (cx, top + 29), "HAZARD", "xbold", 38, PAPER, a, anchor="mm", tracking=6)
    a = appear(t, 0.8)
    n = len(ctx["cands"]) + 1
    text(d, (96, H - 250), "A recovery for a new failure mode.", "bold", 72, PAPER, a, rise=a)
    mono(
        d,
        (100, H - 132),
        f"rollout {n} · fitted parameters · never seen in the first {n - 1}",
        30,
        SOFT,
        appear(t, 1.6),
    )
    result = hero["result"]
    samples = hero["samples"]
    landed = [s["t"] for s in samples if s["phase"] in ("release", "retreat") and s["cube"][2] < 0.05]
    land_t = (landed[0] - samples[0]["t"]) / speed + 0.9 if landed else dur - 1.6
    if result["delivered"]:
        ms.stamp(d, W - 300, H - 112, "DELIVERED", GREEN, appear(t, land_t, 0.25))
    else:
        ms.stamp(d, W - 370, H - 112, "NOT DELIVERED", RED, appear(t, dur - 1.6, 0.25), width=640)
    return frame


def scene_end(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    flip = appear(t, 1.3, 0.3)
    ok = ctx["hero"]["result"]["delivered"]
    if flip < 1:
        status_tag(
            d, 330, "SO-101 · GRIPPER FAULT · OUT OF COMMISSION", RED, (1 - flip) * appear(t, 0.1, 0.2)
        )
    if flip > 0 and ok:
        status_tag(d, 330, "SO-101 · DEGRADED MODE · RECOVERY VERIFIED IN SIM", GREEN, flip)
    elif flip > 0:
        status_tag(d, 330, "SO-101 · GRIPPER FAULT · STILL OUT OF COMMISSION", RED, flip)
    n = len(ctx["cands"]) + 1
    a = appear(t, 2.0)
    text(
        d,
        (W / 2, 560),
        f"{n} simulated rollouts. 0 hardware trials.",
        "xbold",
        84,
        PAPER,
        a,
        anchor="mm",
        rise=a,
    )
    a = appear(t, 2.6)
    text(
        d,
        (W / 2, 670),
        "Next: train a policy on this data, then validate on the real arm.",
        "medium",
        46,
        SOFT,
        a,
        anchor="mm",
        rise=a,
    )
    a = appear(t, 3.2)
    logos = ctx["logos"]
    f = font("medium", 34)
    parts = [("Rolled out on", logos["antioch_big"]), ("Case filed in", logos["alloy_big"])]
    widths = [d.textlength(s, font=f) + 22 + logo.width for s, logo in parts]
    x = W / 2 - (sum(widths) + 120) / 2
    for (s, logo), w in zip(parts, widths):
        text(d, (x, 880), s, "medium", 34, SOFT, a, anchor="lm")
        ms.paste(frame, logo, (x + d.textlength(s, font=f) + 22, 880 - logo.height / 2), a)
        x += w + 120
    return frame


SCENES = [
    (T_STOP, scene_stop),
    (T_FAULT, scene_fault),
    (T_NOMINAL, scene_nominal),
    (T_WALL, scene_wall),
    (T_FIT, scene_fit),
    (T_HERO, scene_hero),
    (T_END, scene_end),
]


def render(t, ctx):
    index = max(i for i, (start, _) in enumerate(SCENES) if t >= start)
    start, fn = SCENES[index]
    since = t - start
    frame = fn(since, ctx)
    if fn is scene_hero and since < 0.5:  # push in on the fitted policy's mark, then cut to its rollout
        prev = scene_fit(T_HERO - T_FIT, ctx)
        mx, my = ctx.get("policy_xy", (W / 2, H / 2))
        z = 1 + 9 * ease(since / 0.5) ** 2
        box = (mx - W / (2 * z) * (mx / (W / 2)), my - H / (2 * z) * (my / (H / 2)))
        box = (clamp(box[0], 0, W - W / z), clamp(box[1], 0, H - H / z))
        zoomed = prev.resize((W, H), Image.BILINEAR, box=(box[0], box[1], box[0] + W / z, box[1] + H / z))
        frame = Image.blend(zoomed, frame, clamp((since - 0.3) / 0.2))
    elif index > 0 and since < 0.2 and fn is not scene_fit:
        frame = Image.blend(Image.new("RGB", (W, H), INK), frame, since / 0.2)
    if t > T_TOTAL - 0.5:
        frame = Image.blend(frame, Image.new("RGB", (W, H), INK), clamp((t - (T_TOTAL - 0.5)) / 0.5))
    return frame


# ---------------------------------------------------------------- inputs


def load(args) -> dict:
    ctx = ms.load_run(args.injured, args.healthy)
    if "pinch_healthy" not in ctx:
        sys.exit("the healthy run's pinch did not lift the pipe, so there is no fair control to show")
    sweep = json.loads(ms.find(args.sweep, "sweep.json").read_text())
    ctx["low"], ctx["high"] = sweep["low"], sweep["high"]
    ctx["cands"] = [
        {
            **row,
            "clip": ms.load_clip(
                ms.find(args.sweep, f"sweep_{row['index']:02d}.mp4"), (CELL_W, CELL_H), crop=CELL_CROP
            ),
        }
        for row in sweep["rows"]
    ]
    sys.path.insert(0, str(Path(__file__).parent.parent / "sim"))
    from fit_policy import fit

    ctx["policy"] = fit(sweep)
    hero = json.loads(ms.find(args.hero, "sweep_hero.json").read_text())
    clip = ms.load_clip(ms.find(args.hero, "sweep_hero.mp4"), (W, H))
    ctx["hero"] = {"clip": clip, "samples": hero["samples"], "result": hero["result"]}
    ran = [hero["result"][k] for k in sweep["dials"]]
    if not np.allclose(ran, ctx["policy"]["mean"], rtol=0.02, atol=1e-3):
        sys.exit(f"the hero run used {ran}, but the policy fitted to this sweep is {ctx['policy']['mean']}")
    ctx["bin_box"] = ms.red_box(clip[0])
    ctx["shade"] = ms.vertical_shade()
    ctx["panel_mask"] = ms.rounded_mask((ms.PANEL_W, ms.PANEL_H), 18)
    ctx["cell_mask"] = ms.rounded_mask((CELL_W, CELL_H), 10)
    ctx["logos"] = {
        "antioch": ms.load_logo(args.logos / "antioch_white.png", 30),
        "antioch_big": ms.load_logo(args.logos / "antioch_white.png", 46),
        "alloy_big": ms.load_logo(args.logos / "alloy_white.png", 70),
    }
    return ctx


def build_audio(engine: Path, ctx: dict, out: Path) -> bool:
    sys.path.insert(0, str(engine))
    try:
        from pipeline import audio
    except ImportError as error:
        print(f"audio engine not usable ({error}); building a silent video")
        return False
    timeline = [
        {"start": T_STOP, "end": T_FAULT, "music_cue": "unease"},
        {"start": T_FAULT, "end": T_WALL, "music_cue": "tension-rise"},
        {"start": T_WALL, "end": T_FIT, "music_cue": "tension-peak"},
        {"start": T_FIT, "end": T_END, "music_cue": "playful"},
        {"start": T_END, "end": T_TOTAL, "music_cue": "revelation"},
    ]
    music = audio.compose(timeline, T_TOTAL, seed=23, bpm=112, key_semi=-3)
    events = [(0.15, "thud", 1.0), (0.15, "sting", 0.6), (T_FAULT, "whoosh", 0.6), (T_NOMINAL, "whoosh", 0.5)]
    events += [
        (T_WALL, "whoosh", 0.7),
        (T_FIT, "whoosh", 0.7),
        (T_FIT + 1.5, "chime", 0.7),
        (T_HERO, "thud", 0.9),
    ]
    events += [(T_END + 0.1, "thud", 0.7), (T_END + 1.3, "chime", 1.0), (T_END + 2.0, "thud", 0.8)]
    for i, cand in enumerate(ctx["cands"]):
        end = cell_times(i, cand)[1]
        events.append(
            (T_WALL + end, "chime" if cand["delivered"] else "tick", 0.5 if cand["delivered"] else 0.3)
        )
    events += [(T_HERO + 0.5 + 0.11 * i, "tick", 0.3) for i in range(12)]
    stereo = audio.mix(T_TOTAL, [], music, sorted(events), seed=23, music_db=-9.0, sfx_db=-9.0)
    audio.write_wav(out, stereo)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--sweep", type=Path, required=True, help="downloaded jaw_outcome run with task=sweep"
    )
    parser.add_argument(
        "--hero", type=Path, required=True, help="downloaded run of the fitted policy (c_theta set)"
    )
    parser.add_argument("--injured", type=Path, required=True, help="downloaded task=pipe run, jaw=sheared")
    parser.add_argument("--healthy", type=Path, required=True, help="downloaded task=pipe run, jaw=intact")
    parser.add_argument("--logos", type=Path, default=ms.ASSETS)
    parser.add_argument("--out", type=Path, default=Path("outputs/antioch_segment.mp4"))
    parser.add_argument("--audio-engine", type=Path, help="folder containing pipeline/audio.py")
    parser.add_argument("--stills", type=float, nargs="*", help="write PNG stills at these times instead")
    args = parser.parse_args()
    ctx = load(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.stills is not None:
        scene_fit(T_HERO - T_FIT, ctx)  # sets the zoom target
        for t in args.stills:
            path = args.out.with_name(f"{args.out.stem}_{t:05.1f}.png")
            render(t, ctx).save(path)
            print(path)
        return
    wav = args.out.with_suffix(".wav")
    has_audio = bool(args.audio_engine) and build_audio(args.audio_engine, ctx, wav)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}"]
    cmd += ["-r", str(FPS), "-i", "-"]
    if has_audio:
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"]
    cmd += ["-movflags", "+faststart", str(args.out)]
    encoder = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(T_TOTAL * FPS)
    for n in range(total):
        encoder.stdin.write(render(n / FPS, ctx).tobytes())
        if n % 150 == 0:
            print(f"frame {n}/{total}", flush=True)
    encoder.stdin.close()
    if encoder.wait() != 0:
        sys.exit("ffmpeg failed")
    if has_audio:
        wav.unlink(missing_ok=True)
    print(args.out)


if __name__ == "__main__":
    main()
