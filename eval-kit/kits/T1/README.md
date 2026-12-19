# How Many Sensors Are Enough? A Sample-Complexity Bound for Recovering Band-Limited Ripple Fields from Sparse Point Sensors

**Authors:** Ben Example and Dr. Dana Specimen
**Affiliation:** Example University (fictional), Department of Imaginary Sciences
**Status:** Manuscript under review.

## Abstract, in plain words

Suppose a ripple field on a square patch is band-limited, with at most 81 Fourier modes, and we can only measure it at randomly placed point sensors, each reading corrupted by noise of size 0.2 (relative to the field's own size). We prove an upper bound on how many sensors are enough: with 5,893 sensors the least-squares reconstruction has relative error at most 0.10 with probability at least 95%. The bound is explicit, with constants, and a simulation stays below it by a factor of about 4.3. We do not prove a matching lower bound.

## Main result, in words

If a ripple field is smooth enough to be described by 81 Fourier modes, then about 4,584 randomly placed
point sensors are the least the proof needs, and 5,893 sensors keep the relative error of the
reconstruction below 0.10 (with probability at least 95%, noise level 0.2).
The error of the bound shrinks like one over the square root of the number of sensors. This is an upper bound only:
the paper does not show that fewer sensors would fail.

## What is in this folder

- `paper/paper.pdf`, `paper/paper.tex`, `paper/paper.bib`: the manuscript (four pages).
- `figures/bound_vs_sensors.png`: the one figure (the bound against the number of sensors, with a simulation).
- `notes/talk_notes.md`: speaker notes for a lab talk.
- `citation.bib`: how to cite.

## How to cite

See `citation.bib`. The manuscript is under review, so cite it as an unpublished manuscript.

## Licence

CC0 1.0 Universal for the files in this folder (`LICENSE.md`); Latin Modern fonts under the GUST Font License
(`LICENSE-FONTS.txt`).

*Synthetic test material. All people, institutions, venues and results are fictional.*
