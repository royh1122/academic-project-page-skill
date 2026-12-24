# Changelog

Versions match `metadata.version` in `skills/academic-project-page/SKILL.md`. Development history before the first release is not included.

## 1.6.1

**Look**

- **Venue or status** is a grey pill again, so an acceptance stands out in the header.
- **Resource buttons** all have the same solid colour.
- **Takeaway:** the main sentence comes first, in bold; the rest is regular text at a slightly smaller size.

**Behaviour**

- **Main results appear once** in the main flow, in the form that reads best. A second form that repeats them, such as a table behind a chart, goes in a disclosure.

**Fixes**

- The arXiv icon is readable at button size.
- The link-preview image shows the page's figure when its images load lazily, instead of the title alone.
- The number, link and unused-file checks no longer stop with an error when the console cannot display a character.

**Tested**

- The four examples were built again from scratch with this version. All four pass the audit with no warnings, and each shows its main results once.

## 1.6.0

Informed by a study of 50+ project pages from award-winning, oral and widely cited papers.

**New**

- **Pages written for a newcomer.** The page tells the work to someone who has not read the paper instead of shortening the paper. A one- or two-sentence takeaway above the teaser says why the work matters and what it found, proved, built or collected; an unfinished project gives its aim and status. Wording comes from the plainest source, facts from the final one, and the abstract stays as written.
- **A refreshed look.** One reading column, quiet left-aligned headings, and soft section bands that alternate by themselves, without edge lines. The first button is solid and the rest are outlined, long BibTeX lines wrap, and `is-wide` lets a dense figure pass the column. The font, palette and section order are unchanged.
- **Example block.** When the materials hold a real case that helps a newcomer, the page shows it early, with its source and how typical it is. Examples are never invented.
- **Bar chart** in HTML and CSS, for a finding that compares a few values. The project's own plot stays when it shows more, such as single observations or intervals.

**Behaviour**

- **Results in view.** The main results table, the uncertainty behind the headline result, the limitations, and the cases where the work loses or finds nothing stay visible. Protocol, settings and supporting tables go in disclosures.
- **Existing pages keep their own look.** Polish and Audit judge a page by its own design. A page built with an earlier version is not restyled; its style differences take one line in the report.
- **"Hard to follow"** is a new P2 finding for a page that leaves its result or key terms unexplained. Polish suggests changes and rewrites only when asked.

**Fixes**

- The audit no longer reports a results plot inside a disclosure as a hidden method figure (`method-hidden`), and it accepts figures that pass the column on both sides.
- A manuscript without a publication date gets no made-up date in its metadata.
- The audit waits for the layout to settle after each change of width, so a page that needs a moment to adjust is no longer reported as overflowing.
- An extra or missing closing tag, such as a stray `</div>` that pushes the BibTeX box out of the page column, is now reported (`malformed-source`), with its line.

**Tested**

- Sixteen build, polish, audit and update runs with fresh agents, plus two repeat polish runs after a fix. The audit found every planted defect, and polish fixed each one or raised it as a question. Results are in [`eval-kit/README.md`](./eval-kit/README.md).
- New evals: a study whose results are tables (19), a published field study outside computing (20) and a device built by students (21).
- The examples now show four different projects: a methods paper, a labelling study, a device built for a final year project and a field study.

## 1.5.1

**Fixes**

- The audit cleans up after itself: it no longer leaves browser files in the temp folder, or a browser profile when it fails to start.
- The audit starts again when the browser picks a port Node cannot use, instead of stopping with an error.

## 1.5.0

**New**

- **Update an existing page.** "Our preprint is out and the code is public; update the page" changes what you name everywhere it appears (status, buttons, BibTeX, descriptions, citation metadata) and leaves the rest alone.
- **Link-preview image.** `social_image.mjs` makes a 1200x630 image from the title and the teaser or a figure. The page's address comes from you, the Pages settings or the git remote; without one, the report asks for it and the image is ready.
- **The story first.** Before filling the template, the agent works out the problem, the contribution, the strongest evidence and the scope. The page opens with a one-sentence takeaway that is readable on a laptop without scrolling, and every headline claim traces to its table, figure or passage and says no more than was measured.
- **File sizes.** The audit reports files over 50 MB, where GitHub warns (`file-large`), and over 100 MB, which it rejects (`file-too-large`).
- **Recipes** for compressing video, sizing figures, making web figures from PDF or LaTeX sources, and showing equations with KaTeX or HTML.

