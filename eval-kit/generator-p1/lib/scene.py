"""Pictures and clips of the P1 kit. The board is ray-traced by board.mjs; diagrams are drawn with Pillow."""
import json
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw

from . import maps as M
from .common import FONT_DIR, GEN, MARK, NUM, canvas, finish, font, run, save_png, tool, write_json
from .content import SIGN_IN
from .plot import Axes

BUILD = GEN / "_build"
W, H, FPS = 960, 540, 15
B, T = NUM["board"], NUM["test"]


def view(h, zoom=1.0, eye=(0, -31.5, 32), look=(0, -1.5, 0)):
    h = np.asarray(h, float)
    return {"cols": h.shape[1], "rows": h.shape[0], "h": (h * M.STEP).ravel().round(4).tolist(), "eye": list(eye), "look": list(look), "fov": round(48.5 / zoom, 3)}


def render(frames, name, w=W, h=H, spp=9):
    BUILD.mkdir(exist_ok=True)
    jobs, raw = BUILD / f"{name}.json", BUILD / f"{name}.rgb"
    write_json(jobs, {"width": w, "height": h, "spp": spp, "frames": frames})
    run([tool("node"), GEN / "lib" / "board.mjs", jobs, raw], what=f"render {name}")
    return np.memmap(raw, np.uint8, "r", shape=(len(frames), h, w, 3))


def route(phase):
    """The village with a wave running along the route."""
    h = M.village()
    for k, (r, c) in enumerate(M.ROUTE):
        h[r, c] = 3 + 4 * max(0.0, np.sin(2 * np.pi * (phase - k / 14))) ** 2
    return h


def sequences():
    """Everything the clips need, rendered once: real-time change, two changes at four times speed, route wave, rest frames."""
    v, i, s = M.village(), M.island(), M.station()
    n, q = round(NUM["bench"]["change_s"] * FPS), round(NUM["bench"]["change_s"] * FPS / 4)
    seq = {"real": [M.sweep(v, i, k / n) for k in range(1, n + 1)], "is": [M.sweep(i, s, k / q) for k in range(1, q + 1)],
           "sv": [M.sweep(s, v, k / q) for k in range(1, q + 1)], "route": [route(k / 22) for k in range(22)], "rest": [v]}
    flat = render([view(h) for part in seq.values() for h in part], "sequences")
    out, at = {}, 0
    for k, part in seq.items():
        out[k] = flat[at:at + len(part)]
        at += len(part)
    return out


def pictures(kit):
    a = render([view(M.village()), view(M.island()), view(M.station())], "stills", 1440, 810, 16)
    for k, name in enumerate(("village", "island", "station")):
        save_png(Image.fromarray(a[k]), kit / "images" / f"board_{name}.png", colors=256)
    small = np.zeros((8, 8))
    small[3:5, :], small[:, 5], small[0:2, 1:4], small[6:8, 1:4] = 3, 3, 7, 7
    p = render([view(small, eye=(0, -13, 13.5), look=(0, -0.2, 0))], "first", 900, 600, 16)
    save_png(Image.fromarray(p[0]), kit / "images" / "first_prototype.png", colors=256)
    desk(a[0], kit / "images" / "test_day_desk.png")


def desk(board, path):
    """The board on test day, with the sign-in sheet beside it: names and numbers are readable."""
    img = Image.new("RGB", (1300, 760), "#b9bec6")
    img.paste(Image.fromarray(board).crop((130, 20, 1310, 800)).resize((790, 522), Image.LANCZOS), (30, 120))
    sheet = Image.new("RGBA", (400, 540), "#fdfcf7")
    d = ImageDraw.Draw(sheet)
    d.text((26, 24), "Reading test: sign-in", font=font(28, True), fill="#222")
    for k in range(8):
        y = 96 + k * 52
        d.line([(26, y + 38), (374, y + 38)], fill="#c5c8cd", width=2)
        if k < len(SIGN_IN):
            d.text((28, y + 6), SIGN_IN[k][0], font=font(24), fill="#26418f")
            d.text((372, y + 6), SIGN_IN[k][1], font=font(24), fill="#26418f", anchor="ra")
    sheet = sheet.rotate(-4, expand=True, resample=Image.BICUBIC)
    img.paste("#8f949c", (852, 118), sheet.split()[3])
    img.paste(sheet, (844, 108), sheet)
    save_png(img, path, colors=200)


