"""Build the 40 second "outcome" video from jaw_outcome pipe runs on Antioch.

Usage:
    uv run antioch scenario run jaw_outcome --set jaw=sheared --set task=pipe --set width=1920 --set height=1080
    uv run antioch scenario run jaw_outcome --set jaw=intact --set task=pipe --set width=1920 --set height=1080
    uv run antioch scenario download <run_id> --output outputs/<run_id>
    uv run python video/make_sample.py --run outputs/<injured_run> --healthy outputs/<healthy_run>

Story: the photo of the cracked jaw, the twin with the same injury beside a healthy twin,
the pinch on a steel pipe, then the hook-and-cradle recovery into the HAZARD bin.

Every verdict on screen (pinch failed, delivered) is read from the runs' outcome.json;
nothing is stamped unless the simulation measured it. Music and sound effects are optional:
pass --audio-engine with the path to a folder containing pipeline/audio.py.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
INK = (15, 19, 24)
INK2 = (26, 32, 41)
PAPER = (243, 239, 230)
ACCENT = (255, 122, 26)
SOFT = (185, 192, 204)
RED = (255, 84, 84)
GREEN = (72, 222, 140)
LINE = (42, 50, 62)

ASSETS = Path(__file__).parent / "assets"
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
FONTS = {
    "xbold": "InterDisplay-ExtraBold.otf",
    "bold": "InterDisplay-Bold.otf",
    "semi": "Inter-SemiBold.otf",
    "medium": "Inter-Medium.otf",
}
MONO = Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
HUD_LINE = "[!] JAW FRACTURE DETECTED -> SWITCHING TO NON-PREHENSILE CRADLE"

# Side-by-side panels (healthy twin left, injured twin right).
PANEL_W, PANEL_H, PANEL_Y = 904, 690, 196
PANEL_X = (48, 968)
JAW_CROP = (0.47, 0.44, 0.615)  # part of the close-up frame shown in a panel: centre x, centre y, width
PINCH_CROP = (0.36, 0.53, 0.58)
SHORT_TIP = (648, 404)  # where the injured jaw's missing tip sits in its panel, jaws closed

# Scene boundaries in seconds.
T_PHOTO, T_TWIN_CARD, T_COMPARE, T_PINCH, T_CRADLE, T_END, T_TOTAL = 0.0, 8.5, 11.0, 16.5, 22.5, 34.0, 40.0
CRACK_AT = 4.4  # when "its jaw is cracked" lands in the photo scene


@cache
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    path = MONO if kind == "mono" else FONT_DIR / FONTS[kind]
    if not path.exists():
        path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    return ImageFont.truetype(str(path), size)


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def ease(x: float) -> float:
    x = clamp(x)
    return 1 - (1 - x) ** 3


def appear(t: float, start: float, dur: float = 0.45) -> float:
    return ease((t - start) / dur)


def rgba(color, alpha: float):
    return (*color, int(255 * clamp(alpha)))


def text(d, xy, s, kind, size, color, alpha=1.0, anchor="la", rise=0.0, tracking=0):
    """Draw text with opacity; `rise` (0..1 progress) slides it up into place."""
    if alpha <= 0:
        return
    x, y = xy
    y += (1 - rise) * 28 if rise else 0
    f = font(kind, size)
    if tracking:
        widths = [d.textlength(ch, font=f) + tracking for ch in s]
        total = sum(widths) - tracking
        if anchor[0] == "m":
            x -= total / 2
        elif anchor[0] == "r":
            x -= total
        for ch, w in zip(s, widths):
            d.text((x, y), ch, font=f, fill=rgba(color, alpha), anchor="l" + anchor[1])
            x += w
        return
    d.text((x, y), s, font=f, fill=rgba(color, alpha), anchor=anchor)


def paste(frame, img, xy, alpha=1.0):
    if alpha <= 0:
        return
    mask = img.getchannel("A")
    if alpha < 1:
        mask = mask.point(lambda v: int(v * alpha))
    frame.paste(img, (int(xy[0]), int(xy[1])), mask)


def load_logo(path: Path, height: int) -> Image.Image:
    img = Image.open(path).convert("RGBA")
    return img.resize((round(img.width * height / img.height), height), Image.LANCZOS)


def load_clip(
    path: Path, size: tuple[int, int], crop: tuple[float, float, float] | None = None
) -> np.ndarray:
    """Decode a clip to RGB frames scaled to cover `size`; `crop` = (centre x, centre y, width) as fractions."""
    w, h = size
    pre = ""
    if crop:
        cx, cy, cw = crop
        pre = f"crop=iw*{cw}:iw*{cw}*{h}/{w}:iw*{cx}-iw*{cw}/2:ih*{cy}-iw*{cw}*{h}/{w}/2,"
    cmd = ["ffmpeg", "-loglevel", "error", "-i", str(path)]
    cmd += ["-vf", f"{pre}scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def chip(frame, d, number: str, label: str, alpha=1.0, xy=(64, 52)):
    """Top-left step marker shared by every scene: number in accent, step name in paper."""
    x, y = xy
    text(d, (x, y), number, "bold", 30, ACCENT, alpha, tracking=3)
    text(d, (x + 62, y), label, "bold", 30, PAPER, alpha, tracking=5)


def antioch_badge(frame, d, logos, alpha=1.0, right=W - 64, y=50):
    logo = logos["antioch"]
    paste(frame, logo, (right - logo.width, y), alpha)
    text(
        d,
        (right - logo.width - 18, y + logo.height / 2 + 1),
        "Simulated on",
        "medium",
        26,
        SOFT,
        alpha,
        anchor="rm",
    )


def cross(d, cx, cy, r, color, alpha, width=12):
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=rgba(color, alpha), width=width)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=rgba(color, alpha), width=width)


def tick(d, cx, cy, r, color, alpha, width=12):
    pts = [(cx - r, cy + r * 0.05), (cx - r * 0.3, cy + r * 0.7), (cx + r, cy - r * 0.7)]
    d.line(pts, fill=rgba(color, alpha), width=width, joint="curve")


# ---------------------------------------------------------------- scenes


def scene_photo(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    photo = ctx["photo"]
    pw, ph = photo.size
    drift = 1.0 + 0.07 * (t / (T_TWIN_CARD - T_PHOTO))
    punch = 0.28 * ease((t - CRACK_AT) / 0.35) if t >= CRACK_AT else 0.0
    zoom = drift + punch
    focus = ease((t - CRACK_AT) / 0.35) if t >= CRACK_AT else 0.0
    cx = pw / 2 + (ctx["crack_xy"][0] - pw / 2) * focus
    cy = ph / 2 + (ctx["crack_xy"][1] - ph / 2) * focus
    cw, ch = pw / zoom, ph / zoom
    x0 = clamp(cx - cw / 2, 0, pw - cw)
    y0 = clamp(cy - ch / 2, 0, ph - ch)
    view = photo.resize((810, 1080), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    if t < CRACK_AT:  # before the reveal the photo sits back, slightly dimmed
        view = Image.blend(view, Image.new("RGB", view.size, INK), 0.35)
    frame.paste(view, (W - 810, 0), ctx["photo_mask"])
    d = ImageDraw.Draw(frame, "RGBA")
    flash = 1 - clamp((t - CRACK_AT) / 0.3) if t >= CRACK_AT else 0.0
    if flash > 0:
        d.rectangle([W - 810, 0, W, H], fill=(255, 255, 255, int(150 * flash)))
    chip(frame, d, "01", "SEE", appear(t, 0.1))
    a = appear(t, 0.4)
    text(d, (124, 190), "This robot", "xbold", 118, PAPER, a, rise=a)
    a = appear(t, 0.7)
    text(d, (124, 318), "has a secret.", "xbold", 118, PAPER, a, rise=a)
    a = appear(t, 2.5)
    text(d, (128, 520), "Its motors report nothing wrong.", "medium", 44, SOFT, a, rise=a)
    a = appear(t, CRACK_AT, 0.3)
    text(d, (128, 640), "But its jaw is", "bold", 84, PAPER, a, rise=a)
    w = d.textlength("But its jaw is ", font=font("bold", 84))
    text(d, (128 + w, 640), "cracked.", "bold", 84, ACCENT, a, rise=a)
    a = appear(t, 6.3)
    text(d, (128, 790), "A new one takes hours to print.", "medium", 44, SOFT, a, rise=a)
    return frame


def scene_twin_card(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    chip(frame, d, "02", "TWIN", appear(t, 0.0))
    a = appear(t, 0.1)
    text(d, (W / 2, 400), "So we gave its digital twin", "bold", 92, PAPER, a, anchor="mm", rise=a)
    a = appear(t, 0.5)
    text(d, (W / 2, 520), "the same injury.", "bold", 92, ACCENT, a, anchor="mm", rise=a)
    a = appear(t, 1.1)
    logo = ctx["logos"]["antioch_big"]
    label = "Simulated on"
    lw = d.textlength(label, font=font("medium", 36))
    total = lw + 24 + logo.width
    x = W / 2 - total / 2
    text(d, (x, 700), label, "medium", 36, SOFT, a, anchor="lm")
    paste(frame, logo, (x + lw + 24, 700 - logo.height / 2), a)
    return frame


def clip_frame(clip: np.ndarray, t: float, speed: float = 1.0) -> np.ndarray:
    return clip[min(len(clip) - 1, max(0, int(t * speed * FPS)))]


def stamp(d, cx, cy, label, color, a, width=520):
    """A verdict stamp that lands with a slight overshoot."""
    if a <= 0:
        return
    s = 1.0 + 0.25 * (1 - a)
    box_w, box_h = width * s, 120 * s
    d.rounded_rectangle(
        [cx - box_w / 2, cy - box_h / 2, cx + box_w / 2, cy + box_h / 2],
        radius=18,
        outline=rgba(color, a),
        width=8,
        fill=(15, 19, 24, int(190 * a)),
    )
    text(d, (cx, cy), label, "xbold", int(64 * s), color, a, anchor="mm", tracking=4)


def panel(frame, d, ctx, img, x, title, color, alpha=1.0):
    """One side of a split screen: a rounded sim view with a coloured title above it."""
    frame.paste(Image.fromarray(img), (x, PANEL_Y), ctx["panel_mask"])
    d.rounded_rectangle(
        [x, PANEL_Y, x + PANEL_W, PANEL_Y + PANEL_H], radius=18, outline=rgba(color, 0.9 * alpha), width=4
    )
    text(d, (x + 4, PANEL_Y - 30), title, "bold", 34, color, alpha, anchor="lm", tracking=5)


def hud(d, t, x=48, y=40):
    """Corner HUD: the fault line types itself out, the [!] marker blinks."""
    f = font("mono", 30)
    step = d.textlength("M", font=f)
    shown = HUD_LINE[: int(clamp(t / 1.3) * len(HUD_LINE))]
    if not shown:
        return
    box = [x, y, x + step * len(HUD_LINE) + 44, y + 62]
    d.rounded_rectangle(box, radius=8, fill=(10, 13, 17, 215), outline=rgba(ACCENT, 0.95), width=3)
    split = HUD_LINE.index("->")
    for i, ch in enumerate(shown):
        color = PAPER if i >= split else RED
        if i < 3 and int(t * 3) % 2 == 1:  # blink the [!]
            color = ACCENT
        d.text((x + 22 + i * step, y + 31), ch, font=f, fill=rgba(color, 1.0), anchor="lm")


def phase_time(samples, names, speed=1.0, after=0.0):
    """Seconds into the played clip at which the first of `names` phases begins."""
    hits = [s["t"] for s in samples if s.get("phase") in names]
    return (hits[0] - samples[0]["t"]) / speed + after if hits else None


def scene_compare(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    chip(frame, d, "02", "TWIN", 1.0)
    antioch_badge(frame, d, ctx["logos"])
    hold = ctx["jaw_hold_s"]  # stop on the frame where the jaws are closed
    shown = min(t, hold)
    sides = [("INJURED TWIN", ACCENT, ctx["jaw_injured"])]
    if ctx.get("jaw_healthy") is not None:
        sides.insert(0, ("HEALTHY TWIN", GREEN, ctx["jaw_healthy"]))
    xs = PANEL_X if len(sides) == 2 else ((W - PANEL_W) // 2,)
    for x, (title, color, clip) in zip(xs, sides):
        panel(frame, d, ctx, clip_frame(clip, shown), x, title, color)
    a = appear(t, hold + 0.1, 0.3)
    if a > 0:  # ring the gap where the tip used to be
        cx, cy = xs[-1] + SHORT_TIP[0], PANEL_Y + SHORT_TIP[1]
        r = 58 + 26 * (1 - a)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(ACCENT, a), width=7)
        label = "1 cm missing"
        half = d.textlength(label, font=font("bold", 44)) / 2 + 22
        lx, ly = cx - 40, cy + r + 78
        d.line([(cx, cy + r), (cx - 14, ly - 34)], fill=rgba(ACCENT, a), width=5)
        d.rounded_rectangle(
            [lx - half, ly - 34, lx + half, ly + 34], radius=12, fill=(15, 19, 24, int(225 * a))
        )
        text(d, (lx, ly), label, "bold", 44, ACCENT, a, anchor="mm")
    a = appear(t, 0.3)
    text(d, (W / 2, 952), "Same arm. One jaw is now 1 cm short.", "bold", 62, PAPER, a, anchor="mm", rise=a)
    a = appear(t, 1.2)
    text(
        d,
        (W / 2, 1022),
        "Modelled fault: the cracked jaw loses its tip.",
        "medium",
        34,
        SOFT,
        a,
        anchor="mm",
    )
    return frame


def scene_pinch(t, ctx):
    dur = T_CRADLE - T_PINCH
    injured, healthy = ctx["pinch_injured"], ctx.get("pinch_healthy")
    speed = max(1.0, (len(injured["clip"]) / FPS) / (dur - 0.9))
    verdict_t = phase_time(injured["samples"], ("lift",), speed, after=0.9) or dur * 0.7
    if healthy is not None:  # split screen: the same pinch on both twins
        frame = Image.new("RGB", (W, H), INK)
        d = ImageDraw.Draw(frame, "RGBA")
        chip(frame, d, "03", "TRY", 1.0)
        antioch_badge(frame, d, ctx["logos"])
        a = appear(t, verdict_t, 0.25)
        for x, title, color, side in (
            (PANEL_X[0], "HEALTHY TWIN", GREEN, healthy),
            (PANEL_X[1], "INJURED TWIN", ACCENT, injured),
        ):
            panel(frame, d, ctx, clip_frame(side["clip"], t, speed), x, title, color)
            ok = side["result"]["lifted"]
            stamp(
                d,
                x + PANEL_W / 2,
                PANEL_Y + PANEL_H - 96,
                "HOLDS" if ok else "SLIPS",
                GREEN if ok else RED,
                a,
                width=360,
            )
        a = appear(t, 0.3)
        text(d, (W / 2, 952), "Task: pick up the steel pipe.", "bold", 62, PAPER, a, anchor="mm", rise=a)
        text(
            d, (W / 2, 1022), "Same pinch, same grip force.", "medium", 34, SOFT, appear(t, 1.0), anchor="mm"
        )
        return frame
    frame = Image.fromarray(clip_frame(injured["clip"], t, speed))
    frame.paste(ctx["shade"], (0, 0), ctx["shade"])
    d = ImageDraw.Draw(frame, "RGBA")
    chip(frame, d, "03", "TRY", 1.0)
    antioch_badge(frame, d, ctx["logos"])
    a = appear(t, 0.3)
    text(d, (96, H - 236), "Task: pick up the steel pipe.", "bold", 76, PAPER, a, rise=a)
    failed = not injured["result"]["lifted"]
    a = appear(t, 1.2) * (1 - appear(t, verdict_t - 0.2, 0.2))
    text(d, (100, H - 118), "The usual way: pinch it from above.", "medium", 40, SOFT, a)
    a = appear(t, verdict_t, 0.25)
    if a > 0:
        line = "The short jaw cannot hold it." if failed else "The pinch held."
        text(d, (100, H - 118), line, "bold", 44, RED if failed else GREEN, a)
        stamp(d, W - 380, H - 150, "PINCH FAILED" if failed else "PINCH HELD", RED if failed else GREEN, a)
    return frame


CRADLE_STEPS = [
    (("approach", "slide"), "Slide the long finger under."),
    (("cradle", "raise"), "Cradle it against the short jaw."),
    (("carry", "lower"), "Carry it across."),
    (("release", "retreat"), "Drop it in the HAZARD bin."),
]


def scene_cradle(t, ctx):
    dur = T_END - T_CRADLE
    cradle = ctx["cradle"]
    speed = max(1.0, (len(cradle["clip"]) / FPS) / (dur - 1.2))
    frame = Image.fromarray(clip_frame(cradle["clip"], t, speed))
    frame.paste(ctx["shade"], (0, 0), ctx["shade"])
    d = ImageDraw.Draw(frame, "RGBA")
    antioch_badge(frame, d, ctx["logos"])
    hud(d, t - 0.2)
    # HAZARD tag, pinned above the red bin
    x0, y0, x1, _ = ctx["bin_box"]
    a = appear(t, 0.9)
    if a > 0:
        cx, top = (x0 + x1) / 2, y0 - 96
        d.line([(cx, top + 56), (cx, y0 + 26)], fill=rgba(PAPER, 0.9 * a), width=4)
        d.rounded_rectangle([cx - 122, top, cx + 122, top + 58], radius=8, fill=rgba((214, 28, 28), a))
        text(d, (cx, top + 29), "HAZARD", "xbold", 38, PAPER, a, anchor="mm", tracking=6)
    # step captions follow the phases recorded in the run's telemetry
    starts = [phase_time(cradle["samples"], names, speed) for names, _ in CRADLE_STEPS]
    for i, (_, line) in enumerate(CRADLE_STEPS):
        if starts[i] is None:
            continue
        later = [s for s in starts[i + 1 :] if s is not None]
        a = appear(t, starts[i] + 0.1, 0.3) * (1 - appear(t, (later[0] if later else dur) - 0.15, 0.2))
        text(d, (96, H - 250), f"{i + 1}", "xbold", 76, ACCENT, a)
        text(d, (166, H - 250), line, "bold", 76, PAPER, a)
    text(
        d,
        (100, H - 126),
        "Hook and cradle: no pinch needed.",
        "medium",
        40,
        SOFT,
        appear(t, 1.6),
    )
    if cradle["result"]["in_bin"]:
        landed = [
            s["t"] for s in cradle["samples"] if s["phase"] in ("release", "retreat") and s["cube"][2] < 0.05
        ]
        land_t = (landed[0] - cradle["samples"][0]["t"]) / speed + 0.4 if landed else dur - 1.5
        stamp(d, W - 380, H - 150, "DELIVERED", GREEN, appear(t, land_t, 0.25))
    return frame


def scene_end(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    pinch_failed = not ctx["pinch_injured"]["result"]["lifted"]
    delivered = ctx["cradle"]["result"]["in_bin"]
    chip(frame, d, "04", "FILE", appear(t, 1.5))
    a = appear(t, 0.05, 0.3)
    first = "The pinch failed safely." if pinch_failed else "The pinch still held."
    text(d, (W / 2, 390), first, "xbold", 120, PAPER, a, anchor="mm", rise=a)
    a = appear(t, 0.5, 0.3)
    second = "The cradle is the plan." if delivered else "The cradle needs work."
    text(d, (W / 2, 540), second, "xbold", 120, ACCENT, a, anchor="mm", rise=a)
    a = appear(t, 1.0)
    text(d, (W / 2, 680), "Zero tests on the broken arm.", "medium", 48, SOFT, a, anchor="mm", rise=a)
    a = appear(t, 1.5)
    logos = ctx["logos"]
    left, right = "Rehearsed on", ctx.get("alloy_line", "Next: the case goes to")
    f = font("medium", 34)
    parts = [(left, logos["antioch_big"]), (right, logos["alloy_big"])]
    widths = [d.textlength(s, font=f) + 22 + logo.width for s, logo in parts]
    gap = 120
    x = W / 2 - (sum(widths) + gap) / 2
    for (s, logo), w in zip(parts, widths):
        text(d, (x, 880), s, "medium", 34, SOFT, a, anchor="lm")
        paste(frame, logo, (x + d.textlength(s, font=f) + 22, 880 - logo.height / 2), a)
        x += w + gap
    return frame


SCENES = [
    (T_PHOTO, scene_photo),
    (T_TWIN_CARD, scene_twin_card),
    (T_COMPARE, scene_compare),
    (T_PINCH, scene_pinch),
    (T_CRADLE, scene_cradle),
    (T_END, scene_end),
]


def render(t, ctx):
    index = max(i for i, (start, _) in enumerate(SCENES) if t >= start)
    start, fn = SCENES[index]
    frame = fn(t - start, ctx)
    since = t - start
    if index > 0 and since < 0.2:  # short dip from black between scenes
        frame = Image.blend(Image.new("RGB", (W, H), INK), frame, since / 0.2)
    if t > T_TOTAL - 0.5:
        frame = Image.blend(frame, Image.new("RGB", (W, H), INK), clamp((t - (T_TOTAL - 0.5)) / 0.5))
    return frame


# ---------------------------------------------------------------- inputs


def vertical_shade() -> Image.Image:
    """Darken the top and bottom of sim footage so captions stay readable."""
    alpha = np.zeros((H, W), np.float32)
    rows = np.arange(H, dtype=np.float32)
    alpha += 0.75 * np.clip((rows - (H - 360)) / 360, 0, 1)[:, None] ** 1.3
    alpha += 0.55 * np.clip((150 - rows) / 150, 0, 1)[:, None]
    shade = np.zeros((H, W, 4), np.uint8)
    shade[..., :3] = INK
    shade[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(shade, "RGBA")


def rounded_mask(size, radius) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return mask


def photo_edge_mask() -> Image.Image:
    """Fade the photo's left edge into the background."""
    ramp = np.clip(np.arange(810, dtype=np.float32) / 140, 0, 1) ** 1.5
    return Image.fromarray((np.tile(ramp, (1080, 1)) * 255).astype(np.uint8), "L")


