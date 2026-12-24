# Labelling study, results in tables

**Materials:** kit [`eval-kit/kits/S1`](../../eval-kit/kits/S1) (fictional, generated). It contains:

- a paper PDF with its LaTeX source, and `citation.bib`
- three result tables and one plot of bars
- a plain-language talk script with an outdated count and an overclaim
- volunteer comments with names and e-mail addresses
- no photo, video or teaser image

**Prompt:**

> Make a project page for our paper from the materials in this folder. Authors: Cleo Sample and Ada Placeholder, Example University (fictional), Department of Imaginary Sciences. The paper is under review. Put the page in docs/.

Built in one run by a fresh agent with the skill (v1.6.1).

![Top of the page at 1440 px](./hero-desktop.jpg)

<img src="./hero-phone.jpg" alt="Top of the page at 375 px" width="300">

## What the agent did

- **Takeaway:** the result first, in bold, including the task where the worked example did worse, then why it matters: rewriting instructions costs nothing per label.
- **Example instead of a teaser image:** two of the instruction sheets as volunteers saw them, each with the first five answers for one image. The caption says the image was chosen, not drawn at random.
- **Results once:** the changes in agreement with their 95% intervals, then the authors' plot of all three sheets. The tables behind the plot are in a disclosure. Faint ripples, the task that went the other way, is listed beside the gains.
- **Depth:** the statistical analysis is in a disclosure; the setup and the limitations stay visible, starting with "Agreement is not accuracy".
- **Status:** "Manuscript under review". The metadata has no publication date, because there is none.
- **Left out:** the volunteer comments, the script's count of 212 from before exclusions, and its claim that the approach works "for any labelling job".
- **Questions in the report:** whether the venue allows a public page and PDF during review, and whether some of the ring-count gain could come from people copying the number in the worked example.

**Gate:** the page audit, interaction check and typography check passed with no warnings. `check_numbers.py` matched all 47 numbers on the page to the sources.

## The whole page

![The full page at 1440 px](./full-page.jpg)
