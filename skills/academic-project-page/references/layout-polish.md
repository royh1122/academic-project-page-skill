# Layout and polish contract

Read this before arranging media. Part 1 applies to any academic project page, whatever its theme, so it also guides a Polish, within the page's own design. Part 2 covers the bundled template's components. These rules keep a page consistent; they do not prescribe a layout: which sections exist, their order, and how media are grouped follow the project's material. The audit checks the mechanical parts; the rest needs your eyes on its screenshots.

## Part 1: Core rules

### Alignment

- Each section uses one column. Within a section, every heading, paragraph, figure, table, and disclosure starts at that column's left edge; side-by-side columns each start at their own edge. List markers and indented list text are normal typography, not a second edge.
- On a new page, left-align every section heading. An existing page keeps its own scheme, such as a centered abstract and video above left-aligned sections; only a section that breaks that scheme is a defect.
- Cap long paragraphs at a reading measure (about 750 px).

### Teaser

- Open with a teaser whenever the project has any visual. It shows the main finding or outcome, the visual a visitor would most want to see first, in whatever form the project has it (a result image or plot, a demo or result clip, a qualitative example, a before/after, a screenshot of the working system). Prefer the one legible at 375 px that needs the least explanation. Use the overview or method diagram only when the method itself is the contribution or no outcome visual reads at that size; the method section then refers to it instead of repeating it.
- When no visual reads without explanation (results are tables or plots, or the work is text or theory), open with a real example in the template's example block, when the materials hold a case the reader can follow (not the headline numbers in boxes). Otherwise open with the simplest plot and a caption that says what to see in it; with neither, the takeaway stands alone.
- A dense multi-panel figure is the last choice; if it is used, make it zoomable, and never drop the teaser only because the best visual is dense. A crop of one panel can be the teaser while the full figure appears in Results, when each shows something the other does not.
- On an existing page, a teaser whose text or labels cannot be read in the 375 px slice (the audit prints its shown size against its natural width) is a question for the user, with a suggestion: a clearer visual, or a crop for phones. Polish does not swap it unasked; Audit ranks it P2, "ask the user".
- One medium: full column width at its natural aspect ratio. Two or more side by side: each `width: 100%; height: auto`, in grid columns proportional to each medium's width ÷ height, so they share one height at every width:

  ```css
  /* Columns = each medium's width/height ratio, e.g. a 4:3 image beside a 16:9 video: 1.333 and 1.778.
     minmax(0, ...) lets columns shrink below the media's natural width, so the proportions hold. */
  .teaser-grid { display: grid; grid-template-columns: minmax(0, 1.333fr) minmax(0, 1.778fr); gap: 1.5rem; align-items: start; }
  @media (max-width: 600px) { .teaser-grid { grid-template-columns: 1fr; } }
  ```

- The takeaway goes above the teaser as `<p class="takeaway">`, its main sentence in `<strong>` and the rest plain, inside the first 1440 x 900 slice: it is the page's headline, so it never looks like a caption. The caption says what the medium shows, with a key for its colours or symbols. It may give the key number, but only for the comparison the medium shows.
- Never a fixed `height` with `object-fit: contain` on teaser media: it letterboxes. One caption per medium or one for the group, not both, and never by position ("left", "right"): media stack on phones.

### Figures

- A method, pipeline, or architecture figure is shown inline with its explanation (or as the teaser). Disclosures and carousels hold secondary material only.
- Crop large empty margins from every figure before placing it, then update its `width` and `height`.
- Each image appears once; duplicate files with different names count as the same image. The teaser crop above is the one exception.
- Grids of figures: every cell the same box (`height` with `object-fit: contain` is fine inside a grid cell), with source whitespace cropped so figures have similar visual weight. One corner treatment for comparable media.
- Figures readers need to inspect (dense diagrams, screenshots, plots, comparison grids) get `data-zoom` and the bundled figure viewer.
- Captions describe the figure, not its position on the page ("the plot below", "Figure 3 in the paper") and not panels the page does not show.

### Examples and result charts

