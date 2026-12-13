"""Render the three diagrams that are drawn with TikZ inside the paper as standalone PDF and PNG files.

The paper itself keeps them inline. This script exists so that the figures zip and the project page
have every figure of the paper as a file. Run it after main.tex has been compiled (it reads main.aux
to resolve section and equation numbers).

    python3 scripts/make_tikz_figs.py
"""
import os, re, subprocess, tempfile, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = {
    "fig_roadmap": "sec/s01_intro.tex",
    "fig_levers": "sec/s02_problem.tex",
    "fig_order_of_work": "sec/s12_decide.tex",
}
PRE = r"""\documentclass[border=5pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta,shapes.geometric,calc}
\usepackage{xr-hyper}
\usepackage{hyperref}
\definecolor{linkc}{rgb}{0,0,0.45}
\hypersetup{colorlinks=true,linkcolor=linkc,filecolor=linkc,urlcolor=linkc}
\externaldocument{main}
\newcommand{\x}{\ensuremath{\times}}
\newcommand{\pre}{\textsuperscript{\dag}}
\newcommand{\cfg}[1]{\textsf{#1}}
\begin{document}
"""


def main():
    if not os.path.exists(os.path.join(ROOT, "main.aux")):
        raise SystemExit("compile main.tex first (main.aux is needed for the cross-references)")
    for name, src in FIGS.items():
        tex = open(os.path.join(ROOT, src)).read()
        m = re.search(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", tex, flags=re.S)
        body = PRE + m.group(0) + "\n\\end{document}\n"
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(os.path.join(ROOT, "main.aux"), os.path.join(tmp, "main.aux"))
            open(os.path.join(tmp, name + ".tex"), "w").write(body)
            for _ in range(2):
                r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
                                   cwd=tmp, capture_output=True, text=True)
                if r.returncode != 0:
                    print(r.stdout[-1500:])
                    raise SystemExit(f"{name}: LaTeX failed")
            shutil.copy(os.path.join(tmp, name + ".pdf"), os.path.join(ROOT, "figs", name + ".pdf"))
        subprocess.run(["pdftoppm", "-png", "-r", "170", "-singlefile",
                        os.path.join(ROOT, "figs", name + ".pdf"), os.path.join(ROOT, "figs", name)], check=True)
        print("drew", name)


if __name__ == "__main__":
    main()
