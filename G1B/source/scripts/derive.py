"""Derived quantities used in the text. Run: python3 scripts/derive.py
Writes derived.json and numbers.tex (LaTeX macros) so text and figures share one source."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

out = {}
GIB = D.GIB

# --- memory ------------------------------------------------------------------
out['w_nominal_gib'] = D.N_TOTAL * 2 / GIB
out['w_ckpt_gib'] = D.CKPT_BYTES / GIB
out['w_per_gpu_ckpt'] = out['w_ckpt_gib'] / 8
out['kv_bytes_per_tok'] = 2 * D.L_ATTN * D.H_KV * D.D_HEAD * 2
out['kv_kib_per_tok'] = out['kv_bytes_per_tok'] / 1024
out['kv_gib_256k'] = out['kv_bytes_per_tok'] * 262144 / GIB
out['kv_gib_128k'] = out['kv_bytes_per_tok'] * 131072 / GIB
cap16 = dict(D.KV_CAPACITY)['TP8-16K']
out['kappa_tp8_kib'] = D.MEM_LEDGER['kv_pool'] * GIB / cap16 / 1024
out['kappa_tp4pp2_kib'] = D.TP4PP2['kv_per_gpu'] * GIB / dict(D.KV_CAPACITY)['TP4×PP2 layout'] / 1024
out['kv_per_gpu_256k_tp8'] = out['kappa_tp8_kib'] * 1024 * 262144 / GIB
out['kv_per_gpu_128k_tp8'] = out['kappa_tp8_kib'] * 1024 * 131072 / GIB
out['cap_ratio_256k'] = cap16 / 262144
for name, cap in D.KV_CAPACITY:
    out['cap_vs_16k_' + name] = cap / cap16
out['cap_int4_vs_2k'] = dict(D.KV_CAPACITY)['Int4 weights'] / dict(D.KV_CAPACITY)['TP8-2K']
# minimum GPUs by precision: weights + reserve for one request <= budget
reserve_256 = out['kv_per_gpu_256k_tp8'] + D.MEM_LEDGER['other']
reserve_128 = out['kv_per_gpu_128k_tp8'] + D.MEM_LEDGER['other']
out['reserve_256'] = reserve_256; out['reserve_128'] = reserve_128
for lab, w in [('bf16', out['w_ckpt_gib']), ('b8', out['w_ckpt_gib'] / 2), ('b4', out['w_ckpt_gib'] / 4), ('int4est', D.INT4_GIB_EST)]:
    out[f'gmin_{lab}_256'] = w / (D.GPU_BUDGET_GIB - reserve_256)
    out[f'gmin_{lab}_128'] = w / (D.GPU_BUDGET_GIB - reserve_128)
    out[f'w_{lab}'] = w

# --- decode floor, roofline --------------------------------------------------
out['floor_1gpu_ms'] = 2 * D.N_ACTIVE / (D.BW_TBS * 1e12) * 1e3
out['floor_8gpu_ms'] = out['floor_1gpu_ms'] / 8
out['ridge'] = D.PEAK_TFLOPS / D.BW_TBS
out['act_frac'] = D.N_ACTIVE / D.N_TOTAL
out['chunk_ridge_tokens'] = out['ridge'] / out['act_frac']
for lab, c, *_ in D.CHUNK_SWEEP:
    out[f'intensity_{lab}'] = c * out['act_frac']
out['intensity_32K'] = 32768 * out['act_frac']
out['weight_stream_ms_per_chunk'] = D.CKPT_BYTES / (8 * D.BW_TBS * 1e12) * 1e3
out['roof8_tflops'] = 8 * D.PEAK_TFLOPS
out['share_lb_hf'] = 27.0 / out['roof8_tflops'] * 100
out['share_lb_16k'] = 382.9 / out['roof8_tflops'] * 100
out['share_lb_2k'] = 245.9 / out['roof8_tflops'] * 100
out['launch_gap_us'] = 13.2 / 483475 * 1e6
out['graphs_off_extra_ms'] = 96.95 - 9.886
out['graphs_off_decode_x'] = 96.95 / 9.886
out['fp8kv_over_triton'] = 1.355 / 1.575

# --- per-chunk model TTFT(c) = t_inf + o * T/c --------------------------------
T = D.PROMPT_TOKENS_128K
x = np.array([T / c for _, c, _, _ in D.CHUNK_SWEEP]); y = np.array([t for _, _, t, _ in D.CHUNK_SWEEP])
A = np.vstack([np.ones_like(x), x]).T
(t_inf, o), *_ = np.linalg.lstsq(A, y, rcond=None)
out['chunk_fit_tinf'] = float(t_inf); out['chunk_fit_o_ms'] = float(o * 1e3)
out['chunk_fit_pred'] = [float(t_inf + o * xi) for xi in x]
out['chunk_fit_resid_max'] = float(np.max(np.abs(y - (t_inf + o * x))))
out['chunk_fit_pred_32k'] = float(t_inf + o * T / 32768)
out['chunk_fit_gain_32k'] = float(y[-1] - out['chunk_fit_pred_32k'])
out['chunk_nchunks'] = [float(v) for v in x]
out['stream_share_of_o'] = out['weight_stream_ms_per_chunk'] / out['chunk_fit_o_ms']

# --- context scaling t(T) = a x + b x^2, x = T / 32K --------------------------
xc = np.array([1, 2, 4, 8.0]); yc = np.array(D.CONTEXT_SWEEP['tp8_16k'])
A = np.vstack([xc, xc ** 2]).T
(a, b), *_ = np.linalg.lstsq(A, yc, rcond=None)
out['ctx_a'] = float(a); out['ctx_b'] = float(b)
out['ctx_pred'] = [float(a * v + b * v * v) for v in xc]
out['ctx_resid_pct'] = [float((a * v + b * v * v - m) / m * 100) for v, m in zip(xc, yc)]
out['ctx_quad_share'] = [float(b * v * v / (a * v + b * v * v) * 100) for v in xc]
out['ctx_cross_tokens_k'] = float(a / b * 32)
out['ctx_doubling'] = [float(yc[i + 1] / yc[i]) for i in range(3)]
out['hf_doubling'] = 105.9 / 41.1

# --- pipeline -----------------------------------------------------------------
C = S = 8
out['pipe_bound'] = C * S / (C + S - 1)
out['pipe_busy_bound'] = C / (C + S - 1) * 100
out['pipe_frac_of_bound'] = D.PIPE_PREFILL_SPEEDUP / out['pipe_bound'] * 100
tr = D.load_trace()
dur = {g: [p['dur'] for p in tr['prefill'] if p['gpu'] == g] for g in range(8)}
out['stage_work'] = {g: float(sum(v)) for g, v in dur.items()}
out['stage_work_total'] = float(sum(sum(v) for v in dur.values()))
out['prefill_wall'] = tr['prefill_end']
out['overlap_speedup_item'] = out['stage_work_total'] / out['prefill_wall']
# critical path through stage s: first chunk reaches s, stage s runs all chunks, last chunk walks on
cp = {}
for s in range(8):
    cp[s] = sum(dur[j][0] for j in range(s)) + sum(dur[s]) + sum(dur[j][-1] for j in range(s + 1, 8))
out['critical_path'] = {s: float(v) for s, v in cp.items()}
out['critical_path_max'] = float(max(cp.values())); out['critical_stage'] = int(max(cp, key=cp.get))
out['critical_share'] = out['critical_path_max'] / out['prefill_wall'] * 100
out['equal_cost_wall'] = out['stage_work_total'] * (C + S - 1) / (C * S)
# slope of chunk time vs chunk index, by stage type
k = np.arange(1, 9)
def slope(g):
    p = np.polyfit(k, np.array(dur[g]), 1); return float(p[0]), float(p[1])
out['slope'] = {g: slope(g) for g in range(8)}
out['slope_2layer'] = float(np.mean([out['slope'][g][0] for g in (1, 3, 5, 7)]))
out['slope_1layer'] = float(np.mean([out['slope'][g][0] for g in (2, 4, 6)]))
out['slope_ratio'] = out['slope_2layer'] / out['slope_1layer']
out['work_2layer'] = float(np.mean([out['stage_work'][g] for g in (1, 3, 5, 7)]))
out['work_1layer'] = float(np.mean([out['stage_work'][g] for g in (2, 4, 6)]))
# decode staircase
dw = tr['decode_window']
g0 = sorted(r['start_win'] for r in dw if r['gpu'] == 0)
out['decode_period_ms'] = float(np.mean(np.diff(g0)) * 1e3)
out['decode_visit_ms'] = float(np.mean([r['dur'] for r in dw]) * 1e3)
out['decode_visit_sum_ms'] = float(sum(np.mean([r['dur'] for r in dw if r['gpu'] == g]) for g in range(8)) * 1e3)
out['decode_busy_pred'] = out['decode_visit_ms'] / out['decode_period_ms'] * 100

# --- E2E = TTFT + n * TPOT crossovers -----------------------------------------
def cross(a_id, b_id):
    A_, B_ = D.EXP[a_id], D.EXP[b_id]
    return (B_['ttft'] - A_['ttft']) / ((A_['tpot'] - B_['tpot']) * 1e-3)
out['n_cross_tp4pp2'] = cross(11, 21)     # TP4xPP2 faster below this many output tokens
out['n_cross_ep'] = cross(12, 21)
out['n_cross_fp8kv'] = (D.EXP[27]['ttft'] - D.EXP[2]['ttft']) / ((D.EXP[2]['tpot'] - D.EXP[27]['tpot']) * 1e-3)
out['tokens_measured_16k'] = (D.EXP[21]['e2e'] - D.EXP[21]['ttft']) / (D.EXP[21]['tpot'] * 1e-3)

# --- throughput / replicas / queue ---------------------------------------------
out['replica_scale'] = D.REPLICAS['two_nodes'] / D.REPLICAS['one_node']
out['replica_scale_fullcheck'] = D.REPLICAS['two_nodes'] / D.REPLICAS['one_node_full_check']
out['replica_eff'] = out['replica_scale'] / 2 * 100
out['gpuh_1node'] = 8000 / D.REPLICAS['one_node']; out['gpuh_2node'] = 16000 / D.REPLICAS['two_nodes']
out['queue_tput_ratio'] = D.EXP[22]['reqh'] / D.EXP[2]['reqh']
out['queue_lat_ratio'] = D.EXP[22]['e2e'] / D.EXP[2]['e2e']
out['queue_serial_pred'] = 4 * D.EXP[2]['e2e']
out['chunk_time_cut_pct'] = (1 - 0.655) * 100
out['int4_time_cut_pct'] = (1 - 0.905) * 100
out['ratio_medians_hf_16k'] = 105.89 / 7.232
out['pipe_prefill_ratio_medians'] = 96.47 / 33.74
out['sglang_vs_vllm4k'] = 8.59 / 8.68
out['budget_frac'] = {t: 1024 / (t * 1024) * 100 for t in (32, 128, 256)}
out['qa_rel_drop_pct'] = (1 - 0.953) * 100

json.dump(out, open(os.path.join(D.ROOT, 'data', 'derived.json'), 'w'), indent=1)
for k_, v in out.items():
    print(f'{k_:32s} {v}')
