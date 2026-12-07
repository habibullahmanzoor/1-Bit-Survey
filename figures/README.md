# Figures

Every figure used in the paper is a pre-rendered PDF in this folder.

| paper figure | file | made by |
|---|---|---|
| 1 | `fig-story` | `scripts/render_fig_story.py` |
| 2 | `fig-roadmap` | edit `fig-roadmap.tex` by hand |
| 3 | `fig3-timeline` | `scripts/render_fig3.py` |
| 4, 5, 7, 8, 10, 11, 13, 14 | `fig-ste`, `fig-growth`, `fig-heatmap`, `fig-weightyear`, `fig-systemsvenn`, `fig-effbits`, `fig-controlledpairs`, `fig-efficiency-bars` | `scripts/build_paper.py` writes the `.tex` |
| 6 | `fig1-taxonomy` | `scripts/gen_fig1.py`, then `scripts/render_fig1.py` |
| 9 | `fig-datapath` | `scripts/render_fig_datapath.py` |
| 12 | `fig-evaldesign` | `scripts/render_fig_framework.py` |

The `render_*.py` scripts take the path to `pdflatex` as their argument. For files whose
`.tex` is written by `build_paper.py`, compile them with `pdflatex` inside this folder.
The `.drawio` and `.mmd` files are older sources and are not used by the paper.
