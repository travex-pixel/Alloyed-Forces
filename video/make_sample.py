"""Build the 40 second "outcome" sample video from a jaw_outcome run on Antioch.

Usage:
    uv run antioch scenario run jaw_outcome --set width=1920 --set height=1080
    uv run antioch scenario download <run_id>
    uv run python video/make_sample.py --run outputs/<run_id>

Everything on screen that looks like a result comes from the run's outcome.json.
Music and sound effects are optional: pass --audio-engine with the path to a
folder containing pipeline/audio.py (compose, sfx, mix, write_wav).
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

# Scene boundaries in seconds.
T_PHOTO, T_TWIN_CARD, T_PICK, T_QUESTION, T_GRID, T_END, T_TOTAL = 0.0, 8.5, 11.0, 20.5, 23.5, 36.5, 40.0
CRACK_AT = 4.4  # when "its jaw is cracked" lands in the photo scene


@cache
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / FONTS[kind]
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


def scene_pick(t, ctx):
    clip = ctx["pick"]
    dur = T_QUESTION - T_PICK
    speed = max(1.0, (len(clip) / FPS) / (dur - 1.2))  # keep the last 1.2 s as a hold
    frame = Image.fromarray(clip_frame(clip, t, speed))
    frame.paste(ctx["shade"], (0, 0), ctx["shade"])
    d = ImageDraw.Draw(frame, "RGBA")
    chip(frame, d, "02", "TWIN", 1.0)
    antioch_badge(frame, d, ctx["logos"])
    a = appear(t, 0.3)
    text(d, (96, H - 236), "Same arm. Same injury.", "bold", 76, PAPER, a, rise=a)
    fail_t = ctx["pick_fail_s"] / speed
    a = appear(t, 1.6) * (1 - appear(t, fail_t - 0.2, 0.2))
    text(d, (100, H - 118), "Jaw removed. Task: pick up the cube.", "medium", 40, SOFT, a)
    a = appear(t, fail_t, 0.25)
    if a > 0:
        text(d, (100, H - 118), "No jaw, no grip.", "bold", 44, RED, a)
        s = 1.0 + 0.25 * (1 - a)
        box_w, box_h = 520 * s, 120 * s
        cx, cy = W - 380, H - 150
        d.rounded_rectangle(
            [cx - box_w / 2, cy - box_h / 2, cx + box_w / 2, cy + box_h / 2],
            radius=18,
            outline=rgba(RED, a),
            width=8,
            fill=(15, 19, 24, int(170 * a)),
        )
        text(d, (cx, cy), "PICK FAILED", "xbold", int(64 * s), RED, a, anchor="mm", tracking=4)
    return frame


def scene_question(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    a = appear(t, 0.05, 0.3)
    text(d, (W / 2, 420), "So what can it", "xbold", 190, PAPER, a, anchor="mm", rise=a)
    a = appear(t, 0.55, 0.3)
    text(d, (W / 2, 640), "still do?", "xbold", 190, ACCENT, a, anchor="mm", rise=a)
    return frame


GRID_X, GRID_Y, CELL_W, CELL_H, GAP = 156, 138, 528, 297, 12
GRID_CROP = (0.50, 0.53, 0.60)  # the part of each sim frame shown in a grid cell


def scene_grid(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    attempts = ctx["attempts"]
    all_done = max(a["end_s"] for a in attempts) + 0.5
    chip(frame, d, "03", "TRY", 1.0, xy=(GRID_X, 52))
    title_x = GRID_X + 210
    out = 1 - appear(t, all_done, 0.25)
    text(d, (title_x, 46), "One finger. No grip. Try everything.", "bold", 40, PAPER, out * appear(t, 0.1))
    wins = sum(1 for a in attempts if a["success"])
    swap = appear(t, all_done + 0.25, 0.3)
    if swap > 0:
        head = f"{len(attempts)} tried. "
        text(d, (title_x, 46), head, "bold", 40, PAPER, swap, rise=swap)
        w = d.textlength(head, font=font("bold", 40))
        tail = f"{wins} works." if wins == 1 else f"{wins} work."
        text(d, (title_x + w, 46), tail, "bold", 40, ACCENT, swap, rise=swap)
    antioch_badge(frame, d, ctx["logos"], right=GRID_X + 3 * CELL_W + 2 * GAP)
    focus = appear(t, all_done + 0.3, 0.5)
    for i, att in enumerate(attempts):
        col, row = i % 3, i // 3
        x = GRID_X + col * (CELL_W + GAP)
        y = GRID_Y + row * (CELL_H + GAP)
        pop = appear(t, att["start_s"] - 0.25, 0.3)
        if pop <= 0:
            continue
        cell = Image.fromarray(clip_frame(att["clip"], t - att["start_s"]))
        if pop < 1:
            cell = Image.blend(Image.new("RGB", cell.size, INK), cell, pop)
        frame.paste(cell, (x, y), ctx["cell_mask"])
        done = appear(t, att["end_s"], 0.25)
        box = [x, y, x + CELL_W, y + CELL_H]
        if not att["success"]:
            dim = 0.45 * done + 0.25 * focus
            if dim > 0:
                d.rounded_rectangle(box, radius=14, fill=(15, 19, 24, int(255 * dim)))
        # label band along the top keeps the cube and target visible below
        d.rounded_rectangle([x, y, x + CELL_W, y + 56], radius=14, fill=(15, 19, 24, int(215 * pop)))
        d.rectangle([x, y + 28, x + CELL_W, y + 56], fill=(15, 19, 24, int(215 * pop)))
        text(d, (x + 20, y + 28), f"{i + 1}", "bold", 28, ACCENT, pop, anchor="lm")
        text(d, (x + 52, y + 28), att["label"], "semi", 28, PAPER, pop, anchor="lm")
        if done <= 0:
            continue
        colour = GREEN if att["success"] else RED
        note = "on target" if att["success"] else f"missed by {att['miss_m'] * 100:.0f} cm"
        text(d, (x + CELL_W - 20, y + 28), note, "semi", 24, colour, done, anchor="rm")
        grow = 1 + 0.6 * (1 - done)
        if att["success"]:
            d.rounded_rectangle(box, radius=14, outline=rgba(GREEN, done), width=int(6 + 4 * focus))
            tick(d, x + CELL_W - 62, y + 112, 26 * grow, GREEN, done, width=11)
        else:
            cross(d, x + CELL_W - 58, y + 112, 22 * grow, RED, done, width=10)
    return frame


def scene_end(t, ctx):
    frame = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(frame, "RGBA")
    attempts = ctx["attempts"]
    wins = sum(1 for a in attempts if a["success"])
    fails = len(attempts) - wins
    chip(frame, d, "04", "FILE", appear(t, 1.5))
    a = appear(t, 0.05, 0.3)
    text(d, (W / 2, 390), f"{fails} ideas failed safely.", "xbold", 120, PAPER, a, anchor="mm", rise=a)
    a = appear(t, 0.5, 0.3)
    text(
        d,
        (W / 2, 540),
        f"{wins} is the plan." if wins == 1 else f"{wins} are the plan.",
        "xbold",
        120,
        ACCENT,
        a,
        anchor="mm",
        rise=a,
    )
    a = appear(t, 1.0)
    text(d, (W / 2, 680), "Zero tests on the broken arm.", "medium", 48, SOFT, a, anchor="mm", rise=a)
    a = appear(t, 1.5)
    logos = ctx["logos"]
    left, right = "Rehearsed on", "Next: the case goes to"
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
    (T_PICK, scene_pick),
    (T_QUESTION, scene_question),
    (T_GRID, scene_grid),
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


def load_run(run_dir: Path) -> dict:
    def find(name):
        hits = sorted(run_dir.rglob(name))
        if not hits:
            sys.exit(f"{name} not found under {run_dir}")
        return hits[0]

    outcome = json.loads(find("outcome.json").read_text())
    pick_json = json.loads(find("pick_removed.json").read_text())
    attempts = []
    for i, att in enumerate(outcome["attempts"]):
        clip = load_clip(
            find(f"attempt_{att['index']:02d}_{att['id']}.mp4"), (CELL_W, CELL_H), crop=GRID_CROP
        )
        start = 0.5 + 0.18 * i
        attempts.append({**att, "clip": clip, "start_s": start, "end_s": start + len(clip) / FPS})
    pick = load_clip(find("pick_removed.mp4"), (W, H))
    frames = pick_json["samples"]
    lift = [f["t"] for f in frames if f.get("phase") == "lift"]
    t0 = frames[0]["t"]
    pick_fail_s = (lift[0] - t0 + 0.8) if lift else 0.75 * len(pick) / FPS
    return {"attempts": attempts, "pick": pick, "pick_fail_s": pick_fail_s, "outcome": outcome}


def build_audio(engine: Path, ctx: dict, out: Path) -> bool:
    sys.path.insert(0, str(engine))
    try:
        from pipeline import audio
    except ImportError as error:  # the video still builds without sound
        print(f"audio engine not usable ({error}); building a silent video")
        return False
    timeline = [
        {"start": T_PHOTO, "end": T_TWIN_CARD, "music_cue": "unease"},
        {"start": T_TWIN_CARD, "end": T_QUESTION, "music_cue": "tension-rise"},
        {"start": T_QUESTION, "end": T_GRID, "music_cue": "tension-peak"},
        {"start": T_GRID, "end": T_END, "music_cue": "playful"},
        {"start": T_END, "end": T_TOTAL, "music_cue": "revelation"},
    ]
    music = audio.compose(timeline, T_TOTAL, seed=11, bpm=104, key_semi=-3)
    pick_speed = max(1.0, (len(ctx["pick"]) / FPS) / (T_QUESTION - T_PICK - 1.2))
    events = [
        (0.4, "thump", 0.8),
        (0.7, "thump", 0.8),
        (CRACK_AT - 0.35, "swell", 0.7),
        (CRACK_AT, "thud", 1.0),
        (CRACK_AT, "sting", 0.6),
        (T_TWIN_CARD, "whoosh", 0.7),
        (T_PICK, "whoosh", 0.5),
        (T_PICK + ctx["pick_fail_s"] / pick_speed, "stamp", 1.0),
        (T_QUESTION, "thud", 0.9),
        (T_QUESTION + 0.55, "thud", 1.0),
        (T_GRID, "whoosh", 0.6),
        (T_END, "thud", 0.8),
        (T_END + 0.5, "chime", 0.9),
    ]
    for att in ctx["attempts"]:
        events.append((T_GRID + att["start_s"] - 0.2, "tick", 0.5))
        events.append(
            (T_GRID + att["end_s"], "chime" if att["success"] else "stamp", 0.9 if att["success"] else 0.45)
        )
    stereo = audio.mix(T_TOTAL, [], music, sorted(events), seed=11, music_db=-9.0, sfx_db=-8.0)
    audio.write_wav(out, stereo)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--run", type=Path, required=True, help="folder with the downloaded jaw_outcome artifacts"
    )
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
        "--stills", type=float, nargs="*", help="write PNG stills at these times instead of a video"
    )
    args = parser.parse_args()

    ctx = load_run(args.run)
    ctx["photo"] = Image.open(args.photo).convert("RGB")
    ctx["crack_xy"] = tuple(args.crack_xy)
    ctx["photo_mask"] = photo_edge_mask()
    ctx["shade"] = vertical_shade()
    ctx["cell_mask"] = rounded_mask((CELL_W, CELL_H), 14)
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
    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
    ]
    cmd += [str(args.out)]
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
