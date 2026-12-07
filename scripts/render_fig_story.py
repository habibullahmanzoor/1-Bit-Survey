"""Overview figure that follows ternary weights from training to measurement.

The weight values in the grids are illustrative; file sizes, speeds and scores are the
measurements of Section 10 (Tables tab:bytes, tab:efficiency, tab:gguf-acc).

    python scripts/render_fig_story.py [path-to-pdflatex] [output-name]
"""
import collections
import csv
import os
import random
import shutil
import subprocess
import sys

PDFLATEX = sys.argv[1] if len(sys.argv) > 1 else (shutil.which('pdflatex') or 'pdflatex')
NAME = sys.argv[2] if len(sys.argv) > 2 else 'fig-story'

body = []


def add(fmt, *args):
    body.append(fmt % args if args else fmt)


def rect(x0, y0, x1, y1, opts):
    add(r'\draw[%s] (%.2f,%.2f) rectangle (%.2f,%.2f);', opts, x0, y0, x1, y1)


def text(x, y, s, opts='font=\\scriptsize'):
    add(r'\node[%s] at (%.2f,%.2f) {%s};', opts, x, y, s)


def arrow(x0, y0, x1, y1):
    add(r'\draw[->, line width=1.1pt, black!55] (%.2f,%.2f) -- (%.2f,%.2f);', x0, y0, x1, y1)


def head(x, y, letter, title, section):
    text(x, y, r'\textbf{(%s) %s}' % (letter, title), 'anchor=base west, font=\\small')
    text(x, y - 4.2, section, 'anchor=base west, font=\\scriptsize, text=black!50')


# 36 illustrative weights; the ternary grid is their quantized image
rng = random.Random(7)
latent = [rng.uniform(-1, 1) for _ in range(36)]
latent[:4] = [0.82, 0.12, -0.71, 0.64]   # the worked example followed through panels (c) and (e)
ternary = [0 if abs(v) < 0.38 else (1 if v > 0 else -1) for v in latent]
assert ternary[:4] == [1, 0, -1, 1]


def grid(x0, y0, values, fill_of, label_of=None, s=5.2):
    for i, v in enumerate(values):
        r, k = divmod(i, 6)
        x, y = x0 + k * s, y0 - (r + 1) * s
        rect(x, y, x + s, y + s, 'draw=white, line width=0.6pt, fill=%s' % fill_of(v))
        if label_of:
            lab, col = label_of(v)
            text(x + s / 2, y + s / 2, lab, 'font=\\tiny, text=%s' % col)


def shade(v):
    return ('pos!%d!white' % int(8 + 80 * v)) if v >= 0 else ('neg!%d!white' % int(8 + 80 * -v))


def tfill(v):
    return {1: 'pos', 0: 'black!8', -1: 'neg'}[v]


def tlabel(v):
    return {1: ('$+1$', 'white'), 0: ('$0$', 'black!60'), -1: ('$-1$', 'white')}[v]


# ----- row 1 -----
TOP = 0.0
head(0, TOP, 'a', 'Train', r'full-precision weights (\S6)')
grid(2, TOP - 7, latent, shade)
rect(2, TOP - 12.2, 2 + 4 * 5.2, TOP - 7, 'draw=black, line width=1.3pt')
for k, (lo, lab) in enumerate([('neg!85', 'negative'), ('pos!85', 'positive')]):
    rect(3 + k * 16, TOP - 42.8, 5.6 + k * 16, TOP - 40.2, 'draw=none, fill=%s' % lo)
    text(6.3 + k * 16, TOP - 41.5, lab, 'anchor=west, font=\\scriptsize')