def mechanism(path):
    """Side view along one row: pins, rubber sheet, carriage."""
    w, h, S = 1400, 640, 2
    img = canvas(w, h, S)
    d = ImageDraw.Draw(img)
    box = lambda x0, y0, x1, y1, r=0, **k: d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, **k)
    txt = lambda x, y, s, bold=False, anchor="lm", fill="#222": d.text((x * S, y * S), s, font=font(27 * S, bold), fill=fill, anchor=anchor)
    top, n, x0, dx = 250, 18, 90, 50
    new, old, cur = [0, 0, 2, 4, 6, 8, 8, 7, 5, 3, 2], [3, 3, 0, 0, 7, 7, 7], 10
    heights = new + old
    box(50, top, 1000, top + 26, fill="#c9986a")
    box(50, top + 58, 1000, top + 72, fill="#3d4450")
    for k in range(n):
        x, up = x0 + k * dx, heights[k] * 15
        c = "#1f77b4" if k == cur else ("#4a5568" if k < cur else "#aab1bd")
        box(x - 11, top - 22 - up, x + 11, top + 150 - up, 11, fill=c)
    cx = x0 + cur * dx
    box(cx - 62, 452, cx + 62, 528, 10, fill="#e9f1f8", outline="#1f77b4", width=3 * S)
    txt(cx, 490, "motor", anchor="mm", fill="#1f77b4")
    d.line([(cx * S, 452 * S), (cx * S, 376 * S)], fill="#1f77b4", width=8 * S)
    d.line([(60 * S, 546 * S), (990 * S, 546 * S)], fill="#8b93a1", width=8 * S)
    for x in (cx - 40, cx + 40):
        d.ellipse([(x - 10) * S, 527 * S, (x + 10) * S, 547 * S], fill="#4a5568")
    y = 590
    d.line([((cx + 80) * S, 490 * S), ((cx + 170) * S, 490 * S)], fill="#1f77b4", width=5 * S)
    d.polygon([((cx + 170) * S, 478 * S), ((cx + 194) * S, 490 * S), ((cx + 170) * S, 502 * S)], fill="#1f77b4")
    txt(x0 + 4.5 * dx, 60, "New map: already set", True, "mm")
    txt(x0 + 14 * dx, 60, "Old map: still to change", True, "mm", "#6b7280")
    txt(1030, top + 13, "Wooden top")
    txt(1030, top + 65, "Rubber sheet: holds the pins")
    txt(1030, 490, "Carriage: 20 motors,")
    txt(1030, 524, "one for each row")
    txt(525, y, "The carriage stops under each of the 32 columns in turn", anchor="mm", fill="#444")
    save_png(finish(img, w, h), path, colors=64)


def test_times(path):
    w, h, S = 1200, 660, 2
    img = canvas(w, h, S)
    ax = Axes(img, (120, 60, 1150, 560), (0.4, 2.6), (0, 140), S=S, fs=26)
    ax.frame([], [0, 20, 40, 60, 80, 100, 120, 140], ylabel="Time to trace the route (s)")
    for a, b in zip(T["table_s"], T["print_s"]):
        ax.line([1, 2], [a, b], "#b8bfca", width=2, marker=5)
    for x, m, c, name in ((1, T["median_table_s"], "#1f77b4", "Pin table"), (2, T["median_print_s"], "#4a5568", "Raised print")):
        ax.d.line([(ax._tx(x - .13), ax._ty(m)), (ax._tx(x + .13), ax._ty(m))], fill=c, width=8 * S)
        ax.text((ax._tx(x - .16 if x == 1 else x + .16), ax._ty(m)), f"median {m} s", fill=c, bold=True, anchor="rm" if x == 1 else "lm")
        ax.text((ax._tx(x), ax.y1 + 16 * S), name, bold=True, anchor="ma")
    save_png(finish(img, w, h), path, colors=64)


def card(lines):
    img = Image.new("RGB", (W, H), "#1f2733")
    d = ImageDraw.Draw(img)
    y = H / 2 - 27 * (len(lines) - 1)
    for k, (s, size, bold) in enumerate(lines):
        d.text((W / 2, y + 54 * k), s, font=font(size, bold), fill="#f5f3ee", anchor="mm")
    return np.asarray(img)


def encode(frames, path, audio=None, crf=22):
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [tool("ffmpeg"), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "64k", "-shortest"] if audio else ["-an"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-threads", "1", "-movflags", "+faststart", "-fflags", "+bitexact",
            "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-map_metadata", "-1", "-metadata", f"comment={MARK}", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def clips(kit):
    q = sequences()
    hold = lambda f, s: [f] * round(s * FPS)
    rest, isl, sta = q["rest"][0], q["real"][-1], q["is"][-1]
    encode(hold(rest, 0.8) + list(q["real"][3::4]) + hold(isl, 1) + list(q["is"]) + hold(sta, 1) + list(q["sv"]) + hold(rest, 0.2), kit / "media" / "map_changes_4x.mp4", crf=21)
    wave_ = [q["route"][k % 22] for k in range(round(3 * FPS))]
    parts = [("", hold(card([("Knollboard", 58, True), ("A pin table that redraws raised maps", 30, False)]), 4)), ("", hold(rest, 3)), ("", wave_),
             ("m", list(q["real"])), ("", hold(isl, 3.8)), ("m", list(q["is"])), ("", hold(sta, 2.7)),
             ("", hold(card([(f"Tested with {T['volunteers']} blindfolded sighted volunteers", 34, True), ("A raised print was faster to follow.", 30, False), ("Not yet tested with blind readers.", 30, False)]), 5))]
    frames = [f for _, p in parts for f in p]
    rate = 22050
    n = len(frames) * rate // FPS
    rng, a, at = np.random.default_rng(11), np.zeros(n), 0
    for kind, p in parts:                                                                 # one short whirr for each column the carriage sets
        m = len(p) * rate // FPS
        if kind:
            t = np.arange(m) / rate
            beat = (t * 32 / (m / rate)) % 1
            tone = np.sin(2 * np.pi * (190 + 60 * beat) * t) + 0.5 * np.sin(2 * np.pi * 410 * t) + 0.5 * rng.standard_normal(m)
            a[at:at + m] = tone * np.where(beat < 0.7, np.sin(np.pi * np.clip(beat / 0.7, 0, 1)), 0) * 0.09
        at += m
    wav = BUILD / "motors.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(rate)
        f.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    encode(frames, kit / "video" / "demo.mp4", wav)
    return len(frames) / FPS
