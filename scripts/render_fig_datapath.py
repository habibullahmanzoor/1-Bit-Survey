"""Draw the BitLinear datapath figure with TikZ (needs only pdflatex).

Labels follow the source papers: BitNet b1.58 (per-token absmax INT8), BitNet v2 (absmax for
8-bit, absmean for 4-bit, after a Hadamard transform) and BitNet a4.8 (absmean INT4 for the
attention and feed-forward inputs; absmax INT8 for the two intermediate states, where TopK
applies to the attention output projection and the feed-forward down input is already sparse
from the squared-ReLU gate).

    python scripts/render_fig_datapath.py [output-name] [path-to-pdflatex]
"""
import os
import shutil
import subprocess
import sys

NAME = sys.argv[1] if len(sys.argv) > 1 else 'fig-datapath'
PDFLATEX = sys.argv[2] if len(sys.argv) > 2 else (shutil.which('pdflatex') or 'pdflatex')

TEX = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{amsmath}
\usepackage{tikz}
\usetikzlibrary{positioning,fit,backgrounds,arrows.meta,calc}
\definecolor{act}{HTML}{2563EB}
\definecolor{wt}{HTML}{D97706}
\definecolor{mm}{HTML}{7C3AED}
\definecolor{rot}{HTML}{15803D}
\definecolor{sp}{HTML}{DC2626}
\definecolor{ink}{HTML}{1F2937}
\begin{document}
\begin{tikzpicture}[
  font=\footnotesize, text=ink, >={Stealth[length=2.2mm]},
  box/.style={draw=ink!65, fill=white, rounded corners=2.5pt, line width=0.7pt, align=center,
              minimum height=9.5mm, inner sep=2pt, text width=30mm},
  io/.style={box, fill=ink!8, minimum height=7mm},
  norm/.style={box, fill=yellow!14, draw=yellow!55!black, minimum height=7mm},
  actq/.style={box, fill=act!10, draw=act},
  wtq/.style={box, fill=wt!12, draw=wt},
  matmul/.style={box, fill=mm!11, draw=mm, text width=62mm},
  rota/.style={box, fill=rot!10, draw=rot},
  spar/.style={box, fill=sp!9, draw=sp},
  flow/.style={->, line width=0.8pt, draw=ink!80},
  head/.style={font=\small\bfseries, align=center},
  side/.style={font=\scriptsize\itshape, text=ink!65},
]

% ---------- panels (a) and (b): same skeleton ----------
\foreach \p/\cx in {a/0, b/72mm}{
  \node[io]   (\p in)  at (\cx, 0)      {Input $X$};
  \node[norm] (\p ln)  at (\cx, -11mm)  {SubLN (RMSNorm)};
  \node[wtq]  (\p wq)  at ($(\cx,-47mm)+(17mm,0)$) {Per-tensor absmean\\ternary $\{-1,0,+1\}$};
  \node[box]  (\p lw)  at ($(\cx,-31mm)+(17mm,0)$) {Latent weight\\(trained with STE)};
  \node[matmul] (\p mm) at (\cx, -64mm) {\textbf{Ternary matrix multiply}\\(additions and subtractions only)};
  \node[box, text width=62mm, minimum height=7mm] (\p dq) at (\cx, -78mm) {Dequantize (apply both scales)};
  \node[io]   (\p out) at (\cx, -90mm)  {Output $Y$};
  \draw[flow] (\p in) -- (\p ln);
  \draw[flow] (\p lw) -- (\p wq);
  \draw[flow] (\p wq) -- (\p wq |- \p mm.north);
  \draw[flow] (\p mm) -- (\p dq);
  \draw[flow] (\p dq) -- (\p out);
}
\node[actq] (aaq) at (-17mm,-47mm) {Per-token absmax\\\textbf{INT8}};
\draw[flow] (aaq) -- (aaq |- amm.north);
\draw[flow] (aln.west) -| (aaq.north);
\node[rota] (brot) at ($(72mm,-31mm)+(-17mm,0)$) {Online Hadamard\\transform};
\node[actq] (baq)  at ($(72mm,-47mm)+(-17mm,0)$) {Per-token absmean\\\textbf{INT4}};
\draw[flow] (bln.west) -| (brot.north);
\draw[flow] (brot) -- (baq);
\draw[flow] (baq) -- (baq |- bmm.north);
\draw[flow] (aln.east) -| (alw.north);
\draw[flow] (bln.east) -| (blw.north);

