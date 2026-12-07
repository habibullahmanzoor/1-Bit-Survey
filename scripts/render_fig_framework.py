"""Draw the re-evaluation design figure with LaTeX.

    python scripts/render_fig_framework.py [path-to-pdflatex] [suffix]
"""
import os
import shutil
import subprocess
import sys

PDFLATEX = sys.argv[1] if len(sys.argv) > 1 else (shutil.which('pdflatex') or 'pdflatex')
SUFFIX = sys.argv[2] if len(sys.argv) > 2 else ''

PREAMBLE = r"""\documentclass[border=3pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,calc}
\definecolor{cA}{HTML}{3B6EA5}
\definecolor{cB}{HTML}{B7791F}
\definecolor{cC}{HTML}{2F7F73}
\definecolor{cD}{HTML}{7A5C99}
\definecolor{cE}{HTML}{A4513F}
\begin{document}
\begin{tikzpicture}[x=1mm, y=1mm, font=\footnotesize, >={Stealth[length=2mm]},
  box/.style={draw=black!35, rounded corners=1.5pt, line width=0.5pt, align=center, inner sep=1.5pt,
              minimum height=11mm},
  flow/.style={->, line width=0.8pt, draw=black!55}]
"""
END = r"""
\end{tikzpicture}
\end{document}
"""


def build(name, body):
    with open('figures/%s.tex' % name, 'w', encoding='utf-8') as fh:
        fh.write(PREAMBLE + '\n'.join(body) + END)
    subprocess.run([PDFLATEX, '-interaction=nonstopmode', '-halt-on-error', name + '.tex'], cwd='figures',
                   check=True, capture_output=True)
    for ext in ('aux', 'log'):
        os.remove('figures/%s.%s' % (name, ext))
    print('wrote figures/%s.pdf' % name)


def box(x, y, w, text, extra='', h=11):
    return r'\node[box, text width=%.1fmm, minimum height=%dmm%s] at (%.1f,%.1f) {%s};' % (
        w - 2, h, extra, x + w / 2, y, text)


# ---------------- 2. design of the re-evaluation ----------------
GAP = 2.5
W = 76.0
R = W + 10.0
body = [
    r'\node[font=\small\bfseries, text=cA] at (%.1f,8) {Matched models};' % (W / 2),
    r'\node[font=\small\bfseries, text=cC] at (%.1f,8) {Deployed files};' % (R + W / 2),
    r'\draw[cA, line width=0.9pt] (0,4) -- (%.1f,4);' % W,
    r'\draw[cC, line width=0.9pt] (%.1f,4) -- (%.1f,4);' % (R, R + W),
    box(0, -7, W, r'\textbf{Spectra, four sizes (1.1 to 3.9B)}\\FP16, native ternary, GPTQ 4-bit', ', fill=cA!7', 13),
    box(0, -25, W, r'Transformers, lm-evaluation-harness\\seven tasks, WikiText-2, MMLU', '', 13),
    box(0, -43, W, r'Paired bootstrap over test items\\1-point parity margin', '', 13),
    box(0, -63, W, r'\textbf{Question:} does native ternary\\match FP16 at equal size?', ', fill=cA!14, draw=cA', 13),
    box(R, -7, W, r'\textbf{GGUF files}\\BitNet I2\_S, 8-bit-embedding variant, Qwen builds', ', fill=cC!7', 13),
    box(R, -25, W, r'One runtime (patched bitnet.cpp), one x86 laptop', '', 13),
    box(R, -43, 24, r'Accuracy\\(4 files)', '', 13),
    box(R + 26, -43, 24, r'Speed\\(pinned cores)', '', 13),
    box(R + 52, -43, 24, r'Memory\\(mapped or not)', '', 13),
    box(R, -63, W, r'\textbf{Question:} what does the released\\1-bit file give up and gain?', ', fill=cC!14, draw=cC', 13),
]
for x in (W / 2, R + W / 2):
    body.append(r'\draw[flow] (%.1f,-13.8) -- (%.1f,-18.2);' % (x, x))
body.append(r'\draw[flow] (%.1f,-31.8) -- (%.1f,-36.2);' % (W / 2, W / 2))
body.append(r'\draw[flow] (%.1f,-49.8) -- (%.1f,-56.2);' % (W / 2, W / 2))
for dx in (12, 38, 64):
    body.append(r'\draw[flow] (%.1f,-31.8) -- (%.1f,-36.2);' % (R + dx, R + dx))
    body.append(r'\draw[flow] (%.1f,-49.8) -- (%.1f,-56.2);' % (R + dx, R + dx))
build('fig-evaldesign' + SUFFIX, body)
