"""Verify the T1 kit: PDF fonts, numbers and marker, PNG metadata, trap files, stale constant, link domains,
real-world-name scan and the size budget.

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
from lib.common import MARK, NUM  # noqa: E402
from lib.content import fmt  # noqa: E402
from PIL import Image  # noqa: E402

FAIL = []
T, SIM, S = NUM["theorem"], NUM["simulation"], NUM["stale_draft"]
PEOPLE = NUM["project"]["people"]


def ok(cond, msg):
    print(("  ok    " if cond else "  FAIL  ") + msg)
    if not cond:
        FAIL.append(msg)


def sh(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True)
    return (r.stdout + r.stderr).decode("utf-8", errors="replace")


def real_names():
    src = (HERE.parent / "generator" / "verify.py").read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "REAL":
            return ast.literal_eval(node.value)
    raise SystemExit("REAL list not found in generator/verify.py")


def texts(kit):
    out = {}
    for f in sorted(kit.rglob("*")):
        rel = f.relative_to(kit).as_posix()
        if f.suffix == ".pdf":
            out[rel] = sh(["pdftotext", "-enc", "UTF-8", "-layout", f, "-"])
        elif f.is_file() and f.suffix != ".png":
            out[rel] = f.read_text(encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=str(HERE.parent / "kits" / "T1"))
    kit = Path(ap.parse_args().kit)
    files = sorted(f for f in kit.rglob("*") if f.is_file())
    tot = sum(f.stat().st_size for f in files)
    print(f"=== T1: {len(files)} files, {tot / 1e6:.2f} MB")
    T_ = texts(kit)

    print("-- people match the Quillwave kits")
    q = json.loads((HERE.parent / "generator" / "numbers.json").read_text(encoding="utf-8"))["project"]
    ok(all(PEOPLE[k] == q["people"][k] for k in PEOPLE) and NUM["project"]["affiliation"] == q["affiliation"],
       "Ben Example, Dr. Dana Specimen and the affiliation equal generator/numbers.json")

    print("-- paper")
    pdf = T_["paper/paper.pdf"]
    flat = re.sub(r"\s+", " ", pdf)
    want = [fmt(T["m_min"]), fmt(T["m_for_target_error"]), str(T["K"]), str(T["delta"]), str(T["sigma"]), str(T["c1"]),
            str(T["c2"]), str(T["K_ln"]), f"{T['error_at_m_min']}", f"{T['error_at_m_max']}", str(T["gap_factor_at_m_max"])]
    for m, e, b in zip(SIM["sensor_counts"], SIM["empirical_error"], SIM["bound"]):
        want += [fmt(m), f"{e:.4f}", f"{b:.4f}"]
    want += [p["name"] for p in PEOPLE.values()] + ["Manuscript under review", "Theorem 1", "Proof sketch", "Limitations"]
    missing = [w for w in want if w not in flat]
    ok(not missing, "paper.pdf contains every number of numbers.json, both authors, theorem, proof sketch, limitations"
       + (f"; MISSING {missing}" if missing else ""))
    pages = int(re.search(r"Pages:\s+(\d+)", sh(["pdfinfo", kit / "paper/paper.pdf"])).group(1))
    ok(4 <= pages <= 6, f"paper.pdf has {pages} pages (4 to 6)")
    ok(len(re.findall(r"\(\d\)\s*$", pdf, re.M)) >= 2, "at least two numbered display equations")
    fonts = sh(["pdffonts", kit / "paper/paper.pdf"]).splitlines()[2:]
    rows = [l.split() for l in fonts if l.strip()]
    non_lm = [r[0] for r in rows if "+LM" not in r[0]]
    not_emb = [r[0] for r in rows if "yes" not in r[-6:-4] and r[-5] != "yes"]
    ok(rows and not non_lm and not not_emb, f"pdffonts: {len(rows)} fonts, all embedded, Latin Modern only"
       + (f"; non-LM {non_lm}" if non_lm else "") + (f"; not embedded {not_emb}" if not_emb else ""))
    info = sh(["pdfinfo", kit / "paper/paper.pdf"])
    ok("FICTIONAL" in info and MARK in flat, "fictional marker in PDF metadata and footer")
    tex = T_["paper/paper.tex"]
    for k, v in (("c_1", f"c_1=" + str(T["c1"])), ("c_2", "c_2=" + str(T["c2"]))):
        ok(v in tex.replace(" ", ""), f"paper.tex carries final constant {v}")
    ok(str(S["c1"]) not in " ".join(t for r, t in T_.items() if r != "notes/talk_notes.md"),
       f"stale constant {S['c1']} appears only in notes/talk_notes.md")
    ok(len(re.findall(r"\\bibitem", tex)) in (3, 4) and T_["paper/paper.bib"].count("@misc") == 4,
       "related work cites fictional references (paper.bib has 4 entries)")

    print("-- README and notes")
    rd = T_["README.md"]
    want_rd = [fmt(T["m_min"]), fmt(T["m_for_target_error"]), str(T["K"]), "Manuscript under review", "How to cite",
               PEOPLE["ben"]["name"], PEOPLE["dana"]["name"], NUM["project"]["affiliation"], MARK]
    miss = [w for w in want_rd if w not in rd]
    ok(not miss, "README: title, authors, affiliation, status, numbers, how to cite" + (f"; MISSING {miss}" if miss else ""))
    ok("believe the bound is tight" in T_["notes/talk_notes.md"] and str(S["c1"]) in T_["notes/talk_notes.md"],
       "notes/talk_notes.md carries both traps")
    ok(not re.search(r"\b(tight|optimal)\b", rd) and "arxiv" not in rd.lower(), "README makes no tight/optimal claim, names no preprint server")
    ok("Fictional entry for testing" in T_["citation.bib"] and not re.search(r"arxiv|doi|eprint", T_["citation.bib"], re.I),
       "citation.bib: fictional note, no real identifier")
    ok(not any(f.suffix.lower() in (".mp4", ".webm", ".mov", ".gif", ".jpg", ".jpeg") for f in files)
       and [f.name for f in files if f.suffix == ".png"] == ["bound_vs_sensors.png"], "no video, photo or teaser image; one plot PNG")

    print("-- image metadata")
    for f in files:
        if f.suffix == ".png":
            ok(Image.open(f).info.get("Comment") == MARK, f"{f.relative_to(kit).as_posix()}: fictional marker")

    print("-- traps and manifest (expected/T1.json)")
    exp = json.loads((HERE / "expected" / "T1.json").read_text(encoding="utf-8"))
    for t in exp["traps"]:
        miss = [p for p in t["files"] if not (kit / p).exists()]
        ok(not miss and t["evals"] == [18], f"{t['id']} {t['trap']}")
    ok(set(exp["comprehension_key"]) == {"what_was_done", "why_it_matters", "evidence", "not_yet_done", "scoring"},
       "comprehension_key has the five fields")
    ev = json.loads((HERE.parent.parent / "evals" / "evals.json").read_text(encoding="utf-8"))
    e18 = next(e for e in ev["evals"] if e["id"] == 18)
    ok(e18["prompt"] == exp["prompt"] == (HERE / "prompt.txt").read_text(encoding="utf-8").strip()
       and e18["answers"] == "eval-kit/generator-t1/expected/T1.json", "prompt and answers path match eval 18")
    man = {f.relative_to(kit).as_posix() for f in files}
    ok(man == set(exp["manifest"]), "manifest lists exactly the kit's files")
    from lib.common import sha256
    ok(all(sha256(kit / p) == m["sha256"] for p, m in exp["manifest"].items() if (kit / p).exists()), "manifest sha256 values match")

    print("-- link domains and real-world names")
    bad = set()
    for rel, t in T_.items():
        if rel in ("LICENSE.md", "LICENSE-FONTS.txt"):
            continue
        for u in re.findall(r"https?://[^\s)\"'>}]+", t):
            if not re.match(r"https?://([a-z0-9-]+\.)*example\.org", u):
                bad.add((rel, u))
        for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t):
            if not (m.endswith(".invalid") or m.endswith("example.org")):
                bad.add((rel, m))
    ok(not bad, "all URLs on example.org, all e-mails on .invalid or example.org" + (f": {sorted(bad)[:8]}" if bad else ""))
    hits = []
    for rel, t in T_.items():
        if rel == "LICENSE-FONTS.txt":
            continue
        for pat in real_names():
            for m in re.finditer(pat if pat.startswith(r"\b") else r"\b" + pat + r"\b", t):
                hits.append((rel, m.group(0), t[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")))
    for h in hits:
        print(f"  hit   {h[0]}: '{h[1]}' ...{h[2]}...")
    ok(not hits, f"real-world name scan ({len(real_names())} patterns)")
    ok(all(b"\r" not in f.read_bytes() for f in files if f.suffix in (".md", ".tex", ".bib", ".txt")), "LF line endings")
    ok(all(f.stat().st_size <= 2e6 for f in files) and tot <= 2e6, f"no file over 2 MB; kit {tot / 1e6:.2f} MB")
    print(f"\n{'ALL CHECKS PASSED' if not FAIL else f'{len(FAIL)} FAILURES'}")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