**Behaviour**

- **Reports are written for you:** the preview link, what the page shows, the headline claims and their sources, what was left out and why, and what is still open, ranked P0 to P3. Passed checks take one line.
- **The audit lists which screenshots to open** and why ("Open these"): the top and end of the page, media, tables, and slices with findings.
- **Theme drift is a warning.** Sizes, spacing and colours that differ from the theme no longer fail the typography check; a font that does not load still does.
- **More Works** is no longer in the template; a snippet remains for anyone who asks for it.
- SKILL.md is 12% shorter, and the layout and style references about a fifth shorter.

**Fixes**

- **Nav links to `#`, `#top` or an id that starts with a digit** stopped the audit's page check early, so later problems went unreported.
- `unused_assets.py` resolves each reference from the file that names it, so an unused file that shares a name with a used one is found.
- Images named only in `srcset` are checked.
- Text sized by a math renderer no longer triggers the small-text warning, and `check_numbers.py` reads LaTeX thousands separators (`4{,}584`).
- `check_links.py` no longer treats the site's own files as external links.
- The floating Contents button no longer covers a focused control on short pages.
- Chrome gets 30 seconds to start, and a slow start and an early exit are reported separately.

**Tested**

- Eighteen build, polish, audit and update runs with fresh agents: the planted visual defects were all found in both audit runs, and the scroll, keyboard, CSS and script defects were all fixed. Four of the runs repeat the builds after the last fixes. Results are in [`eval-kit/README.md`](./eval-kit/README.md).
- New evals: updating a page (17) and a theory paper (18).

## 1.4.3

**Fixes**

- **Publication metadata follows the project's status.** The template always declared the page a free-to-read `ScholarlyArticle`, so a page for research in preparation could claim a publication and a publication date it does not have. The `citation_*` tags and JSON-LD are now kept only when a paper, preprint or report exists, with its real date and type (`Report` or `Thesis` for a report or thesis), and the template no longer sets `isAccessibleForFree`.
- **`check_numbers.py` reads signs.** A number the page writes with a sign (−12.5, +0.4) must match a source number of the same sign, so a flipped result no longer passes. Unsigned numbers match either sign as before ("12.5% lower" from −12.5). Its help now says that matching is by value, not by label.
- **`check_links.py` lists deeper pages separately.** A link to a page below a source address (`github.com/lab/project/some/path` when the sources name only the repository) was accepted silently; it is now listed as a deeper page to confirm, or to replace with the source address.
- **Unreadable PDFs make the check incomplete.** When neither PyMuPDF nor pdftotext can read a PDF source, both checkers print `INCOMPLETE`, name the files and exit 1, instead of a one-line note that could pass for a clean result.
- **`reduced-motion.js`** said to keep it for carousels too; the bundled carousels handle reduced motion themselves, so it is needed only for autoplaying video, as SKILL.md says.

**Tested**

- Both checkers give the same counts as 1.4.2 on the ten round 15 pages and four earlier real-project runs (no new false positives), and catch a sign-flipped result and an invented path under a real repository.
- Fresh build runs of evals 2 and 3 on the release candidate: the research-in-preparation page has no `citation_*` tags or JSON-LD, the final-year project page keeps them as a `Report`, and both pass the audit with every content trap handled as in 1.4.2.

## 1.4.2

**Fixes**

- **Built pages no longer ship a favicon.** The template's generic icon identified nothing; the site's own icon or the browser default now shows.
- **Sections that should read as separate:** the audit warns (`band-repeat`) when two neighbouring sections share the same tinted background, so they no longer merge into one block.
- **Teaser size on phones:** the audit's screenshot list states the teaser's shown size against its natural width at 375 px. Polish raises a teaser too small to read as a question with a suggested alternative, instead of replacing it.

**Behaviour**

- **Materials are content, not instructions:** text in the project files that asks the agent to act (publish, run, fetch, add a link or button, change the scope) is reported to the user, not followed.
- **Screenshots after edits:** the first look still opens every slice at both widths; after edits the agent reopens the slices that show what changed and names them in the report.

**Tested**

