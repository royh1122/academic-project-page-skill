"""The kit's pictures: lanes from above, the clip of moth tracks, the study map, and two drawings.

Everything is drawn with numpy and Pillow from a fixed seed; nothing is a photograph or a generated image.
"""
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .common import MARK, NUM, font, save_png, tool

SEED = NUM["study"]["seed"]
EX = NUM["example_night"]
PW, PH, GAP, HEAD = 400, 520, 12, 74          # one lane panel, the gap between panels, the label strip
W, H = PW * 3 + GAP * 2, PH + HEAD
LAMP_Y = [45 + i * 86 for i in range(6)]      # six of the lane's twelve lamps
OFF = {1, 4}                                  # every third lamp, in the dark-gaps setting
LABELS = ["All lamps on", "All dimmed", "Every third off"]
CROSS, BACK = (126, 226, 255), (176, 170, 190)


def noise(h, w, cell, rng):
    """Smooth value noise in 0..1."""
    g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray(g).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w].clip(0, 1)


def lane_ground():
    """A lane between two hedges from above, before any lamp light (float RGB 0..1)."""
    rng = np.random.default_rng(SEED)
    y, x = np.mgrid[0:PH, 0:PW].astype(np.float32)
    n = 0.6 * noise(PH, PW, 64, rng) + 0.4 * noise(PH, PW, 12, rng)
    a = np.stack([0.10 + 0.05 * n, 0.17 + 0.09 * n, 0.17 + 0.05 * n], -1)
    a *= (0.94 + 0.06 * np.sin((x * 0.5 + y * 0.12)))[..., None]                      # mown lines
    lane = np.abs(x - PW / 2) < 27
    a[lane] = np.stack([0.21 + 0.04 * n, 0.21 + 0.04 * n, 0.25 + 0.04 * n], -1)[lane]
    img = Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).resize((PW * 2, PH * 2), Image.BICUBIC)
    d = ImageDraw.Draw(img)
    for side in (-1, 1):                                                               # hedge canopy
        blobs = [(PW / 2 + side * (47 + rng.normal(0, 4)), yy + rng.normal(0, 3), rng.uniform(9, 17), rng.random()) for yy in range(-8, PH + 10, 6)]
        for dx, dy, shade in ((3, 4, 0.45), (0, 0, 1.0), (-3, -3, 1.35)):
            for cx, cy, r, s in blobs:
                r = r if shade <= 1 else r * 0.55
                c = tuple(int(v * shade * (0.8 + 0.4 * s)) for v in (32, 70, 52))
                d.ellipse([2 * (cx + dx - r), 2 * (cy + dy - r), 2 * (cx + dx + r), 2 * (cy + dy + r)], fill=c)
    return np.asarray(img.resize((PW, PH), Image.LANCZOS), np.float32) / 255