def find(run_dir: Path, name: str) -> Path:
    hits = sorted(run_dir.rglob(name))
    if not hits:
        sys.exit(f"{name} not found under {run_dir}")
    return hits[0]


def red_box(frame: np.ndarray) -> tuple[int, int, int, int]:
    """Bounding box of the red bin in a sim frame, so its label can sit above it."""
    r, g, b = (frame[..., k].astype(int) for k in range(3))
    ys, xs = np.nonzero((r > 150) & (g < 110) & (b < 110))
    if len(xs) < 500:
        return (W - 520, 420, W - 200, 640)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


def load_run(run_dir: Path, healthy_dir: Path | None) -> dict:
    outcome = json.loads(find(run_dir, "outcome.json").read_text())
    jaw = outcome["jaw"]
    panel_size = (PANEL_W, PANEL_H)
    ctx = {"outcome": outcome}
    ctx["jaw_injured"] = load_clip(find(run_dir, f"jaw_{jaw}.mp4"), panel_size, crop=JAW_CROP)
    ctx["jaw_hold_s"] = 3.55  # the close-up ends its second close at about 3.7 s
    pinch_samples = json.loads(find(run_dir, f"pipe_pinch_{jaw}.json").read_text())["samples"]
    ctx["pinch_injured"] = {
        "clip": load_clip(find(run_dir, f"pipe_pinch_{jaw}.mp4"), (W, H)),
        "samples": pinch_samples,
        "result": outcome["pinch"],
    }
    cradle = load_clip(find(run_dir, f"pipe_cradle_{jaw}.mp4"), (W, H))
    ctx["cradle"] = {
        "clip": cradle,
        "samples": json.loads(find(run_dir, f"pipe_cradle_{jaw}.json").read_text())["samples"],
        "result": outcome["cradle"],
    }
    ctx["bin_box"] = red_box(cradle[0])
    if healthy_dir:
        healthy = json.loads(find(healthy_dir, "outcome.json").read_text())
        ctx["jaw_healthy"] = load_clip(find(healthy_dir, "jaw_intact.mp4"), panel_size, crop=JAW_CROP)
        if healthy["pinch"]["lifted"]:  # only compare pinches when the healthy one is a fair control
            ctx["pinch_healthy"] = {
                "clip": load_clip(find(healthy_dir, "pipe_pinch_intact.mp4"), panel_size, crop=PINCH_CROP),
                "result": healthy["pinch"],
            }
            ctx["pinch_injured"]["clip"] = load_clip(
                find(run_dir, f"pipe_pinch_{jaw}.mp4"), panel_size, crop=PINCH_CROP
            )
    return ctx


