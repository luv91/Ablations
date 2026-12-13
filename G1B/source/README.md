# Big Model, Fixed GPUs: source

LaTeX source, figure scripts, data, the project-page generator and the film for the paper
"Big Model, Fixed GPUs: How to Make It Fit, Make It Fast, and Keep It Accurate".

## Build the PDF

```
pdflatex main.tex && pdflatex main.tex && pdflatex main.tex
```

The figures are already in `figs/` as PDF, so LaTeX is all you need.

## Rebuild the figures and tables

```
python3 scripts/make_fonts.py      # once; makes fonts/InterTT-*.ttf from an installed Inter
python3 scripts/derive.py          # writes data/derived.json
python3 scripts/make_figures.py    # all 47 plotted figures; add a name fragment to redraw some, e.g. "pareto"
python3 scripts/make_tables.py     # sec/tab_speed.tex and sec/tab_quality.tex
```

Needs Python 3 with numpy, matplotlib and fontTools. Without the converted fonts the figures fall back to an
installed Inter, then to DejaVu Sans, and labels may shift a little.

Three more figures (the path of the paper, the six levers, the order of work) are drawn with TikZ inside the
LaTeX files. They need no script.

## Export the figures and build the project page

Do this after the PDF is built, because the scripts read the figure numbers from `main.aux`.

```
python3 scripts/make_tikz_figs.py                                   # the three TikZ figures as files
python3 scripts/export_figures.py OUT/Big_Model_Fixed_GPUs_figures  # figNN_name.pdf / .png + FIGURES.md
(cd OUT && zip -r Big_Model_Fixed_GPUs_figures.zip Big_Model_Fixed_GPUs_figures)
python3 site/build_site.py OUT/github_page --paper main.pdf --figures-zip OUT/Big_Model_Fixed_GPUs_figures.zip --film OUT/film
```

These need `pdftoppm` (poppler) and Pillow. `OUT/github_page` is a complete static site for GitHub Pages; its
own `README.md` says how to publish it. Adding `--preview` to the last command builds a lighter copy without the
downloads and without the font files (it loads the same two fonts from a public CDN). `--film OUT/film` puts the
film on the page; leave it out to build the page without the film.

## The film

The film (about four minutes, no sound) is drawn by a web page in `film/` and filmed frame by frame. `film/README.md`
says how to watch it in a browser, how to render it again, and where to change a number. It needs Node.js with
Playwright, a Chrome or Chromium browser, and ffmpeg.

## Where things are

| Path | What it holds |
|---|---|
| `main.tex` | preamble, title, abstract |
| `sec/s01_intro.tex` | introduction and the roadmap figure |
| `sec/s02_problem.tex`, `sec/s02b_method.tex` | terms, the problem as one formula, the six levers; how we measure |
| `sec/s03_fit.tex` to `sec/s10_scale.tex` | Steps 1 to 8, one file per step |
| `sec/s11_pareto.tex`, `sec/s12_decide.tex` | all results in one place; what to do with your GPUs |
| `sec/s13_related.tex` | related work, limitations, conclusion |
| `sec/appendix.tex`, `sec/refs.tex` | appendix and references |
| `scripts/data.py` | every measured number, with the experiment IDs of the catalogue in Appendix C |
| `scripts/derive.py` | every quantity that the paper computes from those numbers |
| `scripts/style.py` | one shared look for all figures |
| `scripts/make_figures.py` | one function per plot |
| `scripts/schematics.py` | the explanatory diagrams (layer split, three splits, kernels, chunks, flips, MoE, the problem) |
| `scripts/figindex.py` | reads figure numbers and captions from the paper sources |
| `site/` | generator, styles, fonts and notes for the project page |
| `film/` | the film: stage, clock, the 19 scenes, and the script that films them |
| `data/hf_pipeline_trace.json` | per-GPU trace of one request |

## Changing a number

Edit it in `scripts/data.py`, rerun the four commands of "Rebuild the figures and tables", then search `sec/`
for the old value. The text quotes numbers directly and does not read them from the registry. The film quotes
numbers too: search `film/scenes_a.js` and `film/scenes_b.js`.

## What is computed in the paper and not measured

Appendix B of the paper lists every formula with its source. The values that we computed ourselves are: the
per-GPU cache rate (Eq. 10), the smallest number of GPUs (Eq. 11), the mean launch gap, the growth of the chunk
time and the pipeline limit (Eq. 15), the estimate of launches per decode step, the chunk-size fit (Eq. 19),
the fit of time against prompt length (Eq. 21), the answer length at which two configurations are equal
(Eq. 24), the scaling efficiency of replicas (Eq. 25) and the Pareto fronts.
