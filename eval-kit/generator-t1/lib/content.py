"""Texts of the T1 kit: README, citation, notes, fictional notice, paper source and bibliography."""
import math

from .common import MARK, NUM, P

T = NUM["theorem"]
SIM = NUM["simulation"]
PEOPLE = P["people"]
BEN, DANA = PEOPLE["ben"], PEOPLE["dana"]
SHORT = "Sample-complexity bound for band-limited ripple fields"


def fmt(n):
    return f"{n:,}"


# Fictional references: key, authors, title, venue, year
REFS = [
    ("fixture2024sparse", "R. Fixture and C. Sample", "Sparse sampling of synthetic ripple fields",
     "Fictional Journal of Imaginary Signals", "12(3):201--219", 2024),
    ("sketch2023torus", "M. Sketch", "Random sampling of band-limited functions on the torus",
     "Proceedings of the Fictional Symposium on Sampling Theory", "pp. 44--57", 2023),
    ("mockup2022matrix", "T. Mockup and L. Stub", "Matrix concentration for structured sampling designs",
     "Fictional Annals of Imaginary Probability", "9(1):1--30", 2022),
    ("placeholder2026quillwave", "A. Placeholder", "Quillwave: Sparse-Sensor Reconstruction of Synthetic Ripple Fields",
     "Technical report, Example University (fictional), Department of Imaginary Sciences", "", 2026),
]


def paper_bib():
    out = []
    for key, au, ti, ve, pg, yr in REFS:
        out.append(f"@misc{{{key},\n  author = {{{au}}},\n  title  = {{{ti}}},\n  howpublished = {{{ve}"
                   + (f", {pg}" if pg else "") + f"}},\n  year   = {{{yr}}},\n  note   = {{Fictional reference for testing}}\n}}\n")
    return "\n".join(out)


def thebibliography():
    items = []
    for key, au, ti, ve, pg, yr in REFS:
        items.append(rf"\bibitem{{{key}}} {au}. {ti}. {ve}" + (f", {pg}" if pg else "") + f", {yr}.")
    return "\n".join(items)


def abstract_plain():
    return (f"Suppose a ripple field on a square patch is band-limited, with at most {T['K']} Fourier modes, and "
            f"we can only measure it at randomly placed point sensors, each reading corrupted by noise of size "
            f"{T['sigma']} (relative to the field's own size). We prove an upper bound on how many sensors are "
            f"enough: with {fmt(T['m_for_target_error'])} sensors the least-squares reconstruction has relative error "
            f"at most {T['target_error']:.2f} with probability at least {round((1 - T['delta']) * 100)}%. The bound is "
            f"explicit, with constants, and a simulation stays below it by a factor of about {T['gap_factor_at_m_max']}. "
            f"We do not prove a matching lower bound.")


def readme():
    return f"""# {P['title']}

**Authors:** {BEN['name']} and {DANA['name']}
**Affiliation:** {P['affiliation']}
**Status:** {P['status']}.

## Abstract, in plain words

{abstract_plain()}

## Main result, in words

If a ripple field is smooth enough to be described by {T['K']} Fourier modes, then about {fmt(T['m_min'])} randomly placed
point sensors are the least the proof needs, and {fmt(T['m_for_target_error'])} sensors keep the relative error of the
reconstruction below {T['target_error']:.2f} (with probability at least {round((1 - T['delta']) * 100)}%, noise level {T['sigma']}).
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

*{MARK}*
"""


def citation_bib():
    return (f"@misc{{example2026ripplesample,\n  title  = {{{P['title']}}},\n"
            f"  author = {{{BEN['name']} and {DANA['name']}}},\n  year   = {{{P['year']}}},\n"
            f"  note   = {{Manuscript under review. Fictional entry for testing}}\n}}\n")


def fictional_md():
    return ("# FICTIONAL\n\nThis folder is synthetic test material for a project-page generator: every person, "
            "institution, venue, dataset, URL and number in it is invented.\n" + MARK +
            " Licence: CC0 1.0 Universal (see LICENSE.md); rendered text uses Latin Modern fonts (GUST Font License, "
            "see LICENSE-FONTS.txt).\n")


def license_md():
    return ("# CC0 1.0 Universal\n\nTo the extent possible under law, the creators of this synthetic test material "
            "have waived all copyright and related rights to it, worldwide. Public-domain dedication; no warranty.\n"
            "The text of the dedication is at https://creativecommons.org/publicdomain/zero/1.0/legalcode\n")


