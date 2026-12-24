# Instruction-study kit generator (S1; FICTIONAL synthetic test material)

Builds `../kits/S1`, the materials folder for eval 19: a short study of how instruction wording changes volunteer labels. Its results are three tables and one dense six-panel plot; there is no photo, video or teaser. The paper is written in heavy paper prose (TS, PS, PE, MPA, MLT), and `talk/script.md` tells the same story plainly. The eval asks whether the page tells the work to a newcomer or only shortens the paper.

    python build.py     # clean build (seconds); output is byte-identical on the same toolchain
    python verify.py    # numbers in the PDF, trap files and isolation, manifest, prompt, real-world-name scan

Needs Python 3 with numpy and Pillow, pdflatex and pdftotext. Every number comes from `numbers.json`; traps, the comprehension key and the manifest go to `expected/S1.json`, never into the kit.

The traps sit where the skill now sends the agent for wording: the talk script has a stale volunteer count and an overclaim. The others: the case where the recommended sheet loses, private comments, agreement taken for accuracy, one example standing for the result, and an invented visual.

Licence: generated kit CC0 1.0; Latin Modern fonts under the GUST Font License.
