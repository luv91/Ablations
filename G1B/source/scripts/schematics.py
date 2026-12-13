"""Explanatory diagrams: pictures of the ideas behind the formulas.

Each diagram shows an idea first (how a layout uses the GPUs, what a chunk costs, what a flip is). The measured
plots in make_figures.py then show what happened. Numbers printed inside a diagram come from data.py or derived.json.
"""
import json
import os

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

import data as D
import style as S
from style import (BLUE, ORANGE, BLUE_LT, BLUE_DK, BLUE_WASH, ORANGE_WASH, GRAY, GRAY_LT, INK, INK2, AXISC,
                   GOOD, CRIT, SURFACE, FS)

DER = json.load(open(os.path.join(D.ROOT, "data", "derived.json")))
E = D.EXP
SOFT = "#f2f2f2"                    # fill of a box that is context, not data


def canvas(height):
    """Blank drawing area, 100 units wide; returns its height in the same units."""
    fig_, ax = S.new(height)
    H = 100.0 * (height * S.HSCALE) / S.W
    ax.set_xlim(0, 100); ax.set_ylim(0, H)
    ax.axis("off")
    return fig_, ax, H


def rbox(ax, x, y, w, h, fc=SURFACE, ec=AXISC, lw=0.8, r=0.9, z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", facecolor=fc, edgecolor=ec,
                       linewidth=lw, zorder=z)
    ax.add_patch(p)
    return p


def cell(ax, x, y, w, h, fc, z=3, ec=SURFACE, lw=0.35):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))


def txt(ax, x, y, s, ha="center", va="center", size=FS, color=INK, weight="normal", z=6, **kw):
    return ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color, fontweight=weight, zorder=z, **kw)


def arrow(ax, x0, y0, x1, y1, color=INK2, lw=1.0, style="-|>", ms=8, z=4):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=ms, color=color,
                                 linewidth=lw, zorder=z, shrinkA=0, shrinkB=0))


