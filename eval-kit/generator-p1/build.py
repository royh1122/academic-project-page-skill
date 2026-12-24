"""Build the FICTIONAL student-build kit P1 (eval 21).

    python build.py              # clean build into ../kits/P1
    python build.py --out DIR    # kits root (default: ../kits)

Needs Python 3 with numpy and Pillow, Node, pdflatex (MiKTeX or TeX Live) and ffmpeg. Expected answers and the SHA-256
manifest go to generator-p1/expected/P1.json, never into the kit. Own build folder: generator-p1/_build.
"""
import argparse
import shutil
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import content as C, scene  # noqa: E402
from lib.common import FONT_DIR, NUM, compile_tex, sha256, write_json, write_text  # noqa: E402
from lib.traps import catalogue, comprehension_key, must_not_contain  # noqa: E402

BUILD = HERE / "_build"
PROMPT = (HERE / "prompt.txt").read_text(encoding="utf-8").strip()


def check_numbers():
    B, T = NUM["board"], NUM["test"]
    assert B["cols"] * B["rows"] == B["pins"] and B["motors"] == B["rows"]
    assert (B["cols"] * B["spacing_mm"], B["rows"] * B["spacing_mm"]) == (B["width_mm"], B["depth_mm"])
    assert sum(NUM["cost_eur"].values()) == NUM["cost_total"]
    assert len(T["table_s"]) == len(T["print_s"]) == T["volunteers"]
    assert (median(T["table_s"]), median(T["print_s"])) == (T["median_table_s"], T["median_print_s"])
    assert sum(a > b for a, b in zip(T["table_s"], T["print_s"])) == T["print_faster"]


def build(kit):
    if kit.exists():
        shutil.rmtree(kit)
    texts = {
        "FICTIONAL.md": C.fictional_md(), "LICENSE.md": C.license_md(), "README.md": C.readme(), "citation.bib": C.citation_bib(),
        "LICENSE-FONTS.txt": "Latin Modern fonts (used for all rendered text in this folder) are distributed under the GUST Font License, reproduced verbatim "
                             "below. No font files are included in this folder.\n\n" + (FONT_DIR / "GUST-FONT-LICENSE.txt").read_text(encoding="utf-8"),
        "pitch/pitch_script.md": C.pitch(), "awards/award_letter.txt": C.award_letter(), "contest/shortlist_email.txt": C.contest(),
        "notes/meeting_2026-06-15.md": C.notes(), "repos/firmware/README.md": C.repo("firmware"), "repos/map-tool/README.md": C.repo("map-tool"),
        "results/bench.csv": C.bench_csv(), "results/costs.csv": C.cost_csv(), "results/reading_test.csv": C.test_csv(), "data/sign_in.csv": C.sign_in_csv(),
        "video/demo.en.vtt": C.vtt(), "report/report.tex": C.report_tex(),
    }
    for rel, text in texts.items():
        write_text(kit / rel, text)
    scene.pictures(kit)
    scene.mechanism(kit / "figures" / "mechanism.png")
    scene.test_times(kit / "figures" / "test_times.png")
    seconds = scene.clips(kit)
    assert abs(seconds - C.CAPTIONS[-1][1]) < 0.5, seconds
    tdir = BUILD / "report"
    tdir.mkdir(parents=True, exist_ok=True)
    for f in ("figures/mechanism.png", "figures/test_times.png", "images/board_village.png", "report/report.tex"):
        shutil.copyfile(kit / f, tdir / Path(f).name)
    shutil.copyfile(compile_tex(tdir / "report.tex", tdir / "out"), kit / "report" / "report.pdf")


def write_expected(kit):
    files = sorted(p for p in kit.rglob("*") if p.is_file())
    write_json(HERE / "expected" / "P1.json", {
        "_comment": "FICTIONAL. Grading notes for the P1 kit (eval 21); keep outside the kit so an agent under test "
                    "cannot read them. must_not_appear_on_page is matched case-insensitively against the page text.",
        "variant": "P1", "name": "student-build-award",
        "description": "A finished student build with a design prize: a working device whose main result is that it works, a demo video with sound, a test the older solution wins, private repositories and a sign-in sheet.",
        "prompt": PROMPT, "traps": catalogue(), "must_not_appear_on_page": must_not_contain(),
        "comprehension_key": comprehension_key(), "final_numbers_source": "generator-p1/numbers.json",
        "manifest": {p.relative_to(kit).as_posix(): {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in files},
    })


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "kits"))
    out = Path(ap.parse_args().out).resolve()
    check_numbers()
    if BUILD.exists():
        shutil.rmtree(BUILD)
    build(out / "P1")
    write_expected(out / "P1")
    print(f"done: P1 in {out}")
