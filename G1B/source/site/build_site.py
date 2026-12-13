"""Build the project page (a static site for GitHub Pages) from the paper sources.

    python3 site/build_site.py OUTDIR [--paper main.pdf] [--figures-zip FILE.zip]

Everything on the page that also appears in the paper (captions, step answers, ablation summaries,
the decision table, the abstract) is read from the LaTeX sources and from main.aux, so the page cannot
drift from the paper. The only text written for the page is in site/figure_notes.py and in PAGE below.

Compile main.tex and run scripts/make_tikz_figs.py before this script.
"""
import os, re, sys, shutil, subprocess, html, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, HERE)
import figindex
from figindex import braced, strip_comments, to_html
from figure_notes import WHY, STEP_SHORT

# ------------------------------------------------------------------ things to edit before publishing
PAGE = dict(
    title="Big Model, Fixed GPUs",
    subtitle="How to make it fit, make it fast, and keep it accurate",
    what="A step-by-step ablation study of a 122B mixture-of-experts model on eight A100 40GB GPUs.",
    authors="Authors: to be added",          # EDIT: author names and affiliations
    arxiv_url="",                            # EDIT: e.g. https://arxiv.org/abs/XXXX.XXXXX  (empty = not shown as a link)
    code_url="",                             # EDIT: link to a code repository, if there is one
    paper_file="Big_Model_Fixed_GPUs.pdf",
    figures_zip="Big_Model_Fixed_GPUs_figures.zip",
    bibtex="""@misc{bigmodel_fixedgpus,
  title  = {Big Model, Fixed GPUs: How to Make It Fit, Make It Fast, and Keep It Accurate},
  author = {AUTHORS TO BE ADDED},
  year   = {2026},
  note   = {arXiv identifier to be added}
}""",
)

STEP_FILES = ["sec/s03_fit.tex", "sec/s04_slow.tex", "sec/s05_parallel.tex", "sec/s06_engine.tex",
              "sec/s07_chunk.tex", "sec/s08_precision.tex", "sec/s09_context.tex", "sec/s10_scale.tex"]


def read(path):
    return strip_comments(open(os.path.join(ROOT, path)).read())