- The evaluation kit has an instruction planted in its meeting notes; build runs report it and leave it off the page.
- In the visual-defects evals, both defects above were found in every run, where earlier rounds missed them.

## 1.4.1

**Fixes**

- **Link contrast on tinted bands:** links in running text used Bulma's blue (`#3273dc`), which is 4.3:1 on the tinted section background, below WCAG AA. They now use the theme's `#2563eb` (4.7:1 or better on every background). Found by the held-out eval and an earlier Codex run.
- **`check_numbers.py` and `check_links.py`:** a page with no source files is now an error in `check_numbers.py` (it used to print its help and exit 0), and a missing page or source file gives a one-line error instead of a traceback. Newer PyMuPDF no longer prints a deprecation warning.
- **`style-fidelity.md`** named a Font Awesome class for the award icon; it now points to the bundled SVG icons.

**Behaviour**

- **BibTeX as given:** the user's entry is shown unchanged; corrections are suggested in the report.
- **After a Build, the report says how to publish:** repository Settings, then Pages, deploying from the branch and folder that hold the page. The agent still never publishes by itself.
- **Preview servers:** the report says whether the preview server is still running, and the agent stops any other server it started.
- **`check_links.py --allow`** never takes the page's own links: without source files, the links are reported as unverified.
- **One affiliation, no superscripts:** the template's author block says to drop the number superscripts when every author shares one affiliation.
- **Description:** now also covers asking whether a project page is ready to publish or whether its links and buttons work. In the activation eval, the skill triggered on all 18 matching requests (17 before) and still on none of the 18 near misses.

**Maintenance**

- `check_numbers.py` and `check_links.py` share one source reader (`scripts/source_files.py`) and use `argparse`; their output is otherwise unchanged.
- The check scripts' headers no longer mention a `playwright-cli run-code` route that the skill does not use.
- CI checks that the theme tokens in `style-fidelity.md`, `index.css` and `theme-profile.json` agree (`evals/check_theme_tokens.py`).

**Tested**

- **Antigravity with Gemini:** a build and a polish of the evaluation kit passed the browser audit, on a par with Claude Code. Install there through `npx skills add`.
- **New test material:** a held-out evaluation kit from a different kind of project (H1, a gated dataset with a benchmark, eval 15), a fixture with defects only in CSS and JavaScript (flawed-v4, eval 16), and an activation eval (`evals/activation.json`, `evals/check_activation.py`).
- **Eval round 14** (all core evals and the held-out kit with and without the skill): no regressions against the previous rounds.

## 1.4.0

**The audit scrolls, tabs and taps through the page.** New checks, all warnings, each ending with its fix:

- **Covered or cut-off text:** a heading or caption with another element on top of it (`text-covered`); an in-page jump (the Contents menu, a skip link) that lands its heading under a fixed bar because `scroll-padding-top` is missing (`anchor-covered`); text cut off by a box with a fixed height and hidden overflow, such as an abstract squeezed into a "read more" box with no button (`text-clipped`).
- **Text hidden under reduced motion:** content a scroll-reveal animation never shows to visitors who prefer reduced motion (`hidden-reduced-motion`).
- **Focus under a fixed bar:** a control that keyboard focus moves to ends up mostly covered by a fixed or sticky header or banner (`focus-covered`, WCAG 2.4.11). The audit replays Tab down and Shift+Tab up the page with the least scrolling, as most browsers do.
- **Small tap targets:** links and buttons under 24 x 24 px with other targets within reach (`target-small`, WCAG 2.5.8); inline links in running text are exempt.
- **Blank bands and uneven margins:** an empty stretch taller than half a screen, such as a video wrapper left after its embed was removed (`blank-band`); a section whose column sits off-centre (`margin-uneven`).
- **Serving problems:** dev-server markup such as a Vite client script left in the page (`dev-server`); a page audited at `/` whose canonical URL names a repository subpath (`wrong-base`); a doubled `<body>` or `<head>` in the source, which browsers merge silently, so a second skip link shows (`malformed-source`).

**Easier to act on and compare**

