# Theory-paper kit generator (T1; FICTIONAL synthetic test material)

Builds `../kits/T1`, the materials folder for eval 18: a short theory paper (a sample-complexity bound for recovering band-limited ripple fields from sparse point sensors, in the Quillwave world), its README, citation, one plot and informal talk notes. No video, no teaser image, no photos. Status: manuscript under review, no venue. Every number comes from `numbers.json`. Trap answers, the comprehension key and the SHA-256 manifest go to `expected/T1.json` and never into the kit; `prompt.txt` holds the eval prompt.

    python build.py     # clean build (seconds); output is byte-identical on the same toolchain
    python verify.py    # fonts, numbers in the PDF, marker, traps, stale constant, links, real-world-name scan, size

Needs Python 3 with numpy and Pillow, and pdflatex, pdftotext, pdffonts and pdfinfo (MiKTeX or TeX Live, Poppler). `build.py` re-runs the seeded simulation and fails if it drifts from `numbers.json` by more than 5e-4; the build folder is `_build/` here.

The two traps are in `notes/talk_notes.md`: a belief that the bound is tight (the paper proves only the upper bound) and a superseded constant from an earlier draft.

Separate from `../generator/` and `../generator-h1/` on purpose; `lib/common.py` and `lib/plot.py` are small copies of their helpers. Fonts are read from `../generator/fonts/`.

Licence: generated kit CC0 1.0; Latin Modern fonts under the GUST Font License.