def build_audio(engine: Path, ctx: dict, out: Path) -> bool:
    sys.path.insert(0, str(engine))
    try:
        from pipeline import audio
    except ImportError as error:  # the video still builds without sound
        print(f"audio engine not usable ({error}); building a silent video")
        return False
    timeline = [
        {"start": T_PHOTO, "end": T_TWIN_CARD, "music_cue": "unease"},
        {"start": T_TWIN_CARD, "end": T_PINCH, "music_cue": "tension-rise"},
        {"start": T_PINCH, "end": T_CRADLE, "music_cue": "tension-peak"},
        {"start": T_CRADLE, "end": T_END, "music_cue": "playful"},
        {"start": T_END, "end": T_TOTAL, "music_cue": "revelation"},
    ]
    music = audio.compose(timeline, T_TOTAL, seed=11, bpm=104, key_semi=-3)
    pinch, cradle = ctx["pinch_injured"], ctx["cradle"]
    pinch_speed = max(1.0, (len(pinch["clip"]) / FPS) / (T_CRADLE - T_PINCH - 0.9))
    cradle_speed = max(1.0, (len(cradle["clip"]) / FPS) / (T_END - T_CRADLE - 1.2))
    verdict = phase_time(pinch["samples"], ("lift",), pinch_speed, after=0.9) or 4.0
    events = [
        (0.4, "thump", 0.8),
        (0.7, "thump", 0.8),
        (CRACK_AT - 0.35, "swell", 0.7),
        (CRACK_AT, "thud", 1.0),
        (CRACK_AT, "sting", 0.6),
        (T_TWIN_CARD, "whoosh", 0.7),
        (T_COMPARE, "whoosh", 0.5),
        (T_COMPARE + ctx["jaw_hold_s"] + 0.1, "sting", 0.6),
        (T_PINCH, "whoosh", 0.5),
        (T_PINCH + verdict, "stamp", 1.0),
        (T_CRADLE, "thud", 0.9),
        (T_END, "thud", 0.8),
        (T_END + 0.5, "chime", 0.9),
    ]
    events += [(T_CRADLE + 0.2 + 0.11 * i, "tick", 0.35) for i in range(12)]  # the HUD typing out
    for names, _ in CRADLE_STEPS[1:]:
        start = phase_time(cradle["samples"], names, cradle_speed)
        if start is not None:
            events.append((T_CRADLE + start, "tick", 0.5))
    if cradle["result"]["in_bin"]:
        landed = [
            s["t"] for s in cradle["samples"] if s["phase"] in ("release", "retreat") and s["cube"][2] < 0.05
        ]
        if landed:
            events.append(
                (T_CRADLE + (landed[0] - cradle["samples"][0]["t"]) / cradle_speed + 0.4, "chime", 0.9)
            )
    stereo = audio.mix(T_TOTAL, [], music, sorted(events), seed=11, music_db=-9.0, sfx_db=-8.0)
    audio.write_wav(out, stereo)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--run", type=Path, required=True, help="downloaded jaw_outcome pipe run with the injured jaw"
    )
    parser.add_argument("--healthy", type=Path, help="downloaded jaw_outcome pipe run with jaw=intact")
    parser.add_argument(
        "--photo",
        type=Path,
        default=ASSETS / "crack.jpg",
        help="annotated photo of the cracked jaw (portrait)",
    )
    parser.add_argument(
        "--logos", type=Path, default=ASSETS, help="folder with alloy_white.png and antioch_white.png"
    )
    parser.add_argument("--out", type=Path, default=Path("outputs/outcome_sample.mp4"))
    parser.add_argument("--audio-engine", type=Path, help="folder containing pipeline/audio.py")
    parser.add_argument(
        "--crack-xy", type=float, nargs=2, default=(310, 470), help="crack position in photo pixels"
    )
    parser.add_argument(
        "--filed", action="store_true", help="say the case is filed in Alloy (only once the report exists)"
    )
    parser.add_argument(
        "--stills", type=float, nargs="*", help="write PNG stills at these times instead of a video"
    )
    args = parser.parse_args()

    ctx = load_run(args.run, args.healthy)
    if args.filed:
        ctx["alloy_line"] = "Case filed in"
    ctx["photo"] = Image.open(args.photo).convert("RGB")
    ctx["crack_xy"] = tuple(args.crack_xy)
    ctx["photo_mask"] = photo_edge_mask()
    ctx["shade"] = vertical_shade()
    ctx["panel_mask"] = rounded_mask((PANEL_W, PANEL_H), 18)
    ctx["logos"] = {
        "antioch": load_logo(args.logos / "antioch_white.png", 30),
        "antioch_big": load_logo(args.logos / "antioch_white.png", 46),
        "alloy_big": load_logo(args.logos / "alloy_white.png", 70),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)

    if args.stills is not None:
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