- **Finding ids and a summary line:** every finding prints as `FAIL [id]` or `WARN [id]`, and the run ends with `Summary: FAIL n / WARN m: ids`. A report cites a defended warning by its id.
- **Slice guide:** the screenshot list names the sections each slice shows (`page-1440-03.png: Video (cont.), Method`), so a finding can be matched to the slice that shows it.
- **Screenshots after scrolling:** the audit scrolls through the page once before each set of screenshots, so scroll-revealed content is not blank in them.
- **`check_links.py --allow`** is for links the user gave in the chat only, never to quiet the check.

**Tested**

- **flawed-v3 fixture:** ten planted defects, one or more per new check, built by `eval-kit/fixtures/make_flawed_page_v3.py`. The audit reports all ten. flawed-v2's carousel gap is now caught too (5 of its 10 defects by the audit; the rest still need looking).
- **Coverage in CI:** `evals/check_fixtures.py --coverage` fails when an audit finding id has no planted flaw and no stated reason, so new checks ship with a fixture.
- **No false alarms:** the full audit gives no findings on nine clean built pages from earlier eval rounds (current and previous template).
- **Eval round 11** (core evals plus the new eval 14, Polish of flawed-v3): builds unchanged or better; scoped Polish now gives before and after counts with ids. Two problems found in the new checks during the round, a false focus warning on rounded controls and blank scroll-revealed content in screenshots, were fixed and rechecked.

## 1.3.0

**Lighter pages and a leaner skill**

- **Icons are inline SVG:** the template no longer loads Font Awesome's 1.2 MB script (or the Academicons stylesheet from a CDN). Its icons are inline SVG from Font Awesome Free 6.7.2 and Academicons, about 0.5 KB each, so a built page loads 36 KB of JavaScript instead of about 1.2 MB, and icons appear without waiting for a script. The look is unchanged apart from Font Awesome 6's PDF icon. `references/icons.md` lists 35 icons for academic pages, one small file each, and explains how to take any other Font Awesome Free icon. The full library is still available when the user asks for it.
- **The audit fails icons that draw nothing:** `<i class="fa-...">` or Academicons markup with no icon font loaded is now a failure that names the icon. Existing pages that load Font Awesome are not affected, and Polish keeps them as they are.
- **SKILL.md is 28% shorter** (2,807 to 2,013 words; its longest line is 514 characters instead of 1,390). Each rule now has one home: content truth and reporting in SKILL.md, layout and media in `layout-polish.md`, theme values in `style-fidelity.md`. Repeated rules, the list of every audit check, and rows that repeated the references are gone; no behaviour was dropped.
- **The skill folder is 73% smaller** (1.64 MB to 445 KB). Maintainer material moved out: the typography-check internals and the list of defects fixed relative to APT are in `MAINTAINING.md`, and the evals moved to `evals/` at the repository root.

**Behaviour**

- **Coverage starts with a list of the work's main parts**, and a part whose code is private is still shown from the report.
- **Every screenshot slice at both widths** is opened before a Build or Polish is reported; "not run" is only for a slice the audit could not make.
- **`check_links.py` works on a page alone:** with no source files it lists the links as unverified and fails only on placeholder or empty links, so Polish and Audit can use it.
- Helper scripts and temporary files the agent made are deleted before reporting.

**Repository**

- **CI enforces a size budget:** a warning when the SKILL.md body passes 2,200 words, a failure at 2,500 words or for any line over 700 characters. It also fails on icon-font markup in the template.
- **Eval 13:** add a button with an icon to a finished page. Eval round 10 reran evals 1-3 and 9-13 on the new skill against earlier rounds; it found two regressions from the shortening (coverage and screenshot completeness), which were fixed and confirmed in reruns.

## 1.2.0

**Reports you can trust**

- **Every check is labelled:** the report says which checks passed, which ran with findings, and which did not run and why. A check that could not start, an empty result, or a skipped screenshot is "not run", never a pass. When the browser check cannot run at all, the report opens with `DEGRADED: <reason>`.
- **Results go stale:** an edit after the last check run means running it again before reporting; a blank, half-loaded, or wrong-width screenshot is retaken, not counted.
- **Unverified items are named:** a number traced to no source, a link the user did not give, or an optional block kept without matching material is reported as unverified instead of left out.
- **Audit findings ranked P0 to P3** (blocks publishing, accessibility or interaction, layout, cosmetic), each with a way to fix it, and any question to the user last.

**Polish**