- **Example block** (`.example`, template): a case quoted from the materials: two sides that differ in one thing, an input and its output, a worked setting, an excerpt. The caption says where it comes from and, when the materials say, how typical it is, so one case never stands for the result.
- **Bar chart** (`.bar-chart`, template): for a finding that compares a few values, none negative. One measure per chart, bars from zero, each value printed, the unit in the caption, with the better direction when there is one, and the baselines that matter; highlight a bar only when the finding is about it. Use values from the final source, never read off a plot. When every value is zero, use a sentence or the table.
- **The project's own plot** stays when it shows what bars would lose: single observations, intervals, trends, negative values. Crop or re-export it to the panels the finding needs, and give its main values in the sentence or table beside it.
- **Uncertainty:** the interval, spread or test behind a headline result stands beside it in the main flow, in a few words ("3.1 points higher, 95% interval 1.8 to 4.4"); the rest goes in the disclosure.
- **Supporting visuals** (a study map, a setup photo, a portrait of the subject) come after the main result or beside the text, not at full width ahead of it. A demo or diagram of the system is not supporting when the system is the contribution.
- **Disclosures** (`<details class="figure-details">`): supporting tables, protocol, settings, extra plots. The summary names what is inside ("PSNR at each sensor count, Table 2"). Show the main results once in the main flow, in the form that reads best; a second form that repeats them goes in the disclosure. When a table is long, show the rows and columns the finding needs and put the full one in the disclosure.

### Video

- Short silent loops (results, comparisons): `autoplay muted loop playsinline`, with `static/js/reduced-motion.js`, which pauses them for visitors who prefer reduced motion.
- Videos with speech or an audio track, or longer than about 30 s: `controls playsinline preload="none"`, a poster, a captions track (`<track kind="captions">`), and a transcript link. Never autoplay them.
- Every local video: explicit `width`/`height`, a poster unless it autoplays, and a fallback download link. YouTube or Vimeo: the privacy-enhanced domain where one exists, `loading="lazy"`, and a `title`.
- Convert GIFs and re-encode large recordings to H.264 MP4 with square pixels and even dimensions; a non-square sample aspect ratio displays a different shape than the file's pixel size:

  ```bash
  ffmpeg -i input.gif -movflags +faststart -pix_fmt yuv420p -vf "scale=trunc(iw*sar/2)*2:trunc(ih/2)*2,setsar=1" -an output.mp4
  ```

- Pick local poster frames by looking at candidates: a representative frame with no typos, black frames, or mid-transition blur.

### Media files

- Video for the web: H.264 at CRF 26, at most 1920 px wide, AAC audio at 96 kbit/s (for a silent loop, `-an` instead of the audio options):

  ```bash
  ffmpeg -i input.mp4 -c:v libx264 -crf 26 -preset slow -vf "scale='min(1920,iw)':-2" -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart output.mp4
  ```

  A video still over 50 MB belongs on YouTube, embedded; GitHub rejects files over 100 MB.
- Figures: export at about twice their shown width, no more (a 750 px column needs about 1500 px, a 960 px wide figure about 1920 px). PNG for plots and diagrams, JPEG at quality 85 for photos and renders.
- A figure only in a PDF: prefer its file from the LaTeX source when the materials have one; otherwise render the page with `pdftoppm -r 200 -f <page> -l <page> -png paper.pdf fig` and crop to the figure, or extract the embedded image with PyMuPDF.

### Motion

- Nothing moves by itself for visitors who prefer reduced motion: no autoplaying video, no rotating carousel, no entrance animation, no smooth scrolling. Any rotation has a visible pause control and stops on hover and focus.

### Text

- `text-wrap: balance` for the title, author and affiliation lines, and headings; `text-wrap: pretty` for paragraphs and captions only (on list items it causes early breaks).
- Tables: caption above, the column's width, a keyboard-focusable scrolling container on narrow screens; cells do not wrap. Right-align numeric columns, left-align text.
- In the title, keep hyphenated terms (such as Non-Autoregressive) from breaking at the hyphen; in the header's status, venue, and award lines, keep year ranges and short labels together ("2025–2026" in `<span class="nowrap">`). In body text a break at a hyphen is normal.
- Buttons and links say what they do or where they go ("Paper", "Code", "Download poster (PDF, 2.4 MB)", "Copy"), never "Click here" or "Learn more". One action keeps one name across the page, buttons share one capitalisation style, and each label fits one line at 360 px.

### Math

- Inline symbols in HTML: `<i>x</i><sup>2</sup>`, `<i>O</i>(<i>n</i> log <i>n</i>)`, Unicode (α, ≤, ∑). No library for these.
- Display equations (a theorem, a loss, a bound): KaTeX from a CDN, only on a page that shows them. Write `$$ ... $$` for a display and `\( ... \)` inline, then check the slice shows rendered math, not its source:

  ```html
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
    onload="renderMathInElement(document.body, {delimiters: [{left: '$$', right: '$$', display: true}, {left: '\\(', right: '\\)', display: false}]})"></script>
  ```

## Part 2: The bundled template

Class names and values are in [style-fidelity.md](style-fidelity.md). The template's comments mark each optional block.

