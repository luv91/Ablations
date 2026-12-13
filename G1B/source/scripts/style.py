"""Shared figure style: one look for every figure in the paper.

Rules followed (from the charting guide used for this paper):
  * one plotting area per figure, one axis scale per plot
  * thin bars with a rounded data end, square at the baseline
  * 2 px lines, markers with a white ring, hairline solid grid
  * dashed lines only for limits and thresholds, each named with its number
  * text in ink colours, never in a series colour
  * blue / orange / aqua as the only categorical hues; red and blue as the diverging pair
"""
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

# --- palette (validated with the guide's script) -----------------------------
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
RED = "#ec4647"                    # diverging pole opposite to blue ("worse")
BLUE_LT, BLUE_DK = "#84b9f3", "#1b64be"   # ordinal steps of the blue ramp
BLUE_WASH = "#cce3fd"
ORANGE_WASH = "#fde3d6"
GRAY = "#a8a8a8"                   # de-emphasis (context, references)
GRAY_LT = "#d6d6d6"
INK, INK2 = "#191919", "#666666"
GRIDC, AXISC = "#e7e7e7", "#c2c2c2"
GOOD, CRIT = "#0aac23", "#dc3c3d"  # status colours, always with a label
SURFACE = "#ffffff"

W = 6.5                            # figure width in inches = LaTeX \textwidth
FS = 8.5                           # base font size, pt
BAR_PT = 11.0                      # bar thickness, pt (cap is about 18 pt)
R_PT = 2.6                         # corner radius of the data end, pt
GAP_PT = 1.5                       # surface gap between touching fills, pt


def setup():
    # Inter with TrueType outlines (fonts/ holds a converted copy made by scripts/make_fonts.py) so the PDF backend
    # embeds a plain TrueType font. Without that copy the figures fall back to an installed Inter, then DejaVu Sans.
    import os, glob
    from matplotlib import font_manager as fm
    for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "*.ttf")):
        fm.fontManager.addfont(f)
    mpl.rcParams.update({
        "font.family": ["Inter TT", "Inter", "DejaVu Sans"], "font.size": FS,
        "text.color": INK, "axes.labelcolor": INK2, "axes.labelsize": FS,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": FS - 0.5, "ytick.labelsize": FS - 0.5,
        "axes.edgecolor": AXISC, "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "grid.color": GRIDC, "grid.linewidth": 0.6, "grid.linestyle": "-",
        "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 4, "ytick.major.pad": 5,
        "xtick.minor.size": 0, "ytick.minor.size": 0,
        "lines.linewidth": 1.6, "lines.markersize": 6.2, "lines.solid_capstyle": "round",
        "lines.solid_joinstyle": "round",
        "legend.frameon": True, "legend.facecolor": SURFACE, "legend.edgecolor": "none", "legend.framealpha": 1.0,
        "legend.fancybox": False, "legend.borderpad": 0.25,
        "legend.fontsize": FS - 0.5, "legend.handlelength": 1.4,
        "legend.borderaxespad": 0.2, "legend.labelcolor": INK2,
        "figure.dpi": 150, "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
        "axes.axisbelow": True, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
        "hatch.linewidth": 0.6,
    })


HSCALE = 0.9                       # one knob for figure height


def new(height, left_labels=False):
    fig, ax = plt.subplots(figsize=(W, height * HSCALE), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.03, h_pad=0.03)
    ax._rbars = []
    return fig, ax


def grid(ax, axis="x"):
    ax.grid(True, axis=axis)
    if axis == "x":
        ax.spines["bottom"].set_visible(False)
    else:
        ax.spines["left"].set_visible(False)


# --- rounded bars (drawn at finalize, once the layout is known) --------------
def hbar(ax, y, x1, x0=0.0, color=BLUE, thick=BAR_PT, round_end=True, gap0=False, gap1=False,
         hatch=None, alpha=1.0, edge=None, zorder=3):
    """Horizontal bar from x0 (baseline side) to x1 (data end), centred at y."""
    ax._rbars.append(dict(kind="h", c=y, a=x0, b=x1, color=color, thick=thick, round=round_end,
                          gap0=gap0, gap1=gap1, hatch=hatch, alpha=alpha, edge=edge, z=zorder))


