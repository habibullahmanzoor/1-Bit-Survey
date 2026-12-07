"""Draw the timeline figure: a vertical list of milestones, with LaTeX.

The selection and descriptions are curated; each month comes from the arXiv identifier in
scripts/pdf-metadata.tsv (via data/inventory.csv).

    python scripts/render_fig3.py [path-to-pdflatex]
"""
import csv
import os
import re
import shutil
import subprocess
import sys

PDFLATEX = sys.argv[1] if len(sys.argv) > 1 else (shutil.which('pdflatex') or 'pdflatex')
KINDS = {'t': ('Training and scaling', '3B6EA5'), 'p': ('Post-training', 'B7791F'), 's': ('Kernels and hardware', '2F7F73')}
MILESTONES = [  # name, inventory id, kind, description
    ('BitNet', 'Wang2023-BitNet', 't', 'binary weights trained from scratch'),
    ('PB-LLM', 'Shang2023-PBLLM', 'p', 'partial binarization of trained models'),
    ('BitNet b1.58', 'Ma2024-BitNetB158', 't', 'ternary weights trained from scratch'),
    ('BiLLM', 'Huang2024-BiLLM', 'p', 'about 1-bit post-training quantization'),
    ('MatMul-free LM', 'Zhu2024-MatmulFree', 't', 'removes matrix multiplication'),
    ('Spectra', 'Kaushal2024-Spectra', 't', 'open suite of ternary models'),
    ('bitnet.cpp', 'Wang2024-1bitAIInfra', 's', 'CPU kernels for ternary inference'),
    ('BitNet a4.8', 'Wang2024-BitNetA48', 't', '4-bit activations'),
    ('ParetoQ', 'Liu2025-ParetoQ', 't', 'one framework for 1 to 4 bits'),
    ('BitNet 2B4T', 'Ma2025-BitNet2B4T', 't', 'open 2B-parameter native model'),
    ('BitNet v2', 'Wang2025-BitNetV2', 't', 'native 4-bit activations'),
    ('BitCPM4', 'MiniCPM2025-MiniCPM4', 't', 'ternary training from a full-precision start'),
    ('BitROM', 'Zhang2025-BitROM', 's', 'ternary compute-in-ROM accelerator'),
    ('PT2-LLM', 'Yan2025-PT2LLM', 'p', 'ternary post-training quantization'),
    ('Sherry', 'Huang2026-Sherry', 's', '1.25-bit ternary packing'),
    ('Sparse-BitNet', 'Zhang2026-SparseBitNet', 't', 'ternary weights with structured sparsity'),
]
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

inv = {r['id']: r for r in csv.DictReader(open('data/inventory.csv', encoding='utf-8'))}
meta = {}
for line in open('scripts/pdf-metadata.tsv', 'rb').read().decode('latin-1').splitlines():
    parts = line.split('\t')
    if len(parts) > 1:
        meta[parts[0]] = parts[1]


def month_of(rid):
    lf = inv[rid]['local_file']
    m = re.search(r'(\d{2})(\d{2})\.\d{4,5}', meta.get(lf, '') + ' ' + lf)
    return (int(m.group(1)) - 23) * 12 + int(m.group(2)) - 1


ITEMS = sorted(((month_of(r), n, k, d) for n, r, k, d in MILESTONES), key=lambda x: (x[0], x[1]))


def build(name, body):
    colors = [r'\definecolor{k%s}{HTML}{%s}' % (k, v[1]) for k, v in KINDS.items()]
    tex = '\n'.join([r'\documentclass[border=3pt]{standalone}', r'\usepackage[T1]{fontenc}', r'\usepackage{lmodern}',
                     r'\usepackage{tikz}'] + colors + [r'\begin{document}', r'\begin{tikzpicture}[x=1mm, y=1mm]']
                    + body + [r'\end{tikzpicture}', r'\end{document}', ''])
    with open('figures/%s.tex' % name, 'w', encoding='utf-8') as fh:
        fh.write(tex)
    subprocess.run([PDFLATEX, '-interaction=nonstopmode', '-halt-on-error', name + '.tex'], cwd='figures',
                   check=True, capture_output=True)
    for ext in ('aux', 'log'):
        os.remove('figures/%s.%s' % (name, ext))
    print('wrote figures/%s.pdf' % name)


def legend(x, y, step):
    out = []
    for i, (k, (label, _)) in enumerate(KINDS.items()):
        out.append(r'\fill[k%s] (%.1f,%.1f) circle (1.1);' % (k, x + i * step, y))
        out.append(r'\node[anchor=west, font=\footnotesize] at (%.1f,%.1f) {%s};' % (x + i * step + 2, y, label))
    return out


# ---------------- layout ----------------
ROW, SPINE = 7.2, 36.0
body = legend(8, 8, 48)
last_year = None
y = 0.0
spine_top, dots = y, []
for month, name, kind, desc in ITEMS:
    year = 2023 + month // 12
    if year != last_year:
        y -= 3.0 if last_year else 0.0
        body.append(r'\node[anchor=west, font=\large\bfseries] at (0,%.1f) {%d};' % (y - ROW / 2, year))
        last_year = year
    yy = y - ROW / 2
    body.append(r'\node[anchor=east, font=\footnotesize, text=black!55] at (%.1f,%.1f) {%s};'
                % (SPINE - 4, yy, MON[month % 12]))
    dots.append(r'\fill[k%s] (%.1f,%.1f) circle (1.5);' % (kind, SPINE, yy))
    body.append(r'\node[anchor=base west, font=\small\bfseries] at (%.1f,%.1f) {%s};' % (SPINE + 4, yy - 1.3, name))
    body.append(r'\node[anchor=base west, font=\small, text=black!70] at (%.1f,%.1f) {%s};' % (SPINE + 34, yy - 1.3, desc))
    y -= ROW
body.append(r'\draw[black!35, line width=0.8pt] (%.1f,%.1f) -- (%.1f,%.1f);' % (SPINE, spine_top, SPINE, y))
body += dots
build('fig3-timeline', body)
