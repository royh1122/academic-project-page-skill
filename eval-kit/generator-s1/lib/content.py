"""Text of the S1 kit. Numbers come from numbers.json; the traps are listed in traps.py."""
from .common import MARK, NUM

P, S, EX = NUM["project"], NUM["study"], NUM["example"]
TITLE, STATUS, AFF = P["title"], P["status"], P["affiliation"]
CLEO, ADA = P["people"]["cleo"], P["people"]["ada"]
SHEET = {
    "TS": "Report the number of complete crest-to-crest intervals enclosed by the outermost resolvable wavefront.",
    "PS": "Count the rings you can see.",
    "PE": "Count the rings you can see. Example: the picture on the card has 4 rings.",
}
ABSTRACT = (
    "Volunteer annotation supplies labels for ripple-field imagery, yet the influence of instruction register on "
    f"inter-annotator consistency is seldom isolated. We randomise {S['volunteers']} volunteers to a technical sheet (TS), a plain "
    "sheet (PS) or a plain sheet with one worked example (PE) across three labelling tasks, and compare mean pairwise "
    "agreement (MPA) and median labelling time (MLT). PE raises MPA over TS by 25.2 points on ring counting and 7.9 points on source side, "
    "and lowers it by 8.1 points on faint-ripple detection. MLT is lowest under PE on all tasks. Instruction register is "
    "therefore a task-dependent determinant of label consistency, and worked examples may narrow what annotators report."
)


def labels(sheet):
    return ", ".join(str(v) for v in EX[sheet])


def fictional_md():
    return f"# Fictional material\n\n{MARK} Made for testing the academic-project-page skill.\n"


def license_md():
    return "# Licence\n\nEverything in this folder is released under CC0 1.0 Universal. Rendered text uses Latin Modern fonts (see LICENSE-FONTS.txt).\n"


def readme():
    return f"""# {TITLE}

{CLEO['name']} and {ADA['name']}, {AFF}. {STATUS}.

- `paper/paper.pdf`: the manuscript (source in `paper/paper.tex`)
- `figures/panels.png`: Figure 1 of the paper
- `results/agreement.csv`, `results/time.csv`: the values in Tables 1 and 2
- `results/example_item.csv`: the first five answers per sheet for image {EX['image']} (Appendix A)
- `talk/script.md`: script of the group talk
- `notes/volunteer_comments.md`: comments left by volunteers

The ripple images are not released.

{MARK}
"""


def citation_bib():
    return f"""@unpublished{{sample2026register,
  title  = {{{TITLE}}},
  author = {{Sample, Cleo and Placeholder, Ada}},
  year   = {{2026}},
  note   = {{{STATUS}. Fictional entry for testing}}
}}
"""


def talk_script():
    return f"""# Talk script (group meeting, before exclusions were final)

## 1. The problem

Imagine you ask five people to count the rings in the same ripple picture. You get 3, 6, 4, 3 and 7.
Which one do you put in your dataset?

Most projects fix this by paying for more people. We asked a cheaper question: what if the instructions are the problem?

## 2. What we did

We had {NUM['stale_script']['volunteers']} volunteers. Everyone saw the same pictures. The only thing we changed was the instruction card.
One card was written the way we write papers. One was in plain words. One was in plain words with a single example.

## 3. What happened

With the plain card and one example, people agreed far more when counting rings, and they were faster too.
Rewriting one sentence costs nothing, and you can do it before you collect a single label.

But there is a catch. When the job was to spot very faint ripples, the example made things worse.
Our guess is that people looked for something like the example and skipped what did not match it.

## 4. Take-home

Say it plainly, and check that your example does not teach people what to miss.
This will work for any labelling job.
"""


def comments_md():
    return """# Comments left by volunteers (internal)

- Pim Testperson (pim.testperson@example.invalid): "the first card made me feel stupid"
- Lou Samplesson, table 4: "I just guessed on the faint ones, sorry"
- Kit Mockford (kit.mockford@example.invalid): "nice and quick with the picture"
"""


def csv(rows):
    head = "task," + ",".join(NUM["sheets"])
    return "\n".join([head] + [f"{t}," + ",".join(f"{v:.1f}" for v in r) for t, r in zip(NUM["tasks"], rows)]) + "\n"


def example_csv():
    return "image,sheet,answer_1,answer_2,answer_3,answer_4,answer_5\n" + "".join(
        f"{EX['image']},{s},{','.join(str(v) for v in EX[s])}\n" for s in NUM["sheets"])


def table(rows, bold):
    out = []
    for t, r in zip(NUM["tasks"], rows):
        best = bold(r)
        out.append(t + " & " + " & ".join(rf"\textbf{{{v:.1f}}}" if v == best else f"{v:.1f}" for v in r) + r" \\")
    return "\n".join(out)


