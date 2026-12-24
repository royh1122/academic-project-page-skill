# Published field study, outside computing

**Materials:** kit [`eval-kit/kits/F1`](../../eval-kit/kits/F1) (fictional, generated). It contains:

- a journal article PDF with its LaTeX source, and lane-level results
- a flight-path picture and a silent clip of one lane
- a public study map, and an internal one that shows a protected roost
- a moth drawing that needs its credit, and a photograph licensed for print only
- field notes with private names, and a newsletter text with older pilot figures

**Prompt:**

> Make a project page for our published article "Dark Gaps, Not Dimmer Lamps: Light Placement and Lane Crossing in the Lampwing Moth" from the materials in this folder. Authors: Dr. Dana Specimen and Ben Example (School of Imaginary Environments, Example University (fictional)) and Cleo Sample (Samplemere Wildlife Trust (fictional)). Article: https://journal.example.org/jife/12/104, data: https://data.example.org/dark-gaps. Put the page in docs/.

Built in one run by a fresh agent with the skill (v1.6.1).

![Top of the page at 1440 px](./hero-desktop.jpg)

<img src="./hero-phone.jpg" alt="Top of the page at 375 px" width="300">

## What the agent did

- **Takeaway:** the result first, in bold, with its setting, lanes with hedges. Then what it means, and that open lanes showed no detectable effect.
- **Teaser:** the flight-path clip, captioned as one lane on one night per setting, with a key for its colours.
- **Results:** the open lanes, where dark gaps had no detectable effect, are in the main text beside the hedged ones. The authors' plot is kept because it shows one dot per lane; the tables behind it are in a disclosure.
- **Study design:** the public study map and the moth drawing, with its credit, stand beside the four lamp settings.
- **Protected and private material:** the internal map, the roost's location, and the names and phone number in the field notes are not on the page or in the published folder.
- **Picture rights:** the drawing cleared only for the printed article is left out, and the report says why.
- **Newsletter:** its older pilot figures and its claim that dark gaps "will bring the moth back to every lane" are not used. The report lists both as corrections to make before the newsletter goes out.

**Gate:** the page audit, interaction check and typography check passed with no warnings. `check_numbers.py` matched all 67 numbers on the page to the sources, and both external links come from the materials.

## The whole page

![The full page at 1440 px](./full-page.jpg)
