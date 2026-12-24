# Theme baseline

The bundled template uses one theme: the modern look of the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) (APT), which was itself adapted from [Nerfies](https://github.com/nerfies/nerfies.github.io). Both are CC BY-SA 4.0; the footer credits both. This bundle keeps APT's font, palette, cards, header and section order, fixes its accessibility and motion defects, and sets the page in one column with quiet headings and soft alternating section bands without edge lines. The consistent, familiar look is deliberate: change it only when the user asks. Values were measured in Chrome at 1440 × 1000 on the filled template. Component behaviour (carousels, poster, tables, contents menu, figure viewer) is in layout-polish.md, part 2.

## Typography

One family, Inter, requested from Google Fonts css2 at the weights the CSS uses: `family=Inter:wght@400;500;600;700`. A 400-only request renders synthesized bold for every heading.

| Element | Size / line height | Weight | Colour |
| --- | --- | --- | --- |
| Body | 16 / 25.6 px (1.6) | 400 | `#1e293b` |
| Title `.publication-title` (`h1.title.is-1`) | 44 / 50.6 px (1.15), scaling down to 30 px on phones | 700 | `#1e293b` |
| Authors `.publication-authors` | 17 / 27.2 px | 500 | `#1e293b` |
| Author links | as authors | 600 | `#2563eb` (5.2:1), gradient underline on hover/focus |
| Affiliations `.publication-affiliations` | 17 / 27.2 px | 400 | `#475569` |
| Equal-contribution note `.eql-cntrb` | 14 px, italic; its `sup` stays ≥12 px | 400 | `#5b6576` |
| Venue / status `.publication-venue` | 16 px | 500 | `#475569`, plain text |
| Award `.publication-awards` | 16 px | 600 | `#7c4a03` on `#fef3c7`, 1 px `#f3d98b` border, 12 px radius; optional trophy or award SVG icon (icons.md) in the text colour |
| Resource buttons `.publication-links .button` | 16 px; 14 px at ≤480 px | 600 | first: white on `#1e293b`; the rest: `#1e293b` on white with a `#e2e8f0` border; hover white on `#2563eb`; 12 px radius |
| Section heading `h2.title.is-3` | 24 / 30 px | 700 | `#1e293b` |
| Sub-heading `h3.title.is-4` | 19 px | 600 | `#1e293b` |
| Section text `.section .content` | 17 / 27.2 px, left-aligned | 400 | `#1e293b` |
| Takeaway `.takeaway` | 24 / 32.4 px, left-aligned, scaling down to 20 px on phones | 600 | `#1e293b` |
| Teaser, figure and table captions | 15 px, upright, left-aligned (carousel captions centered) | 400 | `#475569`; label in `<strong>` |
| BibTeX `pre` | 14.4 px, long lines wrap, `SF Mono, Monaco, Cascadia Code, Consolas, Roboto Mono, monospace` | 400 | `#1e293b` on `#f1f5f9` |
| Footer | 14 px / 1.7 | 400 | `#475569`; links `#2563eb`, underlined |

## Palette (CSS custom properties in `static/css/index.css`)

| Token | Value | Use and contrast |
| --- | --- | --- |
| `--primary-color` | `#2563eb` | links, copy button, focus ring; 5.2:1 on white, 4.7:1 on `#f1f5f9` |
| `--primary-hover` | `#1d4ed8` | hover |
| `--text-primary` | `#1e293b` | body, headings, dark buttons |
| `--text-secondary` | `#475569` | captions, venue line, affiliations, footer; 6.9:1 on `#f1f5f9` (APT `#64748b`: 4.3:1) |
| `--text-light` | `#5b6576` | notes, carousel dots; 5.4:1 on `#f1f5f9` (APT `#94a3b8`: 2.6:1) |
| `--success-color` | `#047857` | "Copied" state, white text 5.5:1 (APT `#10b981`: 2.5:1) |
| `--award-color` / `--award-background` / `--award-border` | `#7c4a03` / `#fef3c7` / `#f3d98b` | award pill, 6.6:1 (APT's red `#ef4444` on pink: 3.4:1, and it read as an alert); the border is decoration. A re-themed page overrides the three tokens, keeping text 4.5:1 on its fill |
| `--accent-color`, `--gradient-accent` | `#0ea5e9`, `#f093fb → #f5576c` | decoration only, never text |
| `--background-secondary` / `--background-accent` / `--border-color` | `#f8fafc` / `#f1f5f9` / `#e2e8f0` | every other section, code and hover fills, hairlines |

Every text colour meets WCAG AA (4.5:1) on every background it is used on. Check any new colour against `#f1f5f9`, the darkest light background.

Further tokens, all on `:root` in `index.css` (and read by `figure-viewer.css`, which falls back to the default if one is missing):

| Token | Default | Use |
| --- | --- | --- |
| `--on-primary` | `#ffffff` | text on a `--primary-color` / `--primary-hover` fill: copy button, button and contents-pill hover |
| `--button-background` | `var(--text-primary)` | resource buttons, skip link, contents-pill toggle |
| `--on-button` | `var(--background-primary)` | their label colour; follows the two tokens above, so it flips by itself in a dark theme |
| `--on-success` | `#ffffff` | text on the `--success-color` fill |
| `--link-color` / `--link-hover` | `#2563eb` / `var(--text-strong)` | links in running text (transcript, poster); 4.7:1 on `#f1f5f9` (Bulma's `#3273dc`: 4.3:1) |
| `--text-strong` | `#363636` | bold text, row headers, content headings, viewer controls; set it equal to `--text-primary` |
| `--shadow-sm` to `--shadow-lg`, `--column`, `--column-wide`, `--border-radius*`, `--font-*` | | not colours of the palette, but overridable the same way |

Fixed on purpose: the video embed's `#0f172a` placeholder (it must be dark in any theme) and the figure viewer's neutral black shadows.

## Re-theming

A requested theme (dark, a lab colour) is one `:root` block placed after the defaults, with no component selectors. Override:

1. **Surfaces and text:** `--background-primary`, `--background-secondary`, `--background-accent`, `--border-color`, `--text-primary`, `--text-strong`, `--text-secondary`, `--text-light`. Add `color-scheme: dark` for a dark theme.
2. **Accent:** `--primary-color`, `--primary-hover`, `--accent-color`, `--gradient-accent`, and `--on-primary`, the text on accent fills. White is not right for every accent: orange `#f26b1d` takes dark text (`#0f172a`, 5.9:1), where white is 3.0:1. `--button-background` and `--on-button` need no override unless the buttons should be the accent.
3. **Links:** `--link-color` and `--link-hover`.
4. **State and award:** `--success-color` with `--on-success`; `--award-color`, `--award-background`, `--award-border`.
5. **Shadows,** darker on a dark page.

Text still needs 4.5:1 on its background, and focus rings and carousel dots 3:1; borders are decoration. On a dark page an accent that works as a fill can fail as text: give `--link-color` and `--primary-color` (links, focus rings, author links) a lighter shade and pick `--on-primary` for it. Audit with `--skip-style` (the typography profile expects the default colours), then look at the buttons (first and outlined), charts, tables, BibTeX block, carousel controls, captions, award pill, and contents pill.

## Spacing and layout

| Element | Value |
| --- | --- |
| Main container `.container.is-max-desktop` | 752 px (`--column`) in sections, teaser and footer; 896 px in the title block |
| Wide figure `figure.is-wide` | up to 960 px (`--column-wide`), centered on the column; caption in the column |
| Sections `section.section` | 36 px above and below the content, 24 px sides (16 px at ≤768 px); every other one is tinted `#f8fafc`, starting with the first after the teaser. `index.css` alternates them; no class is needed |
| Title block `.publication-header .hero-body` | 48 px top, 32 px bottom |
| Teaser `.teaser .hero-body` | 36 px bottom |
| Section heading | 16 px below, left-aligned |
| Footer | 24 px top, 32 px bottom; a hairline above when the last section is plain |
| Radii | 12 px for media, buttons, award pill, code; 16 px for carousel cards |
| Shadows | only on floating controls and hovered buttons; media and cards have none |
| Focus | 3 px `--primary-color` ring, 2 px offset, on `:focus-visible` for links, buttons, and focusable regions |

## Typography check

`audit.mjs` compares the rendered page with these values (`references/theme-profile.json`): a wrong font family, or a face the browser did not actually draw, fails; size, weight and colour drift is a warning. For a requested redesign, pass `--skip-style` and say so.

A page built with an earlier version of this theme keeps the stylesheet it came with, and its size and colour warnings are expected; do not restyle it in a Polish or Update. When the user asks for the current look: replace `static/css/index.css`, keeping the page's own rules (`--shadow-xl` no longer exists); remove `is-light`, `measure`, `has-text-justified` and the `.columns` wrappers; give a headline sentence above the teaser the class `takeaway`; then audit.