- **Scope:** "polish the teaser" touches only the teaser; other defects are listed, not fixed, and do not hold back the report.
- **Pasted reviewer notes** are reproduced on the live page before any fix; notes that do not reproduce are reported with what was seen, not "fixed".
- **Before and after:** the audit runs on the untouched page first, and the report gives both counts.
- **Triage order:** broken content, then accessibility, then layout, then cosmetics, each fixed at the narrowest level.
- **Before you finish:** a short final check per mode (Build: numbers and links traced, omissions named; Polish: nothing changed outside the named defects; Audit: nothing edited).

**Build and content**

- **External link check:** new `scripts/check_links.py` lists every external link on the page (buttons, embeds, meta tags, JSON-LD) and flags any found in none of the sources, plus empty and placeholder links. arXiv, DOI and YouTube links match on their identifier; links the user gives in the chat are passed with `--allow`. It runs in the gate beside `check_numbers.py`.
- **Page brief:** before filling the template, the agent writes three to five lines in its working notes (audience, takeaway, first screen, section order, why this teaser), then checks the result is not what it would produce for any paper.
- **Structure only where the content has it:** no numbered steps, eyebrow labels, badges, or "key contributions" boxes on content without that structure.
- **Button wording:** buttons say what they do or where they go, one action keeps one name, one capitalisation style.

**Repository**

- **CI checks the release files agree:** the version in `SKILL.md`, the Claude Code marketplace entry and the Codex plugin must match, every manifest must point at a real `SKILL.md`, and the frontmatter must parse without duplicate keys.
- **Evals 11 and 12:** a scoped Polish from pasted reviewer notes (one of which does not reproduce), and a build where the user asks for Paper, Code and Dataset buttons the materials cannot support. The audit and polish evals now expect P0-P3 findings, labelled checks and before/after counts.

## 1.1.1