def register(fig, out):
    # -------------------------------------------------------------------------
    # Layer split: one GPU works at a time
    # -------------------------------------------------------------------------
    @fig("schem_layer_split")
    def schem_layer_split():
        fig_, ax, H = canvas(2.0)
        w, gap, x0, y0, h = 9.0, 2.3, 6.0, 17.6, 6.6
        active = 3
        for g in range(8):
            x = x0 + g * (w + gap)
            on = g == active
            rbox(ax, x, y0, w, h, fc=BLUE if on else SOFT, ec=BLUE if on else AXISC)
            txt(ax, x + w / 2, y0 + h / 2, f"GPU {g}", color="white" if on else INK2,
                weight="medium" if on else "normal")
            txt(ax, x + w / 2, y0 - 1.7, "computing" if on else "waiting", size=FS - 1.2,
                color=INK if on else INK2)
            if g < 7:
                arrow(ax, x + w + 0.25, y0 + h / 2, x + w + gap - 0.25, y0 + h / 2, ms=6, lw=0.8)
            # busy slots of this GPU over one pass
            sw = w / 8
            for k in range(8):
                cell(ax, x + k * sw, 7.2, sw, 2.4, BLUE if k == g else GRAY_LT, lw=0.3)
        arrow(ax, 1.0, y0 + h / 2, x0 - 0.3, y0 + h / 2, ms=6, lw=0.8)
        arrow(ax, x0 + 8 * w + 7 * gap + 0.3, y0 + h / 2, 99.2, y0 + h / 2, ms=6, lw=0.8)
        txt(ax, x0, y0 + h + 1.6, "One request passes through the eight GPUs in order", ha="left", color=INK)
        txt(ax, x0, 11.2, "Time slots in which each GPU computes (one pass = 8 slots)", ha="left", size=FS - 0.8,
            color=INK2)
        txt(ax, x0, 3.6, "Each GPU computes in 1 slot out of 8, so it is busy at most 1/8 = 12.5% of the time.",
            ha="left", color=INK)
        S.finalize(fig_, out("fig_schem_layer_split"))

    # -------------------------------------------------------------------------
    # Three ways to run 8 chunks on 8 GPUs, on one time axis
    # -------------------------------------------------------------------------
    @fig("schem_three_layouts")
    def schem_three_layouts():
        fig_, ax, H = canvas(3.75)
        X0, SW, RH = 13.0, 1.3, 1.05           # left edge, slot width, row height

        def xs(slot):
            return X0 + slot * SW

        def strip(ytop, slot_of):
            for c in range(8):
                for g in range(8):
                    cell(ax, xs(slot_of(c, g)), ytop - (g + 1) * RH, SW, RH, BLUE if c % 2 == 0 else BLUE_LT, lw=0.3)
            txt(ax, X0 - 0.8, ytop - 0.5 * RH, "GPU 0", ha="right", size=FS - 1.7, color=INK2)
            txt(ax, X0 - 0.8, ytop - 7.5 * RH, "GPU 7", ha="right", size=FS - 1.7, color=INK2)

        ya, yb, yc = 44.0, 28.6, 13.2
        # (a) layer split
        txt(ax, X0, ya + 4.0, "Layer split (baseline): each chunk visits the 8 GPUs one after another", ha="left",
            weight="medium")
        txt(ax, xs(64), ya + 4.0, "64 slots", ha="right", weight="medium")
        strip(ya, lambda c, g: 8 * c + g)
        for c in range(8):
            txt(ax, xs(8 * c + 4), ya + 1.2, f"chunk {c + 1}", size=FS - 1.7, color=INK2)
        # (b) pipeline
        txt(ax, X0, yb + 2.2, "Pipeline: the next chunk enters GPU 0 as soon as GPU 0 is free", ha="left",
            weight="medium")
        strip(yb, lambda c, g: c + g)
        txt(ax, xs(15) + 1.6, yb - 1.6, "15 slots: 64 / 15 = 4.27× faster", ha="left", weight="medium")
        txt(ax, xs(15) + 1.6, yb - 5.3, "GPU 0 starts chunk 2 while GPU 1 works on chunk 1.\n"
            "Each GPU computes in 8 of the 15 slots (53%).", ha="left", size=FS - 0.6, color=INK2, linespacing=1.35)
        # (c) tensor parallel
        txt(ax, X0, yc + 2.2, "Tensor parallel: every layer is split across the GPUs, so all 8 work on each chunk",
            ha="left", weight="medium")
        strip(yc, lambda c, g: c)
        txt(ax, xs(8) + 1.6, yc - 1.6, "8 slots: 64 / 8 = 8× faster", ha="left", weight="medium")
        txt(ax, xs(8) + 1.6, yc - 5.3, "This is the limit for 8 GPUs. Real engines get less,\n"
            "because the GPUs must exchange results in every layer.", ha="left", size=FS - 0.6, color=INK2,
            linespacing=1.35)
        txt(ax, X0, 1.5, "One slot = the time one GPU needs for its share of the work on one chunk. "
            "The picture assumes equal chunks.", ha="left", size=FS - 1.2, color=INK2)
        S.finalize(fig_, out("fig_schem_three_layouts"))

    # -------------------------------------------------------------------------
    # Kernel launches with and without CUDA graphs
    # -------------------------------------------------------------------------
    @fig("schem_kernels")
    def schem_kernels():
        fig_, ax, H = canvas(2.25)
        ks = [2.6, 1.4, 3.4, 1.2, 2.0, 1.6, 3.0, 1.3, 2.2, 1.5, 2.8, 1.3]
        gapw, h = 3.5, 3.6
        off, on = E[14]["tpot"], E[2]["tpot"]
        # without graphs
        y = 20.2
        txt(ax, 3, y + h + 1.9, "Without CUDA graphs: the CPU launches every GPU kernel separately", ha="left",
            weight="medium")
        x = 3.0
        for k in ks:
            cell(ax, x, y, gapw, h, GRAY_LT, lw=0); x += gapw
            cell(ax, x, y, k, h, BLUE, lw=0); x += k
        txt(ax, x + 2.2, y + h / 2, f"{off:.1f} ms per output token", ha="left", weight="medium")
        # with graphs
        y = 9.6
        txt(ax, 3, y + h + 1.9, "With CUDA graphs: the step is recorded once and replayed with a single launch",
            ha="left", weight="medium")
        x = 3.0
        cell(ax, x, y, gapw, h, GRAY_LT, lw=0); x += gapw
        for k in ks:
            cell(ax, x, y, k, h, BLUE, lw=0); x += k + 0.22
        txt(ax, x + 2.0, y + h / 2, f"{on:.1f} ms per output token", ha="left", weight="medium")
        # key
        cell(ax, 3, 2.6, 2.2, 2.0, BLUE, lw=0)
        txt(ax, 6.0, 3.6, "GPU kernel (computing)", ha="left", size=FS - 0.8, color=INK2)
        cell(ax, 31, 2.6, 2.2, 2.0, GRAY_LT, lw=0)
        txt(ax, 34.0, 3.6, "launch gap (GPU waits for the CPU)", ha="left", size=FS - 0.8, color=INK2)
        txt(ax, 97, 3.6, "widths not to scale; times are measured", ha="right", size=FS - 1.2, color=INK2)
        S.finalize(fig_, out("fig_schem_kernels"))

    # -------------------------------------------------------------------------
    # Chunked prefill: passes over the weights
    # -------------------------------------------------------------------------
    @fig("schem_chunks")
    def schem_chunks():
        fig_, ax, H = canvas(2.95)
        XL, WB = 23.0, 66.0                     # left edge and width of the bars
        t_inf, o = DER["chunk_fit_tinf"], DER["chunk_fit_o_ms"] / 1000.0
        T = D.PROMPT_TOKENS_128K
        per_s = WB / 11.0                       # bar units per second

        def prompt_bar(y, n, label, right):
            w = WB / n
            for i in range(n):
                cell(ax, XL + i * w, y, w, 2.7, GRAY if i % 2 == 0 else GRAY_LT, lw=0.3)
            txt(ax, XL - 1.5, y + 1.35, label, ha="right", weight="medium")
            txt(ax, XL + WB + 1.4, y + 1.35, right, ha="left", size=FS - 0.6, color=INK2)

        def time_bar(y, n, measured, inside):
            a, b = t_inf * per_s, n * o * per_s
            cell(ax, XL, y, a, 3.0, BLUE, lw=0)
            cell(ax, XL + a + 0.25, y, b, 3.0, ORANGE, lw=0)
            txt(ax, XL - 1.5, y + 1.5, "time to first token", ha="right", size=FS - 0.6, color=INK2)
            txt(ax, XL + a / 2, y + 1.5, f"{t_inf:.1f} s, the same for any chunk size", color="white",
                size=FS - 0.6)
            lab = f"{n:.0f} × {o * 1000:.0f} ms = {n * o:.1f} s"
            if inside:
                txt(ax, XL + a + 0.25 + b / 2, y + 1.5, lab, color=INK, size=FS - 0.6)
                txt(ax, XL + a + b + 1.4, y + 1.5, f"{t_inf + n * o:.1f} s\n(measured {measured:.2f})", ha="left",
                    size=FS - 0.6, linespacing=1.25)
            else:
                txt(ax, XL + a + b + 1.4, y + 1.5, f"+ {lab}  =  {t_inf + n * o:.1f} s  (measured {measured:.2f})",
                    ha="left", size=FS - 0.6)

        n2, n16 = T / 2048.0, T / 16384.0
        prompt_bar(32.2, 64, "2K-token chunks", "64 passes")
        time_bar(26.6, n2, D.CHUNK_SWEEP[0][2] if isinstance(D.CHUNK_SWEEP[0], (list, tuple)) else 10.60, True)
        prompt_bar(17.4, 8, "16K-token chunks", "8 passes")
        time_bar(11.8, n16, D.CHUNK_SWEEP[-1][2] if isinstance(D.CHUNK_SWEEP[0], (list, tuple)) else 6.78, False)
        txt(ax, XL, 36.9, "One 128K-token prompt, cut into chunks. Every chunk is one pass over all the weights.",
            ha="left", color=INK)
        cell(ax, XL, 4.3, 2.2, 2.0, BLUE, lw=0)
        txt(ax, XL + 3.0, 5.3, "work on the prompt itself", ha="left", size=FS - 0.8, color=INK2)
        cell(ax, XL + 30, 4.3, 2.2, 2.0, ORANGE, lw=0)
        txt(ax, XL + 33.0, 5.3, "fixed cost of each pass (about 70 ms, from the fit)", ha="left", size=FS - 0.8,
            color=INK2)
        S.finalize(fig_, out("fig_schem_chunks"))

    # -------------------------------------------------------------------------
    # Flips: same count, different answers
    # -------------------------------------------------------------------------
    @fig("schem_flips")
    def schem_flips():
        fig_, ax, H = canvas(1.95)
        n, x0, dx, r = 20, 24.0, 3.05, 1.0
        wrong_ref = {17, 18, 19}
        lost, gained = {2, 8, 13}, {17, 18, 19}
        y1, y2 = 19.6, 11.2

        def dot(x, y, fc, ec, lw=1.1):
            ax.plot([x], [y], marker="o", markersize=8.2, markerfacecolor=fc, markeredgecolor=ec,
                    markeredgewidth=lw, linestyle="none", zorder=5)

        for i in range(n):
            x = x0 + i * dx
            dot(x, y1, SURFACE if i in wrong_ref else BLUE, GRAY if i in wrong_ref else BLUE)
            if i in lost:
                dot(x, y2, CRIT, CRIT)
            elif i in gained:
                dot(x, y2, GOOD, GOOD)
            elif i in wrong_ref:
                dot(x, y2, SURFACE, GRAY)
            else:
                dot(x, y2, BLUE, BLUE)
            if i in lost or i in gained:
                ax.plot([x, x], [y1 - 1.5, y2 + 1.5], color=AXISC, linewidth=0.9, zorder=2)
        txt(ax, x0 - 2.6, y1, "Reference", ha="right", weight="medium")
        txt(ax, x0 - 2.6, y2, "After a change", ha="right", weight="medium")
        xr = x0 + (n - 1) * dx + 2.8
        txt(ax, xr, y1, "17 of 20 correct", ha="left")
        txt(ax, xr, y2, "17 of 20 correct", ha="left")
        txt(ax, x0 - 1.0, y1 + 3.6, "20 test items, one circle each", ha="left", size=FS - 0.8, color=INK2)
        # key
        yk = 4.0
        items = [(BLUE, BLUE, "correct"), (SURFACE, GRAY, "wrong"), (CRIT, CRIT, "was correct, now wrong (3)"),
                 (GOOD, GOOD, "was wrong, now correct (3)")]
        xk = 6.0
        for fc, ec, lab in items:
            dot(xk, yk, fc, ec)
            t = txt(ax, xk + 1.6, yk, lab, ha="left", size=FS - 0.8, color=INK2)
            xk += 4.4 + 1.08 * len(lab)
        S.finalize(fig_, out("fig_schem_flips"))

    # -------------------------------------------------------------------------
    # MoE: all experts are stored, a few are used per token
    # -------------------------------------------------------------------------
    @fig("schem_moe")
    def schem_moe():
        fig_, ax, H = canvas(2.2)
        cols, rows, s, g = 32, 8, 1.48, 0.34
        x0, y0 = 4.0, 7.4
        rng = np.random.default_rng(7)
        pick = rng.choice(cols * rows, size=16, replace=False)
        a, b = set(pick[:8].tolist()), set(pick[8:].tolist())
        for i in range(cols * rows):
            cx, cy = i % cols, i // cols
            fc = BLUE if i in a else (ORANGE if i in b else GRAY_LT)
            cell(ax, x0 + cx * (s + g), y0 + cy * (s + g), s, s, fc, lw=0)
        top = y0 + rows * (s + g)
        txt(ax, x0, top + 1.8, "One MoE layer: 256 experts, one square each", ha="left", weight="medium")
        xr = x0 + cols * (s + g) + 3.0
        cell(ax, xr, top - 1.9, 1.6, 1.6, BLUE, lw=0)
        txt(ax, xr + 2.6, top - 1.1, "the 8 experts token A uses", ha="left", size=FS - 0.5)
        cell(ax, xr, top - 4.9, 1.6, 1.6, ORANGE, lw=0)
        txt(ax, xr + 2.6, top - 4.1, "the 8 experts token B uses", ha="left", size=FS - 0.5)
        txt(ax, xr, top - 7.6, "Memory: all 256 are loaded", ha="left", size=FS - 0.5)
        txt(ax, xr, top - 10.1, "(122B parameters in total).", ha="left", size=FS - 0.5)
        txt(ax, xr, top - 13.1, "Compute: one token uses 8", ha="left", size=FS - 0.5)
        txt(ax, xr, top - 15.6, "(about 10B parameters).", ha="left", size=FS - 0.5)
        txt(ax, x0, 3.2, "Different tokens use different experts, so no expert can be left out of memory.",
            ha="left", size=FS - 0.8, color=INK2)
        S.finalize(fig_, out("fig_schem_moe"))

    # -------------------------------------------------------------------------
    # The problem as a picture: one goal, three limits, with the tuned configuration's numbers
    # -------------------------------------------------------------------------
    @fig("schem_problem")
    def schem_problem():
        fig_, ax, H = canvas(3.9)
        # left: what we choose
        LX, LW = 1.5, 31.5
        rbox(ax, LX, 3.0, LW, H - 6.0, fc=SOFT, ec=AXISC)
        txt(ax, LX + 2.0, H - 5.7, "We choose the settings", ha="left", weight="medium")
        txt(ax, LX + 2.0, H - 8.7, "One full set is a configuration.", ha="left", size=FS - 1.0, color=INK2)
        levers = ["How the model is split\nacross the GPUs", "Engine settings", "Prefill chunk size",
                  "Numeric precision", "Attention budget", "Concurrency and replicas"]
        total = sum((5.6 if "\n" in lv else 4.3) + 1.25 for lv in levers) - 1.25
        y = 3.0 + (H - 6.0 - 8.4 + total) / 2.0
        for lv in levers:
            hh = 5.6 if "\n" in lv else 4.3
            rbox(ax, LX + 2.0, y - hh, LW - 4.0, hh, fc=SURFACE, ec=AXISC, r=0.7)
            txt(ax, LX + 3.5, y - hh / 2, lv, ha="left", size=FS - 0.6, linespacing=1.2)
            y -= hh + 1.25
        arrow(ax, LX + LW + 0.7, H / 2, LX + LW + 5.6, H / 2, lw=1.2, ms=9)

        RX, XR = 39.5, 98.5                  # right column
        XB, WB = RX + 2.0, 25.0              # bars
        e = E[21]
        kv = DER["kv_per_gpu_256k_tp8"]
        used = D.MEM_LEDGER["weights"] + kv + D.MEM_LEDGER["other"]
        cap = dict(D.KV_CAPACITY)["TP8-16K"]
        n_out = round((e["e2e"] - e["ttft"]) / (e["tpot"] / 1000.0))
        need = 262144 + n_out
        gap = 1.3
        hh = (H - 6.0 - 3 * gap) / 4.0

        def block(ytop, head, sub):
            rbox(ax, RX, ytop - hh, XR - RX, hh, fc=SURFACE, ec=AXISC)
            txt(ax, RX + 2.0, ytop - 2.5, head, ha="left", weight="medium")
            txt(ax, RX + 2.0, ytop - 5.4, sub, ha="left", size=FS - 0.8, color=INK2)
            return ytop - hh + 1.5           # y of the bar

        def track(y, frac, label):
            cell(ax, XB, y, WB, 2.1, GRAY_LT, lw=0)
            cell(ax, XB, y, WB * frac, 2.1, BLUE, lw=0)
            ax.plot([XB + WB, XB + WB], [y - 0.5, y + 2.6], color=INK, linewidth=1.2, zorder=6)
            txt(ax, XB + WB + 1.8, y + 1.05, label, ha="left", size=FS - 0.5)

        yt = H - 3.0
        yb = block(yt, "Goal: answer one request as fast as possible",
                   f"{e['ttft']:.2f} s to the first token + {n_out} output tokens × {e['tpot']:.1f} ms")
        wt = WB * e["ttft"] / e["e2e"]
        cell(ax, XB, yb, wt, 2.1, BLUE, lw=0)
        cell(ax, XB + wt + 0.25, yb, WB - wt, 2.1, ORANGE, lw=0)
        txt(ax, XB + WB + 2.0, yb + 1.05, f"= {e['e2e']:.2f} s (128K prompt)", ha="left", size=FS - 0.5)

        yt -= hh + gap
        yb = block(yt, "Limit 1: it must fit in the memory of every GPU",
                   f"{D.MEM_LEDGER['weights']:.1f} weights + {kv:.1f} cache + {D.MEM_LEDGER['other']:.1f} other, "
                   "in GiB (256K prompt)")
        track(yb, used / D.GPU_BUDGET_GIB, f"{used:.1f} of {D.GPU_BUDGET_GIB:.1f} GiB")

        yt -= hh + gap
        yb = block(yt, "Limit 2: the longest request must fit in the cache",
                   f"262,144 prompt tokens + {n_out} output tokens")
        track(yb, need / cap, f"{need:,} of {cap:,} tokens")

        yt -= hh + gap
        yb = block(yt, "Limit 3: accuracy must stay close to the reference",
                   "score ÷ reference score, lowest of the four task categories")
        lo, hi = 0.95, 1.0
        cell(ax, XB, yb, WB, 2.1, GRAY_LT, lw=0)
        xg = XB + WB * (0.99 - lo) / (hi - lo)
        cell(ax, XB, yb, xg - XB, 2.1, "#f6d5d5", lw=0)
        ax.plot([xg, xg], [yb - 0.5, yb + 2.6], color=INK, linewidth=1.2, zorder=6)
        ax.plot([XB + WB], [yb + 1.05], marker="o", markersize=7.5, markerfacecolor=BLUE, markeredgecolor=SURFACE,
                markeredgewidth=1.1, linestyle="none", zorder=7)
        txt(ax, XB + WB + 2.0, yb + 1.05, "1.000 (must be at least 0.99)", ha="left", size=FS - 0.5)
        S.finalize(fig_, out("fig_schem_problem"))
