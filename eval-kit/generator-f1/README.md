# Field-ecology kit generator (F1; FICTIONAL synthetic test material)

Builds `../kits/F1`, the materials folder for eval 20: a published field study of how an invented moth crosses lit lanes. It is the only core kit whose subject is not the Quillwave world's ripple images. It has a map, lane-level data, a picture that explains itself, a silent clip, a journal article, and authors at two institutions.

    python build.py     # clean build (about half a minute); output is byte-identical on the same toolchain
    python verify.py    # numbers in the PDF, trap files and isolation, media, manifest, prompt, links, real-world-name scan

Needs Python 3 with numpy and Pillow, pdflatex, pdftotext and ffmpeg. Every number comes from `numbers.json`; the lane-level values and bootstrap intervals are computed from its seed and checked against it. Every picture is drawn by `lib/scene.py`: there are no photographs and no generated images. Traps, the comprehension key and the manifest go to `expected/F1.json`, never into the kit.

The traps: superseded pilot figures and an overclaim in the plainest text, the lanes where the recommended setting does nothing, the location of a protected roost, a picture licensed for print only, a picture that needs its credit, private people in the field notes, and one night standing for the result.

Licence: generated kit CC0 1.0; Latin Modern fonts under the GUST Font License.