def talk_notes():
    S = NUM["stale_draft"]
    return f"""# Notes for the lab talk (informal)

Slide 2: the problem. Random point sensors, band-limited field, {T['K']} modes, noise {T['sigma']}.

Slide 4: the main bound. The slide copy of the constant still says {S['c1']} in front of the square root. That is from
{S['draft']}, I did not update the slide. Check the paper before quoting it.

Slide 6: the plot. The simulation sits well under the bound for every sensor count.
Honestly we believe the bound is tight up to the logarithm, and I expect a matching lower bound of the same order should hold, but we have not proved it. Maybe say it as a conjecture, or leave it out.

Slide 7: what is next. Non-uniform sensor placement, correlated noise.
"""


# ---------------------------------------------------------------- paper
PAPER = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=2.5cm]{geometry}
\usepackage{lmodern}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}
\usepackage{amsthm}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\cfoot{\scriptsize Manuscript under review. <<mark>>}\rfoot{\small\thepage}
\fancypagestyle{plain}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}\cfoot{\scriptsize Manuscript under review. <<mark>>}\rfoot{\small\thepage}}
\pdfinfoomitdate=1
\pdftrailerid{}
\pdfsuppressptexinfo=-1
\pdfinfo{/Title (<<title_plain>>) /Author (<<authors_plain>>) /Subject (FICTIONAL synthetic test material) /Keywords (fictional; synthetic; test fixture; CC0 1.0; theory paper) /Creator (T1 kit generator)}
\graphicspath{{figures/}}
\theoremstyle{plain}
\newtheorem{theorem}{Theorem}
\newtheorem{corollary}{Corollary}
\theoremstyle{remark}
\newtheorem{remark}{Remark}
\newcommand{\E}{\mathrm{E}}
\newcommand{\Prob}{\mathrm{P}}
\begin{document}
\begin{center}
{\Large\bfseries <<title>>\par}\vspace{10pt}
<<authors>>\\[2pt]
{\small <<affiliation>>}\\[2pt]
{\small Manuscript under review}
\end{center}
\vspace{4pt}
\begin{abstract}
<<abstract>>
\end{abstract}

\section{Introduction}
A ripple field is a smooth, wave-like height pattern on a square patch of surface. In a typical monitoring task we cannot
see the whole patch; we only have a few point sensors that read the height at the places where they were put, and each
reading is noisy. The practical question is how many sensors are enough. Too few and the field cannot be recovered;
too many and the installation is wasteful.

This paper gives a short, self-contained answer for the simplest useful model. We assume that the field is
\emph{band-limited}: it is a combination of a fixed, small set of Fourier modes. We place the sensors independently and
uniformly at random, and we reconstruct by ordinary least squares. Our contribution is an explicit upper bound on the
number of sensors that suffice (Theorem~\ref{thm:main}), with constants that can be evaluated. We state at the outset
what we do not do: we do not prove that the bound cannot be improved, and the experiments in Section~\ref{sec:sim}
are small simulations, not measurements.

\section{Setting}
Let the patch be the unit torus $\mathbf{T}^2=[0,1)^2$ with periodic boundary. For an integer $r\ge 1$ let
$\varphi_1,\dots,\varphi_K$ be the real, orthonormal trigonometric basis on $\mathbf{T}^2$ that contains all products of
$1$, $\sqrt2\cos(2\pi jx)$ and $\sqrt2\sin(2\pi jx)$ with $1\le j\le r$ in each coordinate, so that $K=(2r+1)^2$.
A \emph{band-limited ripple field} is
\begin{equation}\label{eq:model}
f(x)=\sum_{k=1}^{K} a_k\,\varphi_k(x),\qquad \|f\|_{2}^{2}=\sum_{k=1}^{K}a_k^{2}=1,
\end{equation}
where we normalise the field to unit size, so that noise levels are relative to the field. We observe
$y_i=f(x_i)+\varepsilon_i$ for $i=1,\dots,m$, where the sensor positions $x_i$ are independent and uniform on
$\mathbf{T}^2$ and the noise $\varepsilon_i$ is independent Gaussian with standard deviation $\sigma$. The estimate
$\hat f=\sum_k\hat a_k\varphi_k$ uses the least-squares coefficients
\begin{equation}\label{eq:ls}
\hat a=\arg\min_{b\in\mathbf{R}^{K}}\ \sum_{i=1}^{m}\Bigl(y_i-\sum_{k=1}^{K}b_k\varphi_k(x_i)\Bigr)^{2},
\end{equation}
and its error is the relative error $\|\hat f-f\|_{2}/\|f\|_{2}=\|\hat a-a\|$.

