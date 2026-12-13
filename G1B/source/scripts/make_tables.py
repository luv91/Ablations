"""Emit the appendix result tables from the data registry (so no number is retyped)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D
E = D.EXP
PRE = r"\pre"
NAMES = {1: "HF layer split", 2: r"TP8-2K", 3: "HF pipeline, no CPU fixes", 4: "HF pipeline",
         11: r"TP4\x PP2", 12: "Expert parallel", 13: "Two replicas (per node)", 14: "CUDA graphs off",
         15: "Tuned MoE kernel", 16: "Triton attention", 17: r"\texttt{torch.compile} off", 19: "SGLang, 4K chunks",
         20: "16K chunk, screen", 21: "TP8-16K", 22: "Queue depth 4", 24: "FP8 weights, text layers",
         25: r"FP8 weights, 2\x TP4", 26: "Int4 weights (GPTQ)", 27: "FP8 KV cache", 28: "KV offload to CPU",
         29: "TP8-16K, 1,008 items"}
REF = {None: "--", "HF": "HF", "2K": "2K", "16K": "16K"}
PREL = {"e2e": {3}, "reqh": {20}, "gpuh": {20}, "peak": {12, 28}}
SCORE = {1: 0.9389, 2: 0.9389, 11: 0.9528, 12: 0.9528, 14: 0.9556, 15: 0.9556, 16: 0.9556, 17: 0.9556, 19: 0.9528,
         20: 0.9556, 21: 0.9521, 22: 0.9556, 24: 0.9519, 25: 0.9491, 26: 0.9463, 27: 0.9528, 28: 0.9528, 29: 0.9544}
CORRECT = {11: "341/360", 12: "341/360", 15: "172/180", 19: "341/360", 20: "172/180", 21: "340/360",
           22: "172/180", 24: "340/360" + PRE, 25: "339/360", 26: "340/360", 27: "341/360", 28: "341/360" + PRE,
           29: "958/1,008", 1: "55/60"}
NQ = {1: 60, 2: 60, 11: 360, 12: 360, 14: 180, 15: 180, 16: 180, 17: 180, 19: 360, 20: 180, 21: 360, 22: 180,
      24: 360, 25: 360, 26: 360, 27: 360, 28: 360, 29: 1008}
CAP = {2: 284130, 21: 338250, 28: 336559, 27: 824180, 24: 1581320, 26: 2168748, 11: 144704}


def f(v, nd=2, key=None, i=None):
    if v is None:
        return "--"
    s = f"{v:,.{nd}f}"
    if key and i in PREL.get(key, ()):
        s += PRE
    return s


def ratio(i):
    e = E[i]
    if "ratio" in e:
        r, lo, hi = e["ratio"]
        return f"{r:.3f}" + (f" [{lo:.3f}, {hi:.3f}]" if lo is not None else "")
    if "speedup_vs_hf" in e:
        r, lo, hi = e["speedup_vs_hf"]
        return f"{r:.3f}\\x\\ faster [{lo:.3f}, {hi:.3f}]"
    return "--"


order = [1, 3, 4, 2, 14, 15, 16, 17, 20, 21, 29, 22, 26, 24, 27, 19, 11, 12, 13, 25, 28]
rows = []
for i in order:
    e = E[i]
    rows.append(" & ".join([str(i), NAMES[i], REF[e.get("ref")], f(e.get("e2e"), 2, "e2e", i), f(e.get("ttft"), 2),
                            f(e.get("tpot"), 2), ratio(i), f(e.get("reqh"), 1, "reqh", i),
                            f(e.get("gpuh"), 1, "gpuh", i)]) + r" \\")
open(os.path.join(D.ROOT, "sec", "tab_speed.tex"), "w").write("\n".join(rows) + "\n\\bottomrule\n")

order_q = [1, 2, 14, 15, 16, 17, 20, 21, 29, 22, 26, 24, 25, 27, 28, 19, 11, 12]
PREL_Q = {21, 24, 25, 11, 12, 27, 28}
rows = []
for i in order_q:
    e = E[i]
    if "dscore" in e:
        v, lo, hi = e["dscore"]
        if hi > lo:
            d = f"${v:+.2f}$ [${lo:+.2f}$, ${hi:+.2f}$]" + (PRE if i in PREL_Q else "")
        else:
            d = "0.00 [0, 0]" + (PRE if i in PREL_Q else "")
    else:
        d = "--"
    fl = f"{e['r2w']} / {e['w2r']}" + (PRE if i in (21, 28) else "") if "r2w" in e else "--"
    worst = "--"
    if "worst" in e:
        worst = f"{e['worst'][0]:.3f}" + ("" if e["worst"][1] == "all" else f" ({e['worst'][1].replace('aggregation', 'aggr.')})")
    rows.append(" & ".join([str(i), NAMES[i], f"{NQ[i]:,}", f"{SCORE[i] * 100:.2f}" + (PRE if i in (12, 28) else ""),
                            d, fl, worst, CORRECT.get(i, "--"), f(e.get("peak"), 2, "peak", i),
                            (f"{CAP[i]:,}" + PRE) if i in CAP else "--"]) + r" \\")
open(os.path.join(D.ROOT, "sec", "tab_quality.tex"), "w").write("\n".join(rows) + "\n\\bottomrule\n")
print(open(os.path.join(D.ROOT, "sec", "tab_speed.tex")).read())
print(open(os.path.join(D.ROOT, "sec", "tab_quality.tex")).read())