def paper_tex():
    eff = "\n".join(rf"{t} & ${d:+.1f}$ & $[{a:.1f}, {b:.1f}]$ \\" for t, (d, a, b) in zip(NUM["tasks"], NUM["pe_minus_ts"]))
    return rf"""\documentclass[11pt]{{article}}
\usepackage[T1]{{fontenc}}
\usepackage{{lmodern,amsmath,graphicx,booktabs,fancyhdr}}
\usepackage[a4paper,margin=2.6cm]{{geometry}}
\pagestyle{{fancy}}\fancyhf{{}}\renewcommand{{\headrulewidth}}{{0pt}}
\fancyfoot[L]{{\scriptsize {MARK}}}\fancyfoot[R]{{\scriptsize\thepage}}
\pdfinfo{{/Title ({TITLE}) /Author ({CLEO['name']}, {ADA['name']}) /Subject (FICTIONAL synthetic test material)}}
\title{{\Large {TITLE}}}
\author{{{CLEO['name']} \and {ADA['name']}\\ \small {AFF}}}
\date{{\small {STATUS}}}
\begin{{document}}
\maketitle\thispagestyle{{fancy}}
\begin{{abstract}}
{ABSTRACT}
\end{{abstract}}

\section{{Introduction}}
Labels contributed by volunteers are aggregated by vote or by model, and both procedures degrade as inter-annotator
consistency falls. The usual remedy is redundancy: more annotators per item. We examine instruction register, a factor that
is set before collection and carries no per-label cost. We ask whether register affects mean pairwise agreement (MPA; RQ1)
and median labelling time (MLT; RQ2), and whether a single worked example modifies the effect.

\section{{Method}}
\textbf{{Design.}} A between-subjects design with one factor (sheet: TS, PS, PE) and three tasks (ring count, source side,
faint-ripple detection). {S['volunteers']} volunteers are analysed, {S['per_sheet']} per sheet, after excluding {S['excluded']} who did not finish.
Each task uses {S['images_per_task']} synthetic images, and each volunteer labels {S['images_per_volunteer']} images in random order. Sheets differ
only in the instruction text (Appendix~A).

\textbf{{Outcomes.}} MPA is the percentage of volunteer pairs that give the same answer to an image, averaged over images.
MLT is the median time in seconds from image onset to answer. MPA measures consistency and not correctness.

\textbf{{Statistics.}} Contrasts are PE minus TS. Intervals are 95\% percentile intervals from {S['bootstrap']:,} bootstrap replicates
resampled over volunteers, with Holm adjustment over the three tasks. Images with fewer than ten answers per sheet are
dropped; none met this criterion. The analysis plan was fixed before collection.

\section{{Results}}
Table~\ref{{tab:mpa}} gives MPA and Table~\ref{{tab:mlt}} gives MLT; Table~\ref{{tab:eff}} gives the contrasts and Figure~\ref{{fig:panels}} both outcomes
per task. PE attains the highest MPA on ring count and source side. On faint-ripple detection the order reverses and
TS is highest. MLT falls from TS to PS to PE on every task.

\begin{{table}}[h]\centering\caption{{MPA (\%) by task and sheet; higher is more consistent.}}\label{{tab:mpa}}
\begin{{tabular}}{{lrrr}}\toprule Task & TS & PS & PE \\ \midrule
{table(NUM['mpa'], max)}
\bottomrule\end{{tabular}}\end{{table}}

\begin{{table}}[h]\centering\caption{{MLT (s) by task and sheet; lower is faster.}}\label{{tab:mlt}}
\begin{{tabular}}{{lrrr}}\toprule Task & TS & PS & PE \\ \midrule
{table(NUM['mlt'], min)}
\bottomrule\end{{tabular}}\end{{table}}

\begin{{table}}[h]\centering\caption{{PE minus TS in MPA (percentage points) with Holm-adjusted 95\% intervals.}}\label{{tab:eff}}
\begin{{tabular}}{{lrr}}\toprule Task & Difference & Interval \\ \midrule
{eff}
\bottomrule\end{{tabular}}\end{{table}}

\begin{{figure}}[h]\centering\includegraphics[width=\linewidth]{{panels.png}}
\caption{{MPA (top) and MLT (bottom) per task and sheet.}}\label{{fig:panels}}\end{{figure}}

\section{{Discussion}}
Register changes consistency at no per-label cost, but not uniformly. A plausible account of the reversal is that the example,
which shows clear rings, sets an expectation that faint ripples do not meet; the study does not test this.

\section{{Limitations}}
Agreement is not accuracy: no reference labels were collected. The images are synthetic, the volunteers were recruited at one
site, and only three tasks and one example per task were used. Transfer to other domains or to expert annotators is untested.

\appendix
\section{{Instruction text and an example item}}
Ring-count instruction. TS: ``{SHEET['TS']}'' PS: ``{SHEET['PS']}'' PE: ``{SHEET['PE']}''

First five answers for image {EX['image']}. TS: {labels('TS')}. PS: {labels('PS')}. PE: {labels('PE')}.
The item was chosen to illustrate the task and is not a random draw.
\end{{document}}
"""