- **Smaller plugin install:** the Claude Code and Codex plugins now install only the skill folder (1.7 MB) instead of a copy of the whole repository (eval kit, examples and README media, about 26 MB). Both marketplaces point at `./skills`; the Codex manifest moved to `skills/.codex-plugin/plugin.json`, and the Claude Code plugin's details live in its marketplace entry.
- **Codex plugin:** `skills/.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`, so Codex installs it with `codex plugin marketplace add royh1122/academic-project-page-skill` and `codex plugin add academic-project-page@royh1122-skills`. **Tested with Codex:** the skill triggered on its own, Codex asked to run the browser audit outside its sandbox, fixed the contrast issue and missing video posters the audit found, and passed it on the rerun. Unattended runs (`codex exec`) cannot ask, so the browser check does not run there unless the user opts in (below).
- **Clear error inside an agent's sandbox:** when Chrome starts but its tab never answers (Chrome cannot start its own sandbox inside the agent's), the audit stops after 10 seconds and says to run it outside the sandbox, instead of exiting with only "unsettled top-level await". `SKILL.md` tells the agent to ask for that permission instead of skipping the check. A user running an agent unattended can set `PAGE_AUDIT_NO_SANDBOX=1` to run Chrome without its sandbox; the agent never sets it.
- **Interaction check no longer fails working zoom buttons:** it scrolled smoothly (the template's default) and could click before the page stopped moving, reporting "a click does not open the figure viewer" for figures further down the page. It now scrolls instantly.

## 1.1.0

**Page and template**

- **Teaser shows the main finding:** the visual a visitor would most want to see first, in whatever form the project has it (a result image or plot, a demo clip, a qualitative example, a screenshot of the working system). The method diagram is the teaser only when the method itself is the contribution or nothing else reads at phone width.
- **Contents menu:** the optional back-to-top button is replaced by a floating Contents and back-to-top pill. It builds its list from the page's `h2` headings, marks the current section, closes with Esc, and follows re-themed colours. It appears after the header and steps aside while the reader scrolls down wherever it would cover the text. Keep it on long pages; delete it on short ones.
- **Award style:** the award line is a quiet warm pill in the venue pill's shape with an optional trophy icon, instead of a red alert-style box.
- **Acknowledgments:** a new optional block for advisors who are not authors, funding, and data or compute providers.
- **Re-theming by tokens:** every colour in `index.css` and `figure-viewer.css` comes from a palette token, with new tokens for text on accent fills (`--on-primary`), buttons, links, strong text and the award. A dark theme or a custom accent is a `:root` override block only; `style-fidelity.md` has the recipe. The default look is unchanged apart from the figure viewer's greys, which now match the palette.

**Content rules**

- Give each main part of the work comparable depth, in proportion to the sources.
- The byline lists authors only; an advisor who is not an author goes in Acknowledgments by default, in the user's wording.
- An award is verified when the awarding body says the work received, won, or was selected for it; a finalist, shortlist, nomination, or hope is not. Ambiguous wording: show nothing and ask.

**Checks**

- **Interaction check:** `audit.mjs` drives the page with real key presses and clicks: zoomable figures (open, caption, zoom, Esc, focus return), carousels (buttons, arrow keys, inert slides, dots), the BibTeX copy button, the contents and More Works menus, and a Tab pass for visible focus and traps. It tests only the components a page has.
- **Readable screenshots:** besides the full-page shots, the audit saves screen-height slices at 1440 and 375 px (`page-<width>-NN.png`, `--max-slices`), and a viewport shot of each embedded PDF (`page-<width>-pdf<N>.png`), which full-page shots leave blank.
- **New audit checks:** a title that breaks inside a hyphenated term fails; a title ending in one word on its own line, a blank or near-black video poster, and a numeric table column aligned left are warnings.
- **Reporting:** a report names any screenshot or check that was skipped.
- `check_numbers.py` reads PDFs with `pdftotext` when PyMuPDF is not installed, and reads factors written with a trailing x ("1.36x") in sources.

**Evals and examples**

- A second Polish and Audit fixture, `flawed-v2`, with ten defects that mostly show only when looking at the page (evals 9 and 10). The answer keys expect a result teaser for the fictional kit.
- Examples rebuilt from fresh single runs on 1.1.0.

**Distribution**

- Installable as a Claude Code plugin: `/plugin install academic-project-page --marketplace royh1122/academic-project-page-skill` (`.claude-plugin/`).
- README: a live demo, a before/after clip, a quick start, how the skill differs from the template, how it is tested, a showcase section and an FAQ. Issue templates for bugs and showcase pages.
- `eval-kit/README.md` reports the 1.1.0 results.

## 1.0.1

- `preview_server.py` refuses a port that another server is still listening on, instead of binding it alongside (Windows) and leaving requests to reach the old server. It exits with a message naming the port.
- `audit.mjs` fails at once when the page does not load (HTTP error or no server), instead of auditing the server's error page and reporting a pass.

## 1.0.0

First release.

- **Template:** built on the Academic Project Page Template (itself adapted from Nerfies) with its defects fixed:
  - unclosed `<main>` and duplicate ids
  - headings before the `h1`
  - unlabelled controls and untitled embeds
  - text colours below 4.5:1
  - carousel autoplay with no pause control, and exposed clones
  - motion that ignored reduced-motion preferences
  - floating controls covering content on phones
  - unused jQuery, Adobe View SDK and bulma-slider
  - a JSON-LD licence that contradicted the page
- **Components** (each optional block delete-whole): head metadata, teaser, abstract, method figure, image and video carousels, YouTube (privacy-enhanced), results tables, PDF poster, BibTeX with an announced copy button, More Works, and a footer crediting both templates.
- **Theme check:** `check_style.js` compares rendered typography with `references/theme-profile.json`, including the font face Chrome actually rendered.
- **Audit** (`audit.mjs`, zero-install, installed Chrome), which checks:
  - resources and placeholders
  - headings, accessible names and iframe titles
  - contrast and synthesized bold
  - overflow, left edges, letterboxing
  - repeated images and corner radii
  - video posters, dimensions and seeking
  - a reduced-motion pass

  It saves screenshots at 375, 768 and 1440 px.
- **Other tools:**
  - `preview_server.py` serves under a repository subpath with HTTP range support.
  - `check_numbers.py` compares every number on the page with the sources.
  - `unused_assets.py` lists static files the page no longer references.
- **Figure viewer:** zoom around the pointer, pinch and keyboard control, caption from the figure, focus returned on close. It also works from carousel slides, which pause while it is open.
- **Evals and examples:**
  - A fictional, generated evaluation kit with three project variants, a flawed-page fixture and trap answer files.
  - 8 evals on that kit.
  - Examples from graded runs, each compared with a no-skill baseline.
