"""Draw the taxonomy figure as six small bar charts, one muted colour per axis (needs only pdflatex).

The labels and counts come from figures/fig1-taxonomy.drawio, which gen_fig1.py computes
from data/inventory.csv, so run gen_fig1.py first.

    python scripts/render_fig1.py [path-to-pdflatex]
"""
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

PDFLATEX = sys.argv[1] if len(sys.argv) > 1 else (shutil.which('pdflatex') or 'pdflatex')

cells = {c.get('id'): c.get('value', '') for c in ET.parse('figures/fig1-taxonomy.drawio').getroot().iter('mxCell')}
total = int(re.search(r'n = (\d+)', cells['root']).group(1))


def parse(text):
    """'name  (detail)   n = 12' -> (name, detail, '12', 12); approximate counts keep their tilde."""
    m = re.search(r'\s+(?:n = )?(~?)(\d+)\s*$', text)
    label, approx, n = text[:m.start()], m.group(1), int(m.group(2))
    d = re.search(r'\s*\((.*)\)\s*$', label)
    detail = d.group(1) if d else ''
    name = label[:d.start()] if d else label
    if ':' in name and not d:
        name, detail = name.split(':', 1)
    return ' '.join(name.split()), ' '.join(detail.split()), approx, n


def leaves(prefix):
    out, i = [], 0
    while '%s%d' % (prefix, i) in cells:
        out.append(parse(cells['%s%d' % (prefix, i)]))
        i += 1
    return out


def esc(s):
    for a, b in [('{', r'\{'), ('}', r'\}'), ('_', r'\_'), ('&', r'\&'), ('→', r'$\rightarrow$'),
                 ('±', r'$\pm$')]:
        s = s.replace(a, b)
    return s


panels = [  # title, rows
    ('(1) Weight representation', leaves('a0l')),
    ('(2) Training paradigm', leaves('a1l')),
    ('(3) Components quantized', [r for r in leaves('a2l') if not r[0].startswith('subset')]),
    ('(4) Optimization mechanism', leaves('a3l')),
    ('(5) Systems stack', leaves('a4l')),
    ('Secondary cut: modality', leaves('secl')),
]
SHORT = {  # shorter wording for narrow rows
    'scaled STE + minor variants': 'Scaled STE and variants',
    'STE as object of study': 'STE as object of study',
    'reconstruction / calibration PTQ': 'Reconstruction / calibration',
    'stochastic rounding, no STE, no shadow weight': 'Stochastic rounding, no STE',
    'inference systems, kernels, hardware': 'Systems, kernels, hardware',
    'post-training quantization': 'Post-training quantization',
    'QAT fine-tune / short continued train': 'QAT fine-tuning',
}

draw = []
W, COLGAP, ROW, HEAD, GAP = 76.0, 12.0, 4.7, 6.5, 6.0   # mm
BARX, BARMAX = 47.0, 20.0


def height(i):
    return HEAD + len(panels[i][1]) * ROW


def panel(i, x, y):
    title, rows = panels[i]
    draw.append(r'\node[anchor=base west, font=\small\bfseries, text=a%d] at (%.1f,%.1f) {%s};' % (i, x - 1, y - 3.4, title))
    draw.append(r'\draw[a%d, line width=0.8pt] (%.1f,%.1f) -- (%.1f,%.1f);' % (i, x, y - 5.0, x + W, y - 5.0))
    biggest = max(r[3] for r in rows)
    for k, (name, detail, approx, n) in enumerate(rows):
        yy = y - HEAD - k * ROW - ROW / 2
        label = SHORT.get(name, name[0].upper() + name[1:])
        gray = name.startswith('not ')
        ink = 'muted' if gray else 'black'
        draw.append(r'\node[anchor=west, text=%s] at (%.1f,%.1f) {%s};' % (ink, x - 1, yy, esc(label)))
        bar = max(BARMAX * n / biggest, 0.4)
        draw.append(r'\fill[%s] (%.1f,%.2f) rectangle (%.2f,%.2f);'
                    % ('light' if gray else 'a%d' % i, x + BARX, yy + 1.3, x + BARX + bar, yy - 1.3))
        draw.append(r'\node[anchor=east, text=%s] at (%.1f,%.1f) {%s%d};'
                    % (ink, x + W + 1, yy, r'$\sim$' if approx else '', n))


# axes 1-3 down the left column, axes 4-5 and the modality cut down the right
for x, column in [(0.0, [0, 1, 2]), (W + COLGAP, [3, 4, 5])]:
    y = 0.0
    for i in column:
        panel(i, x, y)
        y -= height(i) + GAP

tex = '\n'.join(
    [r'\documentclass[border=2pt]{standalone}', r'\usepackage[T1]{fontenc}', r'\usepackage{lmodern}',
     r'\usepackage{tikz}', r'\definecolor{muted}{gray}{0.45}', r'\definecolor{bar}{gray}{0.38}',
     r'\definecolor{light}{gray}{0.80}']
    + [r'\definecolor{a%d}{HTML}{%s}' % (i, h) for i, h in enumerate(
        ['3B6EA5', 'B7791F', '2F7F73', '7A5C99', 'A4513F', '5B6777'])]
    + [r'\begin{document}',
     r'\begin{tikzpicture}[x=1mm, y=1mm, font=\footnotesize]'] + draw +
    [r'\end{tikzpicture}', r'\end{document}', ''])
with open('figures/fig1-taxonomy.tex', 'w', encoding='utf-8') as fh:
    fh.write(tex)
subprocess.run([PDFLATEX, '-interaction=nonstopmode', '-halt-on-error', 'fig1-taxonomy.tex'], cwd='figures',
               check=True, capture_output=True)
for ext in ('aux', 'log'):
    os.remove('figures/fig1-taxonomy.' + ext)
print('wrote figures/fig1-taxonomy.pdf')