head(62, TOP, 'b', 'Quantize', r'three values only (\S5)')
grid(64, TOP - 7, ternary, tfill, tlabel)
rect(64, TOP - 12.2, 64 + 4 * 5.2, TOP - 7, 'draw=black, line width=1.3pt')
text(79.6, TOP - 41.5, 'small values become 0')
arrow(35.5, TOP - 18, 61.5, TOP - 18)
text(48.5, TOP - 15.2, 'forward: round')
add(r'\draw[->, line width=0.9pt, black!55, dashed] (61.5,%.2f) -- (35.5,%.2f);', TOP - 28, TOP - 28)
text(48.5, TOP - 30.8, 'backward: gradient')
text(48.5, TOP - 34, 'passes through')
head(124, TOP, 'c', 'Store', r'four weights per byte (\S3.3)')
for k, v in enumerate([1, 0, -1, 1]):   # the same four weights as panel (e)
    x = 126 + k * 9.0
    rect(x, TOP - 17, x + 8.4, TOP - 9, 'draw=none, fill=%s' % tfill(v))
    text(x + 4.2, TOP - 13, tlabel(v)[0], 'font=\\scriptsize, text=%s' % tlabel(v)[1])
    rect(x, TOP - 28, x + 8.4, TOP - 20, 'draw=black!60, line width=0.5pt, fill=white')
    text(x + 4.2, TOP - 24, '2 bits')
    arrow(x + 4.2, TOP - 17.3, x + 4.2, TOP - 19.7)
text(144, TOP - 32.5, r'1.58 bits of information, 2 bits stored')
text(144, TOP - 36.5, 'the outlined weights', 'font=\\scriptsize, text=black!55')
arrow(96.5, TOP - 22.6, 123, TOP - 22.6)
text(110, TOP - 19.6, 'pack')

add(r'\draw[->, line width=1.1pt, black!55, rounded corners=3pt] (168,%.2f) -- (171,%.2f) -- (171,%.2f) '
    r'-- (46,%.2f) -- (46,%.2f);', TOP - 22.6, TOP - 22.6, -47.0, -47.0, -52.5)
# ----- row 2 -----
MID = -56.0
head(0, MID, 'd', 'Ship the file', r'BitNet 2B4T, GiB (\S10.4)')
SCALE = 36.0   # mm per GiB
for row, (name, emb, wts) in enumerate([('released', 0.612, 0.485), ('8-bit emb.', 0.325, 0.485)]):
    y = MID - 13 - row * 11
    text(12.5, y, name, 'anchor=east, font=\\scriptsize')
    x = 14
    rect(x, y - 3.4, x + emb * SCALE, y + 3.4, 'draw=none, fill=black!28')
    text(x + emb * SCALE / 2, y, '%.2f' % emb)
    rect(x + emb * SCALE, y - 3.4, x + (emb + wts) * SCALE, y + 3.4, 'draw=none, fill=pos')
    text(x + (emb + wts / 2) * SCALE, y, '0.49', 'font=\\scriptsize, text=white')
    text(x + (emb + wts) * SCALE + 1, y, r'\textbf{%.2f}' % (1.11 if row == 0 else 0.82), 'anchor=west, font=\\scriptsize')
text(14, MID - 30.4, r'embedding: 55\% of the released file', 'anchor=west, font=\\scriptsize, text=black!55')
for x, fill, lab in [(14, 'black!28', 'embedding'), (34, 'pos', 'ternary weights')]:
    rect(x, MID - 35.5, x + 2.6, MID - 32.9, 'draw=none, fill=%s' % fill)
    text(x + 3.2, MID - 34.2, lab, 'anchor=west, font=\\scriptsize')

head(62, MID, 'e', 'Execute', r'no multiplications (\S5, \S7)')
for k, v in enumerate([1, 0, -1, 1]):
    x = 70 + k * 7.0
    rect(x, MID - 15, x + 6.4, MID - 8.6, 'draw=none, fill=%s' % tfill(v))
    text(x + 3.2, MID - 11.8, tlabel(v)[0], 'font=\\scriptsize, text=%s' % tlabel(v)[1])
    text(x + 3.2, MID - 17.8, r'$\times\,x_%d$' % (k + 1))