def esc(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------------ pieces read from the paper
def abstract(labels):
    tex = read("main.tex")
    a = tex[tex.index("\\begin{abstract}") + len("\\begin{abstract}"):tex.index("\\end{abstract}")]
    return to_html(a.replace("\\noindent", ""), labels)


def abstract_paragraphs(labels):
    """The abstract as two paragraphs: what we study, then what we found."""
    a = abstract(labels)
    cut = a.find(" With 16-bit weights")
    parts = [a[:cut], a[cut + 1:]] if cut > 0 else [a]
    return "\n    ".join(f'<p class="prose">{p}</p>' for p in parts)


def observations(labels):
    tex = read("sec/s01_intro.tex")
    a = tex.index("{Six observations we did not expect}")
    b = tex.index("\\end{notebox}", a)
    blk = tex[a:b]
    blk = blk[blk.index("\\begin{enumerate}"):blk.index("\\end{enumerate}")]
    items = [x for x in blk.split("\\item")[1:]]
    return [to_html(x, labels) for x in items]


def table_rows(tex, label):
    """Rows of the tabular that follows \\label{label}: list of lists of cell LaTeX; '---' marks a \\midrule."""
    i = tex.index("\\label{" + label + "}")
    j = tex.index("\\toprule", i)
    k = tex.index("\\bottomrule", j)
    body = tex[j + len("\\toprule"):k]
    rows = []
    for part in re.split(r"\\\\\s*\n?", body):
        part = part.strip()
        while part.startswith("\\midrule"):
            rows.append("---")
            part = part[len("\\midrule"):].strip()
        if part:
            rows.append([c.strip() for c in part.split("&")])
    return rows


def named_configs(labels):
    rows = table_rows(read("sec/s02b_method.tex"), "tab:named")
    return [[to_html(c, labels) for c in r] for r in rows if r != "---"]


def decision_table(labels):
    rows = table_rows(read("sec/s12_decide.tex"), "tab:decide")
    head, main, dont, mode = None, [], [], "head"
    for r in rows:
        if r == "---":
            mode = "main" if mode == "head" else "dont"
            continue
        if mode == "head":
            head = [to_html(c, labels) for c in r]
        elif mode == "main":
            main.append([to_html(c, labels) for c in r])
        else:
            if r[0].startswith("\\multicolumn"):
                continue
            dont.append([to_html(r[0], labels), to_html(r[2], labels)])
    return head, main, dont


def step_parts(path, labels):
    tex = read(path)
    title = re.search(r"\\section\{([^}]*)\}", tex).group(1)
    out = dict(title=title)
    m = re.search(r"\\begin\{takeaway\}\{[^}]*\}(.*?)\\end\{takeaway\}", tex, flags=re.S)
    body = m.group(1)
    ans, nxt = body.split("\\textbf{Next.}")
    out["answer"], out["next"] = to_html(ans, labels), to_html(nxt, labels)
    m = re.search(r"\\begin\{card\}", tex)
    if m:
        ctitle, j = braced(tex, m.end())
        a = tex.index("\\begin{cardrows}", j) + len("\\begin{cardrows}")
        b = tex.index("\\end{cardrows}", a)
        rows = []
        for part in re.split(r"\\\\\s*\n?", tex[a:b]):
            if part.strip():
                k, v = part.split("&", 1)
                rows.append((to_html(k, labels), to_html(v, labels)))
        out["card"] = (to_html(ctitle, labels), rows)
    return out


def results_summary(labels):
    tex = read("sec/s11_pareto.tex")
    m = re.search(r"\\begin\{takeaway\}\{[^}]*\}(.*?)\\end\{takeaway\}", tex, flags=re.S)
    return to_html(m.group(1), labels)


# ------------------------------------------------------------------ html fragments
PREVIEW = False     # True: a copy without downloads and without font files, for a hosted preview


def fig_html(f, sizes):
    w, h = sizes[f["export"]]
    sep = "" if f["rest_html"].startswith("<sup>") else " "
    cap = f"<strong>{f['lead_html']}</strong>{sep}{f['rest_html']}".strip()
    alt = esc(f"Figure {f['number']}: {f['title']}")
    img = f'<img src="figs/{f["export"]}.png" alt="{alt}" width="{w}" height="{h}" loading="lazy">'
    if PREVIEW:
        plate = f'<div class="plate">{img}</div>'
        links = ""
    else:
        plate = f'<a class="plate" href="figs/{f["export"]}.png">{img}</a>'
        links = f' <a href="figs/{f["export"]}.pdf">PDF</a><a href="figs/{f["export"]}.png">PNG</a>'
    return f"""
<figure class="fig" id="fig-{f['number']}">
  {plate}
  <figcaption>
    <p class="no">Figure {f['number']}{links}</p>
    <div class="col"><h4>What it shows</h4><p>{cap}</p></div>
    <div class="col why"><h4>Why it matters</h4><p>{esc(WHY[f['label']])}</p></div>
  </figcaption>
</figure>"""


def card_html(card):
    title, rows = card
    trs = "\n".join(f"      <tr><th scope=\"row\">{k}</th><td>{v}</td></tr>" for k, v in rows)
    return f"""
<div class="tablewrap">
  <table class="ablation">
    <caption>{title}</caption>
    <tbody>
{trs}
    </tbody>
  </table>
</div>"""


FILM = dict(mp4="Big_Model_Fixed_GPUs_film.mp4", small="Big_Model_Fixed_GPUs_film_720p.mp4",
            poster="poster.jpg", teaser="film_teaser.gif")


def film_section(outdir, film_dir):
    """Copy the rendered film into OUTDIR/film and return the HTML of its section.
    What each scene says is read from film/scenes.json, which the film itself writes
    (node film/capture.js info film/scenes.json), so the list under the video matches the film."""
    import json
    dst = os.path.join(outdir, "film")
    os.makedirs(dst, exist_ok=True)
    keep = ["mp4", "poster"] if PREVIEW else ["mp4", "small", "poster", "teaser"]
    for k in keep:
        shutil.copy(os.path.join(film_dir, FILM[k]), os.path.join(dst, FILM[k]))
    info = json.load(open(os.path.join(ROOT, "film", "scenes.json")))
    total = int(round(info["total"]))
    length = f"{total // 60}:{total % 60:02d}"
    mb = lambda k: f"{os.path.getsize(os.path.join(film_dir, FILM[k])) / 1e6:.0f} MB"
    items = []
    for sc in info["scenes"]:
        t = int(sc["start"] + 0.5)
        cap = f' <span class="cap">{esc(sc["caption"])}</span>' if sc["caption"] else ""
        items.append(f'        <li><a href="#film" data-t="{sc["start"] + 0.35:.2f}">{t // 60}:{t % 60:02d}</a>'
                     f'<span>{esc(sc["headline"])}{cap}</span></li>')
    if PREVIEW:   # a hosted preview cannot start downloads
        meta = '<p class="meta">The film files (1080p and a smaller 720p copy) are in the GitHub Pages version of this page.</p>'
    else:
        meta = (f'<p class="meta">Download the film: <a href="film/{FILM["mp4"]}" download>1080p ({mb("mp4")})</a>, or a '
                f'<a href="film/{FILM["small"]}" download>smaller copy (720p, {mb("small")})</a>.</p>')
    html_ = f"""
<section id="film" class="film">
  <div class="wrap">
    <h2>The paper as a film</h2>
    <p class="prose">The eight steps in {total // 60} minutes {total % 60} seconds, without sound: what happens with 1, 2, 4, 8 and 16 GPUs,
    and what each step changed. Every number in the film is a number of the paper.</p>
    <video controls playsinline preload="metadata" poster="film/{FILM['poster']}" width="1920" height="1080" aria-describedby="film-scenes">
      <source src="film/{FILM['mp4']}" type="video/mp4">
      <a href="film/{FILM['mp4']}">Download the film (MP4)</a>
    </video>
    {meta}
    <details id="film-scenes">
      <summary>What each scene says</summary>
      <ol class="scenes">
{chr(10).join(items)}
      </ol>
    </details>
  </div>
</section>
"""
    files = (f'<li><a href="film/{FILM["mp4"]}">The film</a> ({length}, MP4, 1080p, no sound)</li>')
    return dict(html=html_, length=length, files=files)


def build(outdir, paper_pdf, figures_zip, film_dir=""):
    figs, labels = figindex.figures()
    by_sec = {}
    for f in figs:
        by_sec.setdefault(f["section"], []).append(f)

    # ---- files
    os.makedirs(os.path.join(outdir, "figs"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "assets"), exist_ok=True)
    shutil.copytree(os.path.join(HERE, "assets"), os.path.join(outdir, "assets"), dirs_exist_ok=True)
    sizes = {}
    for f in figs:
        src = os.path.join(ROOT, "figs", f["file"] + ".pdf")
        if not PREVIEW:
            shutil.copy(src, os.path.join(outdir, "figs", f["export"] + ".pdf"))
        png = os.path.join(outdir, "figs", f["export"])
        subprocess.run(["pdftoppm", "-png", "-r", "220", "-singlefile", src, png], check=True)
        from PIL import Image
        with Image.open(png + ".png") as im:
            sizes[f["export"]] = im.size
    if PREVIEW:
        # no downloads and no font files: the fonts come from a public CDN copy of the same packages
        shutil.rmtree(os.path.join(outdir, "assets", "fonts"))
        css_path = os.path.join(outdir, "assets", "style.css")
        css = open(css_path).read()
        cdn = "https://cdn.jsdelivr.net/npm/@fontsource-variable/"
        css = css.replace('url("fonts/source-serif-4-', 'url("' + cdn + 'source-serif-4@5.3.2/files/source-serif-4-')
        css = css.replace('url("fonts/inter-', 'url("' + cdn + 'inter@5.3.2/files/inter-')
        open(css_path, "w").write(css)
    else:
        if paper_pdf:
            shutil.copy(paper_pdf, os.path.join(outdir, PAGE["paper_file"]))
        if figures_zip:
            shutil.copy(figures_zip, os.path.join(outdir, PAGE["figures_zip"]))
        open(os.path.join(outdir, ".nojekyll"), "w").write("")
        shutil.copy(os.path.join(HERE, "README_page.md"), os.path.join(outdir, "README.md"))

    film = film_section(outdir, film_dir) if film_dir else None

    # ---- page
    P = PAGE
    steps = [step_parts(p, labels) for p in STEP_FILES]
    strip = "\n".join(
        f'        <li><a href="#step-{i + 1}"><b>{i + 1}</b>{esc(n)}</a></li>' for i, n in enumerate(STEP_SHORT))
    arxiv = (f'<li><a href="{esc(P["arxiv_url"])}">arXiv</a></li>' if P["arxiv_url"]
             else '<li class="todo">arXiv link: to be added</li>')
    code = f'<li><a href="{esc(P["code_url"])}">Code</a></li>' if P["code_url"] else ""
    if PREVIEW:
        actions = """<li><a class="primary" href="#summary">Read the summary</a></li>
      FILM_ACTION
      <li><a href="#cite">Cite</a></li>
      <li class="todo">Preview copy. The paper (PDF) and the figures zip are linked in the GitHub Pages version.</li>"""
        search = ('<meta name="claude:search" content="Project page for the paper Big Model, Fixed GPUs, an ablation '
                  'study of running a 122B mixture-of-experts language model on eight A100 40GB GPUs. It shows all fifty '
                  'figures of the paper in eight steps, each with what it shows and why it matters, plus ablation '
                  'summaries and a decision table. A long scrolling research page with a sticky strip of the eight '
                  'steps. It starts with a silent film of the paper, about four minutes long.">')
        files = '<p class="prose">The paper (PDF) and the figures zip are linked in the GitHub Pages version of this page.</p>'
        fonts = "Set in Source Serif 4 and Inter, both under the SIL Open Font License."
    else:
        actions = f"""<li><a class="primary" href="{esc(P['paper_file'])}">Read the paper (PDF)</a></li>
      FILM_ACTION
      <li><a href="{esc(P['figures_zip'])}">Download all figures (zip)</a></li>
      {code}
      <li><a href="#cite">Cite</a></li>
      {arxiv}"""
        search = ""
        files = f"""<ul class="filelist">
      <li><a href="{esc(P['paper_file'])}">The paper</a> (PDF, {len(figs)} figures)</li>
      <li><a href="{esc(P['figures_zip'])}">All figures</a> as PDF and PNG, numbered as in the paper, with an index of captions (zip)</li>
      FILM_FILES
    </ul>"""
        fonts = ('Set in Source Serif 4 and Inter, both under the SIL Open Font License (see '
                 '<a href="assets/fonts/LICENSE-SourceSerif4.txt">licence</a>, '
                 '<a href="assets/fonts/LICENSE-Inter.txt">licence</a>).')

    files = files.replace("FILM_FILES", film["files"] if film else "")
    actions = actions.replace("FILM_ACTION", f'<li><a href="#film">Watch the film ({film["length"]})</a></li>' if film else "")

    out = []
    out.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(P['title'])}: {esc(P['subtitle'])}</title>
{search}
<meta name="description" content="{esc(P['what'])} Fifty figures, each with what it shows and why it matters.">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>

