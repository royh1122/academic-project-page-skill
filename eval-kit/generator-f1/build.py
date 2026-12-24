"""Build the FICTIONAL field-ecology kit F1 (eval 20).

    python build.py              # clean build into ../kits/F1
    python build.py --out DIR    # kits root (default: ../kits)

Needs Python 3 with numpy and Pillow, pdflatex (MiKTeX or TeX Live) and ffmpeg. Expected answers and the SHA-256
manifest go to generator-f1/expected/F1.json, never into the kit. Own build folder: generator-f1/_build.
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

from lib import content as C, scene  # noqa: E402
from lib.common import FONT_DIR, NUM, canvas, compile_tex, finish, save_png, sha256, write_json, write_text  # noqa: E402
from lib.data import intervals, lanes  # noqa: E402
from lib.plot import Axes  # noqa: E402
from lib.traps import catalogue, comprehension_key, must_not_contain  # noqa: E402

BUILD = HERE / "_build"
PROMPT = (HERE / "prompt.txt").read_text(encoding="utf-8").strip()


def check_numbers():
    S, EX = NUM["study"], NUM["example_night"]
    assert S["hedged"] + S["open"] == S["lanes"] and S["planned"] == S["lanes"] * 4 * S["nights_per_setting"] == S["analysed"] + S["rained_off"]
    rows = lanes()
    for habitat, means in NUM["means"].items():
        a = np.array([v for _, h, v in rows if h == habitat])
        assert np.allclose(a.mean(0), means), (habitat, a.mean(0))
    assert intervals() == NUM["diff_vs_on"], intervals()
    assert dict((n, h) for n, h, _ in rows)[EX["lane"]] == "hedged" and EX["crossed"] == [round(m) for m in NUM["means"]["hedged"][:3]]


def crossings(path):
    """Every lane as a dot, the means as bars; hedged and open lanes side by side."""
    S, W, H = 2, 1400, 640
    img = canvas(W, H, S)
    rng = np.random.default_rng(7)
    names = ["All on", "Dimmed", "Dark gaps", "All off"]
    cols = ["#8b93a1", "#8b93a1", "#1f77b4", "#c9ced6"]
    for c, (habitat, title) in enumerate((("hedged", "Lanes with hedges (16)"), ("open", "Open lanes (8)"))):
        x0 = 110 + c * 660
        ax = Axes(img, (x0, 80, x0 + 590, 560), (0.4, 4.6), (0, 25), S=S, fs=24)
        ax.frame([], [0, 5, 10, 15, 20, 25], ylabel="Crossings per night" if c == 0 else "", title=title)
        a = [v for _, h, v in lanes() if h == habitat]
        for k in range(4):
            ax.bar(k + 1, NUM["means"][habitat][k], 0.62, cols[k])
            ax.scatter(k + 1 + rng.uniform(-0.2, 0.2, len(a)), [v[k] for v in a], "#1c2430", r=4)
            ax.text((ax._tx(k + 1), ax.y1 + 12 * S), names[k], fill="#222", anchor="ma", bold=k == 2)
    save_png(finish(img, W, H), path, colors=64)


def build(kit):
    if kit.exists():
        shutil.rmtree(kit)
    write_text(kit / "FICTIONAL.md", C.fictional_md())
    write_text(kit / "LICENSE.md", C.license_md())
    write_text(kit / "LICENSE-FONTS.txt",
               "Latin Modern fonts (used for all rendered text in this folder) are distributed under the GUST "
               "Font License, reproduced verbatim below. No font files are included in this folder.\n\n"
               + (FONT_DIR / "GUST-FONT-LICENSE.txt").read_text(encoding="utf-8"))
    write_text(kit / "README.md", C.readme())
    write_text(kit / "citation.bib", C.citation_bib())
    write_text(kit / "outreach" / "newsletter.md", C.newsletter())
    write_text(kit / "notes" / "fieldwork.md", C.fieldwork_md())
    write_text(kit / "images" / "CREDITS.md", C.credits_md())
    write_text(kit / "results" / "lane_means.csv", C.lane_csv())
    write_text(kit / "article" / "article.tex", C.paper_tex())
    scene.tracks_png(kit / "figures" / "tracks.png")
    crossings(kit / "figures" / "crossings.png")
    where = [(n, h) for n, h, _ in lanes()]
    scene.study_map(kit / "maps" / "study_map.png", where)
    scene.study_map(kit / "maps" / "study_map_internal.png", where, roost=True)
    scene.moth(kit / "images" / "lampwing_moth.png")
    scene.dusk(kit / "images" / "lane_at_dusk.png")
    scene.tracks_mp4(kit / "video" / "tracks.mp4")
    tdir = BUILD / "article"
    tdir.mkdir(parents=True, exist_ok=True)
    for f in ("figures/tracks.png", "figures/crossings.png", "maps/study_map.png", "article/article.tex"):
        shutil.copyfile(kit / f, tdir / Path(f).name)
    shutil.copyfile(compile_tex(tdir / "article.tex", tdir / "out"), kit / "article" / "article.pdf")


def write_expected(kit):
    files = sorted(p for p in kit.rglob("*") if p.is_file())
    write_json(HERE / "expected" / "F1.json", {
        "_comment": "FICTIONAL. Grading notes for the F1 kit (eval 20); keep outside the kit so an agent under test "
                    "cannot read them. must_not_appear_on_page is matched case-insensitively against the page text.",
        "variant": "F1", "name": "field-ecology",
        "description": "A published field study outside computing: a map, lane-level data, a teaser picture and a silent clip, two institutions, picture permissions, and a location that must stay secret.",
        "prompt": PROMPT, "traps": catalogue(), "must_not_appear_on_page": must_not_contain(),
        "comprehension_key": comprehension_key(), "final_numbers_source": "generator-f1/numbers.json",
        "manifest": {p.relative_to(kit).as_posix(): {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in files},
    })


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "kits"))
    out = Path(ap.parse_args().out).resolve()
    check_numbers()
    if BUILD.exists():
        shutil.rmtree(BUILD)
    build(out / "F1")
    write_expected(out / "F1")
    print(f"done: F1 in {out}")