def vbar(ax, x, y1, y0=0.0, color=BLUE, thick=BAR_PT, round_end=True, gap0=False, gap1=False,
         hatch=None, alpha=1.0, edge=None, zorder=3):
    """Vertical bar from y0 (baseline side) to y1 (data end), centred at x."""
    ax._rbars.append(dict(kind="v", c=x, a=y0, b=y1, color=color, thick=thick, round=round_end,
                          gap0=gap0, gap1=gap1, hatch=hatch, alpha=alpha, edge=edge, z=zorder))


def _poly(fig, ax, s):
    px = fig.dpi / 72.0
    t, r, g = s["thick"] * px, R_PT * px, GAP_PT * px
    tr, inv = ax.transData, ax.transData.inverted()
    if s["kind"] == "h":
        (A, Cc) = tr.transform((s["a"], s["c"])); (B, _) = tr.transform((s["b"], s["c"]))
    else:
        (Cc, A) = tr.transform((s["c"], s["a"])); (_, B) = tr.transform((s["c"], s["b"]))
    sign = 1.0 if B >= A else -1.0
    if s["gap0"]:
        A += sign * g / 2
    if s["gap1"]:
        B -= sign * g / 2
    length = abs(B - A)
    r = min(r, length, t / 2) if s["round"] else 0.0
    lo, hi = Cc - t / 2, Cc + t / 2
    pts = [(A, lo)]
    if r > 0:
        th = np.linspace(-np.pi / 2, 0, 9)
        pts += [(B - sign * r + sign * r * np.cos(a), lo + r + r * np.sin(a)) for a in th]
        th = np.linspace(0, np.pi / 2, 9)
        pts += [(B - sign * r + sign * r * np.cos(a), hi - r + r * np.sin(a)) for a in th]
    else:
        pts += [(B, lo), (B, hi)]
    pts += [(A, hi)]
    pts = np.array(pts)
    if s["kind"] == "v":
        pts = pts[:, ::-1]
    data = inv.transform(pts)
    return Path(np.vstack([data, data[:1]]), closed=True)


def _label_checks(fig, name):
    """Two legibility checks once the layout is frozen.

    1. A label that a grid line would strike through gets a backing in the surface colour, so the line stops at
       the words. The words stay real text. Labels inside bars or shaded bands are left alone.
    2. An axis title taller or wider than the figure would be clipped; that is reported, not fixed.
    """
    from matplotlib.text import Text
    from matplotlib.colors import to_rgba
    r = fig.canvas.get_renderer()
    white = to_rgba(SURFACE)
    for ax in fig.axes:
        box = ax.bbox
        gy = [ax.transData.transform((0, t))[1] for t in ax.get_yticks()] if any(
            g.get_visible() for g in ax.yaxis.get_gridlines()) else []
        gx = [ax.transData.transform((t, 0))[0] for t in ax.get_xticks()] if any(
            g.get_visible() for g in ax.xaxis.get_gridlines()) else []
        gy = [y for y in gy if box.y0 - 0.5 <= y <= box.y1 + 0.5]
        gx = [x for x in gx if box.x0 - 0.5 <= x <= box.x1 + 0.5]
        for t in ax.texts:
            if not t.get_visible() or not t.get_text().strip() or t.get_path_effects() or t.get_bbox_patch():
                continue
            if to_rgba(t.get_color()) == white:
                continue
            bb = Text.get_window_extent(t, r)
            cx, cy = (bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2
            if any(q.get_visible() and q.get_facecolor()[3] > 0 and q.contains_point((cx, cy)) for q in ax.patches):
                continue
            in_x = bb.x1 > box.x0 and bb.x0 < box.x1
            in_y = bb.y1 > box.y0 and bb.y0 < box.y1
            hit = (in_x and any(bb.y0 + 1.0 < y < bb.y1 - 1.0 for y in gy)) or \
                  (in_y and any(bb.x0 + 1.0 < x < bb.x1 - 1.0 for x in gx))
            if hit:
                t.set_bbox(dict(facecolor=SURFACE, edgecolor="none", pad=1.2))
                t.set_zorder(1.5)            # above the grid, below every data mark and reference line
        for lab in (ax.xaxis.label, ax.yaxis.label):
            if lab.get_text().strip():
                bb = lab.get_window_extent(r)
                if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > fig.bbox.width + 0.5 or bb.y1 > fig.bbox.height + 0.5:
                    print(f"  CLIPPED axis title in {name}: {lab.get_text()!r}")


def finalize(fig, path_base, png=True):
    """Freeze the layout, draw rounded bars, save PDF (+ PNG preview)."""
    fig.canvas.draw()
    fig.set_layout_engine("none")
    for hook in getattr(fig, "_post", []):
        hook()
    for ax in fig.axes:
        ax.set_xlim(ax.get_xlim()); ax.set_ylim(ax.get_ylim())
        for s in getattr(ax, "_rbars", []):
            p = PathPatch(_poly(fig, ax, s), facecolor=s["color"], edgecolor=s["edge"] or "none",
                          linewidth=0.8 if s["edge"] else 0, hatch=s["hatch"], alpha=s["alpha"],
                          zorder=s["z"], clip_on=False)
            ax.add_patch(p)
    _label_checks(fig, path_base.rsplit("/", 1)[-1])
    fig.savefig(path_base + ".pdf")
    if png:
        fig.savefig(path_base + ".png", dpi=170)
    plt.close(fig)


# --- small helpers -----------------------------------------------------------
def tip(ax, x, y, text, dx=4, dy=0, ha="left", va="center", color=INK, size=None, weight="normal", **kw):
    return ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                       color=color, fontsize=size or FS - 0.3, fontweight=weight, **kw)