<header class="hero">
  <div class="wrap">
    <h1>{esc(P['title'])}</h1>
    <p class="subtitle">{esc(P['subtitle'])}</p>
    <p class="what">{esc(P['what'])}</p>
    <p class="authors">{esc(P['authors'])}</p>
    <ul class="actions">
      {actions}
    </ul>

    <div class="gpus" role="img" aria-label="With the default placement one of eight GPUs works at a time and a request takes 105.9 seconds. With all eight GPUs working on every token and 16K prefill chunks it takes 7.23 seconds.">
      <div class="row">
        <div class="label"><b>Default placement</b><span>one GPU works at a time</span></div>
        <div class="cells serial" aria-hidden="true"><i class="on"></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
        <div class="time">105.9 s<small>per request</small></div>
      </div>
      <div class="row">
        <div class="label"><b>Tuned</b><span>all eight GPUs work on every token</span></div>
        <div class="cells" aria-hidden="true"><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i><i class="on"></i></div>
        <div class="time">7.23 s<small>per request</small></div>
      </div>
      <p class="note">One request with a 128K-token prompt on eight A100 40GB GPUs. The weights are the same in both rows, and no correct answer was lost on 1,008 test items in the last tuning step.</p>
    </div>
  </div>
</header>

<nav class="strip" aria-label="The eight steps">
  <div class="wrap">
    <a class="side" href="#summary">Summary</a>
    <ol>
{strip}
    </ol>
    <a class="side" href="#results">All results</a>
    <a class="side" href="#decide">What to do</a>
  </div>