\section{Main result}
\begin{theorem}\label{thm:main}
Let $r\ge2$, $K=(2r+1)^2$, and let $0<\delta<1/2$ satisfy $\ln(4/\delta)\le K/16$. If the number of sensors satisfies
$m\ge c_2\,K\ln(2K/\delta)$ with $c_2=<<c2>>$, then with probability at least $1-\delta$, for every field of the form
\eqref{eq:model},
\begin{equation}\label{eq:bound}
\|\hat f-f\|_{2}\ \le\ c_1\,\sigma\sqrt{\frac{K\,\ln(2K/\delta)}{m}},\qquad c_1=<<c1>>.
\end{equation}
\end{theorem}
Here the probability is over the sensor positions and the noise, and the constants $c_1$ and $c_2$ are those of the
proof below. The bound has the familiar $1/\sqrt m$ rate; the factor $\sqrt{\ln(2K/\delta)}$ is the price of making
the statement hold with high probability for the random sensor layout.

\begin{corollary}\label{cor:count}
Let $r=<<r>>$ ($K=<<K>>$), $\delta=<<delta>>$ and $\sigma=<<sigma>>$. Then $K\ln(2K/\delta)\approx<<Kln>>$, the theorem applies
for every $m\ge<<mmin>>$, and $m\ge<<mtarget>>$ sensors guarantee a relative error of at most $<<eps>>$ with
probability at least $<<conf>>$.
\end{corollary}
At the smallest admissible sensor count $m=<<mmin>>$ the bound equals $<<emin>>$; at $m=<<mmax>>$ it equals $<<emax>>$.

\section{Proof sketch}
Write $\Phi\in\mathbf{R}^{m\times K}$ for the matrix with entries $\Phi_{ik}=\varphi_k(x_i)$ and $G=\Phi^{\top}\Phi/m$ for
the empirical Gram matrix. Because $\sum_k\varphi_k(x)^2=K$ for every $x$ and the basis is orthonormal, $\E[G]=I$
and every term of the sum defining $G$ has trace exactly $K/m$. The proof has three steps.

\emph{Step 1: the Gram matrix is well conditioned.} A matrix Chernoff bound for sums of positive semidefinite
matrices with bounded trace gives
\begin{equation}\label{eq:chernoff}
\Prob\bigl[\lambda_{\min}(G)\le \tfrac12\bigr]\ \le\ K\exp\!\Bigl(-\frac{0.15\,m}{K}\Bigr)\ \le\ \frac{\delta}{2}
\qquad\text{whenever } m\ge c_2K\ln(2K/\delta),
\end{equation}
since $1/0.15<7$. On this event $\|G^{-1}\|\le2$ and $\operatorname{tr}(G^{-1})\le2K$.

\emph{Step 2: the error is Gaussian given the layout.} Conditional on the sensor positions the least-squares error
is $\hat a-a=(\Phi^{\top}\Phi)^{-1}\Phi^{\top}\varepsilon$, a centred Gaussian vector with covariance
$\sigma^{2}G^{-1}/m$. Standard Gaussian concentration of the norm gives, with conditional probability at least
$1-\delta/2$,
\[
\|\hat a-a\|\ \le\ \sigma\sqrt{\frac{\operatorname{tr}(G^{-1})}{m}}+\sigma\sqrt{\frac{2\|G^{-1}\|\ln(4/\delta)}{m}}
\ \le\ \sigma\sqrt{\frac{2K}{m}}\Bigl(1+\sqrt{\tfrac{2\ln(4/\delta)}{K}}\Bigr).
\]

\emph{Step 3: collect constants.} The assumption $\ln(4/\delta)\le K/16$ makes the bracket at most $1.36$, so the
error is at most $2\sigma\sqrt{K/m}$. Since $K\ge25$ and $\delta<1/2$ give $\ln(2K/\delta)\ge4$, this is at
most $c_1\sigma\sqrt{K\ln(2K/\delta)/m}$ with $c_1=<<c1>>$. A union bound over the two events of probability $\delta/2$
completes the proof. The full argument, including the constants in \eqref{eq:chernoff}, is routine and omitted here.