text(84, MID - 26, r'$y = x_1 - x_3 + x_4$', 'font=\\normalsize')
text(84, MID - 32.2, 'add, subtract or skip')

head(124, MID, 'f', 'Measure', r'one x86 laptop (\S10)')
rows = [('BitNet', 50.4, 66.6, 'pos'), ('Qwen 4-bit', 54.1, 62.7, 'black!45'), ('Qwen FP16', 23.1, 64.2, 'black!28')]
text(143, MID - 8.5, 'tokens/s')
text(163.5, MID - 8.5, 'accuracy')
for i, (name, spd, acc, fill) in enumerate(rows):
    y = MID - 14.5 - i * 7
    text(133, y, name, 'anchor=east, font=\\scriptsize')
    rect(134.5, y - 2.2, 134.5 + spd * 0.27, y + 2.2, 'draw=none, fill=%s' % fill)
    text(134.5 + spd * 0.27 + 0.6, y, '%.0f' % spd, 'anchor=west, font=\\scriptsize')
    text(163.5, y, '%.1f' % acc)
text(146, MID - 34.5, 'Qwen is a smaller, different model', 'font=\\scriptsize, text=black!55')
arrow(55, MID - 18.5, 65, MID - 18.5)
arrow(104, MID - 18.5, 114, MID - 18.5)

# ----- breadth of the survey, counted from the inventory -----
inv = list(csv.DictReader(open('data/inventory.csv', encoding='utf-8')))
wr = collections.Counter(r['weight_repr'] for r in inv)
pa = collections.Counter(r['paradigm'] for r in inv)
sl = collections.Counter(r['systems_layers'] for r in inv)
kernel = sum(v for k, v in sl.items() if 'kernel' in k)
BASE = MID - 44.0
rect(0, BASE - 19, 171, BASE, 'draw=none, rounded corners=3pt, fill=black!5')
text(4, BASE - 9.5, r'\textbf{Across the}\\\textbf{%d surveyed works}' % len(inv),
     'anchor=west, align=left, font=\\small')
groups = [
    ('Weights', [('binary', wr['binary']), ('ternary', wr['ternary']), ('mixed', wr['mixed-partial'])]),
    ('Training', [('native', pa['native-scratch']), ('continual', pa['continual-QAT']),
                  ('fine-tuning', pa['QAT-finetune']), ('post-training', pa['PTQ'])]),
    ('Systems', [('kernels', kernel), ('hardware', sl['hardware'])]),
]
for row, (title, items) in enumerate(groups):
    y = BASE - 4 - row * 5.6
    text(52, y, r'\textbf{%s}' % title, 'anchor=west, font=\\scriptsize')
    for i, (name, count) in enumerate(items):
        text(74 + i * 24, y, r'%s \textbf{%d}' % (name, count), 'anchor=west, font=\\scriptsize')

tex = '\n'.join([r'\documentclass[border=3pt]{standalone}', r'\usepackage[T1]{fontenc}', r'\usepackage{lmodern}',
                 r'\usepackage{amsmath}', r'\usepackage{tikz}', r'\definecolor{pos}{HTML}{2F5F8F}',
                 r'\definecolor{neg}{HTML}{B5651D}', r'\begin{document}', r'\begin{tikzpicture}[x=1mm, y=1mm]']
                + body + [r'\end{tikzpicture}', r'\end{document}', ''])
with open('figures/%s.tex' % NAME, 'w', encoding='utf-8') as fh:
    fh.write(tex)
subprocess.run([PDFLATEX, '-interaction=nonstopmode', '-halt-on-error', NAME + '.tex'], cwd='figures',
               check=True, capture_output=True)
for ext in ('aux', 'log'):
    os.remove('figures/%s.%s' % (NAME, ext))
print('wrote figures/%s.pdf' % NAME)