</nav>

<main>
{film["html"] if film else ""}
""")

    # ---- summary
    obs = "\n".join(f"      <li>{o}</li>" for o in observations(labels))
    out.append(f"""
<section id="summary">
  <div class="wrap">
    <h2>Summary</h2>
    {abstract_paragraphs(labels)}
    {''.join(fig_html(f, sizes) for f in by_sec['intro'] if f['label'] == 'journey')}
    <h3>Six observations we did not expect</h3>
    <ol class="observations">
{obs}
    </ol>
  </div>
</section>
""")

    # ---- how the study is set up
    rows = named_configs(labels)
    head, body = rows[0], rows[1:]
    trs = "\n".join("      <tr>" + f"<th scope=\"row\">{r[0]}</th>" + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>"
                    for r in body)
    ths = "".join(f"<th scope=\"col\">{c}</th>" for c in head)
    out.append(f"""
<section id="setup">
  <div class="wrap">
    <h2>How the study is set up</h2>
    <p class="prose">The study has eight steps. Each step asks one question, changes one group of settings, and
    measures two things: how the speed changes, and whether the answers of the model change. Below every figure on
    this page you find what it shows, taken from the caption in the paper, and why it matters. Select a figure
    to open it at full size.</p>
    {''.join(fig_html(f, sizes) for f in by_sec['intro'] if f['label'] == 'roadmap')}
    {''.join(fig_html(f, sizes) for f in by_sec['problem'])}
    <h3>Names used in the figures</h3>
    <div class="tablewrap">
      <table>
        <thead><tr>{ths}</tr></thead>
        <tbody>
{trs}
        </tbody>
      </table>
    </div>
    <p class="prose">Other terms: <strong>prefill</strong> is the phase in which the model reads the prompt, and
    <strong>decode</strong> is the phase in which it writes the answer. <strong>TTFT</strong> is the time to the
    first token, and <strong>TPOT</strong> is the time per output token. A dagger (†) marks a preliminary
    measurement.</p>
    <h3>How accuracy is checked</h3>
    <p class="prose">After every change, the new answers are compared with the reference answers on the same
    RULER items in four ways: the mean score, the score ratio in each of four task categories, the number of
    fully correct items, and the flips. A change is kept only if it is at least 5% faster, no category falls more
    than 1% below the reference, and at most 2% of the items go from correct to wrong.</p>
    {''.join(fig_html(f, sizes) for f in by_sec['method'])}
  </div>
