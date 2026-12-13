"""Export every figure of the paper with its number in the file name, as PDF and PNG, plus an index.

    python3 scripts/export_figures.py OUTDIR

OUTDIR gets:  pdf/figNN_name.pdf   png/figNN_name.png   FIGURES.md
Compile main.tex and run scripts/make_tikz_figs.py first.
"""
import os, sys, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "site"))
import figindex
from figure_notes import WHY

SECTION_NAME = {
    "intro": "Introduction", "problem": "The problem and the terms", "method": "How we measure",
    "step1": "Step 1: Does the model fit in memory?", "step2": "Step 2: Why is the baseline slow?",
    "step3": "Step 3: Use all GPUs at the same time", "step4": "Step 4: Which engine settings matter?",
    "step5": "Step 5: Choose the prefill chunk size", "step6": "Step 6: Does lower precision help?",
    "step7": "Step 7: What changes with longer prompts?", "step8": "Step 8: How to serve more requests?",
    "results": "All results in one place", "decide": "What to do with your GPUs", "appendix": "Appendix",
}


def export(outdir, dpi=250):
    figs, labels = figindex.figures()
    os.makedirs(os.path.join(outdir, "pdf"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "png"), exist_ok=True)
    for f in figs:
        src = os.path.join(ROOT, "figs", f["file"] + ".pdf")
        shutil.copy(src, os.path.join(outdir, "pdf", f["export"] + ".pdf"))
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-singlefile", src,
                        os.path.join(outdir, "png", f["export"])], check=True)
    lines = ["# Figures of \"Big Model, Fixed GPUs\"", "",
             "Every figure of the paper, numbered as in the paper. Each one is here as a vector PDF (`pdf/`) "
             "and as a PNG (`png/`).", "",
             "For each figure: the caption from the paper (what it shows) and one or two sentences on why it "
             "matters. Equation, figure and section numbers are those of the paper. A dagger (†) marks a "
             "preliminary measurement.", ""]
    last = None
    for f in figs:
        if f["section"] != last:
            lines += ["", f"## {SECTION_NAME[f['section']]}", ""]
            last = f["section"]
        cap = figindex.to_text(f["caption"], labels)
        lines += [f"### Figure {f['number']}: {f['title']}", "",
                  f"Files: `pdf/{f['export']}.pdf`, `png/{f['export']}.png`", "",
                  f"**What it shows.** {cap}", "",
                  f"**Why it matters.** {WHY[f['label']]}", ""]
    open(os.path.join(outdir, "FIGURES.md"), "w").write("\n".join(lines))
    missing = [f["label"] for f in figs if f["label"] not in WHY]
    assert not missing, missing
    return figs


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "export_figures")
    fs = export(out)
    print(len(fs), "figures written to", out)
