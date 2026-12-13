"""Read the paper sources and return an ordered index of all figures, with numbers and captions.

Used by scripts/export_figures.py (the figures zip) and site/build_site.py (the project page), so that
both always match the compiled paper. Requires main.aux, so compile main.tex first.
"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECTION_FILES = [
    ("intro", "sec/s01_intro.tex"), ("problem", "sec/s02_problem.tex"), ("method", "sec/s02b_method.tex"),
    ("step1", "sec/s03_fit.tex"), ("step2", "sec/s04_slow.tex"), ("step3", "sec/s05_parallel.tex"),
    ("step4", "sec/s06_engine.tex"), ("step5", "sec/s07_chunk.tex"), ("step6", "sec/s08_precision.tex"),
    ("step7", "sec/s09_context.tex"), ("step8", "sec/s10_scale.tex"), ("results", "sec/s11_pareto.tex"),
    ("decide", "sec/s12_decide.tex"), ("appendix", "sec/appendix.tex"),
]
# the three diagrams drawn with TikZ inside the paper: label -> standalone file made by make_tikz_figs.py
TIKZ = {"roadmap": "fig_roadmap", "levers": "fig_levers", "flow": "fig_order_of_work"}


# ---------------------------------------------------------------- numbers from main.aux
def aux_labels():
    """label -> printed number (figures, tables, equations, sections, appendices)."""
    out = {}
    aux = open(os.path.join(ROOT, "main.aux"), errors="ignore").read()
    for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux):
        out[m.group(1)] = m.group(2)
    return out


# ---------------------------------------------------------------- small LaTeX helpers
def braced(s, i):
    """s[i] must be '{'. Return (content, index after the closing brace)."""
    assert s[i] == "{", s[i:i + 20]
    depth, j = 0, i
    while True:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1


def strip_comments(tex):
    return re.sub(r"(?<!\\)%.*", "", tex)


def _math(m, labels):
    t = m.group(1)
    t = t.replace("\\text{\\rtw}", "correct → wrong").replace("\\text{\\wtr}", "wrong → correct")
    for a, b in [("\\times", "×"), ("\\le", "≤"), ("\\ge", "≥"), ("\\rightarrow", "→"), ("\\approx", "≈"),
                 ("\\Nact", "N<sub>act</sub>"), ("\\Ntot", "N<sub>tot</sub>"), ("\\,", ""), ("{,}", ","),
                 ("\\%", "%"), ("\\;", " "), ("\\ ", " "), ("\\kappa", "κ"), ("\\infty", "∞"),
                 ("\\mathrm", ""), ("\\text", "")]:
        t = t.replace(a, b)
    t = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", t)
    t = re.sub(r"\^\{([^}]*)\}", r"<sup>\1</sup>", t)
    t = re.sub(r"_(\w)", r"<sub>\1</sub>", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"(?<=[\d\w>])-(?=[\d\w])", "−", t)          # minus sign between terms
    t = re.sub(r"^-", "−", t)
    t = re.sub(r"\s*([=≤≥≈+])\s*", r" \1 ", t)
    return t.strip()


def to_html(tex, labels, cfg_class="cfg"):
    """Convert the limited LaTeX used in captions, cards and takeaways to HTML."""
    t = strip_comments(tex)
    t = t.replace("\\newline", " ")
    # cross-references
    def ref(m):
        return labels.get(m.group(2), "?")
    t = re.sub(r"\\eqref\{([^}]+)\}", lambda m: "(" + labels.get(m.group(1), "?") + ")", t)
    t = re.sub(r"(\\ref)\{([^}]+)\}", ref, t)
    t = re.sub(r"~?\\cite\{[^}]*\}", "", t)
    # protect escaped characters
    t = t.replace("\\%", "%").replace("\\&", "&amp;").replace("\\_", "_").replace("\\#", "#")
    t = t.replace("<", "&lt;").replace(">", "&gt;") if False else t
    # math
    t = re.sub(r"\$([^$]*)\$", lambda m: _math(m, labels), t)
    # simple macros
    for a, b in [("\\rtw", "correct → wrong"), ("\\wtr", "wrong → correct"), ("\\x\\ ", "×\u0001"), ("\\x ", "×"), ("\\x", "×"), ("\u0001", " "),
                 ("\\pre\\ ", "<sup>†</sup> "), ("\\pre", "<sup>†</sup>"), ("\\textmu ", "µ"), ("\\textmu", "µ"),
                 ("\\ldots", "…"), ("\\,", ""), ("``", "“"), ("''", "”"), ("---", "—"), ("--", "–"),
                 ("\\ ", " "), ("~", "\u00a0"), ("\\\\", " ")]:
        t = t.replace(a, b)
    # commands with one argument
    def wrap(cmd, pre, post):
        nonlocal t
        while True:
            i = t.find("\\" + cmd + "{")
            if i < 0:
                break
            inner, j = braced(t, i + len(cmd) + 1)
            t = t[:i] + pre + inner + post + t[j:]
    wrap("textbf", "<strong>", "</strong>")
    wrap("emph", "<em>", "</em>")
    wrap("texttt", "<code>", "</code>")
    wrap("cfg", f'<span class="{cfg_class}">', "</span>")
    wrap("textit", "<em>", "</em>")
    wrap("scriptsize", "", "")
    t = re.sub(r"\\(scriptsize|small|footnotesize|medskip|noindent)\b", "", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"[ \t\n]+", " ", t).strip()
    return t


def to_text(tex, labels):
    h = to_html(tex, labels)
    h = re.sub(r"<sup>†</sup>", "†", h)
    h = re.sub(r"<sub>([^<]*)</sub>", r"_\1", h)
    h = re.sub(r"<[^>]+>", "", h)
    return html.unescape(h).replace("\u00a0", " ")


def split_caption(cap):
    """Captions start with a bold lead. Return (lead, rest) as LaTeX."""
    cap = cap.strip()
    if cap.startswith("\\textbf{"):
        lead, j = braced(cap, len("\\textbf"))
        rest = cap[j:].strip()
        # words that continue the bold lead as a clause ("... for one 32K item.") stay in the rest
        return lead.strip(), rest
    return cap, ""


# ---------------------------------------------------------------- the figure index
def figures():
    labels = aux_labels()
    figs = []
    for sec, path in SECTION_FILES:
        tex = strip_comments(open(os.path.join(ROOT, path)).read())
        # \figw{file}{caption}{label}
        i = 0
        while True:
            i = tex.find("\\figw{", i)
            if i < 0:
                break
            f, j = braced(tex, i + 5)
            cap, j = braced(tex, j)
            lab, j = braced(tex, j)
            figs.append(dict(section=sec, file=f, label=lab, caption=cap))
            i = j
        # TikZ figures: \begin{figure} ... \caption{...}\label{fig:x}
        for m in re.finditer(r"\\begin\{figure\}.*?\\end\{figure\}", tex, flags=re.S):
            blk = m.group(0)
            k = blk.find("\\caption{")
            cap, k2 = braced(blk, k + len("\\caption"))
            lab = re.search(r"\\label\{fig:([^}]+)\}", blk).group(1)
            figs.append(dict(section=sec, file=TIKZ[lab], label=lab, caption=cap))
    for f in figs:
        f["number"] = int(labels["fig:" + f["label"]])
        lead, rest = split_caption(f["caption"])
        f["lead_tex"], f["rest_tex"] = lead, rest
        f["title"] = to_text(lead, labels).rstrip(".,:")
        f["title_html"] = to_html(lead, labels).rstrip(".,:")
        f["lead_html"] = to_html(lead, labels)
        f["rest_html"] = to_html(rest, labels)
        f["rest_text"] = to_text(rest, labels)
        short = f["file"].replace("fig_", "")
        f["export"] = f"fig{f['number']:02d}_{short}"
    figs.sort(key=lambda f: f["number"])
    assert [f["number"] for f in figs] == list(range(1, len(figs) + 1)), [f["number"] for f in figs]
    return figs, labels


if __name__ == "__main__":
    fs, _ = figures()
    for f in fs:
        print(f"{f['number']:2d}  {f['export']:38s} {f['section']:9s} {f['title']}")
        print("      ", f["rest_text"][:150])
