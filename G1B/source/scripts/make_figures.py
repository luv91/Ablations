"""Draw every figure of the paper. Usage:
    python3 scripts/make_figures.py            # all figures
    python3 scripts/make_figures.py journey    # only figures whose name contains 'journey'
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
import style as S
from style import (BLUE, ORANGE, AQUA, RED, BLUE_LT, BLUE_DK, BLUE_WASH, ORANGE_WASH, GRAY, GRAY_LT,
                   INK, INK2, GRIDC, AXISC, GOOD, CRIT, SURFACE, FS)
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator, NullFormatter

S.setup()
FIGDIR = os.path.join(D.ROOT, "figs")
DER = json.load(open(os.path.join(D.ROOT, "data", "derived.json")))
E = D.EXP
FIGS = {}


def fig(name):
    def deco(fn):
        FIGS[name] = fn
        return fn
    return deco


def out(name):
    return os.path.join(FIGDIR, name)


def fmt_int(v):
    return f"{int(round(v)):,}"


# =============================================================================
# 1. The journey
# =============================================================================
@fig("journey")
def journey():
    rows = [
        ("Start: Hugging Face layer split\n(fits; one GPU works at a time)", 105.89, "105.9 s", GRAY),
        ("Pipeline the layers\n(same output tokens)", 43.76, "43.8 s    2.37× faster", BLUE),
        ("Change engine: vLLM, tensor-parallel\nover all 8 GPUs, 2K prefill chunks", 11.05, "11.05 s    9.77× faster", BLUE),
        ("Raise the prefill chunk\nfrom 2K to 16K tokens", 7.232, "7.23 s    14.89× faster", BLUE),
    ]
    fig_, ax = S.new(2.35)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.62)
    for p, (_, v, lab, c) in zip(pos, rows):
        S.hbar(ax, p, v, color=c, thick=12)
        S.tip(ax, v, p, lab)
    ax.set_xlim(0, 132); ax.set_xlabel("Median request time, 128K-token prompt (s)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_journey"))


# =============================================================================
# 2. Will it fit
# =============================================================================
@fig("weights_per_gpu")
def weights_per_gpu():
    G = np.array([1, 2, 4, 8, 16])
    total = {"BF16 (16-bit)": DER["w_bf16"], "8-bit": DER["w_b8"], "4-bit": DER["w_b4"]}
    cols = {"BF16 (16-bit)": BLUE, "8-bit": ORANGE, "4-bit": AQUA}
    ran = {"BF16 (16-bit)": [8], "8-bit": [4], "4-bit": [8]}
    fig_, ax = S.new(3.05)
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    lo = D.GPU_BUDGET_GIB - DER["reserve_256"]
    ax.axhspan(lo, D.GPU_BUDGET_GIB, color=GRAY_LT, alpha=0.55, linewidth=0, zorder=1)
    S.refline(ax, D.GPU_BUDGET_GIB, None, axis="y")
    ax.annotate("39.5 GiB usable per GPU", (52, D.GPU_BUDGET_GIB), xytext=(-2, 3), textcoords="offset points",
                ha="right", va="bottom", color=INK2, fontsize=FS - 0.8)
    for name, w in total.items():
        y = w / G
        ax.plot(G, y, color=cols[name], linewidth=1.6, zorder=3)
        for g, v in zip(G, y):
            S.dot(ax, g, v, color=cols[name], hollow=(g not in ran[name]))
        ax.annotate(f"{name}: {w:.0f} GiB in total", (16, y[-1]), xytext=(8, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=FS - 0.3)
    # value labels on the points that decide the fit
    for g, w, dy in [(8, total["BF16 (16-bit)"], 8), (4, total["8-bit"], 8), (2, total["4-bit"], 8)]:
        ax.annotate(f"{w / g:.1f}", (g, w / g), xytext=(0, -dy - 1), textcoords="offset points", ha="center",
                    va="top", fontsize=FS - 0.3)
    for g, w in [(4, total["BF16 (16-bit)"]), (2, total["8-bit"]), (1, total["4-bit"])]:
        ax.annotate(f"{w / g:.1f}", (g, w / g), xytext=(7, 5), textcoords="offset points", ha="left",
                    va="bottom", fontsize=FS - 0.3)
    ax.annotate("233", (1, total["BF16 (16-bit)"]), xytext=(7, 4), textcoords="offset points", ha="left",
                va="bottom", fontsize=FS - 0.3)
    ax.set_xlim(0.86, 52); ax.set_ylim(2.6, 420)
    ax.xaxis.set_major_locator(FixedLocator(G)); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}"))
    ax.xaxis.set_minor_locator(NullLocator())
    yt = [5, 10, 20, 40, 80, 160, 320]
    ax.yaxis.set_major_locator(FixedLocator(yt)); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}"))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_xlabel("GPUs sharing one copy of the model"); ax.set_ylabel("Weights per GPU (GiB, log scale)")
    S.grid(ax, "y")
    ax.legend(handles=S.legend_handles([("ran in this study", INK2, "dot"), ("calculated, not run", INK2, "hollow")]),
              loc="lower left", ncol=1)
    S.finalize(fig_, out("fig_weights_per_gpu"))


@fig("memory_ledger")
def memory_ledger():
    L = D.MEM_LEDGER
    need_kv = DER["kv_per_gpu_256k_tp8"]
    rows = [
        ("Reserved at start-up", [("Weights", L["weights"], BLUE), ("Cache pool", L["kv_pool"], ORANGE),
                                   ("Other", L["other"], AQUA)]),
        ("Used by one\n256K-token request", [("Weights", L["weights"], BLUE), ("Cache", need_kv, ORANGE),
                                              ("Other", L["other"], AQUA)]),
    ]
    fig_, ax = S.new(1.95)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.75)
    for p, (_, segs) in zip(pos, rows):
        x = 0.0
        for i, (name, v, c) in enumerate(segs):
            last = i == len(segs) - 1
            S.hbar(ax, p, x + v, x0=x, color=c, thick=17, round_end=last, gap0=i > 0, gap1=not last)
            if v > 4:
                ax.annotate(f"Weights {v:.2f}" if name == "Weights" else f"{v:.2f}", (x + v / 2, p), ha="center",
                            va="center", color="white", fontsize=FS - 0.3, fontweight="medium", zorder=6)
            x += v
        S.tip(ax, 40.0, p, f"other {segs[-1][1]:.2f}, total {x:.2f}", dx=7)
    ax.set_xlim(0, 53); ax.set_xticks([0, 10, 20, 30, 40])
    S.refline(ax, D.GPU_MEM_GIB, "GPU memory 40 GiB", axis="x", pos=-0.75, ha="left", va="bottom", dx=3, dy=1)
    ax.set_xlabel("GiB on each A100-40GB GPU")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Model weights", BLUE), ("Attention cache", ORANGE),
                                        ("Other allocations", AQUA)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, columnspacing=1.2)
    S.finalize(fig_, out("fig_memory_ledger"))


@fig("kv_capacity")
def kv_capacity():
    rows = D.KV_CAPACITY
    labels = {"TP8-2K": "TP8-2K (reference)", "TP8-16K": "TP8-16K (tuned)"}
    fig_, ax = S.new(2.75)
    pos = S.cats(ax, [labels.get(n, n) for n, _ in rows])
    for p, (n, v) in zip(pos, rows):
        S.hbar(ax, p, v / 1e6, color=BLUE)
        S.tip(ax, max(v / 1e6, 0.262144), p, f"{v:,}   ({v / 262144:.2f} × 256K)", dx=5)
    ax.set_xlim(0, 3.15)
    ax.xaxis.set_major_locator(FixedLocator([0, 0.5, 1.0, 1.5, 2.0, 2.5]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "0" if v == 0 else f"{v:g}M"))
    S.refline(ax, 0.262144, "one 256K prompt = 262,144 tokens", axis="x", pos=-0.6, dy=1)
    ax.set_xlabel("Cached tokens the engine reports it can hold on the node")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_kv_capacity"))


@fig("peak_memory")
def peak_memory():
    keep = ["HF layer split", "TP8-2K", "TP8-16K", "TP4×PP2", "FP8 weights (text layers)",
            "Int4 weights (GPTQ)", "FP8 KV cache"]
    d = dict(D.PEAK_GIB)
    fig_, ax = S.new(2.55)
    pos = S.cats(ax, keep)
    for p, n in zip(pos, keep):
        S.hbar(ax, p, d[n], color=BLUE)
        S.tip(ax, 40.0, p, f"{d[n]:.2f}", dx=7)
    ax.set_xlim(0, 46); ax.set_xticks([0, 10, 20, 30, 40])
    S.refline(ax, 40, "GPU memory 40 GiB", axis="x", pos=-0.6, dy=1)
    ax.set_xlabel("Peak memory per GPU during the run (GiB)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_peak_memory"))


# =============================================================================
# 3. Where the time goes
# =============================================================================
@fig("phase_split")
def phase_split():
    rows = [
        ("128K prompt,\none short answer", [("Prefill 96.5 s (91%)", 96.5, BLUE), ("", 8.7, ORANGE), ("", 0.7, GRAY)], 105.9,
         "decode 8.7 s"),
        ("32K prompt,\n17 answers", [("35.9 s", 35.9, BLUE), ("Decode 297.9 s (89%) = 1,845 steps × 161 ms", 297.9, ORANGE)], 333.8,
         ""),
    ]
    fig_, ax = S.new(1.95)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.75)
    for p, (_, segs, tot, tiplab) in zip(pos, rows):
        x = 0.0
        for i, (lab, v, c) in enumerate(segs):
            share = v / tot * 100
            last = i == len(segs) - 1
            S.hbar(ax, p, x + share, x0=x, color=c, thick=17, round_end=last, gap0=i > 0, gap1=not last)
            if lab:
                ax.annotate(lab, (x + share / 2, p), ha="center", va="center", color="white",
                            fontsize=FS - 0.3, fontweight="medium", zorder=6)
            x += share
        if tiplab:
            S.tip(ax, 100, p, tiplab, dx=5)
    ax.set_xlim(0, 116); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of the request time on the Hugging Face layer-split baseline (%)")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Prefill: read the prompt", BLUE), ("Decode: generate tokens", ORANGE),
                                        ("Other", GRAY)]),
              loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=3, columnspacing=1.2)
    S.finalize(fig_, out("fig_phase_split"))


@fig("idle_gaps")
def idle_gaps():
    a = D.PROFILE["HF layer split"]["gaps"]; b = D.PROFILE["HF pipeline"]["gaps"]
    fig_, ax = S.new(3.15)
    pos = S.cats(ax, D.GAP_BUCKETS, pad=0.65)
    off = 0.19
    for p, va, vb in zip(pos, a, b):
        S.hbar(ax, p - off, va, color=BLUE, thick=9.5)
        S.hbar(ax, p + off, vb, color=ORANGE, thick=9.5)
        S.tip(ax, va, p - off, f"{va:g}")
        S.tip(ax, vb, p + off, f"{vb:g}")
    ax.set_xlim(0, 182)
    S.refline(ax, 12.175, "all compute kernels: 12.2 GPU-s", axis="x", pos=-0.65, dy=1)
    ax.annotate("483,475 gaps of about 27 µs each:\nthe pause between one kernel and the next",
                (13.2, 1), xytext=(44, 0), textcoords="offset points", ha="left", va="center",
                fontsize=FS - 0.6, color=INK2)
    ax.annotate("one GPU works, seven wait for their turn", (154.7, 4 + off), xytext=(0, 0), textcoords="offset points",
                ha="right", va="center", fontsize=FS - 0.6, color=INK2)
    ax.set_xlabel("Idle time between kernels, summed over the 8 GPUs (GPU-seconds)")
    ax.set_ylabel("Length of the idle gap")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("HF layer split", BLUE), ("HF pipeline", ORANGE)]),
              loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_idle_gaps"))


@fig("kernel_mix")
def kernel_mix():
    v = D.PROFILE["HF layer split"]["mix"]
    fig_, ax = S.new(1.95)
    pos = S.cats(ax, D.MIX_LABELS)
    for p, x in zip(pos, v):
        S.hbar(ax, p, x, color=BLUE)
        S.tip(ax, x, p, f"{x:.1f}%")
    ax.set_xlim(0, 46); ax.set_xlabel("Share of compute-kernel time, HF layer split, one 32K item (%)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_kernel_mix"))


@fig("decode_step")
def decode_step():
    rows = D.DECODE_LADDER
    fig_, ax = S.new(2.75)
    ax.set_xscale("log")
    pos = S.cats(ax, [f"{n}" for n, _, _ in rows])
    ax.set_xlim(1.0, 6000)
    for p, (n, v, kind) in zip(pos, rows):
        ax.plot([1.0, v], [p, p], color=AXISC, linewidth=0.9, zorder=2)
        S.dot(ax, v, p, color=BLUE)
        S.tip(ax, v if v > 13 else 13.6, p, f"{v:g} ms {kind}", dx=7 if v > 13 else 4)
    S.refline(ax, DER["floor_8gpu_ms"], "8 GPUs: 1.6 ms", axis="x", pos=-0.6, dy=1)
    S.refline(ax, DER["floor_1gpu_ms"], "one GPU reads the active weights: 12.9 ms", axis="x", pos=-0.6, dy=1)
    ax.xaxis.set_major_locator(FixedLocator([1, 3, 10, 30, 100, 300]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}")); ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlabel("Time for one decode step (ms, log scale)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_decode_step"))


# =============================================================================
# 4. Parallelism
# =============================================================================
TR = D.load_trace()
ATTN = D.BUSY_GPU["attn_layers"]


@fig("pipeline_timeline")
def pipeline_timeline():
    fig_, ax = S.new(2.85)
    labels = [f"GPU {g} ({ATTN[g]})" for g in range(8)]
    S.cats(ax, labels, pad=0.7)
    crit = DER["critical_stage"]
    per = {g: [p for p in TR["prefill"] if p["gpu"] == g] for g in range(8)}
    for g in range(8):
        for i, pch in enumerate(per[g]):
            on = (g == crit) or (g < crit and i == 0) or (g > crit and i == len(per[g]) - 1)
            S.hbar(ax, g, pch["end"], x0=pch["start"], color=BLUE_DK if on else BLUE_LT, thick=8.5,
                   round_end=False, gap1=True)
    d0, d1 = TR["decode_band"]
    ax.axvspan(d0, d1, color=ORANGE_WASH, linewidth=0, zorder=1)
    ax.annotate("decode, 13.5 s:\none GPU at a time", ((d0 + d1) / 2, 3.5), ha="center", va="center",
                fontsize=FS - 0.3, color=INK)
    S.refline(ax, TR["prefill_end"], None, axis="x")
    ax.annotate("prefill ends at 31.6 s", (TR["prefill_end"], 0), xytext=(-5, 0), textcoords="offset points",
                ha="right", va="center", fontsize=FS - 0.8, color=INK2)
    # number the chunks under the last row so every row can be read left to right
    ax.set_ylim(8.15, -0.7)
    for i, pch in enumerate(per[7]):
        ax.annotate(f"chunk {i + 1}" if i == 0 else f"{i + 1}", (pch["end"] if i == 0 else (pch["start"] + pch["end"]) / 2, 7),
                    xytext=(0, -8), textcoords="offset points", ha="right" if i == 0 else "center", va="top",
                    fontsize=FS - 1.3, color=INK2)
    ax.set_xlim(0, 46); ax.set_xlabel("Seconds from the start of prefill (HF pipeline, one warm 128K-token item)")
    ax.set_ylabel("Stage (full-attention layers held)")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("chunks on the critical path, 31.3 s", BLUE_DK), ("other prefill chunks", BLUE_LT)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_pipeline_timeline"))


@fig("decode_staircase")
def decode_staircase():
    fig_, ax = S.new(2.6)
    S.cats(ax, [f"GPU {g}" for g in range(8)], pad=0.95)
    for r in TR["decode_window"]:
        S.hbar(ax, r["gpu"], r["start_win"] + r["dur"], x0=r["start_win"], color=ORANGE, thick=8.5, round_end=False)
    g0 = sorted(r["start_win"] for r in TR["decode_window"] if r["gpu"] == 0)
    ax.annotate("", (g0[1], -0.62), (g0[2], -0.62), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.9,
                shrinkA=0, shrinkB=0))
    ax.annotate(f"one token: {DER['decode_period_ms']:.0f} ms", ((g0[1] + g0[2]) / 2, -0.62), xytext=(0, 3),
                textcoords="offset points", ha="center", va="bottom", fontsize=FS - 0.5, color=INK2)
    ax.annotate(f"each bar: one GPU working for about {DER['decode_visit_ms']:.0f} ms", (0.9, -0.62), xytext=(0, 3),
                textcoords="offset points", ha="right", va="bottom", fontsize=FS - 0.5, color=INK2)
    ax.set_xlim(0, 0.92); ax.set_xlabel("Seconds inside a 0.9 s window of decode (same item)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_decode_staircase"))


@fig("busy_vs_bound")
def busy_vs_bound():
    B = D.BUSY_PHASE
    rows = [("Prefill, all GPUs", B["prefill"], "pipeline ceiling 53.3%"),
            ("Decode, GPUs 1–7", B["decode"], "ceiling 1/8 = 12.5%")]
    fig_, ax = S.new(1.75)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.8)
    for p, (_, b, lab) in zip(pos, rows):
        S.hbar(ax, p, 100, color=BLUE_WASH, thick=13, zorder=2)
        S.hbar(ax, p, b["busy"], color=BLUE, thick=13, zorder=3)
        ax.plot([b["bound"], b["bound"]], [p - 0.36, p + 0.36], color=INK, linewidth=1.3, dashes=(3, 2), zorder=5)
        ax.annotate(lab, (b["bound"], p - 0.36), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom",
                    fontsize=FS - 0.8, color=INK2)
        if b["busy"] > 25:
            ax.annotate(f"{b['busy']:.1f}% busy", (b["busy"], p), xytext=(-7, 0), textcoords="offset points",
                        ha="right", va="center", fontsize=FS - 0.3, color="white", fontweight="medium", zorder=6)
        else:
            ax.annotate(f"{b['busy']:.1f}% busy", (b["bound"], p), xytext=(8, 0), textcoords="offset points",
                        ha="left", va="center", fontsize=FS - 0.3, color=INK, zorder=6)
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of the phase a GPU spends computing (%), mean of 60 items")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_busy_vs_bound"))


@fig("busy_per_gpu")
def busy_per_gpu():
    B = D.BUSY_GPU
    fig_, ax = S.new(2.7)
    pos = S.cats(ax, [f"GPU {g}" for g in range(8)], axis="x", pad=0.6)
    off = 0.18
    for g in range(8):
        S.vbar(ax, g - off, B["prefill"][g], color=BLUE_DK if B["attn_layers"][g] == 2 else BLUE_LT, thick=13)
        S.vbar(ax, g + off, B["decode"][g], color=ORANGE, thick=13)
        ax.annotate(f"{B['prefill'][g]:.1f}" + ("*" if g == 0 else ""), (g - off, B["prefill"][g]), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=FS - 0.5)
    ax.set_ylim(0, 54); ax.set_yticks([0, 10, 20, 30, 40, 50])
    S.refline(ax, 12.5, None, axis="y", z=4)
    ax.set_ylabel("Share of the phase\nspent computing (%)")
    S.grid(ax, "y")
    ax.legend(handles=S.legend_handles([("Prefill, stage holds 2 full-attention layers", BLUE_DK),
                                        ("Prefill, stage holds 1", BLUE_LT), ("Decode", ORANGE),
                                        ("Decode ceiling, 1/8 = 12.5%", INK2, "dash")]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_busy_per_gpu"))


@fig("chunk_time_growth")
def chunk_time_growth():
    per = {g: np.array([p["dur"] for p in TR["prefill"] if p["gpu"] == g]) for g in range(8)}
    two = np.mean([per[g] for g in (1, 3, 5, 7)], axis=0); one = np.mean([per[g] for g in (2, 4, 6)], axis=0)
    k = np.arange(1, 9)
    fig_, ax = S.new(2.9)
    S.line(ax, k, per[0], color=GRAY, ms=4.6, lw=1.3)
    S.line(ax, k, one, color=BLUE_LT)
    S.line(ax, k, two, color=BLUE_DK)
    ax.annotate(f"stages with 2 full-attention layers\n+{DER['slope_2layer']:.2f} s for every chunk already read",
                (8, two[-1]), xytext=(9, 0), textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    ax.annotate("GPU 0 (1 layer)", (8, per[0][-1]), xytext=(9, 0), textcoords="offset points", ha="left", va="center",
                fontsize=FS - 0.3, color=INK2)
    ax.annotate(f"stages with 1 full-attention layer\n+{DER['slope_1layer']:.2f} s per chunk",
                (8, one[-1]), xytext=(9, 0), textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    T = D.PROMPT_TOKENS_128K
    ax.set_xticks(k); ax.set_xticklabels([f"{i}\n{round(T * i / 8 / 1000)}K" for i in k])
    ax.set_xlim(0.6, 12.6); ax.set_ylim(0, 3.7)
    ax.set_xlabel("Prefill chunk (top) and prompt tokens read once it finishes (bottom)")
    ax.set_ylabel("Time a stage spends\non the chunk (s)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_chunk_time_growth"))


@fig("pipeline_bound")
def pipeline_bound():
    Cs = np.array([1, 2, 4, 8, 16, 32, 64]); Sg = 8
    fig_, ax = S.new(2.75)
    ax.set_xscale("log", base=2)
    cc = np.geomspace(1, 64, 200)
    ax.plot(cc, cc * Sg / (cc + Sg - 1), color=BLUE, linewidth=1.6, zorder=3)
    for c in Cs:
        S.dot(ax, c, c * Sg / (c + Sg - 1), color=BLUE)
    for c in (1, 16, 32, 64):
        up = c in (1, 16)
        ax.annotate(f"{c * Sg / (c + Sg - 1):.2f}", (c, c * Sg / (c + Sg - 1)), xytext=(0, 6 if up else -7),
                    textcoords="offset points", ha="center", va="bottom" if up else "top", fontsize=FS - 0.5)
    ax.annotate("equal chunks, equal stages: 4.27×", (8, DER["pipe_bound"]), xytext=(-7, 5), textcoords="offset points",
                ha="right", va="bottom", fontsize=FS - 0.3)
    S.dot(ax, 8, D.PIPE_PREFILL_SPEEDUP, color=ORANGE)
    ax.annotate("measured prefill speedup, 60 items: 2.84×", (8, D.PIPE_PREFILL_SPEEDUP), xytext=(8, -3),
                textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    cp = DER["stage_work_total"] / DER["critical_path_max"]
    S.dot(ax, 8, cp, color=ORANGE, hollow=True)
    ax.annotate(f"critical-path limit of the traced item: {cp:.2f}×", (8, cp), xytext=(8, 3),
                textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    ax.set_ylim(0, 8.9); ax.set_xlim(0.85, 76)
    S.refline(ax, 8, "limit with 8 stages: 8×", axis="y", pos=0.9, ha="left", va="bottom", dx=0, dy=2)
    ax.xaxis.set_major_locator(FixedLocator(Cs)); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlabel("Chunks the prompt is cut into, C (8 pipeline stages)")
    ax.set_ylabel("Most speedup a pipeline allows (×)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_pipeline_bound"))


@fig("utilization_counter")
def utilization_counter():
    rows = [("HF layer split", D.PROFILE["HF layer split"]), ("HF pipeline", D.PROFILE["HF pipeline"])]
    fig_, ax = S.new(2.0)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.7)
    off = 0.2
    for p, (_, pr) in zip(pos, rows):
        comp = pr["gpu_equiv"] / 8 * 100
        S.hbar(ax, p - off, pr["smi"], color=BLUE, thick=10)
        S.hbar(ax, p + off, comp, color=ORANGE, thick=10)
        S.tip(ax, pr["smi"], p - off, f"{pr['smi']:.1f}%")
        S.tip(ax, comp, p + off, f"{comp:.1f}%   ({pr['share'][0]}–{pr['share'][1]}% across the 8 GPUs)")
    ax.set_xlim(0, 108); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of the profiled window (%), one 32K item")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Utilization reading (nvidia-smi)", BLUE), ("Time inside compute kernels", ORANGE)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_utilization_counter"))


# =============================================================================
# 5. Engine switches
# =============================================================================
def ratio_axis(ax, lo, hi, ticks):
    ax.set_xscale("log"); ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}×"))
    ax.axvline(1.0, color=INK2, linewidth=0.9, zorder=2.6)


@fig("engine_toggles")
def engine_toggles():
    ids = [14, 16, 17, 15]
    fig_, ax = S.new(2.05)
    pos = S.cats(ax, [E[i]["name"] for i in ids], pad=0.65)
    ratio_axis(ax, 0.86, 2.05, [0.9, 1.0, 1.1, 1.25, 1.5])
    for p, i in zip(pos, ids):
        r, lo, hi = E[i]["ratio"]
        S.hbar(ax, p, r, x0=1.0, color=RED if r > 1 else BLUE)
        ax.plot([lo, hi], [p, p], color=INK, linewidth=1.0, zorder=6, solid_capstyle="butt")
        for e in (lo, hi):
            ax.plot([e, e], [p - 0.13, p + 0.13], color=INK, linewidth=1.0, zorder=6)
        S.tip(ax, max(hi, 1.0), p, f"{r:.3f}×   [{lo:.3f}, {hi:.3f}]", dx=6)
    ax.set_xlabel("Request time relative to TP8-2K, same 20 items (log scale; left of 1 is faster)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_engine_toggles"))


@fig("toggle_phase")
def toggle_phase():
    ids = [14, 16, 17, 15]; ref = E[2]
    fig_, ax = S.new(2.9)
    pos = S.cats(ax, [E[i]["name"] for i in ids], pad=0.65)
    ratio_axis(ax, 0.8, 42, [1, 2, 5, 10])
    off = 0.19
    for p, i in zip(pos, ids):
        a = E[i]["ttft"] / ref["ttft"]; b = E[i]["tpot"] / ref["tpot"]
        S.hbar(ax, p - off, a, x0=1.0, color=BLUE, thick=9.5)
        S.hbar(ax, p + off, b, x0=1.0, color=ORANGE, thick=9.5)
        S.tip(ax, max(a, 1.0), p - off, f"{a:.2f}×   ({ref['ttft']:.1f} → {E[i]['ttft']:.1f} s)", dx=6)
        S.tip(ax, max(b, 1.0), p + off, f"{b:.2f}×   ({ref['tpot']:.1f} → {E[i]['tpot']:.1f} ms)", dx=6)
    ax.set_xlabel("Ratio to TP8-2K (log scale)")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Time to first token (prefill)", BLUE), ("Time per output token (decode)", ORANGE)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_toggle_phase"))


# =============================================================================
# 6. Chunk size and the roofline
# =============================================================================
@fig("chunk_ttft")
def chunk_ttft():
    T = D.PROMPT_TOKENS_128K
    c = np.array([r[1] for r in D.CHUNK_SWEEP]); t = np.array([r[2] for r in D.CHUNK_SWEEP])
    fig_, ax = S.new(3.0)
    ax.set_xscale("log", base=2)
    cc = np.geomspace(1500, 44000, 200)
    ax.plot(cc, DER["chunk_fit_tinf"] + DER["chunk_fit_o_ms"] / 1e3 * T / cc, color=GRAY, linewidth=1.2, zorder=2)
    S.line(ax, c, t, color=BLUE)
    for ci, ti in zip(c, t):
        last = ci == c[-1]
        ax.annotate(f"{ti:.2f} s", (ci, ti), xytext=(-2, 8) if last else (7, 7), textcoords="offset points",
                    ha="right" if last else "left", va="bottom", fontsize=FS - 0.3)
    p32 = DER["chunk_fit_pred_32k"]
    ax.plot([32768], [p32], marker="x", markersize=7.5, markeredgewidth=1.8, color=CRIT, linestyle="none", zorder=6)
    ax.annotate("32K chunk: not timed,\na 256K request no longer fits", (32768, p32), xytext=(0, 12),
                textcoords="offset points", ha="center", va="bottom", fontsize=FS - 0.5, color=INK)
    ax.annotate(f"grey: fit, {DER['chunk_fit_tinf']:.2f} s + {DER['chunk_fit_o_ms']:.0f} ms per chunk",
                (2500, DER["chunk_fit_tinf"] + DER["chunk_fit_o_ms"] / 1e3 * T / 2500), xytext=(10, 12),
                textcoords="offset points", ha="left", va="bottom", fontsize=FS - 0.5, color=INK2)
    ax.set_xlim(1500, 50000); ax.set_ylim(5.4, 11.8)
    S.refline(ax, DER["chunk_fit_tinf"], f"{DER['chunk_fit_tinf']:.1f} s: the part that does not depend on the chunk size", axis="y",
              pos=1500, ha="left", va="bottom", dx=3, dy=2)
    ticks = [2048, 4096, 8192, 16384, 32768]
    ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v / 1024)}K"))
    ax.set_xlabel("Prefill chunk size (tokens)"); ax.set_ylabel("Median time to first token,\n128K prompt (s)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_chunk_ttft"))


@fig("roofline")
def roofline():
    fig_, ax = S.new(3.35)
    ax.set_xscale("log"); ax.set_yscale("log")
    x = np.geomspace(0.4, 3e4, 300)
    ax.plot(x, np.minimum(8 * D.PEAK_TFLOPS, 8 * D.BW_TBS * x), color=INK2, linewidth=1.5, zorder=2)
    ax.plot(x, np.minimum(D.PEAK_TFLOPS, D.BW_TBS * x), color=GRAY, linewidth=1.2, zorder=2)
    ax.annotate("roof of 8 GPUs: 2,496 TFLOP/s", (3e4, 8 * D.PEAK_TFLOPS), xytext=(-2, 3), textcoords="offset points",
                ha="right", va="bottom", fontsize=FS - 0.6, color=INK2)
    ax.annotate("roof of 1 GPU: 312 TFLOP/s", (3e4, D.PEAK_TFLOPS), xytext=(-2, -4), textcoords="offset points",
                ha="right", va="top", fontsize=FS - 0.6, color=INK2)
    lab = {("HF layer split", "prefill"): (8, -1, "left"), ("HF pipeline", "prefill"): (8, 0, "left"),
           ("TP8-2K", "prefill"): (15, -6, "left"), ("TP8-16K", "prefill"): (0, 11, "left"),
           ("HF layer split", "decode"): (8, -1, "left"), ("vLLM, CUDA graphs off", "decode"): (8, 5, "left"),
           ("TP8-16K", "decode"): (8, -9, "left")}
    for name, xi, yi, ph in D.ROOFLINE_POINTS:
        c = BLUE if ph == "prefill" else ORANGE
        S.dot(ax, xi, yi, color=c, marker="o" if ph == "prefill" else "s", size=5.6 if ph == "decode" else 6.2)
        dx, dy, ha = lab[(name, ph)]
        ax.annotate(f"{name}: {yi:g}", (xi, yi), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                    fontsize=FS - 0.5)
    ax.set_xlim(0.4, 3e4); ax.set_ylim(0.04, 9000)
    S.refline(ax, DER["ridge"], "ridge: 201 FLOP per byte", axis="x", pos=0.04, ha="left", va="bottom", dx=3, dy=3)
    ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000, 10000])); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.yaxis.set_major_locator(FixedLocator([0.1, 1, 10, 100, 1000])); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Arithmetic intensity (FLOP per weight byte read, log scale)")
    ax.set_ylabel("Achieved rate, lower bound\n(TFLOP/s, log scale)")
    S.grid(ax, "y")
    from matplotlib.lines import Line2D
    hs = [Line2D([0], [0], linestyle="none", marker="o", markersize=6, markerfacecolor=BLUE, markeredgecolor=SURFACE,
                 label="Prefill"),
          Line2D([0], [0], linestyle="none", marker="s", markersize=5.6, markerfacecolor=ORANGE, markeredgecolor=SURFACE,
                 label="Decode (TB/s of weights read)")]
    ax.legend(handles=hs, loc="upper left", ncol=1)
    S.finalize(fig_, out("fig_roofline"))


# =============================================================================
# 7. Precision and accuracy
# =============================================================================
def ci_whisker(ax, lo, hi, p, h=0.13):
    ax.plot([lo, hi], [p, p], color=INK, linewidth=1.0, zorder=6, solid_capstyle="butt")
    for e in (lo, hi):
        ax.plot([e, e], [p - h, p + h], color=INK, linewidth=1.0, zorder=6)


@fig("precision_time")
def precision_time():
    rows = [(26, "Int4 weights (GPTQ)\nvs TP8-2K"), (28, "KV offload to CPU\nvs TP8-16K"),
            (24, "FP8 weights, text layers\nvs TP8-2K"), (27, "FP8 KV cache, with Triton attention\nvs TP8-2K"),
            (25, "FP8 weights on two 4-GPU replicas\nvs TP8-16K")]
    fig_, ax = S.new(2.95)
    pos = S.cats(ax, [r[1] for r in rows], pad=0.65)
    ratio_axis(ax, 0.82, 5.6, [1.0, 1.25, 1.5, 2.0, 3.0])
    for p, (i, _) in zip(pos, rows):
        r, lo, hi = E[i]["ratio"]
        S.hbar(ax, p, r, x0=1.0, color=RED if r > 1 else BLUE)
        ci_whisker(ax, lo, hi, p)
        S.tip(ax, max(hi, 1.0), p, f"{r:.3f}×   [{lo:.3f}, {hi:.3f}]", dx=6)
    ax.set_xlabel("Request time / reference named in the row (log scale; left of 1 is faster)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_precision_time"))


@fig("flips")
def flips():
    rows = [(21, "TP8-16K (BF16, tuned)†"), (27, "FP8 KV cache"), (28, "KV offload to CPU†"),
            (24, "FP8 weights, text layers"), (25, "FP8 weights, 2×TP4"), (26, "Int4 weights (GPTQ)")]
    fig_, ax = S.new(3.2)
    pos = S.cats(ax, [r[1] for r in rows], pad=0.65)
    off = 0.19
    for p, (i, _) in zip(pos, rows):
        a, b = E[i]["r2w"], E[i]["w2r"]
        S.hbar(ax, p - off, a, color=RED, thick=9.5)
        S.hbar(ax, p + off, b, color=BLUE, thick=9.5)
        S.tip(ax, a, p - off, f"{a}")
        S.tip(ax, b, p + off, f"{b}")
        ax.annotate(f"{E[i]['correct']} of 360", (4.55, p), ha="right", va="center", fontsize=FS - 0.3)
    ax.annotate("fully correct", (4.55, -0.65), xytext=(0, 2), textcoords="offset points", ha="right", va="bottom",
                fontsize=FS - 0.8, color=INK2)
    ax.set_xlim(0, 4.6); ax.set_xticks([0, 1, 2, 3])
    ax.set_xlabel("Items whose correctness changed against the reference (of 360)")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Correct before, wrong after", RED), ("Wrong before, correct after", BLUE)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_flips"))


@fig("category_gate")
def category_gate():
    rows = [(21, "TP8-16K (BF16, tuned)"), (11, "TP4×PP2 layout"), (12, "Expert parallel"), (19, "SGLang, 4K chunks"),
            (28, "KV offload to CPU"), (27, "FP8 KV cache"), (24, "FP8 weights, text layers"),
            (25, "FP8 weights, 2×TP4"), (26, "Int4 weights (GPTQ)")]
    fig_, ax = S.new(3.25)
    pos = S.cats(ax, [r[1] for r in rows], pad=0.65)
    ax.set_xlim(0.945, 1.0165)
    for p, (i, _) in zip(pos, rows):
        v, cat = E[i]["worst"]
        ok = v >= 0.99
        ax.plot([1.0, v], [p, p], color=AXISC, linewidth=1.0, zorder=2)
        S.dot(ax, v, p, color=BLUE if ok else CRIT, hollow=not ok)
        if ok:
            S.tip(ax, 1.0, p, f"{v:.3f}" + (f"  ({cat})" if cat != "all" else ""), dx=8)
        else:
            S.tip(ax, 1.0, p, f"✗ {v:.3f} in {cat}: fails", dx=8)
    S.refline(ax, 0.99, "accuracy check: at least 0.99", axis="x", pos=-0.65, ha="right", dx=-3, dy=1)
    ax.axvline(1.0, color=INK2, linewidth=0.9, zorder=2.5)
    ax.xaxis.set_major_locator(FixedLocator([0.95, 0.96, 0.97, 0.98, 0.99, 1.0]))
    ax.set_xlabel("Lowest category ratio: score ÷ reference score on the same items")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_category_gate"))


@fig("score_change")
def score_change():
    rows = [(29, "TP8-16K, all 1,008 items"), (21, "TP8-16K, 360 items†"), (11, "TP4×PP2 layout†"),
            (12, "Expert parallel†"), (28, "KV offload to CPU†"), (27, "FP8 KV cache†"), (14, "CUDA graphs off"),
            (16, "Triton attention"), (17, "torch.compile off"), (24, "FP8 weights, text layers†"),
            (25, "FP8 weights, 2×TP4†"), (26, "Int4 weights (GPTQ)")]
    fig_, ax = S.new(3.75)
    pos = S.cats(ax, [r[1] for r in rows], pad=0.65)
    ax.set_xlim(-1.9, 1.75)
    ax.axvline(0, color=INK2, linewidth=0.9, zorder=2.5)
    for p, (i, _) in zip(pos, rows):
        v, lo, hi = E[i]["dscore"]
        if hi > lo:
            ci_whisker(ax, lo, hi, p)
        S.dot(ax, v, p, color=BLUE)
        txt = f"{v:+.2f}  [{lo:+.2f}, {hi:+.2f}]" if hi > lo else f"{v:+.2f}  [0, 0]"
        ax.annotate(txt, (0.85, p), ha="left", va="center", fontsize=FS - 0.3)
    ax.set_xticks([-1.5, -1.0, -0.5, 0, 0.5])
    ax.set_xlabel("Mean task score minus the reference, percentage points, with 95% item-bootstrap interval")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_score_change"))


# =============================================================================
# 8. Context length
# =============================================================================
@fig("context_time")
def context_time():
    C = D.CONTEXT_SWEEP
    x = np.array(C["tokens"]); y = np.array(C["tp8_16k"])
    fig_, ax = S.new(2.7)
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    xx = np.array([32, 256])
    for pw, lab in [(1, "in step with the context: 10.6 s"), (2, "with its square: 84.5 s")]:
        ax.plot(xx, y[0] * (xx / 32) ** pw, color=INK2, linewidth=1.0, dashes=(4, 3), zorder=2)
        ax.annotate(lab, (256, y[0] * 8 ** pw), xytext=(8, 0), textcoords="offset points", ha="left", va="center",
                    fontsize=FS - 0.8, color=INK2, zorder=6,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
    S.line(ax, C["hf_tokens"], C["hf"], color=GRAY)
    S.line(ax, x, y, color=BLUE)
    for xi, yi in zip(x[:3], y[:3]):
        ax.annotate(f"{yi:.2f} s", (xi, yi), xytext=(7, -7), textcoords="offset points", ha="left", va="top",
                    fontsize=FS - 0.3)
    ax.annotate("TP8-16K: 19.83 s", (256, y[-1]), xytext=(8, 2), textcoords="offset points", ha="left", va="center",
                fontsize=FS - 0.3)
    ax.annotate("41.1 s", (64, 41.1), xytext=(-7, 5), textcoords="offset points", ha="right", va="bottom",
                fontsize=FS - 0.3)
    ax.annotate("HF layer split: 105.9 s", (128, 105.9), xytext=(-8, 5), textcoords="offset points", ha="right",
                va="bottom", fontsize=FS - 0.3)
    ax.set_xlim(26, 900); ax.set_ylim(0.62, 190)
    ax.xaxis.set_major_locator(FixedLocator(x)); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}K"))
    ax.yaxis.set_major_locator(FixedLocator([1, 3, 10, 30, 100])); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Context length (tokens)"); ax.set_ylabel("Median request time (s, log scale)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_context_time"))


@fig("sparse_budget")
def sparse_budget():
    x = np.array([32, 128, 256]); fixed = np.array([-1.25, -7.50, -22.50]); prop = np.array([-1.25, 0.0, 0.0])
    fig_, ax = S.new(2.3)
    ax.set_xscale("log", base=2)
    ax.plot([27, 256], [0, 0], color=INK2, linewidth=0.9, zorder=2.5)
    lo, hi = D.QUEST_FIXED_CI_256K
    ax.plot([256, 256], [lo, hi], color=INK, linewidth=1.0, zorder=6)
    for e in (lo, hi):
        ax.plot([256 / 1.03, 256 * 1.03], [e, e], color=INK, linewidth=1.0, zorder=6)
    S.line(ax, x, prop, color=BLUE)
    S.line(ax, x, fixed, color=ORANGE)
    ax.annotate("−1.25 (both)", (32, -1.25), xytext=(2, -9), textcoords="offset points", ha="left", va="top",
                fontsize=FS - 0.3)
    ax.annotate("−7.50", (128, -7.5), xytext=(-8, -7), textcoords="offset points", ha="right", va="top",
                fontsize=FS - 0.3)
    ax.annotate("−22.50", (256, -22.5), xytext=(-9, -2), textcoords="offset points", ha="right", va="top",
                fontsize=FS - 0.3)
    ax.annotate("Budget = context / 32:  0.00 at 128K and 256K", (256, 0), xytext=(10, 0), textcoords="offset points",
                ha="left", va="center", fontsize=FS - 0.3)
    ax.annotate("Fixed budget of 1,024 tokens\n(interval −31.25 to −15.00)", (256, -22.5), xytext=(10, 0),
                textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    ax.set_xlim(27, 1000); ax.set_ylim(-34, 3.5)
    ax.xaxis.set_major_locator(FixedLocator(x)); ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xticklabels(["32K\n3.1%", "128K\n0.78%", "256K\n0.39%"])
    ax.set_xlabel("Context length (top) and the share of it that 1,024 tokens cover (bottom)")
    ax.set_ylabel("Score minus dense\nattention (points)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_sparse_budget"))


# =============================================================================
# 9. More load, more GPUs
# =============================================================================
@fig("throughput_latency")
def throughput_latency():
    fig_, ax = S.new(3.6)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(3.4, 165); ax.set_ylim(20, 2100)
    t = np.geomspace(3.4, 165, 100)
    iso = []
    for n, lab, xt in [(1, "1 request at a time", 21), (2, "2 at a time", 70), (4, "4 at a time", 100)]:
        ax.plot(t, n * 3600 / t, color=AXISC, linewidth=1.0, zorder=2)
        iso.append(ax.annotate(lab, (xt, n * 3600 / xt), xytext=(0, 3), textcoords="offset points", ha="center",
                               va="bottom", fontsize=FS - 0.8, color=INK2, rotation_mode="anchor"))

    def rotate():
        p0 = ax.transData.transform((10, 360)); p1 = ax.transData.transform((100, 36))
        ang = np.degrees(np.arctan2(p1[1] - p0[1], p1[0] - p0[0]))
        for a_ in iso:
            a_.set_rotation(ang)
    fig_._post = [rotate]
    one = [(1, "HF layer split", (-8, 0), "right", "center"), (4, "HF pipeline", (-8, -2), "right", "center"),
           (2, "TP8-2K", (-7, -7), "right", "center"), (21, "TP8-16K", (-8, -6), "right", "center"),
           (11, "TP4×PP2", (-10, 8), "right", "center")]
    for i, lab, off, ha, va in one:
        S.dot(ax, E[i]["e2e"], E[i]["reqh"], color=BLUE)
        ax.annotate(lab, (E[i]["e2e"], E[i]["reqh"]), xytext=off, textcoords="offset points", ha=ha, va=va,
                    fontsize=FS - 0.3)
    more = [(E[22]["e2e"], E[22]["reqh"], "Queue depth 4 on TP8-2K:\nsame throughput, 4.03× the wait", (9, 6), "left"),
            (E[13]["e2e"], D.REPLICAS["two_nodes"], "Second node as a second replica:\n1.88× the throughput, same wait", (9, 5), "left"),
            (E[25]["e2e"], E[25]["reqh"], "Two FP8 replicas, 4 GPUs each", (0, 9), "center")]
    for x, y, lab, off, ha in more:
        S.dot(ax, x, y, color=ORANGE)
        ax.annotate(lab, (x, y), xytext=off, textcoords="offset points", ha=ha, va="bottom" if ha == "center" else "center",
                    fontsize=FS - 0.3, zorder=4, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.2))
    for (x0, y0), (x1, y1) in [((E[2]["e2e"], E[2]["reqh"]), (E[22]["e2e"], E[22]["reqh"])),
                               ((E[21]["e2e"], E[21]["reqh"]), (E[13]["e2e"], D.REPLICAS["two_nodes"]))]:
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.1, shrinkA=6, shrinkB=6,
                                                             mutation_scale=9), zorder=3)
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100])); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_major_locator(FixedLocator([30, 100, 300, 1000])); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_xlabel("Median request time, 128K prompt (s, log scale)")
    ax.set_ylabel("Requests per hour (log scale)")
    S.grid(ax, "y")
    ax.legend(handles=S.legend_handles([("One engine, one request at a time", BLUE, "dot"),
                                        ("More than one request at a time", ORANGE, "dot")]), loc="lower left")
    S.finalize(fig_, out("fig_throughput_latency"))


@fig("output_length")
def output_length():
    n = np.linspace(0, 1500, 200)
    rows = [(14, "CUDA graphs off", AQUA), (2, "TP8-2K", GRAY), (11, "TP4×PP2", ORANGE), (21, "TP8-16K", BLUE)]
    fig_, ax = S.new(2.65)
    for i, lab, c in rows:
        y = E[i]["ttft"] + E[i]["tpot"] * 1e-3 * n
        ax.plot(n, y, color=c, linewidth=1.6, zorder=4 if i == 21 else 3)
    ncr = DER["n_cross_tp4pp2"]; ycr = E[21]["ttft"] + E[21]["tpot"] * 1e-3 * ncr
    S.dot(ax, ncr, ycr, color=INK, size=4.6)
    ax.annotate(f"the two layouts cross at {ncr:.0f} output tokens", (ncr, ycr), xytext=(8, -12), textcoords="offset points",
                ha="left", va="top", fontsize=FS - 0.5)
    end = {21: (6, -4), 11: (6, 2), 2: (6, 3)}
    for i, lab, c in rows:
        if i == 14:
            continue
        y1 = E[i]["ttft"] + E[i]["tpot"] * 1e-3 * 1500
        ax.annotate(f"{lab}: {y1:.1f} s", (1500, y1), xytext=end[i], textcoords="offset points", ha="left", va="center",
                    fontsize=FS - 0.3)
    xg = (36 - E[14]["ttft"]) / (E[14]["tpot"] * 1e-3)
    ax.annotate("CUDA graphs off:\n156 s at 1,500 tokens", (xg, 36), xytext=(8, -2), textcoords="offset points", ha="left",
                va="top", fontsize=FS - 0.3)
    ax.set_xlim(0, 1890); ax.set_ylim(0, 38)
    S.refline(ax, DER["tokens_measured_16k"], "measured answers: about 43 tokens", axis="x", pos=0, ha="left", va="bottom",
              dx=4, dy=4)
    ax.set_xticks([0, 250, 500, 750, 1000, 1250, 1500])
    ax.set_xlabel("Output tokens generated after a 128K prompt")
    ax.set_ylabel("Projected request time (s)")
    S.grid(ax, "y")
    S.finalize(fig_, out("fig_output_length"))


@fig("replicas")
def replicas():
    R = D.REPLICAS
    rows = [("One node, 8 GPUs", R["one_node"], f"507.4 req/h    {DER['gpuh_1node']:.1f} GPU-hours per 1,000 requests"),
            ("Two nodes, 16 GPUs,\none replica each", R["two_nodes"],
             f"955.6 req/h (1.88×)    {DER['gpuh_2node']:.1f} GPU-hours per 1,000")]
    fig_, ax = S.new(1.85)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.75)
    for p, (_, v, lab) in zip(pos, rows):
        S.hbar(ax, p, v, color=BLUE, thick=12)
        S.tip(ax, max(v, 0), p, lab, dx=5 if p == 0 else 14)
    ax.plot([2 * R["one_node"]] * 2, [1 - 0.36, 1 + 0.36], color=INK, linewidth=1.3, dashes=(3, 2), zorder=5)
    ax.annotate("2 × one node = 1,014.8", (2 * R["one_node"], 1 - 0.36), xytext=(0, 2), textcoords="offset points",
                ha="center", va="bottom", fontsize=FS - 0.8, color=INK2)
    ax.set_xlim(0, 2150); ax.set_xticks([0, 250, 500, 750, 1000])
    ax.set_xlabel("Requests per hour, 128K prompts, one request at a time per replica")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_replicas"))


# =============================================================================
# 10. The ledger and the Pareto planes
# =============================================================================
@fig("lever_ledger")
def lever_ledger():
    rows = [
        (21, "Prefill chunk 2K → 16K", "2K", "✓ 0 lost of 1,008"),
        (26, "Int4 weights (GPTQ)", "2K", "✗ 3 lost of 360, QA 0.953"),
        (11, "TP4×PP2 layout", "16K", "✓ 0 lost of 360"),
        (15, "Tuned MoE kernel", "2K", "✓ 0 lost of 180"),
        (12, "Expert parallel", "16K", "✓ 0 lost of 360"),
        (13, "Second node as a replica", "16K", "✓ same tokens, 60 of 60"),
        (28, "KV offload to CPU", "16K", "✓ 0 lost of 360"),
        (17, "torch.compile off", "2K", "✓ 0 lost of 180"),
        (24, "FP8 weights, text layers", "2K", "✓ 1 lost of 360, lowest 0.996"),
        (19, "SGLang with 4K chunks", "16K", "✓ 0 lost of 360"),
        (14, "CUDA graphs off", "2K", "✓ 0 lost of 180"),
        (27, "FP8 KV cache + Triton", "2K", "✓ 0 lost of 360"),
        (16, "Triton attention", "2K", "✓ 0 lost of 180"),
        (25, "FP8 weights, 2×TP4", "16K", "✗ 2 lost of 360, QA 0.984"),
    ]
    fig_, ax = S.new(4.55)
    pos = S.cats(ax, [f"{r[1]}  (vs {r[2]})" for r in rows], pad=0.7)
    ratio_axis(ax, 0.56, 14.5, [0.6, 0.8, 1.0, 1.5, 2.0, 3.0])
    for p, (i, _, _, acc) in zip(pos, rows):
        r = E[i]["ratio"][0]
        S.hbar(ax, p, r, x0=1.0, color=RED if r > 1 else BLUE, thick=9.5)
        S.tip(ax, max(r, 1.0), p, f"{r:.3f}×", dx=6)
        ax.annotate(acc, (4.15, p), ha="left", va="center", fontsize=FS - 0.3)
    ax.annotate("Accuracy check", (4.15, -0.7), xytext=(0, 2), textcoords="offset points", ha="left", va="bottom",
                fontsize=FS - 0.8, color=INK2)
    ax.set_xlabel("Paired request time relative to the reference in brackets (log scale; left of 1 is faster)")
    ax.xaxis.set_label_coords(0.37, -0.085)
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_lever_ledger"))


def pareto_set(pts, x_better="min", y_better="max"):
    """Indices of points no other point beats on both axes (ties do not dominate)."""
    sx = 1 if x_better == "min" else -1; sy = 1 if y_better == "min" else -1
    keep = []
    for i, (xi, yi) in enumerate(pts):
        dominated = any((sx * xj <= sx * xi and sy * yj <= sy * yi) and (sx * xj < sx * xi or sy * yj < sy * yi)
                        for j, (xj, yj) in enumerate(pts) if j != i)
        if not dominated:
            keep.append(i)
    return keep


def pareto_points(ax, pts, labels):
    """pts: list of (key, x, y, role); role in frontier / dominated / fails / reference."""
    for key, x, y, role in pts:
        if role == "fails":
            S.dot(ax, x, y, color=CRIT, hollow=True)
        elif role == "frontier":
            S.dot(ax, x, y, color=BLUE)
        elif role == "reference":
            S.dot(ax, x, y, color=INK2, marker="D", size=4.8)
        else:
            S.dot(ax, x, y, color=GRAY)
        if key in labels:
            txt, off, ha, va = labels[key]
            ax.annotate(txt, (x, y), xytext=off, textcoords="offset points", ha=ha, va=va, fontsize=FS - 0.5)


def pareto_legend(ax, loc, with_ref=True, **kw):
    from matplotlib.lines import Line2D
    hs = S.legend_handles([("On the Pareto front", BLUE, "dot"), ("Not on the front", GRAY, "dot"),
                           ("✗ Fails the accuracy check", CRIT, "hollow")])
    if with_ref:
        hs.append(Line2D([0], [0], linestyle="none", marker="D", markersize=5, markerfacecolor=INK2,
                         markeredgecolor=SURFACE, label="TP8-2K reference"))
    leg = ax.legend(handles=hs, loc=loc, frameon=True, framealpha=1.0, facecolor=SURFACE, edgecolor="none",
                    borderpad=0.35, **kw)
    leg.set_zorder(6)


def roles(ids, xs, ys, fails, ref, x_better="min", y_better="max"):
    ok = [k for k, i in enumerate(ids) if i not in fails]
    front = [ok[j] for j in pareto_set([(xs[k], ys[k]) for k in ok], x_better, y_better)]
    out_ = []
    for k, i in enumerate(ids):
        r = "fails" if i in fails else ("frontier" if k in front else ("reference" if i == ref else "dominated"))
        out_.append((i, xs[k], ys[k], r))
    return out_


@fig("pareto_ttft_decode")
def pareto_ttft_decode():
    ids = [11, 12, 28, 21, 19, 26, 2, 24, 27, 25]
    pts = roles(ids, [E[i]["ttft"] for i in ids], [E[i]["toks"] for i in ids], fails={26, 25}, ref=2)
    labels = {
        11: ("TP4×PP2", (-3, -9), "right", "top"), 12: ("Expert parallel", (5, -9), "left", "top"),
        28: ("KV offload", (9, -2), "left", "center"), 21: ("TP8-16K", (-8, 3), "right", "center"),
        19: ("SGLang, 4K chunks", (0, 9), "center", "bottom"), 26: ("✗ Int4 weights", (0, -9), "center", "top"),
        2: ("TP8-2K", (8, -4), "left", "center"), 24: ("FP8 weights, text layers", (9, 0), "left", "center"),
        27: ("FP8 KV cache", (0, 9), "center", "bottom"), 25: ("✗ FP8 weights, 2×TP4", (8, 9), "right", "bottom"),
    }
    fig_, ax = S.new(3.2)
    fr = sorted([(x, y) for _, x, y, r in pts if r == "frontier"])
    ax.plot([p[0] for p in fr], [p[1] for p in fr], color=BLUE, linewidth=1.3, drawstyle="steps-post", zorder=3)
    pareto_points(ax, pts, labels)
    ax.set_xlim(4.3, 20.8); ax.set_ylim(83.6, 110.5)
    for i in (16, 14):
        ax.plot([E[i]["ttft"]], [84.25], marker="v", markersize=6.5, color=GRAY, markeredgecolor=SURFACE, linestyle="none",
                zorder=5)
    ax.annotate("▼ below the scale: CUDA graphs off (10.5 s, 10 tokens/s) and Triton attention (16.6 s, 54 tokens/s)",
                (4.6, 85.5), ha="left", va="center", fontsize=FS - 0.8, color=INK2)
    ax.set_yticks([85, 90, 95, 100, 105, 110])
    ax.annotate("better", (4.75, 109.6), xytext=(24, -14), textcoords="offset points", ha="left", va="top",
                fontsize=FS - 0.5, color=INK2, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, mutation_scale=8))
    ax.set_xlabel("Time to first token, 128K prompt (s)"); ax.set_ylabel("Decode speed (output tokens per second)")
    S.grid(ax, "y")
    pareto_legend(ax, "upper right", bbox_to_anchor=(1.0, 0.7))
    S.finalize(fig_, out("fig_pareto_ttft_decode"))


@fig("pareto_accuracy")
def pareto_accuracy():
    low = {24, 25, 26}                       # runs that changed the precision of the weights
    ids = [11, 28, 12, 21, 19, 2, 14, 27, 16, 24, 26, 25]
    fig_, ax = S.new(3.0)
    ax.set_xscale("log")
    ax.set_xlim(6.3, 23.5); ax.set_ylim(0.944, 1.0135)
    ax.axhspan(0.944, 0.99, color="#fbe9e9", linewidth=0, zorder=1)
    for i in ids:
        y = 1.0 if i == 2 else E[i]["worst"][0]
        S.dot(ax, E[i]["e2e"], y, color=ORANGE if i in low else BLUE)
    n16 = len([i for i in ids if i not in low])
    ax.annotate(f"All {n16} runs with 16-bit weights:\nevery category stays at 1.000", (6.45, 1.0), xytext=(0, 9),
                textcoords="offset points", ha="left", va="bottom", fontsize=FS - 0.3, linespacing=1.25)
    ax.annotate("tuned (TP8-16K): 7.23 s", (E[21]["e2e"], 1.0), xytext=(-2, -8), textcoords="offset points",
                ha="left", va="top", fontsize=FS - 0.5, color=INK2)
    ax.annotate("FP8 weights, text layers: 0.996", (E[24]["e2e"], E[24]["worst"][0]), xytext=(9, -1),
                textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    ax.annotate("FP8 weights on two 4-GPU replicas: 0.984 (QA)", (E[25]["e2e"], E[25]["worst"][0]), xytext=(-9, 0),
                textcoords="offset points", ha="right", va="center", fontsize=FS - 0.3)
    ax.annotate("Int4 weights: 0.953 (QA)", (E[26]["e2e"], E[26]["worst"][0]), xytext=(9, 0),
                textcoords="offset points", ha="left", va="center", fontsize=FS - 0.3)
    S.refline(ax, 0.99, None, axis="y")
    ax.annotate("shaded: below the accuracy check of 0.99", (6.45, 0.9735), ha="left", va="center",
                fontsize=FS - 0.8, color=INK2)
    ax.xaxis.set_major_locator(FixedLocator([7, 8, 10, 12, 15, 20])); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_major_locator(FixedLocator([0.95, 0.96, 0.97, 0.98, 0.99, 1.0]))
    ax.set_xlabel("Median request time, 128K prompt (s, log scale)")
    ax.set_ylabel("Lowest category score\n÷ reference score")
    S.grid(ax, "y")
    leg = ax.legend(handles=S.legend_handles([("16-bit weights (BF16)", BLUE, "dot"),
                                              ("Lower-precision weights (FP8 or Int4)", ORANGE, "dot")]),
                    loc="lower right", bbox_to_anchor=(1.0, 0.02))
    leg.get_frame().set_facecolor("#fbe9e9")
    S.finalize(fig_, out("fig_pareto_accuracy"))


@fig("pareto_capacity")
def pareto_capacity():
    cap = dict(D.KV_CAPACITY)
    ids = [11, 28, 21, 2, 24, 27, 26]
    cs = [cap["TP4×PP2 layout"], cap["KV offload to CPU"], cap["TP8-16K"], cap["TP8-2K"], cap["FP8 weights"],
          cap["FP8 KV cache"], cap["Int4 weights"]]
    pts = roles(ids, [E[i]["e2e"] for i in ids], cs, fails={26}, ref=2)
    labels = {11: ("TP4×PP2: 144,704", (2, -15), "left", "center"),
              21: ("TP8-16K: 338,250  (KV offload: 336,559)", (5, 10), "left", "center"),
              2: ("TP8-2K: 284,130", (8, -13), "left", "center"),
              24: ("FP8 weights, text layers: 1,581,320", (9, 0), "left", "center"),
              27: ("FP8 KV cache: 824,180", (9, 0), "left", "center"),
              26: ("✗ Int4 weights: 2,168,748", (9, 0), "left", "center")}
    fig_, ax = S.new(2.9)
    ax.set_yscale("log")
    fr = sorted([(x, y) for _, x, y, r in pts if r == "frontier"])
    ax.plot([p[0] for p in fr], [p[1] for p in fr], color=BLUE, linewidth=1.3, drawstyle="steps-post", zorder=3)
    pareto_points(ax, pts, labels)
    ax.set_xlim(6, 17.5); ax.set_ylim(8.2e4, 3.6e6)
    S.refline(ax, 262144, "one 256K prompt", axis="y", pos=17.5, ha="right", va="bottom", dx=-2, dy=2)
    S.refline(ax, 131072, "one 128K prompt", axis="y", pos=17.5, ha="right", va="bottom", dx=-2, dy=2)
    ax.yaxis.set_major_locator(FixedLocator([1e5, 2e5, 5e5, 1e6, 2e6])); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1e6:g}M" if v >= 1e6 else f"{int(v / 1e3)}K"))
    ax.set_xlabel("Median request time, 128K prompt (s)")
    ax.set_ylabel("Cache capacity (tokens, log scale)")
    S.grid(ax, "y")
    pareto_legend(ax, "upper left", bbox_to_anchor=(0.0, 1.0))
    S.finalize(fig_, out("fig_pareto_capacity"))


@fig("gpu_hours")
def gpu_hours():
    rows = [(11, "TP4×PP2 layout"), (12, "Expert parallel"), (28, "KV offload to CPU"), (21, "TP8-16K"),
            (13, "Two nodes, two replicas"), (19, "SGLang, 4K chunks"), (25, "FP8 weights, 2×TP4  ✗"),
            (26, "Int4 weights  ✗"), (15, "Tuned MoE kernel"), (2, "TP8-2K (reference)"), (22, "Queue depth 4"),
            (24, "FP8 weights, text layers"), (27, "FP8 KV cache")]
    fig_, ax = S.new(3.4)
    pos = S.cats(ax, [r[1] for r in rows], pad=0.7)
    for p, (i, _) in zip(pos, rows):
        v = E[i]["gpuh"]
        S.hbar(ax, p, v, color=GRAY if i == 2 else BLUE, thick=9.5)
        S.tip(ax, v, p, f"{v:.1f}")
    ax.set_xlim(0, 37.5)
    ax.set_xlabel("GPU-hours per 1,000 requests with 128K prompts (lower is cheaper)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_gpu_hours"))


# =============================================================================
# 11. The fit grid
# =============================================================================
@fig("fit_grid")
def fit_grid():
    F = D.FIT_GRID
    style = {"M": (BLUE_DK, "white", "Measured"), "E": (BLUE_WASH, INK, "Estimate: fits (not run)"),
             "Q": (ORANGE_WASH, INK, "Estimate: Int4 only (not run)"), "N": (GRAY_LT, INK, "Does not fit")}
    fig_, ax = plt.subplots(figsize=(S.W, 3.0), layout="constrained")
    ax._rbars = []
    nr, nc = len(F["models"]), len(F["hardware"])
    ax.set_xlim(0, nc); ax.set_ylim(nr, -0.42)
    ax.axis("off")
    for j, h in enumerate(F["hardware"]):
        ax.text(j + 0.5, -0.12, h, ha="center", va="center", fontsize=FS, fontweight="medium", color=INK)
    for i, m in enumerate(F["models"]):
        ax.text(-0.04, i + 0.5, m, ha="right", va="center", fontsize=FS, color=INK)
        for j in range(nc):
            code, txt = F["cells"][i][j]
            bg, fg, word = style[code]
            ax.add_patch(plt.Rectangle((j + 0.03, i + 0.07), 0.94, 0.86, facecolor=bg, edgecolor="none"))
            ax.text(j + 0.5, i + 0.36, word, ha="center", va="center", fontsize=FS - 0.3, color=fg, fontweight="medium")
            ax.text(j + 0.5, i + 0.67, txt, ha="center", va="center", fontsize=FS - 0.8, color=fg)
    S.finalize(fig_, out("fig_fit_grid"))


# =============================================================================
# Appendix figures
# =============================================================================
@fig("per_task_speedup")
def per_task_speedup():
    rows = sorted(D.PER_TASK, key=lambda r: -r[5])
    fig_, ax = S.new(3.2)
    pos = S.cats(ax, [f"{r[0]}  ({r[1]} vs {r[2]} items)" for r in rows], pad=0.65)
    for p, r in zip(pos, rows):
        S.hbar(ax, p, r[5], color=BLUE)
        ci_whisker(ax, r[6], r[7], p)
        S.tip(ax, max(r[7], D.OPERATIONAL["speedup"]), p, f"{r[5]:.2f}×   {r[3]:.0f} → {r[4]:.0f} s", dx=6)
    ax.set_xlim(0, 9.6); ax.set_xticks([0, 1, 2, 3, 4, 5, 6])
    S.refline(ax, D.OPERATIONAL["speedup"], "all tasks, task-stratified: 4.20×", axis="x", pos=-0.65, dy=1)
    ax.set_xlabel("Ratio of median item times, HF layer split / HF pipeline, with 95% interval")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_per_task_speedup"))


@fig("per_task_score")
def per_task_score():
    rows = D.PER_TASK
    fig_, ax = S.new(3.2)
    labs = [r[0] for r in rows] + ["All nine tasks"]
    pos = S.cats(ax, labs, pad=0.65)
    vals = [(r[8] * 100, r[9] * 100, r[10] * 100) for r in rows] + [(1.19, -2.42, 4.73)]
    ax.axvline(0, color=INK2, linewidth=0.9, zorder=2.5)
    for p, (v, lo, hi) in zip(pos, vals):
        if hi > lo:
            ci_whisker(ax, lo, hi, p)
        S.dot(ax, v, p, color=BLUE)
        ax.annotate(f"{v:+.1f}  [{lo:+.1f}, {hi:+.1f}]", (38, p), ha="left", va="center", fontsize=FS - 0.3)
    ax.set_xlim(-20, 60); ax.set_xticks([-20, -10, 0, 10, 20, 30])
    ax.set_xlabel("Score, HF pipeline minus HF layer split (points), items resampled whole")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_per_task_score"))


@fig("scout_prefill")
def scout_prefill():
    Sc = D.SCOUT
    rows = [("HF layer split", Sc["baseline"], "54.99 s", GRAY),
            ("HF pipeline, first port", Sc["first_port"], "17.47 s    3.16×    same answers on 2 of 2, tokens not identical", BLUE),
            ("HF pipeline, model's own\nrotary-position setup", Sc["fixed"], "13.17 s    4.18×    identical on 2 of 2†", BLUE)]
    fig_, ax = S.new(2.0)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.65)
    for p, (_, v, lab, c) in zip(pos, rows):
        S.hbar(ax, p, v, color=c); S.tip(ax, v, p, lab)
    ax.set_xlim(0, 96); ax.set_xticks([0, 20, 40, 60])
    ax.set_xlabel("Prefill time, Llama-4-Scout (s)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_scout_prefill"))


@fig("all_times")
def all_times():
    ids = [1, 3, 4, 22, 25, 16, 27, 14, 24, 2, 17, 15, 26, 19, 21, 13, 29, 20, 12, 28, 11]
    nm = {1: "HF layer split", 3: "HF pipeline, no CPU fixes†", 4: "HF pipeline", 22: "Queue depth 4",
          25: "FP8 weights, 2×TP4", 16: "Triton attention", 27: "FP8 KV cache", 14: "CUDA graphs off",
          24: "FP8 weights, text layers", 2: "TP8-2K (reference)", 17: "torch.compile off", 15: "Tuned MoE kernel",
          26: "Int4 weights (GPTQ)", 19: "SGLang, 4K chunks", 21: "TP8-16K", 13: "Two nodes, two replicas",
          29: "TP8-16K, 1,008-item run", 20: "16K chunk, screening run", 12: "Expert parallel",
          28: "KV offload to CPU", 11: "TP4×PP2 layout"}
    ids = sorted(ids, key=lambda i: -E[i]["e2e"])
    fig_, ax = S.new(4.9)
    ax.set_xscale("log")
    pos = S.cats(ax, [nm[i] for i in ids], pad=0.7)
    ax.set_xlim(5, 260)
    for p, i in zip(pos, ids):
        v = E[i]["e2e"]
        ax.plot([5, v], [p, p], color=AXISC, linewidth=0.9, zorder=2)
        S.dot(ax, v, p, color=GRAY if i in (1, 2) else BLUE, size=5.4)
        S.tip(ax, v, p, f"{v:.2f} s", dx=7)
    ax.xaxis.set_major_locator(FixedLocator([5, 10, 20, 50, 100])); ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Median request time, 128K prompt (s, log scale)")
    S.grid(ax, "x")
    S.finalize(fig_, out("fig_all_times"))


@fig("roof_share")
def roof_share():
    rows = D.ROOF_SHARE
    fig_, ax = S.new(2.45)
    pos = S.cats(ax, [r[0] for r in rows], pad=0.65)
    off = 0.19
    for p, (_, a, b) in zip(pos, rows):
        S.hbar(ax, p - off, a, color=BLUE, thick=9.5); S.hbar(ax, p + off, b, color=ORANGE, thick=9.5)
        S.tip(ax, a, p - off, f"{a:g}%"); S.tip(ax, b, p + off, f"{b:g}%")
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of what eight A100s allow (%), attention work and cache reads counted†")
    S.grid(ax, "x")
    ax.legend(handles=S.legend_handles([("Prefill: share of peak compute", BLUE), ("Decode: share of memory bandwidth", ORANGE)]),
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, columnspacing=1.2)
    S.finalize(fig_, out("fig_roof_share"))


import schematics
schematics.register(fig, out)


if __name__ == "__main__":
    want = sys.argv[1:]
    for name, fn in FIGS.items():
        if not want or any(w in name for w in want):
            fn(); print("drew", name)