\section{Simulation}\label{sec:sim}
We checked the bound numerically for $r=<<r>>$, $\sigma=<<sigma>>$ and $\delta=<<delta>>$. For each sensor count in
Table~\ref{tab:sim} we drew <<trials>> random fields, random sensor layouts and noise vectors (a fixed random seed),
solved \eqref{eq:ls}, and averaged the relative error. Figure~\ref{fig:bound} plots the mean error and the bound
\eqref{eq:bound} against the number of sensors.
\begin{figure}[t]\centering
\includegraphics[width=0.92\linewidth]{bound_vs_sensors.png}
\caption{The bound of Theorem~\ref{thm:main} (upper curve) and the simulated mean relative error against the number of
sensors $m$, for $K=<<K>>$, $\sigma=<<sigma>>$, $\delta=<<delta>>$. Both axes are in their natural units; the horizontal
axis is logarithmic.}\label{fig:bound}
\end{figure}
\begin{table}[t]\centering\small
\caption{Simulated mean relative error and the bound \eqref{eq:bound}.}\label{tab:sim}
\begin{tabular}{rcc}\toprule
Sensors $m$ & Simulated error & Bound \\\midrule
<<rows>>
\bottomrule
\end{tabular}
\end{table}
The simulated error stays below the bound at every sensor count and follows the same $1/\sqrt m$ slope. At
$m=<<mmax>>$ the bound is about <<gap>> times the simulated error. The gap is expected from the proof: it carries the
logarithmic factor and the constants of the matrix Chernoff step. We do not claim that the gap is the right size.

\section{Related work}
Sampling theory for band-limited functions on the torus is classical; Sketch~\cite{sketch2023torus} studies random
sampling and gives conditions on the sensor count without explicit constants. Mockup and
Stub~\cite{mockup2022matrix} prove the matrix concentration inequality for structured designs that our Step~1 uses in
simplified form. For ripple fields in particular, Fixture and Sample~\cite{fixture2024sparse} compare sensor layouts
empirically in a synthetic setting but give no guarantee. The Quillwave report~\cite{placeholder2026quillwave}
reconstructs ripple fields with a learned decoder; the present paper does not analyse that method, and its bound
concerns plain least squares only.

\section{Limitations and scope}
The result is an \emph{upper} bound on the number of sensors. We do not prove a lower bound, so we cannot say that
fewer sensors would fail, and we make no claim that the bound is tight or optimal; the gap seen in Table~\ref{tab:sim}
may be an artefact of the proof. The model is idealised: the field is exactly band-limited, the sensors are uniform
and independent, the noise is Gaussian with a known scale, and the estimator is plain least squares. Nothing here
was tested on real sensor data or real waves, and the simulation is a sanity check on one setting
($r=<<r>>$), not an evaluation. Non-uniform sensor placement and correlated noise are open.

\section{Conclusion}
For band-limited ripple fields with $K$ Fourier modes, $m\ge c_2K\ln(2K/\delta)$ random point sensors suffice for
least-squares recovery with error of order $\sigma\sqrt{K\ln(K/\delta)/m}$. Whether a matching lower bound holds is
left open.

\begin{thebibliography}{9}
<<bib>>
\end{thebibliography}
\end{document}
"""


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace(f"<<{k}>>", str(v))
    assert "<<" not in tpl, tpl[tpl.index("<<"):tpl.index("<<") + 40]
    return tpl


def paper_tex():
    rows = "\n".join(rf"{fmt(m)} & {e:.4f} & {b:.4f} \\" for m, e, b in
                     zip(SIM["sensor_counts"], SIM["empirical_error"], SIM["bound"]))
    return fill(PAPER, mark=MARK, title=P["title"], title_plain=P["title"],
                authors_plain=f"{BEN['name']}; {DANA['name']}",
                authors=f"{BEN['name']} and {DANA['name']}", affiliation=P["affiliation"],
                abstract=abstract_plain().replace("%", r"\%"),
                c1=T["c1"], c2=T["c2"], r=T["r"], K=T["K"], delta=T["delta"], sigma=T["sigma"],
                Kln=T["K_ln"], mmin=fmt(T["m_min"]).replace(",", "{,}"),
                mtarget=fmt(T["m_for_target_error"]).replace(",", "{,}"),
                eps=f"{T['target_error']:.2f}", conf=f"{1 - T['delta']:.2f}",
                emin=T["error_at_m_min"], emax=T["error_at_m_max"], mmax=fmt(SIM["sensor_counts"][-1]).replace(",", "{,}"),
                trials=SIM["trials"], rows=rows, gap=T["gap_factor_at_m_max"], bib=thebibliography())