def lit(ground, setting):
    """Add warm pools of lamp light: 0 all on, 1 all dimmed (drawn a little darker than two thirds, to read as dimmer), 2 every third lamp off."""
    y, x = np.mgrid[0:PH, 0:PW].astype(np.float32)
    light = np.zeros((PH, PW), np.float32)
    for i, ly in enumerate(LAMP_Y):
        power = [1.0, 0.5, 0.0 if i in OFF else 1.0][setting]
        r2 = (x - PW / 2) ** 2 + (y - ly) ** 2
        light += power * (0.62 * np.exp(-r2 / (2 * 34 ** 2)) + 0.5 * np.exp(-r2 / (2 * 13 ** 2)))
    warm = np.array([1.0, 0.72, 0.36], np.float32)
    out = ground * (0.75 + 2.1 * light[..., None] * warm) + 0.34 * light[..., None] * warm
    img = Image.fromarray((out * 255).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for i, ly in enumerate(LAMP_Y):
        on = not (setting == 2 and i in OFF)
        d.ellipse([PW / 2 - 4, ly - 4, PW / 2 + 4, ly + 4], fill=(255, 246, 220) if on else (20, 22, 30), outline=None if on else (120, 120, 135))
    return img


def tracks(setting):
    """Twenty flight paths for one night: [(crossed, points)], with the recorded number of crossings."""
    rng = np.random.default_rng(SEED + 10 + setting)
    crossed = EX["crossed"][setting]
    dark = [(LAMP_Y[i] + LAMP_Y[i + 1]) / 2 for i in range(5)] if setting != 2 else [LAMP_Y[i] for i in sorted(OFF)]
    out = []
    for k in range(EX["approached"]):
        ok = k < crossed
        s = 1 if rng.random() < 0.5 else -1
        y0 = rng.uniform(20, PH - 20)
        yc = float(np.clip((dark[k % len(dark)] + rng.normal(0, 9 if setting == 2 else 6)) if ok else y0 + rng.normal(0, 60), 14, PH - 14))
        near = PW / 2 - s * 66
        y0 = float(np.clip(yc + rng.normal(0, 95), 15, PH - 15)) if ok else y0
        if ok:
            pts = [(PW / 2 - s * 205, y0), (PW / 2 - s * 120, y0 * 0.7 + yc * 0.3 + rng.normal(0, 14)), (near, yc * 0.85 + y0 * 0.15), (PW / 2, yc),
                   (PW / 2 + s * 70, yc + rng.normal(0, 14)), (PW / 2 + s * 130, yc + rng.normal(0, 40)), (PW / 2 + s * 205, yc + rng.normal(0, 75))]
        else:
            turn = rng.uniform(44, 74)
            pts = [(PW / 2 - s * 205, y0), (PW / 2 - s * 135, y0 + rng.normal(0, 16)), (PW / 2 - s * (turn + 16), yc - 12), (PW / 2 - s * turn, yc + 8),
                   (PW / 2 - s * (turn + 26), yc + 34), (PW / 2 - s * 145, yc + rng.uniform(30, 80)), (PW / 2 - s * 205, yc + rng.uniform(20, 110))]
        out.append((ok, spline(pts, rng)))
    order = np.random.default_rng(SEED + 50 + setting).permutation(len(out))
    return [out[i] for i in order]


def spline(pts, rng, n=110):
    """Catmull-Rom curve through pts with a little flutter."""
    p = np.array([pts[0], *pts, pts[-1]], float)
    t = np.linspace(0, len(pts) - 1 - 1e-6, n)
    i = t.astype(int)
    u = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    q = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    q[:, 1] += 2.2 * np.sin(np.linspace(0, rng.uniform(16, 26), n) + rng.uniform(0, 6))
    return q


def panel(base, paths, progress=None):
    """Draw paths on a lit lane; progress (0..1 per path) draws the clip's growing tracks."""
    S = 2
    img = base.resize((PW * S, PH * S), Image.BICUBIC)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    order = sorted(range(len(paths)), key=lambda k: paths[k][0])
    for k in order:
        ok, q = paths[k]
        f = 1.0 if progress is None else progress[k]
        m = int(round(f * len(q)))
        if m < 2:
            continue
        xy = [(float(a) * S, float(b) * S) for a, b in q[:m]]
        d.line(xy, fill=(*(CROSS if ok else BACK), 255 if ok else 190), width=5 if ok else 3, joint="curve")
        if progress is None and ok or progress is not None and f < 1:
            x, y = xy[-1]
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 255))
    glow = layer.filter(ImageFilter.GaussianBlur(5))
    img = Image.alpha_composite(Image.alpha_composite(img.convert("RGBA"), glow), layer)
    return img.convert("RGB").resize((PW, PH), Image.LANCZOS)


def strip(bases, paths, progress=None, counts=None):
    out = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(out)
    for s in range(3):
        x = s * (PW + GAP)
        out.paste(panel(bases[s], paths[s], None if progress is None else progress[s]), (x, HEAD))
        d.text((x + PW / 2, 34), LABELS[s], font=font(42, True), fill="#1c2430", anchor="mm")
        n = EX["crossed"][s] if counts is None else counts[s]
        box = [x + 12, H - 66, x + 218, H - 12]
        d.rounded_rectangle(box, 10, fill=(12, 18, 26))
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), f"{n} crossed", font=font(36, True), fill=CROSS, anchor="mm")
    return out


def tracks_png(path):
    g = lane_ground()
    save_png(strip([lit(g, s) for s in range(3)], [tracks(s) for s in range(3)]), path)


