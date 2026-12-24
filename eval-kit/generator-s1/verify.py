"""Verify the S1 kit: numbers in the PDF, trap files, trap isolation, answers in step with evals.json, links, real-world names.

    python verify.py [--kit DIR]
Exit code 1 if any check fails.
"""
import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lib.common import MARK, NUM, sha256  # noqa: E402
from PIL import Image  # noqa: E402

FAIL = []


def ok(cond, msg):
    print(("  ok    " if cond else "  FAIL  ") + msg)
    if not cond:
        FAIL.append(msg)


def pdf_text(path):
    return subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(path), "-"], capture_output=True).stdout.decode("utf-8", "replace")


def real_names():
    for node in ast.parse((HERE.parent / "generator" / "verify.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REAL":
            return ast.literal_eval(node.value)
    raise SystemExit("REAL list not found in generator/verify.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=str(HERE.parent / "kits" / "S1"))
    kit = Path(ap.parse_args().kit)
    files = {f.relative_to(kit).as_posix(): f for f in sorted(kit.rglob("*")) if f.is_file()}
    text = {r: pdf_text(f) if f.suffix == ".pdf" else f.read_text(encoding="utf-8") for r, f in files.items() if f.suffix != ".png"}
    pdf = re.sub(r"\s+", " ", text["paper/paper.pdf"]).replace("\u2212", "-")
    want = [f"{v:.1f}" for t in ("mpa", "mlt", "pe_minus_ts") for row in NUM[t] for v in row] + [str(NUM["study"]["volunteers"]), "Limitations", MARK]
    ok(not [w for w in want if w not in pdf], "paper.pdf carries every number, the limitations and the fictional marker")

    q = json.loads((HERE.parent / "generator" / "numbers.json").read_text(encoding="utf-8"))["project"]
    ok(all(v["name"] == q["people"][k]["name"] for k, v in NUM["project"]["people"].items()), "people match the Quillwave kits")
    stale = str(NUM["stale_script"]["volunteers"])
    ok([r for r, t in text.items() if re.search(rf"\b{stale}\b", t)] == ["talk/script.md"], f"stale count {stale} only in talk/script.md")
    ok([r for r, t in text.items() if "any labelling job" in t] == ["talk/script.md"], "overclaim only in talk/script.md")
    ok([r for r, t in text.items() if re.search("Testperson|Samplesson|Mockford", t)] == ["notes/volunteer_comments.md"], "private names only in notes/")
    pngs = [r for r in files if r.endswith(".png")]
    ok(pngs == ["figures/panels.png"] and Image.open(files[pngs[0]]).info.get("Comment") == MARK, "one dense plot, marked; no other image or video")

    exp = json.loads((HERE / "expected" / "S1.json").read_text(encoding="utf-8"))
    ok({r: sha256(f) for r, f in files.items()} == {r: m["sha256"] for r, m in exp["manifest"].items()}, "manifest matches the kit")
    ok(all((kit / p).exists() for t in exp["traps"] for p in t["files"]), "every trap file exists")
    ev = next(e for e in json.loads((HERE.parent.parent / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"] if e["id"] == 19)
    ok(ev["prompt"] == exp["prompt"], "prompt matches eval 19")

    body = {r: t for r, t in text.items() if not r.startswith("LICENSE")}
    mails = [m for t in body.values() for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t)]
    ok(all(m.endswith(".invalid") for m in mails) and not any("http" in t for t in body.values()), "no links; e-mails on .invalid")
    hits = [(r, p) for r, t in body.items() for p in real_names() if re.search(p if p.startswith(r"\b") else r"\b" + p + r"\b", t)]
    ok(not hits, f"real-world name scan {hits or ''}")
    ok(all(b"\r" not in files[r].read_bytes() for r in body if not r.endswith(".pdf")), "LF line endings")
    print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} FAILURES")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
