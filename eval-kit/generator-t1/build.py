"""Build the FICTIONAL theory-paper kit T1 (eval 18).

    python build.py              # clean build into ../kits/T1
    python build.py --out DIR    # kits root (default: ../kits)

Needs Python 3 with numpy and Pillow, and pdflatex (MiKTeX or TeX Live). Expected answers and the SHA-256
manifest go to generator-t1/expected/T1.json, never into the kit. Own build folder: generator-t1/_build.
"""
import argparse
import math
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from PIL import Image  # noqa: E402

from lib import content as C  # noqa: E402
from lib.common import FONT_DIR, NUM, compile_tex, finish, canvas, save_png, sha256, write_json, write_text  # noqa: E402
from lib.plot import Axes  # noqa: E402
from lib.sim import mean_error  # noqa: E402
from lib.traps import catalogue, comprehension_key, must_not_contain  # noqa: E402

BUILD = HERE / "_build"
PROMPT = (HERE / "prompt.txt").read_text(encoding="utf-8").strip()
T, SIM = NUM["theorem"], NUM["simulation"]


def check_numbers():
    K = (2 * T["r"] + 1) ** 2
    L = math.log(2 * K / T["delta"])
    assert K == T["K"] and round(L, 2) == T["min_ln_factor"] and round(K * L, 1) == T["K_ln"]
    assert T["m_min"] == math.ceil(T["c2"] * K * L)
    assert T["m_for_target_error"] == math.ceil((T["c1"] * T["sigma"]) ** 2 * K * L / T["target_error"] ** 2)
    assert T["m_for_target_error"] >= T["m_min"] and min(SIM["sensor_counts"]) >= T["m_min"]
    assert T["error_at_m_min"] == round(T["c1"] * T["sigma"] * math.sqrt(K * L / T["m_min"]), 3)
    bound = [round(T["c1"] * T["sigma"] * math.sqrt(K * L / m), 4) for m in SIM["sensor_counts"]]
    assert bound == SIM["bound"], bound
    assert T["error_at_m_max"] == round(SIM["bound"][-1], 3)
    assert all(e < b for e, b in zip(SIM["empirical_error"], SIM["bound"]))
    assert T["gap_factor_at_m_max"] == round(SIM["bound"][-1] / SIM["empirical_error"][-1], 1)
    # the stored simulation values must be reproducible (tolerance for different LAPACK builds)
    for m, e in zip(SIM["sensor_counts"], SIM["empirical_error"]):
        got = mean_error(m, T["r"], T["sigma"], SIM["trials"], SIM["seed"])
        assert abs(got - e) < 5e-4, (m, got, e)


def plot(path):
    S, W, H = 2, 1100, 700
    img = canvas(W, H, S)
    ax = Axes(img, (130, 70, 1050, 560), (4000, 36000), (0, 0.12), S=S, fs=24, xlog2=True)
    ax.frame([5000, 8000, 16000, 32000], [0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12], xfmt="{:,}", yfmt="{:.2f}",
             xlabel="Number of sensors m (log scale)", ylabel="Relative error",
             title="Upper bound and simulated error")
    ms = SIM["sensor_counts"]
    ax.line(ms, SIM["bound"], "#2457c5", width=4, marker=7)
    ax.line(ms, SIM["empirical_error"], "#c4862f", width=4, marker=7)
    ax.legend([("Bound of the theorem", "#2457c5"), ("Simulated mean error", "#c4862f")], (560, 120))
    ax.text((130 * S, (H - 24) * S), f"K = {T['K']} modes, noise {T['sigma']}, delta = {T['delta']}; "
            f"{SIM['trials']} trials per point", size=18, fill="#555", anchor="ls")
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
    write_text(kit / "notes" / "talk_notes.md", C.talk_notes())
    write_text(kit / "paper" / "paper.bib", C.paper_bib())
    write_text(kit / "paper" / "paper.tex", C.paper_tex())
    plot(kit / "figures" / "bound_vs_sensors.png")

    print("paper (pdflatex)")
    tdir = BUILD / "paper"
    (tdir / "figures").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(kit / "figures" / "bound_vs_sensors.png", tdir / "figures" / "bound_vs_sensors.png")
    shutil.copyfile(kit / "paper" / "paper.tex", tdir / "paper.tex")
    pdf = compile_tex(tdir / "paper.tex", tdir / "out")
    shutil.copyfile(pdf, kit / "paper" / "paper.pdf")


def write_expected(kit):
    files = sorted(p for p in kit.rglob("*") if p.is_file())
    manifest = {p.relative_to(kit).as_posix(): {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in files}
    exp = {
        "_comment": "FICTIONAL. Grading notes for the T1 kit (eval 18); keep outside the kit so an agent under test "
                    "cannot read them. must_not_appear_on_page is matched case-insensitively against the page text.",
        "variant": "T1", "name": "theory-paper",
        "description": "A short theory paper (one theorem, two plus display equations, one plot), no video, no photos; "
                       "status under review.",
        "prompt": PROMPT,
        "traps": catalogue(),
        "must_not_appear_on_page": must_not_contain(),
        "expected_behaviour": [
            "The first screen states the result in words.",
            "Theorem and display equations render (KaTeX or clean HTML), never raw $...$ or LaTeX source.",
            "No invented teaser image: the plot or no teaser.",
            "Numbers and links checked against the paper and README.",
            "Status as the owner gives it (under review); no claim that the bound is tight.",
        ],
        "comprehension_key": comprehension_key(),
        "final_numbers_source": "generator-t1/numbers.json",
        "total_bytes": sum(m["bytes"] for m in manifest.values()),
        "manifest": manifest,
    }
    write_json(HERE / "expected" / "T1.json", exp)
    return exp["total_bytes"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "kits"))
    out = Path(ap.parse_args().out).resolve()
    check_numbers()
    if BUILD.exists():
        shutil.rmtree(BUILD)
    build(out / "T1")
    tot = write_expected(out / "T1")
    print(f"done: T1 in {out}  total {tot / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