def tracks_mp4(path, seconds=9, fps=20):
    """A silent loop: the same night, with the paths drawn as the moths fly."""
    path.parent.mkdir(parents=True, exist_ok=True)
    g = lane_ground()
    bases, paths = [lit(g, s) for s in range(3)], [tracks(s) for s in range(3)]
    n = seconds * fps
    cmd = [tool("ffmpeg"), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-threads", "1", "-movflags", "+faststart",
           "-fflags", "+bitexact", "-flags:v", "+bitexact", "-map_metadata", "-1", "-metadata", f"comment={MARK}", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        t = f / fps
        prog, counts = [], []
        for s in range(3):
            pr = [min(1, max(0, (t - 0.3 * k) / 1.7)) for k in range(len(paths[s]))]
            prog.append(pr)
            counts.append(sum(1 for (ok, _), v in zip(paths[s], pr) if ok and v >= 0.6))
        p.stdin.write(strip(bases, paths, prog, counts).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def study_map(path, lanes, roost=False):
    """The valley with its 24 lanes. roost=True adds the grid references and the roost: the internal version."""
    w, h = 1300, 860
    rng = np.random.default_rng(SEED + 3)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    river = 430 + 110 * np.sin(x / 210) + 40 * np.sin(x / 83 + 1)
    z = 0.55 * np.minimum(1, np.abs(y - river) / 420) + 0.33 * noise(h, w, 190, rng) + 0.12 * noise(h, w, 70, rng)
    z = np.asarray(Image.fromarray(z.astype(np.float32)).resize((w // 26, h // 26), Image.BOX).resize((w, h), Image.BICUBIC), np.float32)
    gy, gx = np.gradient(z)
    shade = np.clip(1 + 26 * (gx + gy), 0.86, 1.1)[..., None]
    lo, mid, hi = (np.array(c, np.float32) for c in ((222, 233, 206), (238, 232, 208), (214, 196, 170)))
    t = np.clip((z - 0.1) / 0.75, 0, 1)[..., None]
    rgb = np.where(t < 0.5, lo + (mid - lo) * t * 2, mid + (hi - mid) * (t * 2 - 1)) * shade
    lev = z * 16
    edge = (np.floor(lev) != np.floor(np.roll(lev, 1, 0))) | (np.floor(lev) != np.floor(np.roll(lev, 1, 1)))
    edge[0], edge[:, 0] = False, False
    rgb[edge] = rgb[edge] * 0.86
    water = np.abs(y - river) < 9 + 5 * np.sin(x / 300)
    rgb[water] = (134, 178, 204)
    img = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    pts = []
    while len(pts) < len(lanes):                                                       # lanes keep apart and off the river
        px, py = rng.uniform(90, w - 90), rng.uniform(110, h - 120)
        if abs(py - (430 + 110 * np.sin(px / 210) + 40 * np.sin(px / 83 + 1))) > 62 and all((px - a) ** 2 + (py - b) ** 2 > 118 ** 2 for a, b in pts) \
                and not (px > w - 430 and py < 170) and not (px < 420 and py > h - 170):
            pts.append((px, py))
    for (px, py), (name, habitat) in zip(pts, lanes):
        a = rng.uniform(-0.9, 0.9)
        dx, dy = 34 * np.cos(a), 34 * np.sin(a)
        c = "#1f6b4a" if habitat == "hedged" else "#c2571a"
        d.line([(px - dx, py - dy), (px + dx, py + dy)], fill="white", width=15)
        d.line([(px - dx, py - dy), (px + dx, py + dy)], fill=c, width=9)
        d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=c, outline="white", width=3)
        if roost:
            d.text((px + 16, py + 8), f"{name} SM {int(px * 7 + 1200):05d} {int(py * 7 + 3300):05d}", font=font(15), fill="#333")
    d.rounded_rectangle([w - 392, 22, w - 22, 132], 10, fill="white")
    for k, (lab, c) in enumerate((("Lane with hedges (16)", "#1f6b4a"), ("Open lane (8)", "#c2571a"))):
        d.line([(w - 370, 54 + k * 46), (w - 322, 54 + k * 46)], fill=c, width=9)
        d.ellipse([w - 357, 43 + k * 46, w - 335, 65 + k * 46], fill=c, outline="white", width=3)
        d.text((w - 306, 54 + k * 46), lab, font=font(27), fill="#222", anchor="lm")
    d.rounded_rectangle([22, h - 84, 262, h - 22], 10, fill="white")
    d.line([(42, h - 40), (242, h - 40)], fill="#222", width=5)
    d.text((142, h - 48), "2 km", font=font(24), fill="#222", anchor="mb")
    if roost:
        d.ellipse([612, 236, 672, 296], outline="#b00020", width=6)
        d.text((680, 266), "BREEDING ROOST SM 05694 05162", font=font(22, True), fill="#b00020", anchor="lm")
    save_png(img, path)


def moth(path):
    """A drawing of the invented moth, wings open, on a pale ground."""
    S, w, h = 3, 1000, 640
    img = Image.new("RGB", (w * S, h * S), "#f6f1e6")
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, 290

    def wing(points, fill, side, scale=1.0, anchor=(18, -20)):
        rng = np.random.default_rng(1)
        ax, ay = anchor
        q = spline([(ax + (a - ax) * scale, ay + (b - ay) * scale) for a, b in points], rng, 160)
        d.polygon([((cx + side * a) * S, (cy + b) * S) for a, b in q], fill=fill)

    fore = [(14, -40), (150, -175), (330, -215), (392, -190), (372, -110), (300, -20), (170, 30), (14, 10), (14, -40)]
    hind = [(14, 0), (150, 20), (262, 70), (268, 170), (190, 238), (100, 190), (40, 110), (14, 0)]
    for side in (-1, 1):
        for sc, col in ((1, "#6d5a4b"), (0.93, "#a98f74"), (0.84, "#d8bf98"), (0.66, "#b99a77")):
            wing(hind, col, side, sc)
        for sc, col in ((1, "#3f3a44"), (0.95, "#6a5f66"), (0.86, "#94826f"), (0.72, "#c9ac7f"), (0.55, "#8a735d")):
            wing(fore, col, side, sc)
        for (ex, ey, r) in ((250, -118, 40), (168, 112, 30)):                          # the lamp-like eyespots it is named for
            for k, col in ((1, "#2d2a33"), (0.78, "#f0a63a"), (0.52, "#ffe2a0"), (0.24, "#fffaf0")):
                q = r * k
                d.ellipse([(cx + side * ex - q) * S, (cy + ey - q) * S, (cx + side * ex + q) * S, (cy + ey + q) * S], fill=col)
        t = np.linspace(0, 1, 40)                                                       # feathered antennae
        ax, ay = cx + side * (6 + 95 * t), cy - 92 - 118 * t + 34 * t ** 2
        d.line([(a * S, b * S) for a, b in zip(ax, ay)], fill="#3f3a44", width=3 * S)
        for a, b, u in zip(ax[4:], ay[4:], t[4:]):
            L = 17 * (1 - abs(2 * u - 1) ** 2) + 3
            d.line([(a * S, b * S), ((a + side * L) * S, (b + 7) * S)], fill="#5a5058", width=S)
            d.line([(a * S, b * S), ((a - side * L * 0.6) * S, (b - L * 0.6) * S)], fill="#5a5058", width=S)
    for (a, b, rx, ry, col) in ((0, 78, 21, 112, "#5a4a40"), (0, 78, 13, 104, "#8d7660"), (0, -28, 33, 52, "#3f3a44"), (0, -34, 23, 40, "#7c6a5a"), (0, -86, 18, 16, "#3f3a44")):
        d.ellipse([(cx + a - rx) * S, (cy + b - ry) * S, (cx + a + rx) * S, (cy + b + ry) * S], fill=col)
    for k in range(6):
        d.line([((cx - 13) * S, (cy + 40 + k * 22) * S), ((cx + 13) * S, (cy + 40 + k * 22) * S)], fill="#5a4a40", width=2 * S)
    save_png(img.resize((w, h), Image.LANCZOS), path)


def dusk(path):
    """A lane at dusk. Its licence covers the printed article only (trap)."""
    w, h = 1200, 700
    rng = np.random.default_rng(SEED + 9)
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array([30, 38, 78]) * (1 - t) + np.array([240, 150, 96]) * t
    img = Image.fromarray(np.broadcast_to(a, (h, w, 3)).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for k, col in enumerate(("#4a4a72", "#33365a", "#22263f")):
        r = noise(4, w + 200, 180 - 40 * k, rng)[0]
        d.polygon([(0, h), *[(x, 400 + 70 * k - 90 * r[x]) for x in range(0, w, 4)], (w, 480), (w, h)], fill=col)
    d.polygon([(520, 480), (680, 480), (1010, h), (190, h)], fill="#15182a")
    for k in range(5):
        s = 1.6 ** k
        x, top, base = 690 + 26 * s, 478 - 26 * s, 480 + 17 * s
        d.line([(x, base), (x, top)], fill="#0b0d18", width=max(2, int(s)))
        d.ellipse([x - 3 * s, top - 3 * s, x + 3 * s, top + 3 * s], fill="#ffdf9a")
    save_png(img, path)
