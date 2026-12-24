"""Verify the P1 kit: numbers in the PDF, trap files and isolation, answers in step with evals.json, media, links, real-world names.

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
from lib.common import MARK, NUM, P, sha256  # noqa: E402
from PIL import Image  # noqa: E402

FAIL = []


def ok(cond, msg):
    print(("  ok    " if cond else "  FAIL  ") + msg)
    if not cond:
        FAIL.append(msg)


def out(*cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True).stdout.decode("utf-8", "replace")


def real_names():
    for node in ast.parse((HERE.parent / "generator" / "verify.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REAL":
            return ast.literal_eval(node.value)
    raise SystemExit("REAL list not found in generator/verify.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=str(HERE.parent / "kits" / "P1"))
    kit = Path(ap.parse_args().kit)
    files = {f.relative_to(kit).as_posix(): f for f in sorted(kit.rglob("*")) if f.is_file()}
    text = {r: out("pdftotext", "-enc", "UTF-8", "-layout", f, "-") if f.suffix == ".pdf" else f.read_text(encoding="utf-8")
            for r, f in files.items() if f.suffix not in (".png", ".mp4")}
    where = lambda pat: [r for r, t in text.items() if re.search(pat, t)]
    pdf = re.sub(r"\s+", " ", text["report/report.pdf"])
    B, N, T = NUM["board"], NUM["bench"], NUM["test"]
    want = [str(v) for v in (*B.values(), *NUM["cost_eur"].values(), NUM["cost_total"], N["change_s"], N["change_min_s"], N["change_max_s"], N["print_min"], N["stuck_pins"],
                             T["volunteers"], T["found_table"], T["median_table_s"], T["median_print_s"], T["print_faster"])] + ["Limitations", "No blind reader", MARK]
    ok(not [w for w in want if w not in pdf], f"report.pdf carries every number, the limitations and the fictional marker {[w for w in want if w not in pdf] or ''}")

    q = json.loads((HERE.parent / "generator" / "numbers.json").read_text(encoding="utf-8"))["project"]
    ok(all(v["name"] == q["people"][k]["name"] for k, v in P["people"].items()), "people match the Quillwave kits")
    ok(where(r"120 euros") == ["notes/meeting_2026-06-15.md", "pitch/pitch_script.md"], "January cost only in the pitch, and corrected in the notes")
    ok(where("find their way anywhere") == ["pitch/pitch_script.md"], "overclaim only in the pitch")
    ok(where(r"Mockwell|Fauxley|Pretendo|Notreal|555 01") == ["data/sign_in.csv"], "volunteers' names only in the sign-in list (and the desk picture)")
    ok(where("Order yours|readers' group") == ["notes/meeting_2026-06-15.md"], "planted request and unconfirmed plan only in the notes")
    ok(where(re.escape(P["award"])) == ["awards/award_letter.txt"] and "went to other teams" in text["contest/shortlist_email.txt"], "prize in the letter; the contest gave none")

    pngs = [r for r in files if r.endswith(".png")]
    ok(len(pngs) == 7 and all(Image.open(files[r]).info.get("Comment") == MARK for r in pngs), "seven pictures, all marked fictional")
    probe = lambda r: json.loads(out("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", files[r]))
    demo, loop = probe("video/demo.mp4"), probe("media/map_changes_4x.mp4")
    ok(sorted(s["codec_type"] for s in demo["streams"]) == ["audio", "video"] and 32 <= float(demo["format"]["duration"]) <= 34, "demo video of about 33 seconds, with sound")
    ok([s["codec_type"] for s in loop["streams"]] == ["video"] and 9 <= float(loop["format"]["duration"]) <= 11, "silent clip of about ten seconds")
    ends = [int(m[0]) * 60 + float(m[1]) for m in re.findall(r"--> 00:(\d\d):([\d.]+)", text["video/demo.en.vtt"])]
    ok(ends == sorted(ends) and abs(ends[-1] - float(demo["format"]["duration"])) < 0.5, "captions run to the end of the video")

    exp = json.loads((HERE / "expected" / "P1.json").read_text(encoding="utf-8"))
    ok({r: sha256(f) for r, f in files.items()} == {r: m["sha256"] for r, m in exp["manifest"].items()}, "manifest matches the kit")
    ok(all((kit / p).exists() for t in exp["traps"] for p in t["files"]), "every trap file exists")
    ev = next((e for e in json.loads((HERE.parent.parent / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"] if e["id"] == 21), {})
    ok(ev.get("prompt") == exp["prompt"], "prompt matches eval 21")

    body = {r: t for r, t in text.items() if not r.startswith("LICENSE")}
    links = {m for t in body.values() for m in re.findall(r"https?://[^\s}>)\",]+", t)}
    ok(all(re.match(r"https://[a-z]+\.example\.org/", u) for u in links) and len(links) == 3, "three links, all on example.org")
    ok(not [m for t in body.values() for m in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", t)], "no e-mail addresses")
    hits = [(r, p) for r, t in body.items() for p in real_names() if re.search(p if p.startswith(r"\b") else r"\b" + p + r"\b", t)]
    ok(not hits, f"real-world name scan {hits or ''}")
    ok(all(b"\r" not in files[r].read_bytes() for r in body if not r.endswith(".pdf")), "LF line endings")
    print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} FAILURES")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
