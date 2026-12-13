"""
Data registry for the paper figures.

Every number here is transcribed from the two source documents supplied with the
study (the 30-page paper and the 37-page figure-and-table companion), with one
exception: the per-GPU timeline, which is parsed from the companion's tables into
data/hf_pipeline_trace.json. Nothing in this file is simulated.

Marks used in comments:
  [p]  preliminary in the source record (shown with a dagger in the paper)
  [d]  derived in the source from measured values by a stated formula
  [e]  estimated in the source from a memory model (not run)
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ----------------------------------------------------------------------------
# Hardware and model constants
# ----------------------------------------------------------------------------
GPU_MEM_GIB = 40.0            # A100-SXM 40GB
GPU_BUDGET_GIB = 39.5         # usable per-GPU planning budget in the record [p]
PEAK_TFLOPS = 312.0           # A100 dense BF16 tensor-core peak, per GPU
BW_TBS = 1.555                # A100-40GB HBM2 bandwidth, TB/s per GPU
N_GPU = 8

N_TOTAL = 122e9               # nominal total parameters
N_ACTIVE = 10e9               # nominal active parameters per token
CKPT_BYTES = 250_173_007_840  # public BF16 checkpoint tensor index (232.99 GiB)
L_TOTAL, L_ATTN = 48, 12      # layers; layers with full attention
H_KV, D_HEAD = 2, 256         # KV heads and head width
VOCAB = 248_320
PROMPT_TOKENS_128K = 130_352  # median prompt length of the paired timing workload
GIB = 2 ** 30

# ----------------------------------------------------------------------------
# Experiments (IDs as in the source record)
# time ratio = candidate / reference, median of per-item ratios, 95% bootstrap CI
# ----------------------------------------------------------------------------
EXP = {
    1:  dict(name="HF layer split", long="HF device_map baseline", ref=None,
             e2e=105.89, ttft=96.47, tpot=341.6, toks=2.928, reqh=33.91, gpuh=235.9, peak=36.63),
    2:  dict(name="TP8-2K", long="vLLM TP8, 2K chunks", ref="HF",
             e2e=11.05, ttft=10.60, tpot=9.886, toks=101.2, reqh=328.8, gpuh=24.33, peak=37.50,
             speedup_vs_hf=(9.767, 9.546, 9.785)),
    3:  dict(name="HF pipeline, no fixes", ref="HF", e2e=44.76, reqh=71.86, gpuh=111.3,
             speedup_vs_hf=(2.328, 2.256, 2.406)),
    4:  dict(name="HF pipeline", long="HF pipeline + two host fixes", ref="HF",
             e2e=43.76, ttft=33.74, reqh=75.39, gpuh=106.1,
             speedup_vs_hf=(2.365, 2.293, 2.440), speedup_wall=(2.223, 2.157, 2.293)),
    11: dict(name="TP4×PP2", ref="16K", e2e=6.888, ttft=6.388, tpot=11.01, toks=90.79,
             ratio=(0.950, 0.942, 0.952), reqh=534.5, gpuh=14.97, peak=37.75,
             r2w=0, w2r=1, worst=(1.000, "all"), correct=341, n=360, dscore=(0.06944, 0.0, 0.2083)),
    12: dict(name="Expert parallel", ref="16K", e2e=7.160, ttft=6.641, tpot=11.01, toks=90.83,
             ratio=(0.985, 0.972, 0.989), reqh=514.7, gpuh=15.54, peak=37.48,
             r2w=0, w2r=1, worst=(1.000, "all"), correct=341, n=360, dscore=(0.06944, 0.0, 0.2083)),
    13: dict(name="2 replicas", long="2 nodes, 2 replicas", ref="16K", e2e=7.221,
             ratio=(0.999, None, None), reqh=477.8, gpuh=16.74),
    14: dict(name="CUDA graphs off", ref="2K", e2e=14.33, ttft=10.45, tpot=96.95, toks=10.31,
             ratio=(1.349, 1.092, 1.448), r2w=0, w2r=0, worst=(1.000, "all"), n=180, dscore=(0.0, 0.0, 0.0)),
    15: dict(name="Tuned MoE kernel", ref="2K", e2e=10.66, ttft=10.12, tpot=10.06, toks=99.42,
             ratio=(0.959, 0.943, 1.002), reqh=339.2, gpuh=23.58, peak=37.51,
             r2w=0, w2r=0, worst=(1.000, "all"), n=180),
    16: dict(name="Triton attention", ref="2K", e2e=17.35, ttft=16.62, tpot=18.58, toks=53.81,
             ratio=(1.575, 1.569, 1.579), r2w=0, w2r=0, worst=(1.000, "all"), n=180, dscore=(0.0, 0.0, 0.0)),
    17: dict(name="torch.compile off", ref="2K", e2e=10.81, ttft=10.62, tpot=9.874, toks=101.3,
             ratio=(1.004, 0.996, 1.010), r2w=0, w2r=0, worst=(1.000, "all"), n=180, dscore=(0.0, 0.0, 0.0)),
    19: dict(name="SGLang, 4K chunks", ref="16K", e2e=8.590, ttft=8.147, tpot=9.798, toks=102.1,
             ratio=(1.183, 1.179, 1.189), reqh=414.3, gpuh=19.31, peak=38.05,
             r2w=0, w2r=1, worst=(1.000, "all"), correct=341, n=360),
    20: dict(name="16K chunk (screen)", ref="2K", e2e=7.205, ttft=6.784, reqh=509.2, gpuh=15.71, peak=37.86,
             r2w=0, w2r=0, n=180),
    21: dict(name="TP8-16K", long="vLLM TP8, 16K chunks", ref="2K",
             e2e=7.232, ttft=6.808, tpot=9.848, toks=101.5,
             ratio=(0.655, 0.648, 0.659), reqh=507.4, gpuh=15.77, peak=37.86,
             r2w=0, w2r=0, worst=(1.000, "all"), correct=340, n=360, dscore=(0.0, 0.0, 0.0),
             speedup_vs_hf=(14.894, 14.805, 14.917)),
    22: dict(name="Queue depth 4", ref="2K", e2e=44.57, ttft=38.76, tpot=158.9,
             reqh=321.0, gpuh=24.92, peak=37.51, r2w=0, w2r=0, n=180),
    24: dict(name="FP8 weights (text layers)", ref="2K", e2e=11.85, ttft=11.40, tpot=11.18, toks=89.43,
             ratio=(1.083, 1.071, 1.112), reqh=307.2, gpuh=26.05, peak=39.04,
             r2w=1, w2r=1, worst=(0.996, "aggregation"), correct=340, n=360,
             dscore=(-0.02315, -0.2778, 0.2083)),
    25: dict(name="FP8 weights, 2×TP4", ref="16K", e2e=19.87, ttft=19.35, tpot=11.22, toks=89.16,
             ratio=(2.744, 2.729, 2.799), reqh=371.0, gpuh=21.56,
             r2w=2, w2r=1, worst=(0.984, "QA"), correct=339, n=360,
             dscore=(-0.3009, -0.9722, 0.1389)),
    26: dict(name="Int4 weights (GPTQ)", ref="2K", e2e=9.794, ttft=9.566, tpot=9.943, toks=100.6,
             ratio=(0.905, 0.899, 0.909), reqh=368.1, gpuh=21.73, peak=37.53,
             r2w=3, w2r=3, worst=(0.953, "QA"), correct=340, n=360,
             dscore=(-0.5787, -1.597, 0.2546)),
    27: dict(name="FP8 KV cache", ref="2K", e2e=14.91, ttft=14.51, tpot=9.426, toks=106.1,
             ratio=(1.355, 1.345, 1.365), reqh=242.3, gpuh=33.02, peak=37.49,
             r2w=0, w2r=1, worst=(1.000, "all"), correct=341, n=360, dscore=(0.06944, 0.0, 0.2083)),
    28: dict(name="KV offload to CPU", ref="16K", e2e=7.144, ttft=6.828, tpot=10.36, toks=96.5,
             ratio=(1.004, 1.004, 1.006), reqh=507.7, gpuh=15.76, peak=37.92,
             r2w=0, w2r=1, worst=(1.000, "all"), correct=341, n=360, dscore=(0.06944, 0.0, 0.2083)),
    29: dict(name="TP8-16K, 1,008 items", ref="2K", e2e=7.219, ttft=6.792, tpot=9.851, toks=101.5,
             ratio=(0.654, 0.646, 0.658), reqh=502.8, gpuh=15.91,
             r2w=0, w2r=3, worst=(1.000, "all"), correct=958, n=1008, dscore=(0.2976, 0.0, 0.6944)),
}

# ----------------------------------------------------------------------------
# Section "will it fit": memory
# ----------------------------------------------------------------------------
MEM_LEDGER = dict(weights=28.66, kv_pool=8.46, other=0.74, peak=37.86)       # GiB / GPU, TP8-16K [p]
KV_CAPACITY = [  # engine-reported cache tokens per node [p]
    ("TP4×PP2 layout", 144_704),
    ("TP8-2K", 284_130),
    ("KV offload to CPU", 336_559),
    ("TP8-16K", 338_250),
    ("FP8 KV cache", 824_180),
    ("FP8 weights", 1_581_320),
    ("Int4 weights", 2_168_748),
]
TP4PP2 = dict(kv_per_gpu=0.88, kv_needed_256k=1.56, max_len=135_168)          # GiB [p]
PEAK_GIB = [  # peak GiB per GPU, per experiment
    ("HF layer split", 36.63), ("TP8-2K", 37.50), ("TP4×PP2", 37.75), ("Expert parallel", 37.48),
    ("Tuned MoE kernel", 37.51), ("SGLang, 4K chunks", 38.05), ("TP8-16K", 37.86),
    ("Queue depth 4", 37.51), ("FP8 weights (text layers)", 39.04), ("Int4 weights (GPTQ)", 37.53),
    ("FP8 KV cache", 37.49), ("KV offload to CPU", 37.92),
]
INT4_GIB_EST = 65.0   # source estimate of the Int4 checkpoint footprint [e]

# ----------------------------------------------------------------------------
# Section "where the time goes"
# ----------------------------------------------------------------------------
PHASE_SPLIT = [  # (label, prefill s, decode + rest s)
    ("HF layer split", 96.5, 9.42),
    ("HF pipeline", 33.7, 10.0),
    ("TP8-2K", 10.6, 0.44),
    ("TP8-16K", 6.81, 0.42),
]
OPERATIONAL_32K = dict(total=333.8, decode=297.9, steps=1845, step_ms=161.0)   # one 32K item, 17 settings [p]
PROFILE = {
    "HF layer split": dict(window=27.97, kernel=12.175, nccl=0.0, compute=12.175, gpu_equiv=0.435,
                           smi=5.5, share=(4.9, 6.4),
                           gaps=[0.3, 13.2, 2.3, 32.7, 154.7], n_launch_gaps=483_475,
                           mix=[38.6, 29.0, 26.0, 3.4, 1.2]),
    "HF pipeline": dict(window=(44.5, 58.0), kernel=380.509, nccl=368.2, compute=12.324, gpu_equiv=0.243,
                        smi=91.4, share=(2.5, 4.0),
                        gaps=[0.3, 12.6, 1.7, 0.2, 2.1], n_launch_gaps=497_844,
                        mix=[38.1, 28.8, 27.2, 3.3, 1.1]),
}
GAP_BUCKETS = ["< 10 µs", "10–100 µs", "0.1–1 ms", "1–10 ms", "≥ 10 ms"]
MIX_LABELS = ["Matrix multiply", "Attention", "Norm and elementwise", "Linear attention", "MoE routing"]
DECODE_LADDER = [  # (label, ms, definition)
    ("HF layer split, 128K", 342.0, "per output token"),
    ("HF layer split, 32K", 161.0, "per forward pass"),
    ("vLLM, CUDA graphs off", 97.0, "per output token"),
    ("HF pipeline, 8 sequences\ndecoded together", 54.0, "per forward pass"),
    ("+ next token chosen on the last GPU", 19.5, "per decode step"),
    ("vLLM TP8-16K", 9.8, "per output token"),
]
HOST_FIXES = dict(argmax_cpu_ms=12.7, argmax_gpu_ms=0.011, step_before=31.1, step_after=19.5,
                  gc_before=103.0, gc_after=63.0, inflight8=2.99, inflight17=1.003)

# ----------------------------------------------------------------------------
# Parallelism (host-timed traces, 60 HF-pipeline items at 128K) [p]
# ----------------------------------------------------------------------------
BUSY_PHASE = dict(prefill=dict(busy=36.9, comm=0.03, idle=63.1, bound=53.3),
                  decode=dict(busy=12.2, comm=0.41, idle=87.4, bound=12.5))
BUSY_GPU = dict(prefill=[43.8, 42.7, 27.0, 42.7, 27.6, 42.9, 26.2, 42.1],
                decode=[12.1, 11.7, 11.8, 12.1, 11.8, 12.3, 12.3, 13.1],
                attn_layers=[1, 2, 1, 2, 1, 2, 1, 2])
PIPE_PREFILL_SPEEDUP = 2.84
PIPE_DECODE_SPEEDUP = 1.07

def load_trace():
    with open(os.path.join(ROOT, "data", "hf_pipeline_trace.json")) as f:
        return json.load(f)

# ----------------------------------------------------------------------------
# Chunk size and roofline
# ----------------------------------------------------------------------------
CHUNK_SWEEP = [  # (label, tokens, TTFT s, e2e s)
    ("2K", 2048, 10.60, 11.05), ("4K", 4096, 8.30, 8.68), ("8K", 8192, 7.10, 7.47), ("16K", 16384, 6.784, 7.205),
]
ROOFLINE_POINTS = [  # (label, intensity FLOP/byte, achieved TFLOP/s lower bound, phase) [d]
    ("HF layer split", 1343, 27.0, "prefill"),
    ("HF pipeline", 1343, 77.3, "prefill"),
    ("TP8-2K", 168, 245.9, "prefill"),
    ("TP8-16K", 1343, 382.9, "prefill"),
    ("HF layer split", 1.0, 0.12, "decode"),
    ("vLLM, CUDA graphs off", 1.0, 0.21, "decode"),
    ("TP8-16K", 1.0, 2.03, "decode"),
]
ROOF_SHARE = [  # attention FLOPs and KV bytes counted [p]: (label, prefill % compute roof, decode % bandwidth roof)
    ("HF layer split", 2.3, 0.5), ("HF pipeline", 6.6, 0.6), ("TP8-16K", 32.5, 25.4),
]

# ----------------------------------------------------------------------------
# Context length and sparse attention
# ----------------------------------------------------------------------------
CONTEXT_SWEEP = dict(tokens=[32, 64, 128, 256], tp8_16k=[1.32, 2.90, 6.98, 19.83],
                     hf_tokens=[64, 128], hf=[41.1, 105.9])
SPARSE_N = {"32K": 80, "128K": 40, "256K": 80}
SPARSE = [  # score minus dense, percentage points; None = not run
    ("Oracle page selection", 0.00, 0.00, 0.00),
    ("Oracle token selection", 0.00, 0.00, None),
    ("ShadowKV", 0.00, 0.00, 0.00),
    ("Twilight", 0.00, 0.00, 0.00),
    ("Quest", -1.25, 0.00, 0.00),
    ("RocketKV", -1.25, 0.00, 0.00),
    ("SnapKV", -2.50, 0.00, 0.00),
    ("Quest, fused kernel", -3.75, 0.00, 0.00),
    ("Quest, two-level pages", -6.25, -2.50, -5.00),
    ("Quest, fixed 1,024-token budget", -1.25, -7.50, -22.50),
    ("StreamingLLM", -100.0, -100.0, -97.5),
    ("H2O", -100.0, -100.0, -100.0),
    ("Random pages", -100.0, -100.0, None),
]
QUEST_FIXED_CI_256K = (-31.25, -15.00)

# ----------------------------------------------------------------------------
# Operational 32K run: per task (items baseline, items pipeline, median s base, median s pipe,
# speedup, lo, hi, score diff, lo, hi)
# ----------------------------------------------------------------------------
PER_TASK = [
    ("Common-words extraction", 14, 26, 267.9, 59.4, 4.51, 4.43, 4.86, 0.004, -0.013, 0.021),
    ("Frequent-words extraction", 14, 26, 174.7, 41.9, 4.17, 3.60, 4.40, 0.015, -0.005, 0.038),
    ("Needle, multiple keys", 27, 13, 191.4, 51.5, 3.71, 3.50, 3.96, 0.017, -0.014, 0.048),
    ("Needle, multiple queries", 15, 25, 307.6, 63.0, 4.88, 4.61, 5.13, -0.005, -0.014, 0.004),
    ("Needle, multiple values", 26, 14, 407.6, 69.0, 5.91, 5.18, 6.47, -0.009, -0.026, 0.005),
    ("Needle, single", 27, 13, 296.4, 62.0, 4.78, 4.43, 5.10, 0.000, 0.000, 0.000),
    ("QA, single-hop", 14, 26, 124.5, 35.7, 3.49, 3.35, 3.70, 0.003, -0.133, 0.151),
    ("QA, multi-hop", 14, 26, 125.0, 34.5, 3.62, 3.44, 3.81, 0.085, -0.168, 0.333),
    ("Variable tracking", 14, 26, 153.4, 38.7, 3.96, 3.91, 4.08, 0.007, 0.000, 0.015),
]
OPERATIONAL = dict(n_base=165, n_pipe=195, med_base=256.8, med_pipe=49.0, speedup=4.2017,
                   lo=3.487, hi=5.905, dscore=0.0119, dlo=-0.0242, dhi=0.0473)
SCOUT = dict(baseline=54.99, first_port=17.47, fixed=13.17)

# ----------------------------------------------------------------------------
# Replicas, queue depth
# ----------------------------------------------------------------------------
REPLICAS = dict(one_node=507.4, two_nodes=955.6, one_node_full_check=502.8)

# ----------------------------------------------------------------------------
# Hardware x model fit grid (source memory table; estimates unless "measured")
# verdict codes: M measured, E fits by the memory estimate (not run),
#                Q fits only with Int4 by the estimate (not run), N does not fit
# ----------------------------------------------------------------------------
FIT_GRID = {
    "models": ["Qwen3.5-9B", "Qwen4-35B-A3B", "Llama-4-Scout (109B)", "Qwen3.5-122B-A10B", "Nemotron-3-Super-120B"],
    "hardware": ["1 GPU (40 GB)", "1 node (8 GPUs)", "2 nodes (16 GPUs)"],
    "cells": [
        [("E", "29.0 GiB at 256K"), ("E", "7.3 GiB per GPU at 256K"), ("E", "two replicas")],
        [("Q", "about 30 GiB"), ("E", "18.8 GiB per GPU at 256K"), ("E", "two replicas")],
        [("N", "202 GiB; Int4 still 57 GiB"), ("M", "HF pipeline, prefill 4.18×"), ("E", "two replicas")],
        [("N", "233 GiB; Int4 still 65 GiB"), ("M", "7.23 s at 128K, 19.8 s at 256K"), ("M", "956 req/h, 1.88× one node")],
        [("N", "230 GiB; Int4 still 64 GiB"), ("E", "32.9 GiB per GPU at 256K"), ("E", "two replicas")],
    ],
}