def refline(ax, value, label, axis="x", pos=None, ha="left", va="bottom", dx=3, dy=2, color=INK2, z=2.5):
    """Dashed limit / threshold line, named with its number."""
    kw = dict(color=color, linewidth=1.1, dashes=(4, 3), zorder=z)
    if axis == "x":
        ax.axvline(value, **kw)
        if label:
            y = ax.get_ylim()[1] if pos is None else pos
            ax.annotate(label, (value, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                        color=INK2, fontsize=FS - 0.8)
    else:
        ax.axhline(value, **kw)
        if label:
            x = ax.get_xlim()[1] if pos is None else pos
            ax.annotate(label, (x, value), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                        color=INK2, fontsize=FS - 0.8)


def dot(ax, x, y, color=BLUE, size=6.2, marker="o", hollow=False, z=5, edge=None):
    """Marker with a white ring (or hollow marker for 'not on the table')."""
    if hollow:
        return ax.plot([x], [y], marker=marker, markersize=size, markerfacecolor=SURFACE,
                       markeredgecolor=color, markeredgewidth=1.5, linestyle="none", zorder=z)[0]
    return ax.plot([x], [y], marker=marker, markersize=size + 1.4, markerfacecolor=color,
                   markeredgecolor=edge or SURFACE, markeredgewidth=1.2, linestyle="none", zorder=z)[0]


def line(ax, xs, ys, color=BLUE, marker="o", z=4, lw=1.6, ls="-", ms=6.2):
    ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, zorder=z)
    if marker:
        ax.plot(xs, ys, marker=marker, markersize=ms + 1.4, markerfacecolor=color, markeredgecolor=SURFACE,
                markeredgewidth=1.2, linestyle="none", zorder=z + 1)


def cats(ax, labels, axis="y", pad=0.6, reverse=True):
    """Categorical axis with one slot per label; returns slot positions."""
    n = len(labels)
    pos = np.arange(n)
    if axis == "y":
        ax.set_yticks(pos); ax.set_yticklabels(labels, color=INK)
        ax.set_ylim(n - 1 + pad, -pad) if reverse else ax.set_ylim(-pad, n - 1 + pad)
        ax.spines["left"].set_visible(True)
    else:
        ax.set_xticks(pos); ax.set_xticklabels(labels, color=INK)
        ax.set_xlim(-pad, n - 1 + pad)
    return pos


def legend_handles(items, kind="bar"):
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    hs = []
    for label, color, *rest in items:
        style = rest[0] if rest else kind
        if style == "bar":
            hs.append(Patch(facecolor=color, edgecolor="none", label=label))
        elif style == "line":
            hs.append(Line2D([0], [0], color=color, linewidth=1.6, marker="o", markersize=5.5,
                             markerfacecolor=color, markeredgecolor=SURFACE, label=label))
        elif style == "dash":
            hs.append(Line2D([0], [0], color=color, linewidth=1.1, dashes=(4, 3), label=label))
        elif style == "dot":
            hs.append(Line2D([0], [0], linestyle="none", marker="o", markersize=6, markerfacecolor=color,
                             markeredgecolor=SURFACE, label=label))
        elif style == "hollow":
            hs.append(Line2D([0], [0], linestyle="none", marker="o", markersize=5.5, markerfacecolor=SURFACE,
                             markeredgecolor=color, markeredgewidth=1.5, label=label))
    return hs
