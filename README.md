# Ablations

Ablation studies. Each one lives in its own folder with the paper (PDF), a project page and a short film.
The site is served by GitHub Pages at **https://luv91.github.io/Ablations/**.

| Study | Paper | Page | Film |
| --- | --- | --- | --- |
| **G1B**: Big Model, Fixed GPUs | [PDF](G1B/Big_Model_Fixed_GPUs.pdf) | [page](https://luv91.github.io/Ablations/G1B/) | [watch](https://luv91.github.io/Ablations/G1B/#film) · [MP4](G1B/film/Big_Model_Fixed_GPUs_film.mp4) |

## G1B: Big Model, Fixed GPUs

How to make it fit, make it fast, and keep it accurate. A step-by-step ablation study of a 122B
mixture-of-experts model on eight A100 40GB GPUs: from 105.9 s to 7.23 s per request, with the same weights.

[![Big Model, Fixed GPUs: the film](G1B/film/film_teaser.gif)](https://luv91.github.io/Ablations/G1B/#film)

| Path | Content |
| --- | --- |
| `G1B/index.html` | the project page |
| `G1B/Big_Model_Fixed_GPUs.pdf` | the paper |
| `G1B/film/` | the film: 1080p MP4 (21 MB), 720p MP4 (6 MB), poster, teaser GIF |
| `G1B/figs/` | all 50 figures as PNG and PDF |
| `G1B/source/` | LaTeX sources, figure scripts, site builder and film source (see `G1B/source/README.md`) |

## Layout

```
index.html          landing page listing every study
G1B/                one folder per study, served at /Ablations/G1B/
  source/           everything needed to rebuild the paper, page and film
```

The raw phone photos of the source documents (`G1_Images/`, `G1B_ablation_Images_2_docs/`) are about 5 GB
and are kept out of git by `.gitignore`.