</section>
""")

    # ---- the eight steps
    for i, st in enumerate(steps):
        k = i + 1
        title = st["title"].split(":", 1)[1].strip()
        card = card_html(st["card"]) if "card" in st else ""
        figs_html = "".join(fig_html(f, sizes) for f in by_sec[f"step{k}"])
        out.append(f"""
<section id="step-{k}">
  <div class="wrap">
    <h2><span class="stepno">Step {k} of 8</span>{esc(title)}</h2>
    <div class="answer"><p><span class="lead">What we found</span>{st['answer']}</p></div>
    {figs_html}
    {card}
    <p class="prose"><strong>Next.</strong> {st['next']}</p>
  </div>
</section>
""")

    # ---- all results
    out.append(f"""
<section id="results">
  <div class="wrap">
    <h2>All results in one place</h2>
    <div class="answer"><p><span class="lead">Summary of the results</span>{results_summary(labels)}</p></div>
    {''.join(fig_html(f, sizes) for f in by_sec['results'])}
  </div>
</section>
""")

    # ---- what to do
    head, main, dont = decision_table(labels)
    ths = "".join(f"<th scope=\"col\">{c}</th>" for c in head)
    trs = "\n".join("        <tr>" + f"<th scope=\"row\">{r[0]}</th>" + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>"
                    for r in main)
    drs = "\n".join(f"        <tr><th scope=\"row\">{a}</th><td>{b}</td></tr>" for a, b in dont)
    flow = [f for f in by_sec["decide"] if f["label"] == "flow"]
    grid = [f for f in by_sec["decide"] if f["label"] == "fitgrid"]
    out.append(f"""