### Column

- Every section is `section.section > .container.is-max-desktop`: one 752 px column for text, figures, charts and tables. Keep each one a direct child of `<main>`: the stylesheet then tints every other section, so adding or deleting one needs no other change.
- `is-wide` on a `<figure>` lets it pass the column on both sides, up to 960 px. Use it only where panels or labels are too small in the column (a comparison grid, a multi-panel plot, a long pipeline); its caption stays in the column.

### Header

- Venue or status: `.publication-venue`, a grey pill. Award: the commented `.publication-awards` line, only for a verified award of any kind; a quiet warm pill with an optional trophy, award, or medal icon. Keep its text to one line at 360 px and put the details in the abstract or a sentence below.
- Equal contribution: `*` marks after the names and the `.eql-cntrb` note; delete both together.
- Order the buttons by importance; they all look alike.
- Button icons are inline SVG from [icons.md](icons.md); a deleted button takes its icon with it.
- Other projects by the same group, only when the user gives them: a plain section before the footer, not a menu.

  ```html
  <section class="section"><div class="container is-max-desktop">
    <h2 class="title is-3">More works</h2>
    <ul><li><a href="[verified URL]">[Title]</a>, [venue and year]</li></ul>
  </div></section>
  ```

### Carousels

- A carousel holds a set of comparable items (qualitative results, scenes, clips), never the key result or the method figure.
- `static/js/index.js` drives every `[data-carousel]`: one slide at a time, off-screen slides `inert`, labelled buttons and dots, arrow keys and swipe; slides stack without JavaScript.
- Rotation is off. Add `data-autoplay="6000"` only when the user asks: a pause button appears, and rotation stops on hover, focus, and while the figure viewer is open, and never starts under reduced motion.
- Image slides are `<figure class="carousel-card">` with a `<figcaption>`; add `data-zoom` to images readers will inspect. Give every image the same aspect ratio, or crop to one: the carousel takes its tallest slide's height, so a shorter image leaves a gap.
- Video slides hold short muted clips without `autoplay`; the script plays the current slide's clip only while the carousel is on screen.

### PDF poster

- The poster block embeds the PDF with a titled `<object>`, an inner link as fallback, and a download button that states the file size. Below 769 px only the link and button show.
- The audit saves `page-<width>-pdf<N>.png` of each visible embed (it is blank in full-page shots); check that and the live preview. A poster PNG preview may go in the teaser or results instead, not both.

### BibTeX

- Show the citation whenever the project has one, with the copy button and the `role="status"` region it announces through; keep the `pre` focusable.
- For work without a venue, use the entry the materials give (often `@misc` or `@unpublished`); never invent a booktitle.

### Contents menu, back to top, and footer

- The `.page-nav` block is one floating pill: a Contents button whose menu `index.js` builds from the `h2` headings, and back to top. Keep it on long pages (about five sections or more, or several screens to scroll); delete the whole block on a page short enough to scan.
- It appears after the header, is icon-only on phones, and steps aside while the reader scrolls down over the text column. Its colours are theme tokens, so a re-theme needs no extra CSS.
- Keep the footer credit to both templates and the CC BY-SA 4.0 link. Add a content licence or disclaimer line only when the user gives one.

### Figure viewer

`static/js/figure-viewer.js` with `static/css/figure-viewer.css`; never write a custom lightbox. Add `data-zoom` to an `<img>`; the script wraps it in an accessible button and builds the dialog (zoom, pan, keyboard and touch, reduced motion, focus return). Optional attributes: `data-zoom-src` (a larger file), `data-zoom-title` (defaults to the alt text), `data-zoom-caption`. Otherwise the caption comes from the enclosing `<figure>`'s `<figcaption>`, else a caption-like element in the nearest carousel slide or `[data-zoom-context]`.

## Pre-delivery checklist

The audit checks the measurable parts. Judge these by eye, on the slices it lists under "Open these" and in the live preview:

- [ ] The first screen at 1440 px shows the title, status, buttons and takeaway; at 375 px the title and takeaway read well, and the teaser's labels read as the visitor scrolls.
- [ ] Someone outside the project could say from the first screen what the work found or offers and why it matters.
- [ ] Each caption matches its figure (columns and panels in the order shown) and claims only what the data shows.
- [ ] Figures are sharp at their shown size and in the viewer, with similar visual weight in grids.
- [ ] Video posters are representative frames; embedded YouTube and PDF posters load.
- [ ] Spacing between sections is even; nothing looks crowded, cut off, or adrift.
- [ ] No personal data, unreleased data, or harmful text in images or video frames.
