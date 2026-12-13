# Project page for "Big Model, Fixed GPUs"

This folder is a complete static website. It needs no build step and no server-side code.

## Publish it on GitHub Pages

1. Create a repository on GitHub (for example `big-model-fixed-gpus`).
2. Copy everything in this folder into the repository, either
   - into the root of the repository, or
   - into a folder named `docs/` in the repository.
3. Commit and push.
4. On GitHub, open the repository, then **Settings**, then **Pages**. Under "Build and deployment" choose
   "Deploy from a branch", pick your branch (usually `main`), and pick the folder (`/ (root)` or `/docs`).
5. After a minute the page is online at `https://<your-user>.github.io/<repository>/`.

The empty file `.nojekyll` tells GitHub to serve the files as they are. Keep it.

## Before you publish: three things to fill in

Open `index.html` in a text editor and search for these strings:

| Search for | Replace with |
| --- | --- |
| `Authors: to be added` | the author names and affiliations |
| `arXiv link: to be added` | a link, for example `<a href="https://arxiv.org/abs/XXXX.XXXXX">arXiv</a>` |
| `AUTHORS TO BE ADDED` and `arXiv identifier to be added` (in the BibTeX block) | the real BibTeX entry |

If you rebuild the page from the paper sources (see below), set the same values once in the `PAGE` block at
the top of `site/build_site.py` instead.

## What is in this folder

| Path | Content |
| --- | --- |
| `index.html` | the page |
| `assets/style.css`, `assets/site.js` | layout, and the highlight of the current step in the top strip |
| `assets/fonts/` | Source Serif 4 and Inter (SIL Open Font License; the licence texts are next to the fonts) |
| `figs/` | all 50 figures of the paper as PNG (shown on the page) and PDF (linked under each figure) |
| `Big_Model_Fixed_GPUs.pdf` | the paper |
| `film/` | the film of the paper (see below) |
| `Big_Model_Fixed_GPUs_figures.zip` | all figures with numbered names and an index of captions |

## The film

The page shows a film of the paper under its title (about four minutes, no sound). The files are in `film/`:

| File | Use |
| --- | --- |
| `Big_Model_Fixed_GPUs_film.mp4` | the film in 1080p, shown on the page (about 21 MB) |
| `Big_Model_Fixed_GPUs_film_720p.mp4` | a smaller copy (about 6 MB) |
| `poster.jpg` | the picture shown before the film starts |
| `film_teaser.gif` | an 11-second loop of one scene, for a README |

A README on GitHub does not play a video file that sits in the repository. Two ways to show the film there:

- Show the loop and link it to the page:
  `[![Big Model, Fixed GPUs: the film](film/film_teaser.gif)](https://<your-user>.github.io/<repository>/#film)`
- Or edit the README on github.com and drag the 720p copy into the text. GitHub then hosts the video and
  shows a player. The free plan accepts videos up to 10 MB, which is why the smaller copy exists.

## How the page is made

The page is generated from the LaTeX sources of the paper by `site/build_site.py` in the source bundle.
Captions, step answers, the ablation summaries and the decision table are read from the paper, so the page
and the paper say the same thing. The one-line "Why it matters" notes are in `site/figure_notes.py`.

To rebuild after a change to the paper:

```
pdflatex main.tex            # three times, so that all numbers are up to date
python3 scripts/make_tikz_figs.py
python3 scripts/export_figures.py OUT/Big_Model_Fixed_GPUs_figures
(cd OUT && zip -r Big_Model_Fixed_GPUs_figures.zip Big_Model_Fixed_GPUs_figures)
python3 site/build_site.py OUT/github_page --paper main.pdf --figures-zip OUT/Big_Model_Fixed_GPUs_figures.zip --film OUT/film
```

`OUT/film` is the folder with the four film files. How the film is rendered is described in `film/README.md` of the
source bundle. Leave out `--film` to build the page without the film.

## View it on your computer first

Open `index.html` in a browser. Everything is local: the page loads nothing from other websites.