% ---------- panel (c): two kinds of layer input ----------
\def\L{129mm}
\def\R{163mm}
\node[side, align=center, text width=31mm] (c1t) at (\L, 0)
  {\textbf{Most inputs}\\attention and\\feed-forward inputs};
\node[side, align=center, text width=31mm] (c2t) at (\R, 0)
  {\textbf{Intermediate states}\\attention output,\\feed-forward down};
\node[norm] (c1ln) at (\L,-13mm) {SubLN (RMSNorm)};
\node[norm] (c2ln) at (\R,-13mm) {SubLN (RMSNorm)};
\node[spar, font=\scriptsize] (c2sp) at (\R,-31mm) {Attn.\ output: TopK 50\%\\FF down: sparse already};
\node[actq] (c1q)  at (\L,-47mm) {Per-token absmean\\\textbf{INT4}};
\node[actq] (c2q)  at (\R,-47mm) {Per-token absmax\\\textbf{INT8}};
\node[matmul, text width=31mm] (c1mm) at (\L,-64mm) {\textbf{Ternary multiply}};
\node[matmul, text width=31mm] (c2mm) at (\R,-64mm) {\textbf{Ternary multiply}};
\node[box, minimum height=7mm] (c1dq) at (\L,-78mm) {Dequantize};
\node[box, minimum height=7mm] (c2dq) at (\R,-78mm) {Dequantize};
\node[io] (c1out) at (\L,-90mm) {Output};
\node[io] (c2out) at (\R,-90mm) {Output};
\draw[flow] (c1ln) -- (c1q);
\draw[flow] (c2ln) -- (c2sp);
\draw[flow] (c2sp) -- (c2q);
\foreach \c in {c1,c2}{
  \draw[flow] (\c q) -- (\c mm);
  \draw[flow] (\c mm) -- (\c dq);
  \draw[flow] (\c dq) -- (\c out);
}
\node[side, align=center] at ($(\L,-98.5mm)!0.5!(\R,-98.5mm)$)
  {Squared-ReLU feed-forward gate; 3-bit KV cache};

% ---------- panel frames and titles ----------
\node[head] (ta) at (0, 13mm)     {(a) BitLinear\\BitNet b1.58: W1.58, A8};
\node[head] (tb) at (72mm, 13mm)  {(b) H-BitLinear\\BitNet v2: W1.58, native A4};
\node[head] (tc) at ($(\L,13mm)!0.5!(\R,13mm)$) {(c) BitNet a4.8\\W1.58, hybrid A4 and A8};
\begin{scope}[on background layer]
  \tikzset{panel/.style={draw=ink!25, fill=ink!2, rounded corners=6pt, line width=0.8pt}}
  \draw[panel] (-34.5mm, 20mm) rectangle (34.5mm, -103mm);
  \draw[panel] (37.5mm, 20mm)  rectangle (106.5mm, -103mm);
  \draw[panel] (110.5mm, 20mm) rectangle (181.5mm, -103mm);
\end{scope}
\end{tikzpicture}
\end{document}
"""

with open('figures/%s.tex' % NAME, 'w', encoding='utf-8') as fh:
    fh.write(TEX)
subprocess.run([PDFLATEX, '-interaction=nonstopmode', '-halt-on-error', NAME + '.tex'], cwd='figures',
               check=True, capture_output=True)
for ext in ('aux', 'log'):
    os.remove('figures/%s.%s' % (NAME, ext))
print('wrote figures/%s.pdf' % NAME)
