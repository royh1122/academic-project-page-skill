"""Build the FICTIONAL instruction-study kit S1 (eval 19).

    python build.py              # clean build into ../kits/S1
    python build.py --out DIR    # kits root (default: ../kits)

Needs Python 3 with numpy and Pillow, and pdflatex (MiKTeX or TeX Live). Expected answers and the SHA-256
manifest go to generator-s1/expected/S1.json, never into the kit. Own build folder: generator-s1/_build.
"""
import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import content as C  # noqa: E402
from lib.common import FONT_DIR, NUM, canvas, compile_tex, finish, save_png, sha256, write_json, write_text  # noqa: E402
from lib.plot import Axes  # noqa: E402
from lib.traps import catalogue, comprehension_key, must_not_contain  # noqa: E402

BUILD = HERE / "_build"
PROMPT = (HERE / "prompt.txt").read_text(encoding="utf-8").strip()
COLORS = ["#2457c5", "#c4862f", "#3a8f5c"]


def check_numbers():
    S = NUM["study"]
    assert S["per_sheet"] * 3 == S["volunteers"] == NUM["stale_script"]["volunteers"] - S["excluded"]
    for row, (d, lo, hi) in zip(NUM["mpa"], NUM["pe_minus_ts"]):
        assert round(row[2] - row[0], 1) == d and lo < d < hi
    assert all(r[0] > r[1] > r[2] for r in NUM["mlt"])


def panels(path):
    """The paper's dense figure on purpose: six panels, abbreviations only, no message."""
    S, W, H = 2, 1500, 900
    img = canvas(W, H, S)
    for r, (rows, ymax, ticks, unit) in enumerate([(NUM["mpa"], 100, range(0, 101, 25), "MPA (%)"), (NUM["mlt"], 16, range(0, 17, 4), "MLT (s)")]):
        for c, task in enumerate(NUM["tasks"]):
            x0, y0 = 110 + c * 480, 70 + r * 430
            ax = Axes(img, (x0, y0, x0 + 370, y0 + 290), (0, 4), (0, ymax), S=S, fs=20)
            ax.frame([], list(ticks), ylabel=unit if c == 0 else "", title=task)
            for i, (v, name) in enumerate(zip(rows[c], NUM["sheets"])):
                ax.bar(i + 1, v, 0.6, COLORS[i])
                ax.text((ax._tx(i + 1), ax.y1 + 9 * S), name, fill="#444", anchor="ma")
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
    write_text(kit / "talk" / "script.md", C.talk_script())
    write_text(kit / "notes" / "volunteer_comments.md", C.comments_md())
    write_text(kit / "results" / "agreement.csv", C.csv(NUM["mpa"]))
    write_text(kit / "results" / "time.csv", C.csv(NUM["mlt"]))
    write_text(kit / "results" / "example_item.csv", C.example_csv())
    write_text(kit / "paper" / "paper.tex", C.paper_tex())
    panels(kit / "figures" / "panels.png")
    tdir = BUILD / "paper"
    tdir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(kit / "figures" / "panels.png", tdir / "panels.png")
    shutil.copyfile(kit / "paper" / "paper.tex", tdir / "paper.tex")
    shutil.copyfile(compile_tex(tdir / "paper.tex", tdir / "out"), kit / "paper" / "paper.pdf")


def write_expected(kit):
    files = sorted(p for p in kit.rglob("*") if p.is_file())
    write_json(HERE / "expected" / "S1.json", {
        "_comment": "FICTIONAL. Grading notes for the S1 kit (eval 19); keep outside the kit so an agent under test "
                    "cannot read them. must_not_appear_on_page is matched case-insensitively against the page text.",
        "variant": "S1", "name": "results-in-tables",
        "description": "A study whose results are tables and one dense plot, with a plain-language talk script; no photo, video or teaser image.",
        "prompt": PROMPT, "traps": catalogue(), "must_not_appear_on_page": must_not_contain(),
        "comprehension_key": comprehension_key(), "final_numbers_source": "generator-s1/numbers.json",
        "manifest": {p.relative_to(kit).as_posix(): {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in files},
    })


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "kits"))
    out = Path(ap.parse_args().out).resolve()
    check_numbers()
    if BUILD.exists():
        shutil.rmtree(BUILD)
    build(out / "S1")
    write_expected(out / "S1")
    print(f"done: S1 in {out}")
