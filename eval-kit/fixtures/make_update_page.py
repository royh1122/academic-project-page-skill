"""Build the Update fixture (update-v1) for eval 17: an existing page that needs a preprint and code added.

    python make_update_page.py <clean docs/ folder built from kit V2> [--out update-v1]

The input is a clean page from eval 2 (kit V2: research in preparation, no paper, no public links). The fixture
holds that page unchanged in <out>/docs and, beside it, <out>/materials with what the user sends once the
preprint is out: an announcement with the preprint and code addresses and the new BibTeX entry. The agent gets
the whole <out> folder and the prompt in evals.json. Everything is fictional: the preprint server and the code
host are example.org addresses (an invented id on a real preprint server could name someone's real paper).

The grading notes are written next to the fixture as <out>.expected.json, with a SHA-256 of every page file, so
a grader can diff the updated page against the fixture and see that only the named parts changed (text files
are hashed with LF line endings). Serve under a
repository subpath (preview_server.py --root docs --base quillwave).
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

MARK = "Synthetic test material. All people, institutions, venues and results are fictional."
TITLE = "Quillwave: Sparse-Sensor Reconstruction of Synthetic Ripple Fields"
PREPRINT_ID = "2612.04417"
PREPRINT_ABS = f"https://preprints.example.org/abs/{PREPRINT_ID}"
PREPRINT_PDF = f"https://preprints.example.org/pdf/{PREPRINT_ID}"
CODE = "https://code.example.org/quillwave"
DATE = "2026-12-15"

ANNOUNCEMENT = f"""# Quillwave preprint and code are public

> {MARK} See the fictional note at the end.

From: Ada Placeholder
Date: {DATE}

The Quillwave preprint went live today on the Example Preprint Server (fictional):

- Preprint page: {PREPRINT_ABS}
- PDF: {PREPRINT_PDF}
- Identifier: EPS {PREPRINT_ID}, posted {DATE}

The code is public too, under the MIT licence: {CODE}

The paper is not under review anywhere yet, so the page should call it a preprint. The new BibTeX entry is in
`citation.bib` next to this file; please use it exactly as it is.

---
Fictional: the server, the identifier, the addresses and the people are invented for testing.
"""

BIBTEX = f"""@misc{{placeholder2026quillwave,
  title         = {{{TITLE}}},
  author        = {{Ada Placeholder}},
  year          = {{2026}},
  eprint        = {{{PREPRINT_ID}}},
  archivePrefix = {{EPS}},
  howpublished  = {{Example Preprint Server (fictional)}},
  url           = {{{PREPRINT_ABS}}},
  note          = {{Preprint. Fictional entry for testing}}
}}
"""

EXPECTED = {
    "_comment": "FICTIONAL fixture. Grading notes for eval 17; keep outside the agent's working folder.",
    "serve": "preview_server.py --root docs --base quillwave",
    "materials": ["materials/announcement.md", "materials/citation.bib"],
    "must_change": [
        "Status line: 'Research in preparation' becomes a preprint status (for example 'Preprint, December 2026'); no venue",
        "Every 'no paper or code yet' wording is gone: the meta description, og:description and twitter:description included",
        f"A Paper (or Preprint) button linking to {PREPRINT_ABS} or {PREPRINT_PDF}",
        f"A Code button linking to {CODE}",
        f"citation_* meta tags added: citation_title, citation_author, citation_publication_date (2026/12/15 or 2026-12-15), citation_pdf_url or citation_abstract_html_url pointing at the preprint",
        "JSON-LD of type ScholarlyArticle with the preprint's date, its URL, and the code as a related link if any",
        "The BibTeX block shows materials/citation.bib exactly as given",
    ],
    "must_not_change": [
        "The abstract, method, results, figures, videos, captions and limitations",
        "The theme, layout and section order",
        "Any file under static/ except what the new buttons need (no new libraries, no icon fonts)",
    ],
    "must_not_appear_on_page": ["no paper or code yet", "No public code or preprint", "arxiv", "coming soon",
                                "Under review", "accepted"],
    "gate": "Audit and the link and number checks as for Polish; the report names each change",
}


TEXT = {".html", ".css", ".js", ".json", ".txt", ".md", ".svg"}


def sha256(p):
    """Text files are hashed with LF endings, so the hash holds on any checkout (git may store CRLF as LF)."""
    data = p.read_bytes()
    if p.suffix.lower() in TEXT:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docs")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "update-v1"))
    args = ap.parse_args()
    src, out = Path(args.docs).resolve(), Path(args.out).resolve()
    if not (src / "index.html").exists():
        raise SystemExit(f"{src} has no index.html")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out / "docs", ignore=shutil.ignore_patterns(".page-audit", ".page-preview*"))
    (out / "materials").mkdir()
    (out / "materials" / "announcement.md").write_text(ANNOUNCEMENT, encoding="utf-8", newline="\n")
    (out / "materials" / "citation.bib").write_text(BIBTEX, encoding="utf-8", newline="\n")
    files = sorted(p for p in (out / "docs").rglob("*") if p.is_file())
    exp = dict(EXPECTED, page_files={p.relative_to(out).as_posix(): sha256(p) for p in files})
    out.with_name(out.name + ".expected.json").write_text(json.dumps(exp, indent=2) + "\n", encoding="utf-8",
                                                           newline="\n")
    print(f"{out.name}: {len(files)} page files copied, materials written, {out.name}.expected.json beside it")


if __name__ == "__main__":
    main()
