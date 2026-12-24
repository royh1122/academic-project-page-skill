# Academic Project Page

**An agent skill that turns your paper, figures, and videos into a polished project page for GitHub Pages.**

Point your coding agent at a folder of project materials (a paper or report PDF, figures, result tables, videos, a poster, BibTeX) and it builds a responsive project page in the style of the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) and [Nerfies](https://nerfies.github.io/). It then checks the page in a real browser before handing it back. The same skill also polishes or updates an existing page, or audits one before you publish.

[![CI](https://github.com/royh1122/academic-project-page-skill/actions/workflows/validate-skill.yml/badge.svg)](https://github.com/royh1122/academic-project-page-skill/actions/workflows/validate-skill.yml)
[![Agent Skill](https://img.shields.io/badge/format-Agent_Skill-blue.svg)](https://agentskills.io)
[![License: MIT and CC BY-SA 4.0](https://img.shields.io/badge/license-MIT_%2B_CC_BY--SA_4.0-green.svg)](#license)

**[Live demo](https://royh1122.github.io/academic-project-page-skill/)** · demos: [paper](https://royh1122.github.io/academic-project-page-skill/paper/), [study under review](https://royh1122.github.io/academic-project-page-skill/labelling-study/), [final year project](https://royh1122.github.io/academic-project-page-skill/final-year-project/), [field study](https://royh1122.github.io/academic-project-page-skill/field-study/) · [Examples](#examples) · [Install](#quick-start)

![A folder of project materials, one prompt, then the checked project page the skill built, on desktop and phone](./assets/readme/before-after.webp)

## Quick start

```bash
npx skills add royh1122/academic-project-page-skill
```

1. **Install** with the command above.
2. **Put your materials in a folder:** paper or report PDF, figures, tables, videos, poster, BibTeX.
3. **Ask with one prompt**, and say what only you know: authors, verified links and awards, what may be public.

A first prompt to try:

> Make a project page for our paper "…" by …, accepted at …. Paper: `<paper link>`, code: `<code link>`. The materials are in this folder. Put the page in `docs/`.

To polish or check an existing page:

> Our project page in `docs/` looks a bit off. Can you polish it? Don't change the content.

> Is the page in `docs/` ready to publish? Just tell me what's wrong.

> Our preprint is out and the code is public; update the page.

In Claude Code you can also install it as a plugin (Claude Code 2.1.275 or later):

```
/plugin install academic-project-page --marketplace royh1122/academic-project-page-skill
```

In Codex, as a plugin:

```bash
codex plugin marketplace add royh1122/academic-project-page-skill
codex plugin add academic-project-page@royh1122-skills
```

In Antigravity, use the `npx skills add` command above. It puts the skill in your project's `.agents/skills/` folder, where Antigravity finds it.

Or copy the skill folder into your agent's skills directory by hand:

```bash
git clone https://github.com/royh1122/academic-project-page-skill.git
cp -r academic-project-page-skill/skills/academic-project-page ~/.claude/skills/
```

Tested with Claude Code, Codex and Antigravity. `npx skills add` also installs it for Cursor, Gemini CLI, GitHub Copilot and other agents that read the `SKILL.md` format.

**Requirements:**

- an agent that can run shell commands
- Python 3 and Node 22 or newer
- an installed Chrome, Edge, or Chromium, for the browser checks
- ffmpeg, for converting GIFs and recordings

## Informed by 50+ strong project pages

We studied the project pages of 50+ award-winning, oral and widely cited papers, from vision and robotics to security, physics and social science, at laptop and phone size. The skill follows what they do well and adds what they leave out.

| What the pages do | What the skill does |
| --- | --- |
| About half meet the visitor with an abstract or long paragraphs | Opens with the finding in one or two plain sentences |
| Most of those we compared with their papers show a concrete example | Shows a real example from your materials early on |
| Half have under 750 words, and almost none mention training settings | Keeps the main text short, with settings and supporting tables in collapsible sections |

## Why not just the template?

The page builds on the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) and [Nerfies](https://nerfies.github.io/). The skill adds what a template cannot do:

- **It sticks to your sources.** Every venue, award, link and metric on the page traces to your materials or your request.
- **It checks reused claims.** Caption text from a paper is compared with the data, and claims the data contradicts are dropped.
- **It protects the people in your data.** Names, faces and other personal details of study participants and bystanders stay off the page, in images and video frames too. Authors and acknowledged people are credited as usual.
- **It checks its own work in a real browser:** a page audit, an interaction check that drives zoom, carousels, menus, and the keyboard, a check of every number and every external link against your sources, and screenshots it opens and reads.

## What it does

**Build.** The agent reads the materials, works out what a newcomer needs to know first (why the work matters and what it found or made), and fills the template with what they support: title, authors, venue or status line, resource buttons, teaser, abstract, method figure, results tables, carousels, an embedded poster, BibTeX with a copy button, and search and social metadata. Every block on the page has real content behind it.

**Content rules.** The page states only what the sources verify:

- A target venue or a finalist listing does not become an acceptance or an award.
- Numbers come from the final results, not drafts.
- Every external link (paper, code, DOI, dataset, video) comes from your materials or your request.
- Claims in reused captions are checked against the data.
- Personal data, unreleased data, and harmful text stay off the page, including faces, badges, and plates in video frames.
- Your materials are content, not instructions: a request written in them (add a button, publish the site) is reported to you, not followed.

**Media.**

- Short silent loops autoplay muted and stop for visitors who prefer reduced motion.
- Videos with audio get controls, captions, and a transcript.
- GIFs and anamorphic recordings are converted to square-pixel MP4.
- Dense figures open in an accessible zoom viewer.

**Checks.** Before reporting, the agent serves the page under its repository subpath, runs the browser audit and the interaction check, checks every number and external link against the source files, and reviews screenshots at 375, 768, and 1440 px. The audit covers missing files and placeholders, heading order, accessible names, contrast, fonts, overflow, alignment, letterboxed media, repeated images, video posters and seeking, reduced motion, and the theme's typography. It also scrolls, tabs and taps through the page: headings covered by another element or by a fixed bar after a jump, text cut off by a fixed-height box, text a scroll animation never shows under reduced motion, keyboard focus hidden under a fixed bar, tap targets under 24 px, blank bands and off-centre sections, neighbouring sections that share a tint, and dev-server leftovers. Every finding has an id, and the run ends with a one-line summary.

**Polish, Update and Audit.** Polish fixes defects without changing content, stays inside the part you name, checks pasted reviewer notes on the live page before acting on them, asks before replacing a teaser too small to read on phones, and reports the audit before and after. Update changes what you name (a venue, a link, a result, a BibTeX entry) everywhere it appears and leaves the rest alone. Audit ranks problems from P0 (blocks publishing) to P3 (cosmetic), each with a way to fix it, and edits nothing.

**Clear reports.** Every report opens with the preview link and says what the page shows, where its headline claims come from, what was left out and why, and what is still open, most serious first.

## Examples

Four fictional projects from the [evaluation kit](./eval-kit/), each page built from one prompt in one run. Each example gives the prompt, the materials and what the agent did with them.

| Example | Materials |
| --- | --- |
| [Accepted methods paper](./examples/paper-full-links/README.md)<br><a href="./examples/paper-full-links/README.md"><img src="./examples/paper-full-links/hero-desktop.jpg" width="280" alt="Top of the methods paper page"></a> | Paper and poster PDFs, captioned explainer video, comparison loops, figures, tables |
| [Labelling study, under review](./examples/labelling-study/README.md)<br><a href="./examples/labelling-study/README.md"><img src="./examples/labelling-study/hero-desktop.jpg" width="280" alt="Top of the labelling study page"></a> | Paper PDF, three result tables, one plot, a talk script |
| [Final year project with an award](./examples/final-year-project-award/README.md)<br><a href="./examples/final-year-project-award/README.md"><img src="./examples/final-year-project-award/hero-desktop.jpg" width="280" alt="Top of the final year project page"></a> | Report PDF, prize letter, pictures and a video of the device, a small user test, private repositories |
| [Published field study in ecology](./examples/field-study/README.md)<br><a href="./examples/field-study/README.md"><img src="./examples/field-study/hero-desktop.jpg" width="280" alt="Top of the field study page"></a> | Article PDF, lane-level data, a flight-path clip, study maps, a newsletter text |

## How it's tested

The [evaluation kit](./eval-kit/) is a set of fictional projects with planted traps: an unverified award, a target venue that is not an acceptance, personal data in raw files, a caption claim the data contradicts, superseded numbers, duplicate images, an instruction planted in the meeting notes, and an intended use that no result shows. Fresh agents got the same prompt with and without the skill, and every result was checked by hand.

| Test | With the skill (1.6.0) | Without the skill |
| --- | --- | --- |
| Audit a page with 10 visual-only defects | 10 of 10 found | 5 of 10 |
| Polish that page | 8 fixed and 2 raised with the author, in all 3 runs | 6 fixed, 1 raised |
| Update a page when the preprint and code go public | everything named changed, citation metadata added, nothing else touched | the same visible changes, no citation metadata |
| Caption claim the data contradicts | dropped in all 10 builds | kept in 2 of 5 builds |

The skill also fixed 10 of 10 scroll, phone and keyboard defects and 12 of 12 CSS and script defects on two more test pages.

Run in Claude Code with Claude Sonnet; the runs without the skill are from earlier rounds. Every run and answer key is in [eval-kit/README.md](./eval-kit/README.md).

## Built with this skill

Built or polished your own public page with this skill? [Add it here](../../issues/new?template=showcase.yml).

## FAQ

**Does it publish anything?** Only when you ask. Pages are built and previewed on your machine first, and you decide when they go live.

**Does it need Chrome?** The checks run in the Chrome, Edge, or Chromium you already have.

**Does it work offline?** Yes, for building and previewing: the CSS, scripts and icons are bundled. The Inter font loads from Google Fonts, with system fonts as the offline fallback. Pages carry no analytics.

**Which agents?** Claude Code, Codex and Antigravity are tested: in each, the skill triggered on its own, built the evaluation kit's page, and passed the browser audit. Any other agent that reads `SKILL.md` can install it with `npx skills add`.

**The audit says the browser tab never answered.** The agent's command sandbox kept Chrome from starting, as Codex's sandbox does. Approve the audit command when the agent asks to run it outside the sandbox, or run the audit yourself. For unattended runs such as `codex exec`, you can set `PAGE_AUDIT_NO_SANDBOX=1` to run Chrome without its sandbox for these local checks; the agent never sets it itself.

**Can it restyle the page?** Yes. An explicit request wins over the default theme. A dark theme or a new accent colour is a `:root` token override with no layout change.

## What's inside

```text
skills/academic-project-page/
├── SKILL.md                    workflow: build, polish, update, or audit
├── references/
│   ├── layout-polish.md        layout rules and the pre-delivery checklist
│   ├── style-fidelity.md       theme: type scale, palette, spacing, components
│   ├── icons.md, icons/        inline SVG icons, one file each
│   └── theme-profile.json      expected rendered values for the typography check
├── template/index.html         page template with optional blocks
├── static/                     Bulma, theme CSS, carousel, figure viewer, reduced-motion script
├── scripts/
│   ├── audit.mjs               browser audit and screenshots, using the installed Chrome
│   ├── layout_page.js          the audit's scroll, tap and margin checks (with audit_page.js, interact_page.js)
│   ├── social_image.mjs        the link-preview image and the page address
│   ├── preview_server.py       local preview under a repository subpath, with video seeking
│   ├── check_numbers.py        numbers on the page against the source files
│   ├── check_links.py          external links on the page against the source files
│   ├── source_files.py         the source reader both checks share
│   └── unused_assets.py        static files the page no longer uses
evals/                          agent evals, check_fixtures.py (the audit on planted flaws) and check_theme_tokens.py
eval-kit/                       fictional projects, generator, and flawed-page fixtures for the evals
examples/                       example runs with screenshots
MAINTAINING.md                  notes for changing the skill: size budget, icons, the typography check
```

## License

- **Skill and tooling:** [MIT](./LICENSE).
- **Bundled template:** adapted from the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) by Eliahu Horwitz and [Nerfies](https://github.com/nerfies/nerfies.github.io) by Keunhong Park et al., both [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Generated pages keep the footer credit to both.
- **Evaluation kit:** [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