<section id="decide">
  <div class="wrap">
    <h2>What to do with your GPUs</h2>
    <p class="prose">The results as advice for a reader with a different model or a different number of GPUs:
    the order of work, a decision table, and a memory check for other models.</p>
    {''.join(fig_html(f, sizes) for f in flow)}
    <div class="tablewrap">
      <table class="decide">
        <caption>Decisions supported by this case study, for a 122B MoE model on 40 GB GPUs</caption>
        <thead><tr>{ths}</tr></thead>
        <tbody>
{trs}
        </tbody>
      </table>
    </div>
    <div class="tablewrap">
      <table>
        <caption>What our results say not to rely on</caption>
        <tbody>
{drs}
        </tbody>
      </table>
    </div>
    {''.join(fig_html(f, sizes) for f in grid)}
  </div>
</section>
""")

    # ---- appendix figures
    out.append(f"""
<section id="more">
  <div class="wrap">
    <h2>More figures from the appendix</h2>
    {''.join(fig_html(f, sizes) for f in by_sec['appendix'])}
  </div>
</section>
""")

    # ---- cite and files
    out.append(f"""
<section id="cite">
  <div class="wrap">
    <h2>Cite</h2>
    <pre class="bib">{esc(P['bibtex'])}</pre>
    <h3>Files</h3>
    {files}
  </div>
</section>

</main>

<footer>
  <div class="wrap">
    <p>Figure, equation and section numbers on this page are those of the paper. Captions, step answers and
    tables are taken from the paper sources.</p>
    <p>This is a case study of one model on one type of GPU. The exact numbers will differ on other models and
    other hardware.</p>
    <p>{fonts}</p>
  </div>
</footer>

<script src="assets/site.js" defer></script>
</body>
</html>
""")
    page = "".join(out)
    page = re.sub(r"\n\s*\n\s*\n", "\n\n", page)
    open(os.path.join(outdir, "index.html"), "w").write(page)
    return figs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--paper", default=os.path.join(ROOT, "main.pdf"))
    ap.add_argument("--figures-zip", default="")
    ap.add_argument("--film", default="", help="folder with the rendered film (see film/README.md)")
    ap.add_argument("--preview", action="store_true",
                    help="build a copy without downloads and font files, for a hosted preview")
    a = ap.parse_args()
    PREVIEW = a.preview
    fs = build(a.outdir, a.paper, a.figures_zip, a.film)
    print("page built in", a.outdir, "with", len(fs), "figures")
