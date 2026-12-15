# G1: every table, and the numbers behind every figure

**What G1 studies.** Decode-time selection of the key-value (KV) cache: at each decode step a method reads only a budget of B cached tokens (chosen as pages or as single tokens) instead of the whole cache, and we measure what that costs in accuracy and what it saves in time, against full (dense) attention on the same items.

**Models.** Qwen3.5 9B, Qwen3 8B, Llama-3.1 8B, Llama-3.1 70B, Qwen4 35B-A3B, Qwen3.5 122B-A10B, Llama-4 Scout, Llama-3 8B-1048k, LongChat 7B.
**Contexts.** about 32K tokens, plus 64K and 128K for the context study.
**Budgets.** B = 256 to 4,096 KV tokens read per decode step (default B = 1,024), or B = T/32 where T is the context length.
**Benchmark.** RULER, nine tasks, 40 items per task (360 items per cell) unless a table says otherwise; greedy decoding, string-match scoring.

**Metrics, one clause each.**

- **accuracy** (%): RULER string match per item; mean of the nine task means.
- **difference from dense (Δ)** (pp): method minus dense on the same items; 95% CI from 10,000 item-bootstrap draws within task.
- **budget B** (tokens): KV tokens each query head reads per decode step.
- **budget / context (B/T)** (%): B divided by the prompt length T (derived).
- **kept attention mass** (share): dense attention weight falling inside the selected KV, averaged over sparse layers.
- **top-k page recall** (share): overlap of the selected pages with the pages exact attention would pick.
- **needle kept** (share): share of the answer-bearing tokens inside the selection.
- **time per output token (TPOT)** (ms): decode wall time per token, batch 1, median of 3 runs.
- **time to first token (TTFT)** (s): prefill wall time, median of 3 runs.
- **decode-step speed-up** (×): dense step time over the method's step time, composed from measured kernel times.
- **peak GPU memory** (GiB): peak allocated memory per GPU during the run.

**How to read the tables.** Accuracy differences are in percentage points (pp) against the same model's dense run, with the paired 95% interval in brackets; n is the number of items. A dagger (†) marks a difference between unpaired runs on separate item sets (no interval). Cells that were not run show the reason or the status in capitals (NOT RUN, NOT RUNNABLE, NOT MEASURED). In the figure tables, the last column says whether a value is measured, derived by a stated formula, or a run setting.

## G1 ablation table

**Coverage.** G1: 561 of 1006 cells measured; 445 not run, each with its reason (Part 3 lists every cell).

**Design.** One row per G1 table: the one setting it changes from the shared baseline, the values that setting takes, and, per method, whether the table measured it (✓, or "✓ k of n" when only some of its cells were run), the setting does not exist for it (–), or it was not run (with the reason below). Derived from the matrix cells, not written by hand. The accuracy tables are differences from dense on the same items, so dense is their reference.

| Table | Only this changes | Values | dense | Quest | RocketKV-score | ShadowKV-score | Twilight-score | LServe | oracle-page | oracle-token | random pages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Table 3.1. Token budget | the token budget B (KV tokens read per query head and decode step) | 256 tokens; 512 tokens; 1,024 tokens; 2,048 tokens; 4,096 tokens | reference | ✓ 20 of 30 | ✓ 9 of 20 | ✓ 9 of 20 | ✓ 9 of 20 | not run (a) | ✓ 14 of 30 | ✓ 9 of 20 | ✓ 9 of 20 |
| Table 3.2. Context length | the context length (budget fixed at 1,024, or B = T/32) | 32K; 64K; 128K; 256K | reference | ✓ 10 of 24 | ✓ 10 of 16 | ✓ 10 of 16 | ✓ 10 of 16 | not run (a) | ✓ 12 of 24 | ✓ 10 of 16 | ✓ 10 of 16 |
| Table 3.3. Model | the model (each column is its own anchor) | Qwen3.5-9B (raw prompt); Qwen3-8B (raw prompt); Llama-3.1-8B; Llama-3-8B-1048k; Llama-3.1-70B (chat); Qwen4-35B-A3B; Qwen3.5-122B-A10B; Llama-4-Scout | reference | ✓ 12 of 16 | ✓ 8 of 16 | ✓ 8 of 16 | ✓ 8 of 16 | ✓ 1 of 16 | ✓ 12 of 16 | ✓ 9 of 16 | ✓ 9 of 16 |
| Table 3.4. Model size within a family | the model size within a family (chat prompt) | Qwen3.5-2B; Qwen3.5-9B; Qwen3.5-27B; Qwen3-8B; Qwen3-14B; Qwen3-32B | reference | ✓ 7 of 12 | not run (b) | not run (b) | not run (b) | – | ✓ 6 of 12 | – | – |
| Table 3.5. Page size | the page size (tokens per page) | 16 tokens; 32 tokens; 64 tokens | reference | ✓ 9 of 24 | ✓ 4 of 6 | ✓ 4 of 6 | ✓ 4 of 6 | not run (a) | ✓ 6 of 12 | – | – |
| Table 3.6. Dense leading layers | the number of dense leading layers | 0; 1; 2; 4; 6; 8 | reference | ✓ 14 of 48 | ✓ 6 of 12 | ✓ 6 of 12 | ✓ 6 of 12 | – | ✓ 6 of 12 | – | – |
| Table 3.7. How the question is read | how the question is read (sparse tail-32 or dense) | tail-32 (sparse question); dense question | reference | ✓ 3 of 8 | ✓ 2 of 4 | ✓ 2 of 4 | ✓ 2 of 4 | – | ✓ 3 of 8 | – | – |
| Table 3.8. Page-score precision | the page-score precision (fp32, or fp16 / half2) | fp32 scores; fp16 / half2 scores | reference | ✓ 2 of 8 | ✓ 2 of 4 | ✓ 2 of 4 | ✓ 2 of 4 | – | – | – | – |
| Table 3.9. Page sharing under grouped-query attention | the page-sharing rule under grouped-query attention | G1; G2; G3; G1m | reference | ✓ 7 of 8 | not run (c) | not run (c) | not run (c) | – | – | – | – |
| Table 3.10. Attention mass and page recall by budget (Qwen3-8B) | the budget; measured: attention mass and page recall (Qwen3-8B) | 64 tokens; 256 tokens; 1,024 tokens; 4,096 tokens | – | ✓ | – | – | – | – | ✓ 1 of 4 | ✓ 1 of 4 | ✓ 1 of 4 |
| Table 3.11. Needle-page interventions | the needle page (removed, forced in) or the question read densely | oracle-page minus oracle-page with the needle page removed; Quest with the needle page forced in minus Quest; Quest with the question read densely minus Quest; RocketKV-score: needle-page intervention; ShadowKV-score: needle-page intervention; Twilight-score: needle-page intervention | reference | ✓ | not run (d) | not run (d) | not run (d) | – | ✓ | – | – |
| Table 3.12. Quest's CUDA kernel path | Quest's code path (its CUDA kernel instead of the evaluation path) | Gradient-1048k, 32K, 1,024 tokens | reference | ✓ | – | – | – | – | – | – | – |
| Table 3.13. Engine decode time (Llama-3-8B-1048k) | the serving system and the context; measured: decode time per token | LServe (B4096, interval 4), 32K; OmniServe dense (same engine), 32K; vLLM dense, 32K; LServe (B4096, interval 4), 128K; OmniServe dense (same engine), 128K; vLLM dense, 128K | ✓ 3 of 4 | – | – | – | – | ✓ | – | – | – |
| Table 3.14. Decode-step time on the anchor model (Qwen3.5-9B) | the method and the context; measured: composed decode time per token (Qwen3.5-9B) | 32K; 64K; 128K | ✓ | ✓ | ✓ | ✓ | ✓ | – | ✓ | – | ✓ |
| Table 3.15. Attention mass kept per layer | the layer; measured: attention mass kept per full-attention layer | layer 3; layer 7; layer 11; layer 15; layer 19; layer 23; layer 27; layer 31 | reference | ✓ 12 of 16 | ✓ 6 of 8 | ✓ 6 of 8 | ✓ 6 of 8 | – | ✓ 6 of 8 | ✓ 6 of 8 | ✓ 6 of 8 |
| Table 3.16. Needle kept and page recall by budget (needle-attention probe) | the budget; measured: needle kept and page recall (needle-attention probe) | 512 tokens; 1,024 tokens; 2,048 tokens; 4,096 tokens | – | ✓ 3 of 12 | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |
| Table 3.17. Needle kept and page recall by layer (needle-attention probe) | the layer; measured: needle kept and page recall (needle-attention probe) | L11 (layer); L15 (layer); L19 (layer); L23 (layer); L27 (layer); L31 (layer) | – | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |

**Why a method was not run in a table:**

- (a) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU.
- (b) the size ladders run dense, Quest and oracle-page only.
- (c) no run varies the GQA rule for this method.
- (d) no run applies the needle-page intervention to the page scores (RocketKV-, ShadowKV- and Twilight-score).

**Shared baseline (held fixed unless a table changes it).** Qwen3.5-9B with the raw prompt, 32K context, a budget of 1,024 tokens, 16-token pages, 2 dense leading layers, the question decoded with the method active (tail-32), Quest's evaluation path, RULER-9 with 40 items per task (360 items per cell), greedy decoding and RULER string-match scoring.

**Metrics.** Accuracy change: method minus dense on the same items, in percentage points (pp), the equal-weight mean of the task means, with its 95% bootstrap interval and n, the number of items. Attention mass: the share of the full softmax attention mass that falls on the tokens the method keeps (0 to 1), with its 95% interval over probe items. Decode time per token (TPOT): milliseconds per generated token, the median over timing runs with the lowest and highest run, or composed from measured kernel times, with the speed-up against dense.

**Mechanism tables:** Attention mass and page recall by budget (Qwen3-8B); Needle-page interventions; Attention mass kept per layer; Needle kept and page recall by budget (needle-attention probe); Needle kept and page recall by layer (needle-attention probe). **Cost tables:** Engine decode time (Llama-3-8B-1048k); Decode-step time on the anchor model (Qwen3.5-9B). Every other table measures accuracy (and, where probed, attention mass).

## Part 1. The tables of the paper, in paper order

There are 55 tables. Each is reproduced with the exact numbers the paper prints.

### Table 1. The quantities every result is reported in, and why each matters

**What this table shows:** The quantities every result is reported in, and why each matters. Rows: metric. Columns: unit, how it is measured, why it matters.

| metric | unit | how it is measured | why it matters |
|---|---|---|---|
| accuracy | % | RULER string match per item; mean of the nine task means | the quality the user sees |
| difference from dense (Δ) | pp | method minus dense on the same items; 95% CI from 10,000 item-bootstrap draws within task | the loss caused by the method alone |
| budget B | tokens | KV tokens each query head reads per decode step | sets the KV traffic per token |
| budget / context (B/T) | % | B divided by the prompt length T (derived) | the share of the cache read |
| kept attention mass | share | dense attention weight falling inside the selected KV, averaged over sparse layers | how much of the true attention survives |
| top-k page recall | share | overlap of the selected pages with the pages exact attention would pick | whether the score ranks pages correctly |
| needle kept | share | share of the answer-bearing tokens inside the selection | whether retrieval can succeed at all |
| time per output token (TPOT) | ms | decode wall time per token, batch 1, median of 3 runs | decode latency |
| time to first token (TTFT) | s | prefill wall time, median of 3 runs | prompt latency |
| decode-step speed-up | × | dense step time over the method's step time, composed from measured kernel times | what sparsity buys in speed |
| peak GPU memory | GiB | peak allocated memory per GPU during the run | whether the model fits |

**Leads to figure:** no figure.

### Table 2. The configurations compared, each a method at a budget with its key setting

**What this table shows:** The configurations compared, each a method at a budget with its key setting. Unless noted, B = 1,024 tokens, 16-token pages, one page set per key-value group, two dense leading layers. Budget variants add -512, -2K, -4K or B = T/32. Rows: config. Columns: name, family, what it does (key setting).

| config | name | family | what it does (key setting) |
|---|---|---|---|
| Config-1 | Dense | reference | reads every cached token |
| Config-2 | Quest | page selection | scores each 16-token page by an upper bound from its per-channel min and max keys; reads the top pages up to B |
| Config-3 | Quest (CUDA kernel) | page selection | Quest's own kernel: fp16 page metadata, the current page always kept |
| Config-4 | RocketKV-score | page selection | RocketKV's page score (bound on the largest query channels) on Quest's pages; the score only, not the full system |
| Config-5 | ShadowKV-score | page selection | ShadowKV's page score (mean key per page) on Quest's pages |
| Config-6 | Twilight-score | page selection | Twilight's score (attention estimated from 4-bit keys) on Quest's pages |
| Config-7 | SnapKV | eviction | keeps B tokens chosen by the attention of the last 32 prompt tokens (pooling kernel 7) and drops the rest |
| Config-8 | H2O | eviction | keeps tokens with the largest accumulated attention plus the most recent ones |
| Config-9 | StreamingLLM | eviction | keeps 4 initial "sink" tokens and the most recent tokens |
| Config-10 | XAttention | prefill sparsity | skips low-scoring attention blocks during prefill (stride 8, predicted threshold); decoding is dense |
| Config-11 | LServe | engine | page selection plus streaming heads in its own engine, 8-bit weights, activations and KV |
| Config-12 | oracle-page | reference | Quest's pages ranked by exact attention: the best any page score can do |
| Config-13 | oracle-token | reference | the B tokens with the highest exact attention |
| Config-14 | random pages | reference | B tokens of randomly chosen pages: the floor |

**Leads to figure:** no figure.

### Table 3. At the same 1,024-token budget the loss depends on the method far more than on the model; only the exact-ranking references, Twilight-score and prefill sparsity (XAttention, on its two models) stay within 3 pp of dense on most models where they ran

**What this table shows:** At the same 1,024-token budget the loss depends on the method far more than on the model; only the exact-ranking references, Twilight-score and prefill sparsity (XAttention, on its two models) stay within 3 pp of dense on most models where they ran. Each cell: accuracy (%) / accuracy minus the same model's dense run (pp; **bold** when the 95% interval reaches 0), with the paired 95% interval below. RULER-9, 32K tokens, greedy decoding; n = items; (k) = Config-k. † unpaired runs on a separate 181-item set; ‡ accuracy derived as dense + difference; (b) 600 items; (c) B = 2,048. (d) from a separate run on the same 360 items that reads the prompt in one pass; compared with that run's own dense, 92.1% (the dense row's 91.8% is the earlier run). — not run; n/a cannot run on that model. XAttention sparsifies only the prefill; LServe is compared with its own engine without sparsity. Rows: the configuration. Columns: Qwen3.5 9B<br> n = 360, Qwen3 8B<br> n = 360, Llama-3.1 8B<br> n = 181, Llama-3.1 70B<br> n = 360, Qwen4 35B-A3B<br> n = 360, Qwen3.5 122B-A10B<br> n = 360, Llama-4 Scout<br> n = 360, Llama-3 8B-1048k<br> n = 181, LongChat 7B<br> n = 181.

|  | Qwen3.5 9B<br> n = 360 | Qwen3 8B<br> n = 360 | Llama-3.1 8B<br> n = 181 | Llama-3.1 70B<br> n = 360 | Qwen4 35B-A3B<br> n = 360 | Qwen3.5 122B-A10B<br> n = 360 | Llama-4 Scout<br> n = 360 | Llama-3 8B-1048k<br> n = 181 | LongChat 7B<br> n = 181 |
|---|---|---|---|---|---|---|---|---|---|
| dense (1) | 94.4<br> [92.2, 96.4] | 88.1<br> [85.5, 90.6] | 89.0<br> [85.5, 92.4] | 91.8<br> [89.4, 94.0] | 94.4<br> [92.6, 96.2] | 95.3<br> [93.3, 97.2] | 90.9<br> [88.4, 93.2] | 78.4<br> [73.6, 83.1] | 53.0<br> [48.2, 57.7] |
| Quest (2) | 88.8 / -5.6<br> [-8.0, -3.1] | 59.2 / -28.8<br> [-32.6, -25.1] | 72.4 / -16.5<br> [-21.2, -11.9] | 82.4 / -9.4<br> [-12.2, -6.7] | 94.0 / **-0.5**<br> [-2.4, +1.5] | 94.3 / **-0.9**<br> [-2.6, +0.7] | 87.7 / -3.2<br> [-5.5, -0.8] | 70.7 / -7.8†<br> unpaired | - |
| Quest CUDA kernel (3) | - | - | - | - | - | 93.6 / -1.7<br> [-3.1, -0.3] | 86.7 / -4.2<br> [-6.7, -1.6] | 74.8 / -3.9<br> [-7.6, -0.4] | 41.9 / -11.1<br> [-16.1, -6.2] |
| RocketKV-score (4) | 92.9 / **-1.4**<br> [-3.4, +0.5] | 68.7 / -18.8†<br> unpaired | 76.7 / -12.3<br> [-16.1, -8.5] | n/a | - | 94.5 / **-0.8**<br> [-2.4, +0.7] | 89.1 / **-1.7**<br> [-4.1, +0.7] | 71.3 / -7.1†<br> unpaired | - |
| ShadowKV-score (5) | 93.3 / **-1.0**<br> [-2.4, +0.2] | 68.3 / -19.2†<br> unpaired | 36.1 / -52.9<br> [-57.7, -48.1] | n/a | - | 94.4 / **-0.9**<br> [-2.5, +0.7] | 84.6 / -6.3<br> [-8.7, -3.9] | 15.2 / -63.3†<br> unpaired | - |
| Twilight-score (6) | 94.1 / **-0.3**<br> [-2.0, +1.4] | 83.9 / -3.5†<br> unpaired | 83.4 / -5.5<br> [-9.2, -2.0] | n/a | - | 94.5 / **-0.8**<br> [-2.2, +0.5] | 91.4 / **+0.5**<br> [-1.0, +2.1] | 76.3 / -2.2†<br> unpaired | - |
| SnapKV (7) | 85.1 / -9.3<br> [-11.4, -7.2] | 75.2 / -14.8 (b)<br> [-16.8, -12.8] | 79.8 / -9.2<br> [-12.3, -6.2] | 83.7 / -8.4 (d)<br> [-9.4, -7.5] | - | 85.2 / -10.0<br> [-11.7, -8.5] | 89.1 / **-1.8**<br> [-3.5, +0.1] | - | - |
| H2O (8) | 31.3 / -63.0<br> [-65.9, -60.1] | - | 25.0 / -63.9<br> [-68.2, -59.5] | 36.5 / -55.6 (d)<br> [-57.8, -53.5] | - | 36.1 / -59.2<br> [-61.7, -56.8] | 42.0 / -48.9<br> [-52.1, -45.6] | - | - |
| StreamingLLM (9) | 17.5 / -76.9<br> [-79.9, -73.8] | 11.5‡ / -76.6<br> [-79.8, -73.4] | 15.2 / -73.7<br> [-77.8, -69.5] | 17.7 / -74.4 (d)<br> [-77.4, -71.5] | - | 18.6 / -76.7<br> [-79.3, -73.9] | 26.7 / -64.2<br> [-67.7, -60.7] | 21.9 / -56.7 (c)<br> [-61.5, -51.8] | - |
| XAttention (10) | - | - | 88.0 / **-0.9**<br> [-3.5, +1.4] | - | - | - | - | 76.4 / **-2.2**<br> [-5.0, +0.4] | - |
| LServe engine (11) | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 70.9 / -7.2<br> [-11.2, -3.5] | - |
| oracle-page (12) | 93.9‡ / **-0.5**<br> [-2.1, +1.1] | 86.3‡ / **-1.8**<br> [-4.1, +0.4] | 83.4 / -5.6<br> [-9.3, -1.9] | 90.6 / **-1.2**<br> [-3.0, +0.6] | 94.1 / **-0.4**<br> [-1.8, +1.0] | 94.8 / **-0.4**<br> [-1.7, +0.8] | 91.9 / **+1.0**<br> [-0.2, +2.4] | 76.8 / -1.6†<br> unpaired | - |
| oracle-token (13) | 95.2 / **+0.8**<br> [+0.0, +1.9] | 88.9‡ / **+0.8**<br> [-1.0, +2.7] | 86.3 / -2.6<br> [-5.1, -0.3] | - | 95.0 / **+0.6** (c)<br> [-0.3, +1.6] | 94.9 / **-0.3**<br> [-1.4, +0.6] | 91.9 / **+1.0**<br> [-0.1, +2.2] | - | - |
| random pages (14) | 13.3 / -81.0<br> [-83.5, -78.5] | 2.5‡ / -85.6<br> [-88.2, -83.0] | 2.0 / -87.0<br> [-90.5, -83.5] | - | 27.0 / -67.4 (c)<br> [-70.0, -64.8] | 16.2 / -79.1<br> [-81.7, -76.3] | 25.8 / -65.1<br> [-68.2, -61.9] | - | - |

**Leads to figure:** Figure 1, Figure 2, Figure 7a.

### Table 4. Which approximate method loses this item depends on the model (Quest fails on 9B; ShadowKV-score fails on 122B; Twilight-score fails on Scout; SnapKV fails on 9B, Scout)

**What this table shows:** Which approximate method loses this item depends on the model (Quest fails on 9B; ShadowKV-score fails on 122B; Twilight-score fails on Scout; SnapKV fails on 9B, Scout). Example 1, task frequent-word extraction. Gold answer: *tsamyl, kjzopg, ultalu*. Each cell: correct (✓) or wrong (✗) and the first 60 characters of the model's answer; B = 1,024 tokens, 32K context. Rows: configuration. Columns: Qwen3.5-9B, Qwen3.5-122B-A10B, Llama-4-Scout.

| configuration | Qwen3.5-9B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|
| dense | ✓ tsamyl, kjzopg, ultalu tsamyl, kjzopg, ultalu tsamyl, kjzopg | ✓ 1. \*\*tsamyl\*\* 2. \*\*kjzopg\*\* 3. \*\*ultalu\*\* | ✓ 1. tsamyl 2. kjzopg 3. ultalu |
| Quest | ✗ tsamyl, kjzopg, kibaut tsamyl, kjzopg, kibaut tsamyl, kjzopg | ✓ 1. tsamyl 2. kjzopg 3. ultalu | ✓ 1. tsamyl 2. kjzopg 3. ultalu |
| RocketKV-score | ✓ tsamyl, kjzopg, ultalu tsamyl, kjzopg, ultalu tsamyl, kjzopg | ✓ 1. \*\*tsamyl\*\* 2. \*\*kjzopg\*\* 3. \*\*ultalu\*\* | ✓ 1. tsamyl 2. kjzopg 3. ultalu |
| ShadowKV-score | ✓ tsamyl, kjzopg, ultalu tsamyl, kjzopg, ultalu tsamyl, kjzopg | ✗ 1. tsamyl 2. kjzopg 3. kibaut | ✓ 1. tsamyl 2. kjzopg 3. ultalu |
| Twilight-score | ✓ tsamyl, kjzopg, ultalu tsamyl, kjzopg, ultalu tsamyl, kjzopg | ✓ 1. \*\*tsamyl\*\* 2. \*\*kjzopg\*\* 3. \*\*ultalu\*\* | ✗ 1. tsamyl 2. kjzopg 3. kibaut |
| SnapKV | ✗ tsamyl, kjzopg, kibaut tsamyl, kjzopg, kibaut tsamyl, kjzopg | ✓ 1. tsamyl 2. kjzopg 3. ultalu | ✗ 1. tsamyl 2. kjzopg 3. kibaut |
| H2O | ✗ tsamyl, kibaut, ultalu tsamyl, kibaut, ultalu tsamyl, kibaut | ✓ 1. tsamyl 2. kjzopg 3. ultalu | ✓ 1. tsamyl 2. ultalu 3. kjzopg |
| StreamingLLM | ✗ tsamyl, kjzopg, ilddha tsamyl, kjzopg, ilddha tsamyl, kjzopg | ✗ 1. tsamyl 2. ultalu 3. kibaut | ✓ 1. tsamyl 2. kjzopg 3. ultalu |
| oracle-page | ✓ tsamyl, kjzopg, ultalu tsamyl, kjzopg, ultalu tsamyl, kjzopg | ✓ 1. \*\*tsamyl\*\* 2. \*\*kjzopg\*\* 3. \*\*ultalu\*\* | ✗ 1. tsamyl 2. kjzopg 3. kibaut |

**Leads to figure:** no figure.

### Table 5. Which approximate method loses this item depends on the model (Quest fails on 122B, Scout; RocketKV-score fails on 122B, Scout; ShadowKV-score fails on Scout), while oracle-page answers it on all three

**What this table shows:** Which approximate method loses this item depends on the model (Quest fails on 122B, Scout; RocketKV-score fails on 122B, Scout; ShadowKV-score fails on Scout), while oracle-page answers it on all three. Example 2, task multi-hop question answering. Gold answer: *Terry Richardson*. Each cell: correct (✓) or wrong (✗) and the first 60 characters of the model's answer; B = 1,024 tokens, 32K context. Rows: configuration. Columns: Qwen3.5-9B, Qwen3.5-122B-A10B, Llama-4-Scout.

| configuration | Qwen3.5-9B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|
| dense | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✓ Terry Richardson |
| Quest | ✓ <think> </think> Terry Richardson | ✗ Annie Morton | ✗ Annie Morton |
| RocketKV-score | ✓ <think> </think> Terry Richardson | ✗ Annie Morton | ✗ Annie Morton |
| ShadowKV-score | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✗ Annie Morton |
| Twilight-score | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✓ Terry Richardson |
| SnapKV | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✓ Terry Richardson |
| H2O | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✓ Terry Richardson |
| StreamingLLM | ✓ <think> </think> Terry Richardson | ✗ Annie Morton is older. | ✓ Terry Richardson |
| oracle-page | ✓ <think> </think> Terry Richardson | ✓ Terry Richardson | ✓ Terry Richardson |

**Leads to figure:** no figure.

### Table 6. Which approximate method loses this item depends on the model (Quest fails on 122B; RocketKV-score fails on 122B; Twilight-score fails on 122B; SnapKV fails on 122B)

**What this table shows:** Which approximate method loses this item depends on the model (Quest fails on 122B; RocketKV-score fails on 122B; Twilight-score fails on 122B; SnapKV fails on 122B). Example 3, task needle with several values. Gold answer: *8053918, 7361002, 3919694, 6049101*. Each cell: correct (✓) or wrong (✗) and the first 60 characters of the model's answer; B = 1,024 tokens, 32K context. Rows: configuration. Columns: Qwen3.5-9B, Qwen3.5-122B-A10B, Llama-4-Scout.

| configuration | Qwen3.5-9B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|
| dense | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✓ : 1. \*\*3919694\*\* (Found in the first paragraph) 2. \*\*7361002 | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| Quest | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✗ : 1. \*\*3919694\*\* (Found in the first paragraph: "One of the | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| RocketKV-score | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✗ : 1. \*\*3919694\*\* (Found in the first paragraph: "One of the | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| ShadowKV-score | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✓ : 1. \*\*3919694\*\* (Found in the first paragraph) 2. \*\*7361002 | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| Twilight-score | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✗ : 1. \*\*3919694\*\* (Found in the first paragraph: "One of the | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| SnapKV | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✗ : 1. \*\*3919694\*\* (Found in the first paragraph: "One of the | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |
| H2O | ✗ : 1. 100 2. 1000 3. 10000 4. 100000 5. 1000000 6. 10000000 7 | ✗ : 1. \*\*3,444,444\*\* (Found in the section dated July 2015: "0 | ✗ : 1. 391969 2. 736 3. 391969 (mentioned again, possibly a ty |
| StreamingLLM | ✗ : 1. 1 2. 2 3. 3 4. 4 5. 5 6. 6 7. 7 8. 8 9. 9 10. 10 11. 11 | ✗ : - 1234567890 - 9876543210 - 1122334455 - 5544332211 - 1010 | ✗ : \* 777 \* 427 |
| oracle-page | ✓ : 3919694 7361002 6049101 8053918 Based on the text provided | ✗ : 1. \*\*3919694\*\* (Found in the first paragraph: "One of the | ✓ : 1. 3919694 2. 7361002 3. 6049101 4. 8053918 |

**Leads to figure:** no figure.

### Table 7. Which approximate method loses this item depends on the model (Quest fails on Scout; RocketKV-score fails on Scout; ShadowKV-score fails on Scout), while oracle-page answers it on all three

**What this table shows:** Which approximate method loses this item depends on the model (Quest fails on Scout; RocketKV-score fails on Scout; ShadowKV-score fails on Scout), while oracle-page answers it on all three. Example 4, task single-hop question answering. Gold answer: *10th and 11th centuries, in the 10th and 11th centuries, 10th and 11th centuries, 10th and 11th centuries*. Each cell: correct (✓) or wrong (✗) and the first 60 characters of the model's answer; B = 1,024 tokens, 32K context. Rows: configuration. Columns: Qwen3.5-9B, Qwen3.5-122B-A10B, Llama-4-Scout.

| configuration | Qwen3.5-9B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|
| dense | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✓ The Normans gave their name to Normandy, a region in France |
| Quest | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✗ The distinct cultural and ethnic identity of the Normans eme |
| RocketKV-score | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✗ The distinct cultural and ethnic identity of the Normans eme |
| ShadowKV-score | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✗ The distinct cultural and ethnic identity of the Normans eme |
| Twilight-score | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✓ The Normans gave their name to Normandy, a region in France |
| SnapKV | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✓ The 10th and 11th centuries |
| H2O | ✓ <think> </think> The Normans were in Normandy in the 10th an | ✗ 10th century | ✗ The Normans were in Normandy from 911, when the Viking Rollo |
| StreamingLLM | ✗ <think> </think> The provided documents do not contain speci | ✗ The Normans were in Normandy from the 10th century onwards, | ✗ The document does not provide a specific date for when the N |
| oracle-page | ✓ <think> </think> In the 10th and 11th centuries. | ✓ 10th and 11th centuries | ✓ The Normans gave their name to Normandy, a region in France |

**Leads to figure:** no figure.

### Table 8. Only question-blind eviction loses this item; every page-selection method keeps it on all three models

**What this table shows:** Only question-blind eviction loses this item; every page-selection method keeps it on all three models. Example 5, task single needle. Gold answer: *7210606*. Each cell: correct (✓) or wrong (✗) and the first 60 characters of the model's answer; B = 1,024 tokens, 32K context. Rows: configuration. Columns: Qwen3.5-9B, Qwen3.5-122B-A10B, Llama-4-Scout.

| configuration | Qwen3.5-9B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|
| dense | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606 |
| Quest | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" (dated | ✓ : 7210606. |
| RocketKV-score | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606 |
| ShadowKV-score | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606 |
| Twilight-score | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606. |
| SnapKV | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606 |
| H2O | ✗ : 7 Based on the text provided, the special magic number for | ✗ \*\*730\*\*. It appears in the section discussing "Technology" a | ✗ : 7210 This number seems to be related to a specific example |
| StreamingLLM | ✗ 100. Based on the text provided, there is no mention of a "s | ✗ \*\*42\*\*. This number is famously known as the "Answer to the | ✗ not actually mentioned. However, there is a mention of a "sp |
| oracle-page | ✓ : 7210606. What is the special magic number for discreet-bar | ✓ \*\*7210606\*\*. It appears in the section titled "Trees" within | ✓ : 7210606. |

**Leads to figure:** no figure.

### Table 9. The recommended configuration for each workload, with the accuracy it costs on our runs and the caveat

**What this table shows:** The recommended configuration for each workload, with the accuracy it costs on our runs and the caveat. Rows: workload. Columns: use, expected cost (pp vs dense), caveat.

| workload | use | expected cost (pp vs dense) | caveat |
|---|---|---|---|
| quality-critical retrieval, 32K | Twilight-score, B ≥ 1,024 | -0.3 (Qwen3.5-9B), -0.8 (122B), +0.5 (Scout) | -5.5 on Llama-3.1-8B: re-measure per model |
| context 64K to 128K | any page score with B = T/32 | Quest -4.9, Twilight-score -0.4, ShadowKV-score -2.7 (128K) | a fixed 1,024 budget costs Quest -21.5 |
| Quest as shipped | B ≥ 2,048 at 32K, 16-token pages, one page set per KV group | -1.7 at B = 2,048 (Qwen3.5-9B) | Qwen3-8B still -10.3 [-13.6, -7.1] at B = 4,096 |
| must drop KV after prefill | SnapKV with B ≥ T/32 | -3.0 at 128K, -1.8 on Scout at 32K | peak memory is set by the dense prefill |
| retrieval with eviction | avoid H2O and StreamingLLM | -63.0 and -76.9 (Qwen3.5-9B) | they never see the question |
| lower decode latency, full-attention model | a fused sparse engine (LServe) | -7.2 [-11.2, -3.5] at B = 1,024 | 2.07× faster decode at 128K (B = 4,096) |
| hybrid model with few full-attention layers | dense, or Twilight-score for KV traffic | decode speed-up at most ×1.052 (about 5%) | attention is 2.6% of the step at 32K |
| long prompts, short answers | XAttention for the prefill | -0.9 [-3.5, +1.4] (Llama-3.1-8B), -2.2 [-5.0, +0.4] (1048k) | no decode speed-up |

**Leads to figure:** no figure.

### Table 10. Every measured value of the budget sweep study. 45 values; 40 further cells were not run or cannot run

**What this table shows:** Every measured value of the budget sweep study. 45 values; 40 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 512 | -13.9 [-17.1, -10.6] pp | 360 |
| Quest | 1,024 | -5.6 [-8.0, -3.1] pp | 360 |
| Quest | 2,048 | -1.7 [-3.5, +0.1] pp | 360 |
| Quest | 4,096 | -0.3 [-1.8, +1.2] pp | 360 |
| RocketKV-score | 512 | -8.9 [-11.7, -6.1] pp | 360 |
| RocketKV-score | 1,024 | -1.4 [-3.4, +0.5] pp | 360 |
| RocketKV-score | 2,048 | +0.5 [-0.8, +1.9] pp | 360 |
| RocketKV-score | 4,096 | +0.0 [-1.7, +1.4] pp | 360 |
| ShadowKV-score | 512 | -2.5 [-4.1, -0.9] pp | 360 |
| ShadowKV-score | 1,024 | -1.0 [-2.4, +0.2] pp | 360 |
| ShadowKV-score | 2,048 | +0.4 [-0.5, +1.5] pp | 360 |
| ShadowKV-score | 4,096 | +0.7 [-0.2, +1.7] pp | 360 |
| Twilight-score | 512 | -0.8 [-2.5, +1.0] pp | 360 |
| Twilight-score | 1,024 | -0.3 [-2.0, +1.4] pp | 360 |
| Twilight-score | 2,048 | +0.8 [-0.2, +1.9] pp | 360 |
| Twilight-score | 4,096 | +1.1 [+0.3, +2.2] pp | 360 |
| oracle-page | 512 | -1.3 [-3.2, +0.7] pp | 360 |
| oracle-page | 1,024 | -0.5 [-2.1, +1.1] pp | 360 |
| oracle-page | 2,048 | +0.6 [-0.6, +1.9] pp | 360 |
| oracle-page | 4,096 | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | 512 | +0.8 [-0.3, +1.9] pp | 360 |
| oracle-token | 1,024 | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | 2,048 | +0.6 [-0.6, +1.7] pp | 360 |
| oracle-token | 4,096 | +0.6 [+0.0, +1.4] pp | 360 |
| random pages | 512 | -82.1 [-84.5, -79.7] pp | 360 |
| random pages | 1,024 | -81.0 [-83.5, -78.5] pp | 360 |
| random pages | 2,048 | -77.9 [-80.4, -75.2] pp | 360 |
| random pages | 4,096 | -76.1 [-78.6, -73.6] pp | 360 |
| Quest, Qwen3-8B (raw prompt) | 256 | -71.6 [-75.1, -68.2] pp | 360 |
| Quest, Qwen3-8B (raw prompt) | 512 | -49.5 [-53.2, -45.8] pp | 360 |
| Quest, Qwen3-8B (raw prompt) | 1,024 | -28.8 [-32.6, -25.1] pp | 360 |
| Quest, Qwen3-8B (raw prompt) | 2,048 | -17.1 [-20.7, -13.4] pp | 360 |
| Quest, Qwen3-8B (raw prompt) | 4,096 | -10.3 [-13.6, -7.1] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt) | 256 | -9.7 [-12.4, -6.9] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt) | 1,024 | -1.8 [-4.1, +0.4] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt) | 4,096 | +0.4 [-1.2, +2.1] pp | 360 |
| RocketKV-score (600 items), Qwen3-8B (raw prompt) | 4,096 | -5.7 [-7.6, -3.8] pp | 600 |
| ShadowKV-score (600 items), Qwen3-8B (raw prompt) | 4,096 | -4.5 [-6.3, -2.6] pp | 600 |
| Twilight-score (600 items), Qwen3-8B (raw prompt) | 4,096 | -0.3 [-1.5, +1.0] pp | 600 |
| oracle-token (600 items), Qwen3-8B (raw prompt) | 4,096 | +0.1 [-0.9, +1.1] pp | 600 |
| random pages (600 items), Qwen3-8B (raw prompt) | 4,096 | -88.0 [-89.8, -86.2] pp | 600 |
| Quest, Llama-3.1-70B (chat), 128K, 90-item subset | 1,024 | -30.0 [-37.4, -22.8] pp | 90 |
| Quest, Llama-3.1-70B (chat), 128K, 90-item subset | 4,096 | -12.2 [-18.6, -6.3] pp | 90 |
| oracle-page, Llama-3.1-70B (chat), 128K, 90-item subset | 1,024 | -13.6 [-19.9, -7.7] pp | 90 |
| oracle-page, Llama-3.1-70B (chat), 128K, 90-item subset | 4,096 | -5.6 [-10.9, -0.3] pp | 90 |

**Leads to figure:** Figure 3a, Figure 3c, Figure 3d, Figure 5a, Figure 7a.

### Table 11. Every measured value of the budget sweep (attention) study. 34 values; 51 further cells were not run or cannot run

**What this table shows:** Every measured value of the budget sweep (attention) study. 34 values; 51 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 512 | 0.588 [0.556, 0.620] share | 40 |
| Quest | 1,024 | 0.683 [0.652, 0.713] share | 40 |
| Quest | 2,048 | 0.768 [0.743, 0.793] share | 40 |
| Quest | 4,096 | 0.843 [0.826, 0.861] share | 40 |
| RocketKV-score | 512 | 0.657 [0.627, 0.686] share | 40 |
| RocketKV-score | 1,024 | 0.751 [0.726, 0.775] share | 40 |
| RocketKV-score | 2,048 | 0.817 [0.796, 0.838] share | 40 |
| RocketKV-score | 4,096 | 0.883 [0.869, 0.897] share | 40 |
| ShadowKV-score | 512 | 0.737 [0.716, 0.759] share | 40 |
| ShadowKV-score | 1,024 | 0.787 [0.766, 0.807] share | 40 |
| ShadowKV-score | 2,048 | 0.838 [0.821, 0.855] share | 40 |
| ShadowKV-score | 4,096 | 0.882 [0.869, 0.895] share | 40 |
| Twilight-score | 512 | 0.802 [0.782, 0.822] share | 40 |
| Twilight-score | 1,024 | 0.858 [0.841, 0.874] share | 40 |
| Twilight-score | 2,048 | 0.900 [0.888, 0.912] share | 40 |
| Twilight-score | 4,096 | 0.939 [0.931, 0.947] share | 40 |
| oracle-page | 512 | 0.806 [0.786, 0.826] share | 40 |
| oracle-page | 1,024 | 0.857 [0.840, 0.873] share | 40 |
| oracle-page | 2,048 | 0.900 [0.888, 0.912] share | 40 |
| oracle-page | 4,096 | 0.940 [0.932, 0.948] share | 40 |
| oracle-token | 512 | 0.912 [0.901, 0.922] share | 40 |
| oracle-token | 1,024 | 0.943 [0.935, 0.951] share | 40 |
| oracle-token | 2,048 | 0.964 [0.958, 0.969] share | 40 |
| oracle-token | 4,096 | 0.980 [0.977, 0.983] share | 40 |
| random pages | 512 | 0.016 [0.016, 0.016] share | 40 |
| random pages | 1,024 | 0.032 [0.031, 0.032] share | 40 |
| random pages | 2,048 | +0.064 [+0.063, +0.065] share | 40 |
| random pages | 4,096 | 0.128 [0.127, 0.130] share | 40 |
| Quest, Qwen3-8B (raw prompt) | 256 | 0.661 [0.648, 0.674] share | 30 |
| Quest, Qwen3-8B (raw prompt) | 512 | 0.759 [0.751, 0.768] share | 30 |
| Quest, Qwen3-8B (raw prompt) | 1,024 | 0.817 [0.810, 0.823] share | 30 |
| Quest, Qwen3-8B (raw prompt) | 2,048 | 0.863 [0.858, 0.868] share | 30 |
| Quest, Qwen3-8B (raw prompt) | 4,096 | 0.905 [0.901, 0.909] share | 30 |
| oracle-page, Qwen3-8B (raw prompt) | 1,024 | 0.915 [0.913, 0.916] share | 30 |

**Leads to figure:** Figure 7a.

### Table 12. Every measured value of the context length study. 46 values; 22 further cells were not run or cannot run

**What this table shows:** Every measured value of the context length study. 46 values; 22 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 32K | -5.6 [-8.0, -3.1] pp | 360 |
| Quest | 64K | -15.3 [-18.5, -12.1] pp | 360 |
| Quest | 128K | -21.5 [-24.6, -18.5] pp | 360 |
| RocketKV-score | 32K | -1.4 [-3.4, +0.5] pp | 360 |
| RocketKV-score | 64K | -12.2 [-15.0, -9.4] pp | 360 |
| RocketKV-score | 128K | -17.2 [-20.3, -14.2] pp | 360 |
| ShadowKV-score | 32K | -1.0 [-2.4, +0.2] pp | 360 |
| ShadowKV-score | 64K | -1.6 [-3.1, +0.0] pp | 360 |
| ShadowKV-score | 128K | -5.0 [-7.2, -2.9] pp | 360 |
| Twilight-score | 32K | -0.3 [-2.0, +1.4] pp | 360 |
| Twilight-score | 64K | -1.4 [-3.1, +0.3] pp | 360 |
| Twilight-score | 128K | -1.7 [-3.6, +0.1] pp | 360 |
| oracle-page | 32K | -0.5 [-2.1, +1.1] pp | 360 |
| oracle-page | 64K | -1.9 [-3.6, -0.3] pp | 360 |
| oracle-page | 128K | -2.2 [-3.9, -0.5] pp | 360 |
| oracle-token | 32K | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | 64K | -0.2 [-1.5, +1.1] pp | 360 |
| oracle-token | 128K | -0.3 [-1.9, +1.2] pp | 360 |
| random pages | 32K | -81.0 [-83.5, -78.5] pp | 360 |
| random pages | 64K | -81.4 [-83.8, -78.9] pp | 360 |
| random pages | 128K | -81.7 [-84.1, -79.3] pp | 360 |
| Quest, B/T = 1/32 | 32K | -5.6 [-8.0, -3.1] pp | 360 |
| Quest, B/T = 1/32 | 64K | -5.0 [-7.3, -2.9] pp | 360 |
| Quest, B/T = 1/32 | 128K | -4.9 [-7.3, -2.7] pp | 360 |
| RocketKV-score, B/T = 1/32 | 32K | -1.4 [-3.4, +0.5] pp | 360 |
| RocketKV-score, B/T = 1/32 | 64K | -2.4 [-4.4, -0.7] pp | 360 |
| RocketKV-score, B/T = 1/32 | 128K | -1.6 [-3.4, +0.1] pp | 360 |
| ShadowKV-score, B/T = 1/32 | 32K | -1.0 [-2.4, +0.2] pp | 360 |
| ShadowKV-score, B/T = 1/32 | 64K | -1.0 [-2.5, +0.5] pp | 360 |
| ShadowKV-score, B/T = 1/32 | 128K | -2.7 [-4.4, -1.0] pp | 360 |
| Twilight-score, B/T = 1/32 | 32K | -0.3 [-2.0, +1.4] pp | 360 |
| Twilight-score, B/T = 1/32 | 64K | -1.0 [-2.4, +0.3] pp | 360 |
| Twilight-score, B/T = 1/32 | 128K | -0.4 [-1.8, +1.0] pp | 360 |
| oracle-page, B/T = 1/32 | 32K | -0.5 [-2.1, +1.1] pp | 360 |
| oracle-page, B/T = 1/32 | 64K | -1.2 [-2.6, +0.3] pp | 360 |
| oracle-page, B/T = 1/32 | 128K | -0.1 [-1.3, +1.2] pp | 360 |
| oracle-token, B/T = 1/32 | 32K | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token, B/T = 1/32 | 64K | +0.6 [-0.6, +1.7] pp | 360 |
| oracle-token, B/T = 1/32 | 128K | +0.5 [-0.5, +1.7] pp | 360 |
| random pages, B/T = 1/32 | 32K | -81.0 [-83.5, -78.5] pp | 360 |
| random pages, B/T = 1/32 | 64K | -80.8 [-83.3, -78.2] pp | 360 |
| random pages, B/T = 1/32 | 128K | -78.5 [-81.2, -75.7] pp | 360 |
| Quest, Llama-3.1-70B (chat), B1024 | 32K | -9.4 [-12.2, -6.7] pp | 360 |
| Quest, Llama-3.1-70B (chat), B1024 | 128K | -29.9 [-33.9, -26.0] pp | 360 |
| oracle-page, Llama-3.1-70B (chat), B1024 | 32K | -1.2 [-3.0, +0.6] pp | 360 |
| oracle-page, Llama-3.1-70B (chat), B1024 | 128K | -11.4 [-15.1, -7.8] pp | 360 |

**Leads to figure:** Figure 1, Figure 2, Figure 3b, Figure 4a, Figure 4b, Figure 5a, Figure 5b, Figure 7a.

### Table 13. Every measured value of the context length (attention) study. 26 values; 42 further cells were not run or cannot run

**What this table shows:** Every measured value of the context length (attention) study. 26 values; 42 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 32K | 0.683 [0.652, 0.713] share | 40 |
| Quest | 64K | 0.628 [0.594, 0.662] share | 40 |
| RocketKV-score | 32K | 0.751 [0.726, 0.775] share | 40 |
| RocketKV-score | 64K | 0.709 [0.677, 0.739] share | 40 |
| ShadowKV-score | 32K | 0.787 [0.766, 0.807] share | 40 |
| ShadowKV-score | 64K | 0.747 [0.724, 0.770] share | 40 |
| Twilight-score | 32K | 0.858 [0.841, 0.874] share | 40 |
| Twilight-score | 64K | 0.819 [0.798, 0.841] share | 40 |
| oracle-page | 32K | 0.857 [0.840, 0.873] share | 40 |
| oracle-page | 64K | 0.822 [0.802, 0.843] share | 40 |
| oracle-token | 32K | 0.943 [0.935, 0.951] share | 40 |
| oracle-token | 64K | 0.915 [0.904, 0.927] share | 40 |
| random pages | 32K | 0.032 [0.031, 0.032] share | 40 |
| random pages | 64K | 0.016 [0.016, 0.016] share | 40 |
| RocketKV-score, B/T = 1/32 | 32K | 0.751 [0.726, 0.775] share | 40 |
| RocketKV-score, B/T = 1/32 | 64K | 0.778 [0.751, 0.806] share | 40 |
| ShadowKV-score, B/T = 1/32 | 32K | 0.787 [0.766, 0.807] share | 40 |
| ShadowKV-score, B/T = 1/32 | 64K | 0.792 [0.770, 0.814] share | 40 |
| Twilight-score, B/T = 1/32 | 32K | 0.858 [0.841, 0.874] share | 40 |
| Twilight-score, B/T = 1/32 | 64K | 0.866 [0.849, 0.882] share | 40 |
| oracle-page, B/T = 1/32 | 32K | 0.857 [0.840, 0.873] share | 40 |
| oracle-page, B/T = 1/32 | 64K | 0.867 [0.851, 0.883] share | 40 |
| oracle-token, B/T = 1/32 | 32K | 0.943 [0.935, 0.951] share | 40 |
| oracle-token, B/T = 1/32 | 64K | 0.942 [0.934, 0.950] share | 40 |
| random pages, B/T = 1/32 | 32K | 0.032 [0.031, 0.032] share | 40 |
| random pages, B/T = 1/32 | 64K | 0.031 [0.031, 0.032] share | 40 |

**Leads to figure:** Figure 7a.

### Table 14. Every measured value of the model (32k, b = 1,024) study. 47 values; 17 further cells were not run or cannot run

**What this table shows:** Every measured value of the model (32k, b = 1,024) study. 47 values; 17 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | Qwen3.5-9B (raw prompt) | -5.6 [-8.0, -3.1] pp | 360 |
| Quest | Qwen3-8B (raw prompt) | -28.8 [-32.6, -25.1] pp | 360 |
| Quest | Llama-3.1-8B | -16.5 [-21.2, -11.9] pp | 181 |
| Quest | Llama-3-8B-1048k | 70.7 [64.8, 76.4] % | 181 |
| Quest | Llama-3.1-70B (chat) | -9.4 [-12.2, -6.7] pp | 360 |
| Quest | Qwen4-35B-A3B | -0.5 [-2.4, +1.5] pp | 360 |
| Quest | Qwen3.5-122B-A10B | -0.9 [-2.6, +0.7] pp | 360 |
| Quest | Llama-4-Scout | -3.2 [-5.5, -0.8] pp | 360 |
| RocketKV-score | Qwen3.5-9B (raw prompt) | -1.4 [-3.4, +0.5] pp | 360 |
| RocketKV-score | Qwen3-8B (raw prompt) | 68.7 [62.7, 74.5] % | 181 |
| RocketKV-score | Llama-3.1-8B | -12.3 [-16.1, -8.5] pp | 181 |
| RocketKV-score | Llama-3-8B-1048k | 71.3 [65.7, 76.8] % | 181 |
| RocketKV-score | Qwen3.5-122B-A10B | -0.8 [-2.4, +0.7] pp | 360 |
| RocketKV-score | Llama-4-Scout | -1.7 [-4.1, +0.7] pp | 360 |
| ShadowKV-score | Qwen3.5-9B (raw prompt) | -1.0 [-2.4, +0.2] pp | 360 |
| ShadowKV-score | Qwen3-8B (raw prompt) | 68.3 [62.1, 74.4] % | 181 |
| ShadowKV-score | Llama-3.1-8B | -52.9 [-57.7, -48.1] pp | 181 |
| ShadowKV-score | Llama-3-8B-1048k | 15.2 [11.0, 19.7] % | 181 |
| ShadowKV-score | Qwen3.5-122B-A10B | -0.9 [-2.5, +0.6] pp | 360 |
| ShadowKV-score | Llama-4-Scout | -6.3 [-8.7, -3.9] pp | 360 |
| Twilight-score | Qwen3.5-9B (raw prompt) | -0.3 [-2.0, +1.4] pp | 360 |
| Twilight-score | Qwen3-8B (raw prompt) | 83.9 [79.0, 88.4] % | 181 |
| Twilight-score | Llama-3.1-8B | -5.5 [-9.2, -2.0] pp | 181 |
| Twilight-score | Llama-3-8B-1048k | 76.3 [71.0, 81.2] % | 181 |
| Twilight-score | Qwen3.5-122B-A10B | -0.8 [-2.2, +0.5] pp | 360 |
| Twilight-score | Llama-4-Scout | +0.5 [-1.0, +2.1] pp | 360 |
| LServe (engine) | Llama-3-8B-1048k | -7.2 [-11.2, -3.5] pp | 181 |
| oracle-page | Qwen3.5-9B (raw prompt) | -0.5 [-2.1, +1.1] pp | 360 |
| oracle-page | Qwen3-8B (raw prompt) | -1.8 [-4.1, +0.4] pp | 360 |
| oracle-page | Llama-3.1-8B | -5.6 [-9.3, -1.9] pp | 181 |
| oracle-page | Llama-3-8B-1048k | 76.8 [71.6, 81.8] % | 181 |
| oracle-page | Llama-3.1-70B (chat) | -1.2 [-3.0, +0.6] pp | 360 |
| oracle-page | Qwen4-35B-A3B | -0.4 [-1.8, +1.0] pp | 360 |
| oracle-page | Qwen3.5-122B-A10B | -0.4 [-1.7, +0.8] pp | 360 |
| oracle-page | Llama-4-Scout | +1.0 [-0.2, +2.4] pp | 360 |
| oracle-token | Qwen3.5-9B (raw prompt) | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | Qwen3-8B (raw prompt) | +0.8 [-1.0, +2.7] pp | 360 |
| oracle-token | Llama-3.1-8B | -2.6 [-5.1, -0.3] pp | 181 |
| oracle-token | Qwen3.5-122B-A10B | -0.3 [-1.4, +0.6] pp | 360 |
| oracle-token | Llama-4-Scout | +1.0 [-0.1, +2.2] pp | 360 |
| random pages | Qwen3.5-9B (raw prompt) | -81.0 [-83.5, -78.5] pp | 360 |
| random pages | Qwen3-8B (raw prompt) | -85.6 [-88.2, -83.0] pp | 360 |
| random pages | Llama-3.1-8B | -87.0 [-90.5, -83.5] pp | 181 |
| random pages | Qwen3.5-122B-A10B | -79.1 [-81.7, -76.3] pp | 360 |
| random pages | Llama-4-Scout | -65.1 [-68.1, -61.9] pp | 360 |
| oracle-token | Qwen4-35B-A3B | +0.6 [-0.3, +1.6] pp (B = 2,048) | 360 |
| random pages | Qwen4-35B-A3B | -67.4 [-70.0, -64.8] pp (B = 2,048) | 360 |

**Leads to figure:** Figure 1, Figure 2, Figure 7a.

### Table 15. Every measured value of the model (32k, b = 1,024) (attention) study. 22 values; 42 further cells were not run or cannot run

**What this table shows:** Every measured value of the model (32k, b = 1,024) (attention) study. 22 values; 42 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | Qwen3.5-9B (raw prompt) | 0.683 [0.652, 0.713] share | 40 |
| Quest | Qwen3-8B (raw prompt) | 0.817 [0.810, 0.823] share | 30 |
| RocketKV-score | Qwen3.5-9B (raw prompt) | 0.751 [0.726, 0.775] share | 40 |
| ShadowKV-score | Qwen3.5-9B (raw prompt) | 0.787 [0.766, 0.807] share | 40 |
| Twilight-score | Qwen3.5-9B (raw prompt) | 0.858 [0.841, 0.874] share | 40 |
| oracle-page | Qwen3.5-9B (raw prompt) | 0.857 [0.840, 0.873] share | 40 |
| oracle-page | Qwen3-8B (raw prompt) | 0.915 [0.913, 0.916] share | 30 |
| oracle-token | Qwen3.5-9B (raw prompt) | 0.943 [0.935, 0.951] share | 40 |
| oracle-token | Qwen3-8B (raw prompt) | 0.961 [0.960, 0.962] share | 30 |
| random pages | Qwen3.5-9B (raw prompt) | 0.032 [0.031, 0.032] share | 40 |
| random pages | Qwen3-8B (raw prompt) | 0.085 [0.085, 0.085] share | 30 |
| Quest | Qwen4-35B-A3B | 0.526 [0.500, 0.556] share | 45 |
| Quest | Qwen3.5-122B-A10B | 0.663 [0.643, 0.683] share | 45 |
| RocketKV-score | Qwen3.5-122B-A10B | 0.729 [0.711, 0.747] share | 45 |
| ShadowKV-score | Qwen3.5-122B-A10B | 0.780 [0.766, 0.795] share | 45 |
| Twilight-score | Qwen3.5-122B-A10B | 0.814 [0.801, 0.827] share | 45 |
| oracle-page | Qwen4-35B-A3B | 0.700 [0.681, 0.721] share | 45 |
| oracle-page | Qwen3.5-122B-A10B | 0.816 [0.803, 0.829] share | 45 |
| oracle-token | Qwen4-35B-A3B | 0.844 [0.834, 0.855] share | 45 |
| oracle-token | Qwen3.5-122B-A10B | 0.900 [0.893, 0.908] share | 45 |
| random pages | Qwen4-35B-A3B | 0.032 [0.032, 0.032] share | 45 |
| random pages | Qwen3.5-122B-A10B | 0.032 [0.032, 0.032] share | 45 |

**Leads to figure:** Figure 7a.

### Table 16. Every measured value of the model size (chat prompt) study. 12 values; 18 further cells were not run or cannot run

**What this table shows:** Every measured value of the model size (chat prompt) study. 12 values; 18 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | Qwen3.5-2B | -5.1 [-6.7, -3.6] pp | 360 |
| Quest | Qwen3.5-9B | -2.4 [-4.1, -0.7] pp | 360 |
| Quest | Qwen3.5-27B | -0.3 [-1.8, +1.2] pp | 360 |
| Quest | Qwen3-8B | -23.7 [-27.2, -20.2] pp | 360 |
| Quest | Qwen3-14B | -16.3 [-19.5, -13.1] pp | 360 |
| Quest | Qwen3-32B | -20.1 [-23.7, -16.6] pp | 360 |
| oracle-page | Qwen3.5-2B | -2.8 [-4.2, -1.4] pp | 360 |
| oracle-page | Qwen3.5-9B | +0.2 [-0.3, +0.8] pp | 360 |
| oracle-page | Qwen3.5-27B | -0.1 [-0.9, +0.7] pp | 360 |
| oracle-page | Qwen3-8B | -1.6 [-3.6, +0.4] pp | 360 |
| oracle-page | Qwen3-14B | -1.1 [-2.9, +0.6] pp | 360 |
| oracle-page | Qwen3-32B | -2.0 [-3.5, -0.6] pp | 360 |

**Leads to figure:** no figure.

### Table 17. Every measured value of the model size (chat prompt) (attention) study. 1 value; 29 further cells were not run or cannot run

**What this table shows:** Every measured value of the model size (chat prompt) (attention) study. 1 value; 29 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | Qwen3-14B | +0.008 [+0.004, +0.013] share | 80 |

**Leads to figure:** no figure.

### Table 18. Every measured value of the page size study. 18 values; 12 further cells were not run or cannot run

**What this table shows:** Every measured value of the page size study. 18 values; 12 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B chat | 16 tokens | -2.4 [-4.1, -0.7] pp | 360 |
| Quest, Qwen3.5-9B chat | 32 tokens | -12.7 [-15.9, -9.4] pp | 360 |
| Quest, Qwen3.5-9B chat | 64 tokens | -24.5 [-27.9, -21.1] pp | 360 |
| Quest, Qwen3.5-9B raw | 16 tokens | -5.6 [-8.0, -3.1] pp | 360 |
| Quest, Qwen3.5-9B raw | 32 tokens | -17.0 [-20.6, -13.4] pp | 360 |
| RocketKV-score, raw: change vs 16 | 32 tokens | -11.2 [-14.4, -7.9] pp | 360 |
| RocketKV-score, raw: change vs 16 | 64 tokens | -23.9 [-27.5, -20.2] pp | 360 |
| ShadowKV-score, raw: change vs 16 | 32 tokens | -0.8 [-2.1, +0.5] pp | 360 |
| ShadowKV-score, raw: change vs 16 | 64 tokens | -7.8 [-10.7, -5.0] pp | 360 |
| Twilight-score, raw: change vs 16 | 32 tokens | +0.3 [-0.5, +1.3] pp | 360 |
| Twilight-score, raw: change vs 16 | 64 tokens | -0.1 [-1.5, +1.3] pp | 360 |
| oracle-page, raw: change vs 16 | 32 tokens | +0.2 [-1.0, +1.4] pp | 360 |
| oracle-page, raw: change vs 16 | 64 tokens | +0.3 [-0.7, +1.3] pp | 360 |
| Quest, Qwen3-8B (raw prompt): change vs 16 | 32 tokens | -20.9 [-24.6, -17.3] pp | 360 |
| Quest, Qwen3-8B (raw prompt): change vs 16 | 64 tokens | -37.6 [-41.2, -34.1] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt): change vs 16 | 32 tokens | -0.9 [-2.6, +0.8] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt): change vs 16 | 64 tokens | -2.1 [-4.2, -0.1] pp | 360 |
| Quest, Llama-3.1-70B chat: 64-token pages at 4,096 tokens (64 pages held) minus 16-token pages at 1,024 | 64 tokens | -6.7 [-10.2, -3.3] pp | 360 |

**Leads to figure:** Figure 8.

### Table 19. Every measured value of the page size (attention) study. 9 values; 21 further cells were not run or cannot run

**What this table shows:** Every measured value of the page size (attention) study. 9 values; 21 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B raw | 16 tokens | 0.683 [0.652, 0.713] share | 40 |
| RocketKV-score, raw: change vs 16 | 32 tokens | -0.067 [-0.081, -0.054] share | 40 |
| RocketKV-score, raw: change vs 16 | 64 tokens | -0.152 [-0.172, -0.132] share | 40 |
| ShadowKV-score, raw: change vs 16 | 32 tokens | -0.022 [-0.031, -0.012] share | 40 |
| ShadowKV-score, raw: change vs 16 | 64 tokens | -0.067 [-0.082, -0.051] share | 40 |
| Twilight-score, raw: change vs 16 | 32 tokens | -0.031 [-0.036, -0.026] share | 40 |
| Twilight-score, raw: change vs 16 | 64 tokens | -0.064 [-0.071, -0.058] share | 40 |
| oracle-page, raw: change vs 16 | 32 tokens | -0.028 [-0.032, -0.024] share | 40 |
| oracle-page, raw: change vs 16 | 64 tokens | -0.059 [-0.068, -0.048] share | 40 |

**Leads to figure:** no figure.

### Table 20. Every measured value of the dense leading layers study. 25 values; 23 further cells were not run or cannot run

**What this table shows:** Every measured value of the dense leading layers study. 25 values; 23 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B chat | 0 | -2.2 [-4.5, +0.1] pp | 360 |
| Quest, Qwen3.5-9B chat | 1 | -2.3 [-4.4, -0.2] pp | 360 |
| Quest, Qwen3.5-9B chat | 2 | -2.4 [-4.1, -0.7] pp | 360 |
| Quest, Qwen3.5-9B chat | 4 | -0.5 [-1.8, +0.8] pp | 360 |
| Quest, Qwen3.5-9B chat | 8 | +0.0 [+0.0, +0.0] pp | 360 |
| Quest, Qwen3.5-9B raw | 2 | -5.6 [-8.0, -3.1] pp | 360 |
| Quest, Qwen3.5-9B raw | 4 | -2.3 [-4.1, -0.3] pp | 360 |
| RocketKV-score, raw: change vs 2 dense layers | 0 | -0.6 [-2.5, +1.4] pp | 360 |
| RocketKV-score, raw: change vs 2 dense layers | 4 | +2.2 [+0.5, +4.0] pp | 360 |
| RocketKV-score, raw: change vs 2 dense layers | 6 | +0.9 [-0.9, +2.6] pp | 360 |
| ShadowKV-score, raw: change vs 2 dense layers | 0 | -0.4 [-2.0, +1.2] pp | 360 |
| ShadowKV-score, raw: change vs 2 dense layers | 4 | +0.9 [-0.4, +2.2] pp | 360 |
| ShadowKV-score, raw: change vs 2 dense layers | 6 | +0.9 [-0.7, +2.5] pp | 360 |
| Twilight-score, raw: change vs 2 dense layers | 0 | -0.2 [-1.9, +1.5] pp | 360 |
| Twilight-score, raw: change vs 2 dense layers | 4 | -0.1 [-1.6, +1.3] pp | 360 |
| Twilight-score, raw: change vs 2 dense layers | 6 | +0.0 [-1.8, +1.8] pp | 360 |
| oracle-page, raw: change vs 2 dense layers | 0 | -0.1 [-1.9, +1.6] pp | 360 |
| oracle-page, raw: change vs 2 dense layers | 4 | +0.5 [-1.1, +2.1] pp | 360 |
| oracle-page, raw: change vs 2 dense layers | 6 | +0.3 [-1.5, +2.1] pp | 360 |
| Quest, Qwen3-8B chat | 0 | -41.9 [-45.6, -38.2] pp | 360 |
| Quest, Qwen3-8B chat | 1 | -29.1 [-32.5, -25.6] pp | 360 |
| Quest, Qwen3-8B chat | 2 | -23.7 [-27.1, -20.2] pp | 360 |
| Quest, Qwen3-8B chat | 4 | -22.0 [-25.3, -18.8] pp | 360 |
| Quest, Qwen3-8B chat | 8 | -17.7 [-20.8, -14.5] pp | 360 |
| Quest, Llama-3.1-70B chat: 7 minus 2 dense layers (paired change) | 8 | +2.5 [+0.2, +4.8] pp | 360 |

**Leads to figure:** Figure 8.

### Table 21. Every measured value of the dense leading layers (attention) study. 13 values; 35 further cells were not run or cannot run

**What this table shows:** Every measured value of the dense leading layers (attention) study. 13 values; 35 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B raw | 2 | 0.683 [0.652, 0.713] share | 40 |
| RocketKV-score, raw: change vs 2 dense layers | 0 | -0.002 [-0.012, +0.007] share | 40 |
| RocketKV-score, raw: change vs 2 dense layers | 4 | +0.004 [-0.007, +0.015] share | 40 |
| RocketKV-score, raw: change vs 2 dense layers | 6 | +0.002 [-0.012, +0.017] share | 40 |
| ShadowKV-score, raw: change vs 2 dense layers | 0 | -0.004 [-0.014, +0.006] share | 40 |
| ShadowKV-score, raw: change vs 2 dense layers | 4 | -0.012 [-0.020, -0.004] share | 40 |
| ShadowKV-score, raw: change vs 2 dense layers | 6 | -0.024 [-0.035, -0.012] share | 40 |
| Twilight-score, raw: change vs 2 dense layers | 0 | -0.012 [-0.019, -0.006] share | 40 |
| Twilight-score, raw: change vs 2 dense layers | 4 | +0.005 [-0.002, +0.012] share | 40 |
| Twilight-score, raw: change vs 2 dense layers | 6 | -0.001 [-0.009, +0.008] share | 40 |
| oracle-page, raw: change vs 2 dense layers | 0 | -0.010 [-0.016, -0.006] share | 40 |
| oracle-page, raw: change vs 2 dense layers | 4 | +0.005 [+0.001, +0.009] share | 40 |
| oracle-page, raw: change vs 2 dense layers | 6 | +0.001 [-0.006, +0.009] share | 40 |

**Leads to figure:** no figure.

### Table 22. Every measured value of the question read densely study. 7 values; 7 further cells were not run or cannot run

**What this table shows:** Every measured value of the question read densely study. 7 values; 7 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B raw | tail-32 (sparse question) | -5.6 [-8.0, -3.1] pp | 360 |
| RocketKV-score, raw: dense question minus tail-32 | dense question | +0.9 [-0.9, +2.8] pp | 360 |
| ShadowKV-score, raw: dense question minus tail-32 | dense question | +0.6 [-0.7, +2.0] pp | 360 |
| Twilight-score, raw: dense question minus tail-32 | dense question | +0.4 [-0.6, +1.5] pp | 360 |
| oracle-page, raw: dense question minus tail-32 | dense question | +0.7 [-0.4, +1.9] pp | 360 |
| Quest, Qwen3-8B (raw prompt): dense question minus tail-32 | dense question | +10.6 [+7.0, +14.1] pp | 360 |
| oracle-page, Qwen3-8B (raw prompt): dense question minus tail-32 | dense question | +1.3 [-0.5, +3.2] pp | 360 |

**Leads to figure:** Figure 8.

### Table 23. Every measured value of the question read densely (attention) study. 5 values; 9 further cells were not run or cannot run

**What this table shows:** Every measured value of the question read densely (attention) study. 5 values; 9 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3.5-9B raw | tail-32 (sparse question) | 0.683 [0.652, 0.713] share | 40 |
| RocketKV-score, raw: dense question minus tail-32 | dense question | +0.102 [+0.076, +0.131] share | 40 |
| ShadowKV-score, raw: dense question minus tail-32 | dense question | +0.089 [+0.068, +0.113] share | 40 |
| Twilight-score, raw: dense question minus tail-32 | dense question | +0.060 [+0.044, +0.078] share | 40 |
| oracle-page, raw: dense question minus tail-32 | dense question | +0.062 [+0.045, +0.080] share | 40 |

**Leads to figure:** no figure.

### Table 24. Every measured value of the score precision study. 5 values; 5 further cells were not run or cannot run

**What this table shows:** Every measured value of the score precision study. 5 values; 5 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3-8B, 1,024 tokens: fp16 storage (the Quest kernel) minus fp32 scores, paired | fp16 / half2 scores | -2.2 [-5.0, +0.6] pp | 225 |
| Quest, Qwen3-8B, 1,024 tokens: half2 scores (LServe's selector) minus fp32 scores, paired | fp16 / half2 scores | -2.1 [-4.6, +0.4] pp | 225 |
| RocketKV-score | fp32 scores | -1.4 [-3.4, +0.5] pp | 360 |
| ShadowKV-score | fp32 scores | -1.0 [-2.4, +0.2] pp | 360 |
| Twilight-score | fp32 scores | -0.3 [-2.0, +1.4] pp | 360 |

**Leads to figure:** Figure 8.

### Table 25. Every measured value of the score precision (attention) study. 3 values; 7 further cells were not run or cannot run

**What this table shows:** Every measured value of the score precision (attention) study. 3 values; 7 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| RocketKV-score | fp32 scores | 0.751 [0.726, 0.775] share | 40 |
| ShadowKV-score | fp32 scores | 0.787 [0.766, 0.807] share | 40 |
| Twilight-score | fp32 scores | 0.858 [0.841, 0.874] share | 40 |

**Leads to figure:** no figure.

### Table 26. Every measured value of the page sharing under grouped-query attention study. 3 values; 13 further cells were not run or cannot run

**What this table shows:** Every measured value of the page sharing under grouped-query attention study. 3 values; 13 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3-8B (raw prompt): accuracy change vs one page set per KV group (paired) | pages shared by 2 KV groups | -12.0 [-15.1, -8.8] pp | 360 |
| Quest, Qwen3-8B (raw prompt): accuracy change vs one page set per KV group (paired) | pages shared by 3 KV groups | -21.9 [-25.6, -18.2] pp | 360 |
| Quest, Qwen3-8B (raw prompt): accuracy change vs one page set per KV group (paired) | pages per query head, same traffic | -21.6 [-25.3, -18.1] pp | 360 |

**Leads to figure:** Figure 8.

### Table 27. Every measured value of the page sharing under grouped-query attention (attention) study. 4 values; 12 further cells were not run or cannot run

**What this table shows:** Every measured value of the page sharing under grouped-query attention (attention) study. 4 values; 12 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3-8B (raw prompt): kept attention mass | one page set per KV group | 0.817 [0.810, 0.823] share | 30 |
| Quest, Qwen3-8B (raw prompt): kept attention mass | pages shared by 2 KV groups | 0.807 [0.801, 0.814] share | 30 |
| Quest, Qwen3-8B (raw prompt): kept attention mass | pages shared by 3 KV groups | 0.779 [0.771, 0.787] share | 30 |
| Quest, Qwen3-8B (raw prompt): kept attention mass | pages per query head, same traffic | 0.769 [0.762, 0.777] share | 30 |

**Leads to figure:** no figure.

### Table 28. Every measured value of the needle-page intervention study. 3 values; 3 further cells were not run or cannot run

**What this table shows:** Every measured value of the needle-page intervention study. 3 values; 3 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| oracle-page minus oracle-page with the needle page removed | change (pp) | +95.0 [+91.0, +98.0] pp | 100 |
| Quest with the needle page forced in minus Quest | change (pp) | +45.0 [+33.0, +56.0] pp | 100 |
| Quest with the question read densely minus Quest | change (pp) | +50.0 [+34.0, +66.0] pp | 100 |

**Leads to figure:** Figure 8.

### Table 29. Every measured value of the quest cuda kernel study. 1 value

**What this table shows:** Every measured value of the quest cuda kernel study. 1 value. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest kernel (page 16) minus dense | Gradient-1048k, 32K, 1,024 tokens | -3.9 [-7.6, -0.4] pp | 181 |

**Leads to figure:** Figure 1.

### Table 30. Every measured value of the engine decode time and memory (llama-3-8b-1048k, one a100-40gb) study. 5 values; 1 further cell was not run or cannot run

**What this table shows:** Every measured value of the engine decode time and memory (llama-3-8b-1048k, one a100-40gb) study. 5 values; 1 further cell was not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| LServe (B4096, interval 4), 32K | TPOT | 13.32 ms | 3 |
| OmniServe dense (same engine), 32K | TPOT | 17.71 ms | 3 |
| vLLM dense, 32K | TPOT | 16.64 ms | 3 |
| LServe (B4096, interval 4), 128K | TPOT | 13.63 ms | 3 |
| vLLM dense, 128K | TPOT | 28.17 ms | 3 |

**Leads to figure:** Figure 6a.

### Table 31. Every measured value of the decode-step time on qwen3.5-9b (one a100-40gb) study. 21 values

**What this table shows:** Every measured value of the decode-step time on qwen3.5-9b (one a100-40gb) study. 21 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 32K | 40.39 ms, share of step 0.0262 |  |
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 64K | 40.79 ms, share of step 0.0446 |  |
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 128K | 41.67 ms, share of step 0.0794 |  |
| Quest | 32K | 41.57 ms, speed-up ×0.9717 |  |
| Quest | 64K | 41.38 ms, speed-up ×0.9856 |  |
| Quest | 128K | 41.31 ms, speed-up ×1.0086 |  | [?]
| RocketKV-score | 32K | 42.11 ms, speed-up ×0.9593 |  |
| RocketKV-score | 64K | 41.92 ms, speed-up ×0.9729 |  |
| RocketKV-score | 128K | 42.06 ms, speed-up ×0.9907 |  |
| ShadowKV-score | 32K | 41.12 ms, speed-up ×0.9823 |  |
| ShadowKV-score | 64K | 40.97 ms, speed-up ×0.9955 |  |
| ShadowKV-score | 128K | 40.97 ms, speed-up ×1.0171 |  |
| Twilight-score | 32K | 41.52 ms, speed-up ×0.9728 |  |
| Twilight-score | 64K | 41.77 ms, speed-up ×0.9766 |  |
| Twilight-score | 128K | 42.41 ms, speed-up ×0.9826 |  |
| oracle-page | 32K | 41.74 ms, speed-up ×0.9678 |  |
| oracle-page | 64K | 42.29 ms, speed-up ×0.9645 |  |
| oracle-page | 128K | 43.41 ms, speed-up ×0.9599 |  |
| random pages | 32K | 41.03 ms, speed-up ×0.9846 |  |
| random pages | 64K | 40.93 ms, speed-up ×0.9967 |  |
| random pages | 128K | 40.85 ms, speed-up ×1.0201 |  |

**Leads to figure:** Figure 5b.

### Table 32. Every measured value of the kept attention mass and page recall (qwen3-8b) study. 11 values; 9 further cells were not run or cannot run

**What this table shows:** Every measured value of the kept attention mass and page recall (qwen3-8b) study. 11 values; 9 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest, Qwen3-8B: mass captured | 64 tokens | 0.413 [0.399, 0.428] share | 30 |
| Quest, Qwen3-8B: mass captured | 256 tokens | 0.661 [0.648, 0.674] share | 30 |
| Quest, Qwen3-8B: mass captured | 1,024 tokens | 0.817 [0.810, 0.823] share | 30 |
| Quest, Qwen3-8B: mass captured | 4,096 tokens | 0.905 [0.901, 0.909] share | 30 |
| Quest, Qwen3-8B: top-k page recall vs oracle-page | 64 tokens | 0.400 [0.382, 0.419] share | 30 |
| Quest, Qwen3-8B: top-k page recall vs oracle-page | 256 tokens | 0.563 [0.550, 0.578] share | 30 |
| Quest, Qwen3-8B: top-k page recall vs oracle-page | 1,024 tokens | 0.513 [0.505, 0.523] share | 30 |
| Quest, Qwen3-8B: top-k page recall vs oracle-page | 4,096 tokens | 0.592 [0.585, 0.598] share | 30 |
| oracle-page, Qwen3-8B: mass captured | 1,024 tokens | 0.915 [0.913, 0.916] share | 30 |
| oracle-token, Qwen3-8B: mass captured | 1,024 tokens | 0.961 [0.960, 0.962] share | 30 |
| random pages, Qwen3-8B: mass captured | 1,024 tokens | 0.085 [0.085, 0.085] share | 30 |

**Leads to figure:** no figure.

### Table 33. Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) study. 46 values; 6 further cells were not run or cannot run

**What this table shows:** Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) study. 46 values; 6 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 1,024 | 0.886 [0.843, 0.924] share | 24 |
| RocketKV-score | 512 | 0.788 [0.706, 0.855] share | 24 |
| RocketKV-score | 1,024 | 0.906 [0.863, 0.942] share | 24 |
| RocketKV-score | 2,048 | 0.954 [0.926, 0.977] share | 24 |
| RocketKV-score | 4,096 | 0.982 [0.969, 0.993] share | 24 |
| ShadowKV-score | 512 | 0.861 [0.827, 0.891] share | 24 |
| ShadowKV-score | 1,024 | 0.915 [0.891, 0.936] share | 24 |
| ShadowKV-score | 2,048 | 0.954 [0.939, 0.968] share | 24 |
| ShadowKV-score | 4,096 | 0.975 [0.964, 0.985] share | 24 |
| Twilight-score | 512 | 0.941 [0.918, 0.959] share | 24 |
| Twilight-score | 1,024 | 0.970 [0.951, 0.985] share | 24 |
| Twilight-score | 2,048 | 0.981 [0.967, 0.992] share | 24 |
| Twilight-score | 4,096 | 0.989 [0.980, 0.996] share | 24 |
| oracle-page | 512 | 0.941 [0.918, 0.959] share | 24 |
| oracle-page | 1,024 | 0.969 [0.952, 0.984] share | 24 |
| oracle-page | 2,048 | 0.982 [0.968, 0.992] share | 24 |
| oracle-page | 4,096 | 0.991 [0.983, 0.997] share | 24 |
| oracle-token | 512 | 0.980 [0.968, 0.989] share | 24 |
| oracle-token | 1,024 | 0.987 [0.979, 0.994] share | 24 |
| oracle-token | 2,048 | 0.993 [0.987, 0.997] share | 24 |
| oracle-token | 4,096 | 0.996 [0.993, 0.999] share | 24 |
| random pages | 512 | 0.014 [0.012, 0.015] share | 24 |
| random pages | 1,024 | 0.028 [0.025, 0.030] share | 24 |
| random pages | 2,048 | 0.058 [0.054, 0.062] share | 24 |
| random pages | 4,096 | 0.125 [0.121, 0.129] share | 24 |
| Quest: top-k recall | 1,024 | 0.516 [0.493, 0.538] share | 24 |
| RocketKV-score: top-k recall | 512 | 0.523 [0.491, 0.550] share | 24 |
| RocketKV-score: top-k recall | 1,024 | 0.556 [0.534, 0.576] share | 24 |
| RocketKV-score: top-k recall | 2,048 | 0.572 [0.553, 0.589] share | 24 |
| RocketKV-score: top-k recall | 4,096 | 0.609 [0.595, 0.622] share | 24 |
| ShadowKV-score: top-k recall | 512 | 0.513 [0.494, 0.533] share | 24 |
| ShadowKV-score: top-k recall | 1,024 | 0.520 [0.498, 0.544] share | 24 |
| ShadowKV-score: top-k recall | 2,048 | 0.550 [0.527, 0.571] share | 24 |
| ShadowKV-score: top-k recall | 4,096 | 0.601 [0.581, 0.618] share | 24 |
| Twilight-score: top-k recall | 512 | 0.902 [0.896, 0.908] share | 24 |
| Twilight-score: top-k recall | 1,024 | 0.913 [0.908, 0.918] share | 24 |
| Twilight-score: top-k recall | 2,048 | 0.917 [0.913, 0.920] share | 24 |
| Twilight-score: top-k recall | 4,096 | 0.924 [0.922, 0.926] share | 24 |
| oracle-page: top-k recall | 512 | 1.0 [1.0, 1.0] share | 24 |
| oracle-page: top-k recall | 1,024 | 1.0 [1.0, 1.0] share | 24 |
| oracle-page: top-k recall | 2,048 | 1.0 [1.0, 1.0] share | 24 |
| oracle-page: top-k recall | 4,096 | 1.0 [1.0, 1.0] share | 24 |
| random pages: top-k recall | 512 | 0.016 [0.016, 0.016] share | 24 |
| random pages: top-k recall | 1,024 | 0.031 [0.031, 0.032] share | 24 |
| random pages: top-k recall | 2,048 | 0.063 [0.063, 0.063] share | 24 |
| random pages: top-k recall | 4,096 | 0.126 [0.125, 0.126] share | 24 |

**Leads to figure:** Figure 7b.

### Table 34. Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) (attention) study. 25 values; 3 further cells were not run or cannot run

**What this table shows:** Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) (attention) study. 25 values; 3 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | 1,024 | 0.793 [0.769, 0.814] share | 24 |
| RocketKV-score | 512 | 0.767 [0.739, 0.792] share | 24 |
| RocketKV-score | 1,024 | 0.842 [0.824, 0.859] share | 24 |
| RocketKV-score | 2,048 | 0.887 [0.870, 0.902] share | 24 |
| RocketKV-score | 4,096 | 0.928 [0.915, 0.939] share | 24 |
| ShadowKV-score | 512 | 0.830 [0.816, 0.843] share | 24 |
| ShadowKV-score | 1,024 | 0.869 [0.855, 0.884] share | 24 |
| ShadowKV-score | 2,048 | 0.904 [0.893, 0.916] share | 24 |
| ShadowKV-score | 4,096 | 0.932 [0.923, 0.941] share | 24 |
| Twilight-score | 512 | 0.876 [0.862, 0.890] share | 24 |
| Twilight-score | 1,024 | 0.914 [0.902, 0.926] share | 24 |
| Twilight-score | 2,048 | 0.938 [0.928, 0.948] share | 24 |
| Twilight-score | 4,096 | 0.963 [0.956, 0.969] share | 24 |
| oracle-page | 512 | 0.879 [0.865, 0.892] share | 24 |
| oracle-page | 1,024 | 0.911 [0.898, 0.924] share | 24 |
| oracle-page | 2,048 | 0.938 [0.928, 0.948] share | 24 |
| oracle-page | 4,096 | 0.963 [0.956, 0.969] share | 24 |
| oracle-token | 512 | 0.944 [0.936, 0.952] share | 24 |
| oracle-token | 1,024 | 0.965 [0.960, 0.970] share | 24 |
| oracle-token | 2,048 | 0.977 [0.974, 0.981] share | 24 |
| oracle-token | 4,096 | 0.988 [0.986, 0.990] share | 24 |
| random pages | 512 | 0.262 [0.262, 0.262] share | 24 |
| random pages | 1,024 | 0.273 [0.273, 0.274] share | 24 |
| random pages | 2,048 | 0.297 [0.297, 0.297] share | 24 |
| random pages | 4,096 | 0.344 [0.344, 0.344] share | 24 |

**Leads to figure:** no figure.

### Table 35. Every measured value of the kept attention mass per layer (qwen3.5-9b) study. 48 values; 16 further cells were not run or cannot run

**What this table shows:** Every measured value of the kept attention mass per layer (qwen3.5-9b) study. 48 values; 16 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| layer 11 | Quest, 16-token pages, 1,024 tokens (chat) | 0.63 share | 40 |
| layer 11 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.031 [+0.009, +0.052] share | 40 |
| layer 11 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.794 share | 40 |
| layer 11 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.849 share | 40 |
| layer 11 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.895 share | 40 |
| layer 11 | oracle-page, 1,024 tokens (raw, probe set A) | 0.892 share | 40 |
| layer 11 | oracle-token, 1,024 tokens (raw, probe set A) | 0.958 share | 40 |
| layer 11 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |
| layer 15 | Quest, 16-token pages, 1,024 tokens (chat) | 0.56 share | 40 |
| layer 15 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.059 [+0.036, +0.082] share | 40 |
| layer 15 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.780 share | 40 |
| layer 15 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.829 share | 40 |
| layer 15 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.879 share | 40 |
| layer 15 | oracle-page, 1,024 tokens (raw, probe set A) | 0.879 share | 40 |
| layer 15 | oracle-token, 1,024 tokens (raw, probe set A) | 0.954 share | 40 |
| layer 15 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |
| layer 19 | Quest, 16-token pages, 1,024 tokens (chat) | 0.52 share | 40 |
| layer 19 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.079 [+0.052, +0.107] share | 40 |
| layer 19 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.789 share | 40 |
| layer 19 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.850 share | 40 |
| layer 19 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.895 share | 40 |
| layer 19 | oracle-page, 1,024 tokens (raw, probe set A) | 0.895 share | 40 |
| layer 19 | oracle-token, 1,024 tokens (raw, probe set A) | 0.959 share | 40 |
| layer 19 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |
| layer 23 | Quest, 16-token pages, 1,024 tokens (chat) | 0.47 share | 40 |
| layer 23 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.094 [+0.073, +0.116] share | 40 |
| layer 23 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.713 share | 40 |
| layer 23 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.742 share | 40 |
| layer 23 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.831 share | 40 |
| layer 23 | oracle-page, 1,024 tokens (raw, probe set A) | 0.830 share | 40 |
| layer 23 | oracle-token, 1,024 tokens (raw, probe set A) | 0.937 share | 40 |
| layer 23 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |
| layer 27 | Quest, 16-token pages, 1,024 tokens (chat) | 0.57 share | 40 |
| layer 27 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.076 [+0.057, +0.095] share | 40 |
| layer 27 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.694 share | 40 |
| layer 27 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.645 share | 40 |
| layer 27 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.795 share | 40 |
| layer 27 | oracle-page, 1,024 tokens (raw, probe set A) | 0.795 share | 40 |
| layer 27 | oracle-token, 1,024 tokens (raw, probe set A) | 0.921 share | 40 |
| layer 27 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |
| layer 31 | Quest, 16-token pages, 1,024 tokens (chat) | 0.59 share | 40 |
| layer 31 | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | +0.068 [+0.043, +0.093] share | 40 |
| layer 31 | RocketKV-score, 1,024 tokens (raw, probe set A) | 0.736 share | 40 |
| layer 31 | ShadowKV-score, 1,024 tokens (raw, probe set A) | 0.804 share | 40 |
| layer 31 | Twilight-score, 1,024 tokens (raw, probe set A) | 0.852 share | 40 |
| layer 31 | oracle-page, 1,024 tokens (raw, probe set A) | 0.851 share | 40 |
| layer 31 | oracle-token, 1,024 tokens (raw, probe set A) | 0.929 share | 40 |
| layer 31 | random pages, 1,024 tokens (raw, probe set A) | 0.032 share | 40 |

**Leads to figure:** no figure.

### Table 36. Every measured value of the needle kept per layer (qwen3.5-9b) study. 78 values

**What this table shows:** Every measured value of the needle kept per layer (qwen3.5-9b) study. 78 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| Quest | L11 | 0.877 share | 24 |
| Quest | L15 | 0.879 share | 24 |
| Quest | L19 | 0.918 share | 24 |
| Quest | L23 | 0.943 share | 24 |
| Quest | L27 | 0.883 share | 24 |
| Quest | L31 | 0.815 share | 24 |
| RocketKV-score | L11 | 0.880 share | 24 |
| RocketKV-score | L15 | 0.912 share | 24 |
| RocketKV-score | L19 | 0.944 share | 24 |
| RocketKV-score | L23 | 0.964 share | 24 |
| RocketKV-score | L27 | 0.901 share | 24 |
| RocketKV-score | L31 | 0.838 share | 24 |
| ShadowKV-score | L11 | 0.883 share | 24 |
| ShadowKV-score | L15 | 0.929 share | 24 |
| ShadowKV-score | L19 | 0.948 share | 24 |
| ShadowKV-score | L23 | 0.955 share | 24 |
| ShadowKV-score | L27 | 0.916 share | 24 |
| ShadowKV-score | L31 | 0.857 share | 24 |
| Twilight-score | L11 | 0.961 share | 24 |
| Twilight-score | L15 | 0.978 share | 24 |
| Twilight-score | L19 | 0.980 share | 24 |
| Twilight-score | L23 | 0.990 share | 24 |
| Twilight-score | L27 | 0.967 share | 24 |
| Twilight-score | L31 | 0.941 share | 24 |
| oracle-page | L11 | 0.962 share | 24 |
| oracle-page | L15 | 0.975 share | 24 |
| oracle-page | L19 | 0.981 share | 24 |
| oracle-page | L23 | 0.989 share | 24 |
| oracle-page | L27 | 0.968 share | 24 |
| oracle-page | L31 | 0.941 share | 24 |
| oracle-token | L11 | 0.983 share | 24 |
| oracle-token | L15 | 0.995 share | 24 |
| oracle-token | L19 | 0.998 share | 24 |
| oracle-token | L23 | 0.997 share | 24 |
| oracle-token | L27 | 0.991 share | 24 |
| oracle-token | L31 | 0.961 share | 24 |
| random pages | L11 | 0.032 share | 24 |
| random pages | L15 | 0.026 share | 24 |
| random pages | L19 | 0.028 share | 24 |
| random pages | L23 | 0.027 share | 24 |
| random pages | L27 | 0.026 share | 24 |
| random pages | L31 | 0.027 share | 24 |
| Quest: top-k recall | L11 | 0.556 share | 24 |
| Quest: top-k recall | L15 | 0.521 share | 24 |
| Quest: top-k recall | L19 | 0.517 share | 24 |
| Quest: top-k recall | L23 | 0.488 share | 24 |
| Quest: top-k recall | L27 | 0.518 share | 24 |
| Quest: top-k recall | L31 | 0.498 share | 24 |
| RocketKV-score: top-k recall | L11 | 0.586 share | 24 |
| RocketKV-score: top-k recall | L15 | 0.568 share | 24 |
| RocketKV-score: top-k recall | L19 | 0.560 share | 24 |
| RocketKV-score: top-k recall | L23 | 0.532 share | 24 |
| RocketKV-score: top-k recall | L27 | 0.554 share | 24 |
| RocketKV-score: top-k recall | L31 | 0.535 share | 24 |
| ShadowKV-score: top-k recall | L11 | 0.562 share | 24 |
| ShadowKV-score: top-k recall | L15 | 0.531 share | 24 |
| ShadowKV-score: top-k recall | L19 | 0.520 share | 24 |
| ShadowKV-score: top-k recall | L23 | 0.505 share | 24 |
| ShadowKV-score: top-k recall | L27 | 0.472 share | 24 |
| ShadowKV-score: top-k recall | L31 | 0.531 share | 24 |
| Twilight-score: top-k recall | L11 | 0.899 share | 24 |
| Twilight-score: top-k recall | L15 | 0.908 share | 24 |
| Twilight-score: top-k recall | L19 | 0.907 share | 24 |
| Twilight-score: top-k recall | L23 | 0.920 share | 24 |
| Twilight-score: top-k recall | L27 | 0.927 share | 24 |
| Twilight-score: top-k recall | L31 | 0.918 share | 24 |
| oracle-page: top-k recall | L11 | 1.0 share | 24 |
| oracle-page: top-k recall | L15 | 1.0 share | 24 |
| oracle-page: top-k recall | L19 | 1.0 share | 24 |
| oracle-page: top-k recall | L23 | 1.0 share | 24 |
| oracle-page: top-k recall | L27 | 1.0 share | 24 |
| oracle-page: top-k recall | L31 | 1.0 share | 24 |
| random pages: top-k recall | L11 | 0.032 share | 24 |
| random pages: top-k recall | L15 | 0.031 share | 24 |
| random pages: top-k recall | L19 | 0.031 share | 24 |
| random pages: top-k recall | L23 | 0.031 share | 24 |
| random pages: top-k recall | L27 | 0.031 share | 24 |
| random pages: top-k recall | L31 | 0.032 share | 24 |

**Leads to figure:** no figure.

### Table 37. Every measured value of the budget sweep study. 23 values; 37 further cells were not run or cannot run[?]

**What this table shows:** Every measured value of the budget sweep study. 23 values; 37 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 512 | -81.6 [-84.5, -78.6] pp | 360 |
| StreamingLLM | 1,024 | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM | 2,048 | -69.6 [-73.1, -66.1] pp | 360 |
| StreamingLLM | 4,096 | -58.8 [-62.2, -55.1] pp | 360 |
| SnapKV | 512 | -23.0 [-25.5, -20.5] pp | 360 |
| SnapKV | 1,024 | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV | 2,048 | -3.4 [-4.7, -2.1] pp | 360 |
| SnapKV | 4,096 | +0.0 [-1.0, +1.2] pp | 360 |
| H2O | 512 | -71.4 [-74.3, -68.6] pp | 360 |
| H2O | 1,024 | -63.0 [-65.9, -60.1] pp | 360 |
| H2O | 2,048 | -55.2 [-58.0, -52.5] pp | 360 |
| H2O | 4,096 | -49.8 [-52.8, -46.6] pp | 360 |
| oracle-token | 512 | +0.8 [-0.3, +1.9] pp | 360 |
| oracle-token | 1,024 | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | 2,048 | +0.6 [-0.6, +1.7] pp | 360 |
| oracle-token | 4,096 | +0.6 [+0.0, +1.4] pp | 360 |
| StreamingLLM, Qwen3-8B (raw prompt) | 1,024 | -76.6 [-79.8, -73.4] pp | 360 |
| StreamingLLM (600 items), Qwen3-8B (raw prompt) | 256 | -85.4 [-87.5, -83.4] pp | 600 |
| StreamingLLM (600 items), Qwen3-8B (raw prompt) | 4,096 | -67.3 [-69.9, -64.6] pp | 600 |
| SnapKV (600 items), Qwen3-8B (raw prompt) | 1,024 | -14.8 [-16.8, -12.8] pp | 600 |
| SnapKV (600 items), Qwen3-8B (raw prompt) | 4,096 | -3.8 [-5.2, -2.4] pp | 600 |
| H2O (600 items), Qwen3-8B (raw prompt) | 4,096 | -47.7 [-50.0, -45.4] pp | 600 |
| oracle-token (600 items), Qwen3-8B (raw prompt) | 4,096 | +0.1 [-0.9, +1.1] pp | 600 |

**Leads to figure:** Figure 3a, Figure 3c, Figure 5a, Figure 7a.

### Table 38. Every measured value of the budget sweep (attention) study. 16 values; 44 further cells were not run or cannot run

**What this table shows:** Every measured value of the budget sweep (attention) study. 16 values; 44 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 512 | 0.450 [0.416, 0.483] share | 40 |
| StreamingLLM | 1,024 | 0.452 [0.421, 0.483] share | 40 |
| StreamingLLM | 2,048 | 0.465 [0.438, 0.490] share | 40 |
| StreamingLLM | 4,096 | 0.510 [0.479, 0.539] share | 40 |
| SnapKV | 512 | 0.762 [0.737, 0.787] share | 40 |
| SnapKV | 1,024 | 0.810 [0.786, 0.832] share | 40 |
| SnapKV | 2,048 | 0.854 [0.835, 0.872] share | 40 |
| SnapKV | 4,096 | 0.886 [0.869, 0.902] share | 40 |
| H2O | 512 | 0.623 [0.597, 0.648] share | 40 |
| H2O | 1,024 | 0.661 [0.635, 0.686] share | 40 |
| H2O | 2,048 | 0.710 [0.684, 0.736] share | 40 |
| H2O | 4,096 | 0.773 [0.747, 0.799] share | 40 |
| oracle-token | 512 | 0.912 [0.901, 0.922] share | 40 |
| oracle-token | 1,024 | 0.943 [0.935, 0.951] share | 40 |
| oracle-token | 2,048 | 0.964 [0.958, 0.969] share | 40 |
| oracle-token | 4,096 | 0.980 [0.977, 0.983] share | 40 |

**Leads to figure:** Figure 7a.

### Table 39. Every measured value of the context length study. 24 values; 6 further cells were not run or cannot run[?]

**What this table shows:** Every measured value of the context length study. 24 values; 6 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 32K | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM | 64K | -78.7 [-81.2, -76.2] pp | 360 |
| StreamingLLM | 128K | -79.2 [-81.9, -76.5] pp | 360 |
| StreamingLLM, B/T = 1/32 | 32K | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM, B/T = 1/32 | 64K | -75.0 [-77.7, -72.2] pp | 360 |
| StreamingLLM, B/T = 1/32 | 128K | -72.1 [-74.7, -69.4] pp | 360 |
| SnapKV | 32K | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV | 64K | -13.2 [-15.4, -11.0] pp | 360 |
| SnapKV | 128K | -14.1 [-16.4, -11.9] pp | 360 |
| SnapKV, B/T = 1/32 | 32K | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV, B/T = 1/32 | 64K | -6.9 [-8.8, -5.1] pp | 360 |
| SnapKV, B/T = 1/32 | 128K | -3.0 [-4.3, -1.7] pp | 360 |
| H2O | 32K | -63.0 [-65.9, -60.1] pp | 360 |
| H2O | 64K | -68.8 [-71.6, -66.0] pp | 360 |
| H2O | 128K | -71.4 [-74.2, -68.7] pp | 360 |
| H2O, B/T = 1/32 | 32K | -63.0 [-65.9, -60.1] pp | 360 |
| H2O, B/T = 1/32 | 64K | -60.8 [-63.7, -57.9] pp | 360 |
| H2O, B/T = 1/32 | 128K | -59.7 [-62.7, -56.8] pp | 360 |
| oracle-token | 32K | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | 64K | -0.2 [-1.5, +1.1] pp | 360 |
| oracle-token | 128K | -0.3 [-1.9, +1.2] pp | 360 |
| oracle-token, B/T = 1/32 | 32K | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token, B/T = 1/32 | 64K | +0.6 [-0.6, +1.7] pp | 360 |
| oracle-token, B/T = 1/32 | 128K | +0.5 [-0.5, +1.7] pp | 360 |

**Leads to figure:** Figure 4a, Figure 4b, Figure 5a, Figure 5b.

### Table 40. Every measured value of the context length (attention) study. 16 values; 14 further cells were not run or cannot run

**What this table shows:** Every measured value of the context length (attention) study. 16 values; 14 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 32K | 0.452 [0.421, 0.483] share | 40 |
| StreamingLLM | 64K | 0.450 [0.417, 0.484] share | 40 |
| StreamingLLM, B/T = 1/32 | 32K | 0.452 [0.421, 0.483] share | 40 |
| StreamingLLM, B/T = 1/32 | 64K | 0.456 [0.423, 0.489] share | 40 |
| SnapKV | 32K | 0.810 [0.786, 0.832] share | 40 |
| SnapKV | 64K | 0.773 [0.745, 0.801] share | 40 |
| SnapKV, B/T = 1/32 | 32K | 0.810 [0.786, 0.832] share | 40 |
| SnapKV, B/T = 1/32 | 64K | 0.812 [0.785, 0.839] share | 40 |
| H2O | 32K | 0.661 [0.635, 0.686] share | 40 |
| H2O | 64K | 0.644 [0.608, 0.676] share | 40 |
| H2O, B/T = 1/32 | 32K | 0.661 [0.635, 0.686] share | 40 |
| H2O, B/T = 1/32 | 64K | 0.676 [0.638, 0.711] share | 40 |
| oracle-token | 32K | 0.943 [0.935, 0.951] share | 40 |
| oracle-token | 64K | 0.915 [0.904, 0.927] share | 40 |
| oracle-token, B/T = 1/32 | 32K | 0.943 [0.935, 0.951] share | 40 |
| oracle-token, B/T = 1/32 | 64K | 0.942 [0.934, 0.950] share | 40 |

**Leads to figure:** no figure.

### Table 41. Every measured value of the model (32k, b = 1,024) study. 24 values; 24 further cells were not run or cannot run

**What this table shows:** Every measured value of the model (32k, b = 1,024) study. 24 values; 24 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | Qwen3.5-9B (raw prompt) | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM | Qwen3-8B (raw prompt) | -76.6 [-79.8, -73.4] pp | 360 |
| StreamingLLM | Llama-3.1-8B | -73.7 [-77.8, -69.5] pp | 181 |
| StreamingLLM | Llama-3-8B-1048k | -56.7 [-61.5, -51.8] pp | 181 |
| StreamingLLM | Qwen3.5-122B-A10B | -76.7 [-79.3, -73.9] pp | 360 |
| StreamingLLM | Llama-4-Scout | -64.2 [-67.7, -60.7] pp | 360 |
| SnapKV | Qwen3.5-9B (raw prompt) | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV | Qwen3-8B (raw prompt) | -14.8 [-16.8, -12.8] pp | 600 |
| SnapKV | Llama-3.1-8B | -9.2 [-12.3, -6.2] pp | 181 |
| SnapKV | Qwen3.5-122B-A10B | -10.0 [-11.7, -8.5] pp | 360 |
| SnapKV | Llama-4-Scout | -1.8 [-3.5, +0.1] pp | 360 |
| H2O | Qwen3.5-9B (raw prompt) | -63.0 [-65.9, -60.1] pp | 360 |
| H2O | Llama-3.1-8B | -63.9 [-68.2, -59.5] pp | 181 |
| H2O | Qwen3.5-122B-A10B | -59.2 [-61.7, -56.8] pp | 360 |
| H2O | Llama-4-Scout | -48.9 [-52.1, -45.6] pp | 360 |
| oracle-token | Qwen3.5-9B (raw prompt) | +0.8 [+0.0, +1.9] pp | 360 |
| oracle-token | Qwen3-8B (raw prompt) | +0.8 [-1.0, +2.7] pp | 360 |
| oracle-token | Llama-3.1-8B | -2.6 [-5.1, -0.3] pp | 181 |
| oracle-token | Qwen3.5-122B-A10B | -0.3 [-1.4, +0.6] pp | 360 |
| oracle-token | Llama-4-Scout | +1.0 [-0.1, +2.2] pp | 360 |
| StreamingLLM | Llama-3.1-70B (chat) | -74.4 [-77.4, -71.5] pp (from a separate run on the same 360 items that reads the prompt in one pass; vs that run's own dense, 92.1%) | 360 |
| SnapKV | Llama-3.1-70B (chat) | -8.4 [-9.4, -7.5] pp (from a separate run on the same 360 items that reads the prompt in one pass; vs that run's own dense, 92.1%) | 360 |
| H2O | Llama-3.1-70B (chat) | -55.6 [-57.8, -53.5] pp (from a separate run on the same 360 items that reads the prompt in one pass; vs that run's own dense, 92.1%) | 360 |
| oracle-token | Qwen4-35B-A3B | +0.6 [-0.3, +1.6] pp (B = 2,048) | 360 |

**Leads to figure:** Figure 1, Figure 2.

### Table 42. Every measured value of the model (32k, b = 1,024) (attention) study. 12 values;[?]

**What this table shows:** Every measured value of the model (32k, b = 1,024) (attention) study. 12 values; 36 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | Qwen3.5-9B (raw prompt) | 0.452 [0.421, 0.483] share | 40 |
| SnapKV | Qwen3.5-9B (raw prompt) | 0.810 [0.786, 0.832] share | 40 |
| H2O | Qwen3.5-9B (raw prompt) | 0.661 [0.635, 0.686] share | 40 |
| oracle-token | Qwen3.5-9B (raw prompt) | 0.943 [0.935, 0.951] share | 40 |
| StreamingLLM | Llama-3.1-70B (chat) | 0.772 [0.758, 0.786] share | 45 |
| StreamingLLM | Qwen3.5-122B-A10B | 0.525 [0.505, 0.546] share | 45 |
| SnapKV | Llama-3.1-70B (chat) | 0.847 [0.837, 0.857] share | 45 |
| SnapKV | Qwen3.5-122B-A10B | 0.737 [0.713, 0.761] share | 45 |
| H2O | Llama-3.1-70B (chat) | 0.827 [0.815, 0.839] share | 45 |
| H2O | Qwen3.5-122B-A10B | 0.634 [0.604, 0.663] share | 45 |
| oracle-token | Qwen4-35B-A3B | 0.844 [0.834, 0.855] share | 45 |
| oracle-token | Qwen3.5-122B-A10B | 0.900 [0.893, 0.908] share | 45 |

**Leads to figure:** no figure.

### Table 43. Every measured value of the engine decode time and memory (llama-3-8b-1048k, one a100-40gb) study. 4 values; 8 further cells were not run or cannot run

**What this table shows:** Every measured value of the engine decode time and memory (llama-3-8b-1048k, one a100-40gb) study. 4 values; 8 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM, 32K: TPOT (ms) | decode TPOT | 31.28 ms | 3 |
| StreamingLLM, 32K: TPOT (ms) | KV memory | 21.43 [21.43, 21.43] GiB | 3 |
| StreamingLLM, 128K: TPOT (ms) | decode TPOT | 43.10 ms | 3 |
| StreamingLLM, 128K: TPOT (ms) | KV memory | 38.09 [38.09, 38.09] GiB | 3 |

**Leads to figure:** Figure 6a, Figure 6b.

### Table 44. Every measured value of the decode-step time on qwen3.5-9b (one a100-40gb) study. 15 values

**What this table shows:** Every measured value of the decode-step time on qwen3.5-9b (one a100-40gb) study. 15 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 32K | 40.39 ms, share of step 0.0262 |  |
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 64K | 40.79 ms, share of step 0.0446 |  |
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 128K | 41.67 ms, share of step 0.0794 |  |
| StreamingLLM | 32K | 40.03 ms, speed-up ×1.0091 |  |
| StreamingLLM | 64K | 39.85 ms, speed-up ×1.0235 |  |
| StreamingLLM | 128K | 39.61 ms, speed-up ×1.0519 |  |
| SnapKV | 32K | 40.03 ms, speed-up ×1.0091 |  |
| SnapKV | 64K | 39.85 ms, speed-up ×1.0235 |  |
| SnapKV | 128K | 39.61 ms, speed-up ×1.0519 |  |
| H2O | 32K | 40.59 ms, speed-up ×0.9952 |  |
| H2O | 64K | 40.42 ms, speed-up ×1.0092 |  |
| H2O | 128K | 40.18 ms, speed-up ×1.0372 |  |
| oracle-token | 32K | 41.58 ms, speed-up ×0.9715 |  |
| oracle-token | 64K | 41.88 ms, speed-up ×0.9741 |  |
| oracle-token | 128K | 42.96 ms, speed-up ×0.9700 |  |

**Leads to figure:** Figure 5b.

### Table 45. Every measured value of the eviction settings study. 14 values; 5 further cells were not run or cannot run

**What this table shows:** Every measured value of the eviction settings study. 14 values; 5 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM: attention-sink tokens from 4 (default) to 1 (paper setting) | default setting | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM: attention-sink tokens from 4 (default) to 1 (paper setting) | changed setting | -1.5 [-2.9, -0.2] pp | 360 |
| StreamingLLM: attention-sink tokens from 4 to 8 | default setting | -76.9 [-79.9, -73.8] pp | 360 |
| StreamingLLM: attention-sink tokens from 4 to 8 | changed setting | -0.5 [-1.6, +0.5] pp | 360 |
| SnapKV: observation window (question tail) minus a misplaced window, Qwen3-8B, 1,024 tokens | changed setting | +33.8 [+29.5, +38.3] pp | 443 |
| SnapKV: observation window from 32 (default) to 64 (kvpress default) | default setting | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV: observation window from 32 (default) to 64 (kvpress default) | changed setting | +0.0 [+0.0, +0.0] pp | 360 |
| SnapKV: pooling kernel from 7 (default) to 5 (kvpress default) | default setting | -9.3 [-11.4, -7.2] pp | 360 |
| SnapKV: pooling kernel from 7 (default) to 5 (kvpress default) | changed setting | -4.4 [-6.5, -2.4] pp | 360 |
| H2O: heavy-hitter : recent split | default setting | -63.0 [-65.9, -60.1] pp | 360 |
| kvpress SnapKV, question excluded, compression 0.50, Qwen3-8B RULER-4K | changed setting | -39.6 [-40.5, -38.8] pp | 6500 |
| kvpress SnapKV, question included, compression 0.50 | changed setting | -7.8 [-8.3, -7.3] pp | 6500 |
| Expected Attention, compression 0.50 | changed setting | -0.7 [-0.9, -0.4] pp | 6500 |
| KVzip, compression 0.75 | changed setting | -0.4 [-0.6, -0.1] pp | 6500 |
| H2O: heavy-hitter : recent split | changed setting | not run |  |

**Leads to figure:** Figure 8.

### Table 46. Every measured value of the eviction settings (attention) study. 9 values; 10 further cells were not run or cannot run

**What this table shows:** Every measured value of the eviction settings (attention) study. 9 values; 10 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM: attention-sink tokens from 4 (default) to 1 (paper setting) | default setting | 0.452 [0.421, 0.483] share | 40 |
| StreamingLLM: attention-sink tokens from 4 (default) to 1 (paper setting) | changed setting | -0.012 [-0.029, +0.005] share | 40 |
| StreamingLLM: attention-sink tokens from 4 to 8 | default setting | 0.452 [0.421, 0.483] share | 40 |
| StreamingLLM: attention-sink tokens from 4 to 8 | changed setting | +0.006 [-0.009, +0.020] share | 40 |
| SnapKV: observation window from 32 (default) to 64 (kvpress default) | default setting | 0.810 [0.786, 0.832] share | 40 |
| SnapKV: observation window from 32 (default) to 64 (kvpress default) | changed setting | +0.000 [+0.000, +0.000] share | 40 |
| SnapKV: pooling kernel from 7 (default) to 5 (kvpress default) | default setting | 0.810 [0.786, 0.832] share | 40 |
| SnapKV: pooling kernel from 7 (default) to 5 (kvpress default) | changed setting | +0.003 [-0.006, +0.010] share | 40 |
| H2O: heavy-hitter : recent split | default setting | 0.661 [0.635, 0.686] share | 40 |
| H2O: heavy-hitter : recent split | changed setting | not run |  |

**Leads to figure:** no figure.

### Table 47. Every measured value of the kept attention mass and page recall (qwen3-8b) study. 4 values; 2 further cells were not run or cannot run

**What this table shows:** Every measured value of the kept attention mass and page recall (qwen3-8b) study. 4 values; 2 further cells were not run or cannot run. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | needle kept | 0.010 [0.000, 0.029] share | 24 |
| SnapKV | needle kept | 0.943 [0.901, 0.976] share | 24 |
| H2O | needle kept | 0.456 [0.407, 0.511] share | 24 |
| oracle-token | needle kept | 0.987 [0.979, 0.994] share | 24 |

**Leads to figure:** no figure.

### Table 48. Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) study. 16 values

**What this table shows:** Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) study. 16 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 512 | 0.001 [0.000, 0.002] share | 24 |
| StreamingLLM | 1,024 | 0.010 [0.000, 0.029] share | 24 |
| StreamingLLM | 2,048 | 0.099 [0.014, 0.207] share | 24 |
| StreamingLLM | 4,096 | 0.198 [0.072, 0.343] share | 24 |
| SnapKV | 512 | 0.869 [0.815, 0.918] share | 24 |
| SnapKV | 1,024 | 0.943 [0.901, 0.976] share | 24 |
| SnapKV | 2,048 | 0.970 [0.943, 0.991] share | 24 |
| SnapKV | 4,096 | 0.986 [0.972, 0.997] share | 24 |
| H2O | 512 | 0.443 [0.393, 0.498] share | 24 |
| H2O | 1,024 | 0.456 [0.407, 0.511] share | 24 |
| H2O | 2,048 | 0.489 [0.435, 0.549] share | 24 |
| H2O | 4,096 | 0.580 [0.505, 0.663] share | 24 |
| oracle-token | 512 | 0.980 [0.968, 0.989] share | 24 |
| oracle-token | 1,024 | 0.987 [0.979, 0.994] share | 24 |
| oracle-token | 2,048 | 0.993 [0.987, 0.997] share | 24 |
| oracle-token | 4,096 | 0.996 [0.993, 0.999] share | 24 |

**Leads to figure:** no figure.

### Table 49. Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) (attention) study. 16 values

**What this table shows:** Every measured value of the needle kept and page recall vs budget (qwen3.5-9b, 24 probe items) (attention) study. 16 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | 512 | 0.606 [0.577, 0.633] share | 24 |
| StreamingLLM | 1,024 | 0.607 [0.578, 0.633] share | 24 |
| StreamingLLM | 2,048 | 0.618 [0.597, 0.638] share | 24 |
| StreamingLLM | 4,096 | 0.660 [0.633, 0.685] share | 24 |
| SnapKV | 512 | 0.892 [0.876, 0.907] share | 24 |
| SnapKV | 1,024 | 0.912 [0.896, 0.928] share | 24 |
| SnapKV | 2,048 | 0.930 [0.916, 0.944] share | 24 |
| SnapKV | 4,096 | 0.943 [0.931, 0.956] share | 24 |
| H2O | 512 | 0.809 [0.789, 0.829] share | 24 |
| H2O | 1,024 | 0.824 [0.804, 0.845] share | 24 |
| H2O | 2,048 | 0.849 [0.827, 0.870] share | 24 |
| H2O | 4,096 | 0.883 [0.864, 0.903] share | 24 |
| oracle-token | 512 | 0.944 [0.936, 0.952] share | 24 |
| oracle-token | 1,024 | 0.965 [0.960, 0.970] share | 24 |
| oracle-token | 2,048 | 0.977 [0.974, 0.981] share | 24 |
| oracle-token | 4,096 | 0.988 [0.986, 0.990] share | 24 |

**Leads to figure:** no figure.

### Table 50. Every measured value of the needle kept per layer (qwen3.5-9b) study. 24 values

**What this table shows:** Every measured value of the needle kept per layer (qwen3.5-9b) study. 24 values. Rows: row. Columns: setting, value [95% CI], n.

| row | setting | value [95% CI] | n |
|---|---|---|---|
| StreamingLLM | L11 | 0.012 share | 24 |
| StreamingLLM | L15 | 0.010 share | 24 |
| StreamingLLM | L19 | 0.009 share | 24 |
| StreamingLLM | L23 | 0.011 share | 24 |
| StreamingLLM | L27 | 0.009 share | 24 |
| StreamingLLM | L31 | 0.008 share | 24 |
| SnapKV | L11 | 0.975 share | 24 |
| SnapKV | L15 | 0.986 share | 24 |
| SnapKV | L19 | 0.936 share | 24 |
| SnapKV | L23 | 0.925 share | 24 |
| SnapKV | L27 | 0.898 share | 24 |
| SnapKV | L31 | 0.94 share | 24 |
| H2O | L11 | 0.524 share | 24 |
| H2O | L15 | 0.519 share | 24 |
| H2O | L19 | 0.389 share | 24 |
| H2O | L23 | 0.388 share | 24 |
| H2O | L27 | 0.443 share | 24 |
| H2O | L31 | 0.475 share | 24 |
| oracle-token | L11 | 0.983 share | 24 |
| oracle-token | L15 | 0.995 share | 24 |
| oracle-token | L19 | 0.998 share | 24 |
| oracle-token | L23 | 0.997 share | 24 |
| oracle-token | L27 | 0.991 share | 24 |
| oracle-token | L31 | 0.961 share | 24 |

**Leads to figure:** no figure.

### Table 51. Every configuration on Llama-4-Scout, 32K, B = 1,024 (360 items)

**What this table shows:** Every configuration on Llama-4-Scout, 32K, B = 1,024 (360 items). Accuracy (%) and difference from dense (pp), 95% intervals. Rows: configuration. Columns: accuracy, - dense.

| configuration | accuracy | - dense |
|---|---|---|
| dense | 90.9 [88.4, 93.2] | reference |
| Quest | 87.7 [84.9, 90.4] | -3.2 [-5.5, -0.8] |
| Quest (CUDA kernel) | 86.7 [83.7, 89.6] | -4.2 [-6.7, -1.6] |
| oracle-page | 91.9 [89.5, 94.1] | +1.0 [-0.2, +2.4] |
| SnapKV | 89.1 [86.6, 91.4] | -1.8 [-3.5, +0.1] |
| H2O | 42.0 [38.8, 45.1] | -48.9 [-52.1, -45.6] |
| StreamingLLM | 26.7 [24.0, 29.4] | -64.2 [-67.7, -60.7] |
| Quest, 64-token pages scored as 16-token sub-pages | 78.5 [75.3, 81.7] | -12.4 [-15.9, -8.7] |
| RocketKV-score | 89.1 [86.4, 91.7] | -1.7 [-4.1, +0.7] |
| Twilight-score | 91.4 [88.9, 93.6] | +0.5 [-1.0, +2.1] |
| ShadowKV-score | 84.6 [81.4, 87.7] | -6.3 [-8.7, -3.9] |
| oracle-token | 91.9 [89.5, 94.1] | +1.0 [-0.1, +2.2] |
| random pages | 25.8 [23.5, 28.2] | -65.1 [-68.1, -61.9] |
| Quest with an 8-bit KV cache | 87.6 [84.8, 90.3] | -3.2 [-5.6, -0.9] |
| dense with an 8-bit KV cache | 90.3 [87.6, 92.7] | -0.6 [-1.4, +0.0] |

**Leads to figure:** Figure 1, Figure 2.

### Table 52. Every configuration on Qwen3.5-122B-A10B, 32K, B = 1,024 (360 items)

**What this table shows:** Every configuration on Qwen3.5-122B-A10B, 32K, B = 1,024 (360 items). Accuracy (%) and difference from dense (pp), 95% intervals. Rows: configuration. Columns: accuracy, - dense.

| configuration | accuracy | - dense |
|---|---|---|
| dense | 95.3 [93.3, 97.2] | reference |
| Quest | 94.3 [92.3, 96.3] | -0.9 [-2.6, +0.7] |
| Quest (CUDA kernel) | 93.6 [91.3, 95.8] | -1.7 [-3.1, -0.3] |
| oracle-page | 94.8 [92.8, 96.8] | -0.4 [-1.7, +0.8] |
| SnapKV | 85.2 [82.8, 87.6] | -10.0 [-11.7, -8.5] |
| H2O | 36.1 [33.4, 38.8] | -59.2 [-61.7, -56.8] |
| StreamingLLM | 18.6 [16.5, 20.9] | -76.7 [-79.3, -73.9] |
| Quest, 64-token pages scored as 16-token sub-pages | 90.4 [87.7, 92.9] | -4.9 [-7.6, -2.4] |
| RocketKV-score | 94.5 [92.5, 96.5] | -0.8 [-2.4, +0.7] |
| Twilight-score | 94.5 [92.4, 96.5] | -0.8 [-2.2, +0.5] |
| ShadowKV-score | 94.4 [92.2, 96.3] | -0.9 [-2.5, +0.6] |
| Quest, B = 4,096, 64-token pages | 92.2 [89.7, 94.4] | -3.1 [-5.3, -0.9] |
| Quest, 1 dense leading layer | 94.1 [92.1, 96.1] | -1.1 [-2.9, +0.6] |
| Quest with an 8-bit KV cache | 94.4 [92.4, 96.3] | -0.9 [-2.6, +0.8] |
| dense with an 8-bit KV cache | 95.3 [93.3, 97.2] | +0.0 [+0.0, +0.0] |
| oracle-token | 94.9 [92.8, 96.9] | -0.3 [-1.4, +0.6] |
| random pages | 16.2 [14.3, 18.3] | -79.1 [-81.7, -76.3] |

**Leads to figure:** Figure 1, Figure 2.

### Table 53. At 128K tokens oracle-page is within 1 pp of dense from B = 2,048, while Quest still loses about 5 pp at B = 4,096

**What this table shows:** At 128K tokens oracle-page is within 1 pp of dense from B = 2,048, while Quest still loses about 5 pp at B = 4,096. Qwen3.5-9B, 360 items; difference from dense and paired steps between budgets (pp, 95% CI). Rows: method. Columns: B = 1,024, B = 2,048, B = 4,096, 2,048 - 1,024, 4,096 - 2,048.

| method | B = 1,024 | B = 2,048 | B = 4,096 | 2,048 - 1,024 | 4,096 - 2,048 |
|---|---|---|---|---|---|
| Quest | -21.5<br> [-25.7, -17.3] | -14.6<br> [-18.3, -10.8] | -4.9<br> [-7.4, -2.6] | +6.9<br> [+4.0, +10.2] | +9.6<br> [+6.4, +12.9] |
| RocketKV-score | -17.2<br> [-21.2, -13.2] | -9.2<br> [-12.5, -6.0] | -1.6<br> [-3.4, +0.1] | +8.0<br> [+4.9, +11.2] | +7.6<br> [+4.7, +10.4] |
| ShadowKV-score | -5.0<br> [-7.7, -2.5] | -4.5<br> [-6.7, -2.4] | -2.7<br> [-4.6, -0.9] | +0.5<br> [-1.6, +2.5] | +1.8<br> [+0.5, +3.3] |
| SnapKV | -14.1<br> [-17.4, -10.9] | -7.9<br> [-10.2, -5.6] | -3.0<br> [-4.5, -1.5] | +6.2<br> [+4.1, +8.3] | +4.9<br> [+3.3, +6.6] |
| oracle-page | -2.2<br> [-4.0, -0.5] | -0.6<br> [-2.1, +0.8] | -0.1<br> [-1.4, +1.2] | +1.6<br> [+0.3, +3.0] | +0.6<br> [+0.0, +1.3] |

**Leads to figure:** Figure 3b.

### Table 54. On Qwen3-8B even a 4,096-token budget leaves RocketKV- and ShadowKV-score about 5 pp below dense, while Twilight-score and oracle-token match it

**What this table shows:** On Qwen3-8B even a 4,096-token budget leaves RocketKV- and ShadowKV-score about 5 pp below dense, while Twilight-score and oracle-token match it. 600 items at 32K; difference from dense (pp, 95% CI). Rows: configuration. Columns: - dense (pp).

| configuration | - dense (pp) |
|---|---|
| dense (accuracy, %) | 90.0 [88.2, 91.7] |
| RocketKV-score, B = 4,096 | -5.7 [-7.6, -3.8] |
| ShadowKV-score, B = 4,096 | -4.5 [-6.3, -2.6] |
| Twilight-score, B = 4,096 | -0.3 [-1.5, +1.0] |
| H2O, B = 4,096 | -47.7 [-50.0, -45.4] |
| oracle-token, B = 4,096 | +0.1 [-0.9, +1.1] |
| random pages, B = 4,096 | -88.0 [-89.8, -86.2] |
| SnapKV, B = 4,096 | -3.8 [-5.2, -2.4] |
| SnapKV, B = 1,024 | -14.8 [-16.8, -12.8] |
| StreamingLLM, B = 4,096 | -67.3 [-69.9, -64.6] |
| StreamingLLM, B = 256 | -85.4 [-87.5, -83.4] |

**Leads to figure:** Figure 3c.

### Table 55. Prefill sparsity (XAttention) stays within its interval of dense, while decode page selection costs 3.9 to 11.1 pp on the older Llama-family models

**What this table shows:** Prefill sparsity (XAttention) stays within its interval of dense, while decode page selection costs 3.9 to 11.1 pp on the older Llama-family models. 181 items at 32K; difference from the dense run in the same setup (pp, 95% CI). Rows: configuration. Columns: - dense (pp).

| configuration | - dense (pp) |
|---|---|
| Llama-3.1-8B, XAttention stride 8, predicted threshold | -0.9 [-3.5, +1.4] |
| Llama-3.1-8B, XAttention stride 8, threshold 0.9 | -0.9 [-3.7, +1.9] |
| Llama-3.1-8B, XAttention stride 16, predicted threshold | +0.3 [-2.4, +2.9] |
| Llama-3.1-8B, XAttention stride 16, threshold 0.9 | -0.6 [-3.3, +2.0] |
| Llama-3-8B-1048k, XAttention stride 8 (threshold table from Llama-3.1-8B) | -2.2 [-5.0, +0.4] |
| Llama-3-8B-1048k, StreamingLLM (4 sinks + 2,044 recent) | -56.7 [-61.5, -51.8] |
| Llama-3-8B-1048k, Quest CUDA kernel, B = 1,024 | -3.9 [-7.6, -0.4] |
| Llama-3-8B-1048k, LServe engine, B = 1,024 (vs the same engine, dense) | -7.2 [-11.2, -3.5] |
| LongChat-7B, Quest CUDA kernel, B = 1,024 | -11.1 [-16.1, -6.2] |
| LongChat-7B, Quest CUDA kernel, B = 2,048 | -6.9 [-11.3, -2.5] |

**Leads to figure:** Figure 1.

## Part 2. Every figure, with the full table of the numbers it plots

There are 8 figures in 15 panels. Each panel's table holds every plotted value, so the panel can be redrawn from it.

### Figure 1

#### Figure 1. Accuracy minus dense for every method on every model (32K context, budget 1,024 tokens)

**What this figure plots:** Rows: method. Columns: model. Cell value and colour: accuracy minus dense, in percentage points (pp), on RULER-style long-context tasks at 32K tokens with a budget of 1,024 KV tokens read per decode step. Italic with a dotted frame: unpaired difference (method and dense scored on separate item sets, no interval). Grey: not runnable (n/a) or not run (-).

**Shows:** The same 1,024-token budget is nearly free for the exact-ranking references (within 2 pp of dense in 12 of their 14 cells) and ruinous for H2O, StreamingLLM and random pages (-48.9 pp or below on every model), while the approximate scores in between change order from model to model.

Every cell of the matrix, one row per method and model. The matrix form follows in the next table.

| Method | Model | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Pairing | Status | Note | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| Quest | Qwen3.5-9B | -5.6 | -8.0 | -3.1 | 360 | paired | done | -- | measured |
| Quest | Qwen3-8B | -28.8 | -32.6 | -25.1 | 360 | paired | done | -- | measured |
| Quest | Llama-3.1-8B | -16.5 | -21.2 | -11.9 | 181 | paired | done | -- | measured |
| Quest | Llama-3.1-70B | -9.4 | -12.2 | -6.7 | 360 | paired | done | -- | measured |
| Quest | Qwen4-35B-A3B | -0.5 | -2.4 | +1.5 | 360 | paired | done | -- | measured |
| Quest | Qwen3.5-122B-A10B | -0.9 | -2.6 | +0.7 | 360 | paired | done | -- | measured |
| Quest | Llama-4-Scout | -3.2 | -5.5 | -0.8 | 360 | paired | done | -- | measured |
| Quest | Llama-3-8B-1048k | -7.8 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| Quest | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Qwen3.5-9B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Qwen3-8B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Llama-3.1-8B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Quest CUDA kernel | Qwen3.5-122B-A10B | -1.7 | -3.1 | -0.3 | 360 | paired | done | -- | measured |
| Quest CUDA kernel | Llama-4-Scout | -4.2 | -6.7 | -1.6 | 360 | paired | done | -- | measured |
| Quest CUDA kernel | Llama-3-8B-1048k | -3.9 | -7.6 | -0.4 | 181 | paired | done | -- | measured |
| Quest CUDA kernel | LongChat-7B | -11.1 | -16.1 | -6.2 | 181 | paired | done | -- | measured |
| RocketKV-score | Qwen3.5-9B | -1.4 | -3.4 | +0.5 | 360 | paired | done | -- | measured |
| RocketKV-score | Qwen3-8B | -18.8 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| RocketKV-score | Llama-3.1-8B | -12.3 | -16.1 | -8.5 | 181 | paired | done | -- | measured |
| RocketKV-score | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| RocketKV-score | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| RocketKV-score | Qwen3.5-122B-A10B | -0.8 | -2.4 | +0.7 | 360 | paired | done | -- | measured |
| RocketKV-score | Llama-4-Scout | -1.7 | -4.1 | +0.7 | 360 | paired | done | -- | measured |
| RocketKV-score | Llama-3-8B-1048k | -7.1 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| RocketKV-score | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| ShadowKV-score | Qwen3.5-9B | -1.0 | -2.4 | +0.2 | 360 | paired | done | -- | measured |
| ShadowKV-score | Qwen3-8B | -19.2 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| ShadowKV-score | Llama-3.1-8B | -52.9 | -57.7 | -48.1 | 181 | paired | done | -- | measured |
| ShadowKV-score | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| ShadowKV-score | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| ShadowKV-score | Qwen3.5-122B-A10B | -0.9 | -2.5 | +0.6 | 360 | paired | done | -- | measured |
| ShadowKV-score | Llama-4-Scout | -6.3 | -8.7 | -3.9 | 360 | paired | done | -- | measured |
| ShadowKV-score | Llama-3-8B-1048k | -63.3 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| ShadowKV-score | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Twilight-score | Qwen3.5-9B | -0.3 | -2.0 | +1.4 | 360 | paired | done | -- | measured |
| Twilight-score | Qwen3-8B | -3.5 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| Twilight-score | Llama-3.1-8B | -5.5 | -9.2 | -2.0 | 181 | paired | done | -- | measured |
| Twilight-score | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| Twilight-score | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| Twilight-score | Qwen3.5-122B-A10B | -0.8 | -2.2 | +0.5 | 360 | paired | done | -- | measured |
| Twilight-score | Llama-4-Scout | +0.5 | -1.0 | +2.1 | 360 | paired | done | -- | measured |
| Twilight-score | Llama-3-8B-1048k | -2.2 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| Twilight-score | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| SnapKV | Qwen3.5-9B | -9.3 | -11.4 | -7.2 | 360 | paired | done | -- | measured |
| SnapKV | Qwen3-8B | -14.8 | -16.8 | -12.8 | 600 | paired | done | 600 items | measured |
| SnapKV | Llama-3.1-8B | -9.2 | -12.3 | -6.2 | 181 | paired | done | -- | measured |
| SnapKV | Llama-3.1-70B | -8.4 | -9.4 | -7.5 | 360 | paired | done | separate run on the same 360 items that reads the prompt in one pass; compared with that run's own dense, 92.1% | measured |
| SnapKV | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| SnapKV | Qwen3.5-122B-A10B | -10.0 | -11.7 | -8.5 | 360 | paired | done | -- | measured |
| SnapKV | Llama-4-Scout | -1.8 | -3.5 | +0.1 | 360 | paired | done | -- | measured |
| SnapKV | Llama-3-8B-1048k | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| SnapKV | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| H2O | Qwen3.5-9B | -63.0 | -65.9 | -60.1 | 360 | paired | done | -- | measured |
| H2O | Qwen3-8B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| H2O | Llama-3.1-8B | -63.9 | -68.2 | -59.5 | 181 | paired | done | -- | measured |
| H2O | Llama-3.1-70B | -55.6 | -57.8 | -53.5 | 360 | paired | done | separate run on the same 360 items that reads the prompt in one pass; compared with that run's own dense, 92.1% | measured |
| H2O | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| H2O | Qwen3.5-122B-A10B | -59.2 | -61.7 | -56.8 | 360 | paired | done | -- | measured |
| H2O | Llama-4-Scout | -48.9 | -52.1 | -45.6 | 360 | paired | done | -- | measured |
| H2O | Llama-3-8B-1048k | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| H2O | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| StreamingLLM | Qwen3.5-9B | -76.9 | -79.9 | -73.8 | 360 | paired | done | -- | measured |
| StreamingLLM | Qwen3-8B | -76.6 | -79.8 | -73.4 | 360 | paired | done | -- | measured |
| StreamingLLM | Llama-3.1-8B | -73.7 | -77.8 | -69.5 | 181 | paired | done | -- | measured |
| StreamingLLM | Llama-3.1-70B | -74.4 | -77.4 | -71.5 | 360 | paired | done | separate run on the same 360 items that reads the prompt in one pass; compared with that run's own dense, 92.1% | measured |
| StreamingLLM | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| StreamingLLM | Qwen3.5-122B-A10B | -76.7 | -79.3 | -73.9 | 360 | paired | done | -- | measured |
| StreamingLLM | Llama-4-Scout | -64.2 | -67.7 | -60.7 | 360 | paired | done | -- | measured |
| StreamingLLM | Llama-3-8B-1048k | -56.7 | -61.5 | -51.8 | 181 | paired | done | B = 2,048 | measured |
| StreamingLLM | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Qwen3.5-9B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Qwen3-8B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Llama-3.1-8B | -0.9 | -3.5 | +1.4 | 181 | paired | done | prefill only | measured |
| XAttention | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Qwen3.5-122B-A10B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Llama-4-Scout | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| XAttention | Llama-3-8B-1048k | -2.2 | -5.0 | +0.4 | 181 | paired | done | prefill only | measured |
| XAttention | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| LServe engine | Qwen3.5-9B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Qwen3-8B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Llama-3.1-8B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Qwen4-35B-A3B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Qwen3.5-122B-A10B | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Llama-4-Scout | -- | -- | -- | -- | -- | NOT RUNNABLE | -- | -- |
| LServe engine | Llama-3-8B-1048k | -7.2 | -11.2 | -3.5 | 181 | paired | done | -- | measured |
| LServe engine | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| oracle-page | Qwen3.5-9B | -0.5 | -2.1 | +1.1 | 360 | paired | done | -- | measured |
| oracle-page | Qwen3-8B | -1.8 | -4.1 | +0.4 | 360 | paired | done | -- | measured |
| oracle-page | Llama-3.1-8B | -5.6 | -9.3 | -1.9 | 181 | paired | done | -- | measured |
| oracle-page | Llama-3.1-70B | -1.2 | -3.0 | +0.6 | 360 | paired | done | -- | measured |
| oracle-page | Qwen4-35B-A3B | -0.4 | -1.8 | +1.0 | 360 | paired | done | -- | measured |
| oracle-page | Qwen3.5-122B-A10B | -0.4 | -1.7 | +0.8 | 360 | paired | done | -- | measured |
| oracle-page | Llama-4-Scout | +1.0 | -0.2 | +2.4 | 360 | paired | done | -- | measured |
| oracle-page | Llama-3-8B-1048k | -1.6 | -- | -- | 181 | unpaired (separate item sets) | done | 181 items, unpaired | derived + measured |
| oracle-page | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| oracle-token | Qwen3.5-9B | +0.8 | +0.0 | +1.9 | 360 | paired | done | -- | measured |
| oracle-token | Qwen3-8B | +0.8 | -1.0 | +2.7 | 360 | paired | done | -- | measured |
| oracle-token | Llama-3.1-8B | -2.6 | -5.1 | -0.3 | 181 | paired | done | -- | measured |
| oracle-token | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| oracle-token | Qwen4-35B-A3B | +0.6 | -0.3 | +1.6 | 360 | paired | done | B = 2,048 | measured |
| oracle-token | Qwen3.5-122B-A10B | -0.3 | -1.4 | +0.6 | 360 | paired | done | -- | measured |
| oracle-token | Llama-4-Scout | +1.0 | -0.1 | +2.2 | 360 | paired | done | -- | measured |
| oracle-token | Llama-3-8B-1048k | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| oracle-token | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| random pages | Qwen3.5-9B | -81.0 | -83.5 | -78.5 | 360 | paired | done | -- | measured |
| random pages | Qwen3-8B | -85.6 | -88.2 | -83.0 | 360 | paired | done | -- | measured |
| random pages | Llama-3.1-8B | -87.0 | -90.5 | -83.5 | 181 | paired | done | -- | measured |
| random pages | Llama-3.1-70B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| random pages | Qwen4-35B-A3B | -67.4 | -70.0 | -64.8 | 360 | paired | done | B = 2,048 | measured |
| random pages | Qwen3.5-122B-A10B | -79.1 | -81.7 | -76.3 | 360 | paired | done | -- | measured |
| random pages | Llama-4-Scout | -65.1 | -68.1 | -61.9 | 360 | paired | done | -- | measured |
| random pages | Llama-3-8B-1048k | -- | -- | -- | -- | -- | NOT RUN | -- | -- |
| random pages | LongChat-7B | -- | -- | -- | -- | -- | NOT RUN | -- | -- |

**Figure 1, matrix form** (the cells as drawn: accuracy minus dense in pp, or the status):

| Method | Qwen3.5 9B | Qwen3 8B | Llama-3.1 8B | Llama-3.1 70B | Qwen4 35B-A3B | Qwen3.5 122B-A10B | Llama-4 Scout | Llama-3 8B-1048k | LongChat 7B |
|---|---|---|---|---|---|---|---|---|---|
| Quest | -5.6 | -28.8 | -16.5 | -9.4 | -0.5 | -0.9 | -3.2 | -7.8† | NOT RUN |
| Quest CUDA kernel | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | -1.7 | -4.2 | -3.9 | -11.1 |
| RocketKV-score | -1.4 | -18.8† | -12.3 | NOT RUNNABLE | NOT RUN | -0.8 | -1.7 | -7.1† | NOT RUN |
| ShadowKV-score | -1.0 | -19.2† | -52.9 | NOT RUNNABLE | NOT RUN | -0.9 | -6.3 | -63.3† | NOT RUN |
| Twilight-score | -0.3 | -3.5† | -5.5 | NOT RUNNABLE | NOT RUN | -0.8 | +0.5 | -2.2† | NOT RUN |
| SnapKV | -9.3 | -14.8 | -9.2 | -8.4 | NOT RUN | -10.0 | -1.8 | NOT RUN | NOT RUN |
| H2O | -63.0 | NOT RUN | -63.9 | -55.6 | NOT RUN | -59.2 | -48.9 | NOT RUN | NOT RUN |
| StreamingLLM | -76.9 | -76.6 | -73.7 | -74.4 | NOT RUN | -76.7 | -64.2 | -56.7 | NOT RUN |
| XAttention | NOT RUN | NOT RUN | -0.9 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | -2.2 | NOT RUN |
| LServe engine | NOT RUNNABLE | NOT RUNNABLE | NOT RUNNABLE | NOT RUNNABLE | NOT RUNNABLE | NOT RUNNABLE | NOT RUNNABLE | -7.2 | NOT RUN |
| oracle-page | -0.5 | -1.8 | -5.6 | -1.2 | -0.4 | -0.4 | +1.0 | -1.6† | NOT RUN |
| oracle-token | +0.8 | +0.8 | -2.6 | NOT RUN | +0.6 | -0.3 | +1.0 | NOT RUN | NOT RUN |
| random pages | -81.0 | -85.6 | -87.0 | NOT RUN | -67.4 | -79.1 | -65.1 | NOT RUN | NOT RUN |

### Figure 2

#### Figure 2. How each method's accuracy change differs across models

**What this figure plots:** x: model (only models with a paired 95% interval). Bars: methods. y: accuracy minus dense, percentage points; error bars: 95% interval. 32K context, budget 1,024 tokens.

**Shows:** Quest, RocketKV-score and ShadowKV-score lose much more on Llama-3.1-8B and Qwen3-8B than on the Qwen3.5 and Llama-4 models; Twilight-score and oracle-page vary least.

Unpaired, not drawn: the method and dense were scored on separate item sets, so there is no paired 95% interval; the figure draws only paired values.

| Method | Model | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | Qwen3.5-9B | -5.6 | -8.0 | -3.1 | 360 | done | measured |
| Quest | Qwen3-8B | -28.8 | -32.6 | -25.1 | 360 | done | measured |
| Quest | Llama-3.1-8B | -16.5 | -21.2 | -11.9 | 181 | done | measured |
| Quest | Llama-3.1-70B | -9.4 | -12.2 | -6.7 | 360 | done | measured |
| Quest | Qwen4-35B-A3B | -0.5 | -2.4 | +1.5 | 360 | done | measured |
| Quest | Qwen3.5-122B-A10B | -0.9 | -2.6 | +0.7 | 360 | done | measured |
| Quest | Llama-4-Scout | -3.2 | -5.5 | -0.8 | 360 | done | measured |
| RocketKV-score | Qwen3.5-9B | -1.4 | -3.4 | +0.5 | 360 | done | measured |
| RocketKV-score | Qwen3-8B | -18.8 | -- | -- | 181 | unpaired, not drawn | derived + measured |
| RocketKV-score | Llama-3.1-8B | -12.3 | -16.1 | -8.5 | 181 | done | measured |
| RocketKV-score | Llama-3.1-70B | -- | -- | -- | -- | NOT RUNNABLE | -- |
| RocketKV-score | Qwen4-35B-A3B | -- | -- | -- | -- | NOT RUN | -- |
| RocketKV-score | Qwen3.5-122B-A10B | -0.8 | -2.4 | +0.7 | 360 | done | measured |
| RocketKV-score | Llama-4-Scout | -1.7 | -4.1 | +0.7 | 360 | done | measured |
| ShadowKV-score | Qwen3.5-9B | -1.0 | -2.4 | +0.2 | 360 | done | measured |
| ShadowKV-score | Qwen3-8B | -19.2 | -- | -- | 181 | unpaired, not drawn | derived + measured |
| ShadowKV-score | Llama-3.1-8B | -52.9 | -57.7 | -48.1 | 181 | done | measured |
| ShadowKV-score | Llama-3.1-70B | -- | -- | -- | -- | NOT RUNNABLE | -- |
| ShadowKV-score | Qwen4-35B-A3B | -- | -- | -- | -- | NOT RUN | -- |
| ShadowKV-score | Qwen3.5-122B-A10B | -0.9 | -2.5 | +0.6 | 360 | done | measured |
| ShadowKV-score | Llama-4-Scout | -6.3 | -8.7 | -3.9 | 360 | done | measured |
| Twilight-score | Qwen3.5-9B | -0.3 | -2.0 | +1.4 | 360 | done | measured |
| Twilight-score | Qwen3-8B | -3.5 | -- | -- | 181 | unpaired, not drawn | derived + measured |
| Twilight-score | Llama-3.1-8B | -5.5 | -9.2 | -2.0 | 181 | done | measured |
| Twilight-score | Llama-3.1-70B | -- | -- | -- | -- | NOT RUNNABLE | -- |
| Twilight-score | Qwen4-35B-A3B | -- | -- | -- | -- | NOT RUN | -- |
| Twilight-score | Qwen3.5-122B-A10B | -0.8 | -2.2 | +0.5 | 360 | done | measured |
| Twilight-score | Llama-4-Scout | +0.5 | -1.0 | +2.1 | 360 | done | measured |
| SnapKV | Qwen3.5-9B | -9.3 | -11.4 | -7.2 | 360 | done | measured |
| SnapKV | Qwen3-8B | -14.8 | -16.8 | -12.8 | 600 | done | measured |
| SnapKV | Llama-3.1-8B | -9.2 | -12.3 | -6.2 | 181 | done | measured |
| SnapKV | Llama-3.1-70B | -8.4 | -9.4 | -7.5 | 360 | done | measured |
| SnapKV | Qwen4-35B-A3B | -- | -- | -- | -- | NOT RUN | -- |
| SnapKV | Qwen3.5-122B-A10B | -10.0 | -11.7 | -8.5 | 360 | done | measured |
| SnapKV | Llama-4-Scout | -1.8 | -3.5 | +0.1 | 360 | done | measured |
| oracle-page | Qwen3.5-9B | -0.5 | -2.1 | +1.1 | 360 | done | measured |
| oracle-page | Qwen3-8B | -1.8 | -4.1 | +0.4 | 360 | done | measured |
| oracle-page | Llama-3.1-8B | -5.6 | -9.3 | -1.9 | 181 | done | measured |
| oracle-page | Llama-3.1-70B | -1.2 | -3.0 | +0.6 | 360 | done | measured |
| oracle-page | Qwen4-35B-A3B | -0.4 | -1.8 | +1.0 | 360 | done | measured |
| oracle-page | Qwen3.5-122B-A10B | -0.4 | -1.7 | +0.8 | 360 | done | measured |
| oracle-page | Llama-4-Scout | +1.0 | -0.2 | +2.4 | 360 | done | measured |

### Figure 3

#### Figure 3a. (a) Qwen3.5-9B, 32K (360 items)

**What this figure plots:** x: budget B, KV tokens read per decode step (log scale). y: accuracy minus dense, percentage points; error bars: 95% interval. Qwen3.5-9B, 32K context, 360 items.

**Shows:** On Qwen3.5-9B at 32K every page-selection score reaches dense (its 95% interval reaches 0) by 4,096 tokens; Quest needs the most budget, 2,048 tokens.

| Method | Budget B (tokens) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 512 | -13.9 | -17.1 | -10.6 | 360 | done | measured |
| Quest | 1024 | -5.6 | -8.0 | -3.1 | 360 | done | measured |
| Quest | 2048 | -1.7 | -3.5 | +0.1 | 360 | done | measured |
| Quest | 4096 | -0.3 | -1.8 | +1.2 | 360 | done | measured |
| RocketKV-score | 512 | -8.9 | -11.7 | -6.1 | 360 | done | measured |
| RocketKV-score | 1024 | -1.4 | -3.4 | +0.5 | 360 | done | measured |
| RocketKV-score | 2048 | +0.5 | -0.8 | +1.9 | 360 | done | measured |
| RocketKV-score | 4096 | +0.0 | -1.7 | +1.4 | 360 | done | measured |
| ShadowKV-score | 512 | -2.5 | -4.1 | -0.9 | 360 | done | measured |
| ShadowKV-score | 1024 | -1.0 | -2.4 | +0.2 | 360 | done | measured |
| ShadowKV-score | 2048 | +0.4 | -0.5 | +1.5 | 360 | done | measured |
| ShadowKV-score | 4096 | +0.7 | -0.2 | +1.7 | 360 | done | measured |
| Twilight-score | 512 | -0.8 | -2.5 | +1.0 | 360 | done | measured |
| Twilight-score | 1024 | -0.3 | -2.0 | +1.4 | 360 | done | measured |
| Twilight-score | 2048 | +0.8 | -0.2 | +1.9 | 360 | done | measured |
| Twilight-score | 4096 | +1.1 | +0.3 | +2.2 | 360 | done | measured |
| oracle-page | 512 | -1.3 | -3.2 | +0.7 | 360 | done | measured |
| oracle-page | 1024 | -0.5 | -2.1 | +1.1 | 360 | done | measured |
| oracle-page | 2048 | +0.6 | -0.6 | +1.9 | 360 | done | measured |
| oracle-page | 4096 | +0.8 | +0.0 | +1.9 | 360 | done | measured |
| SnapKV | 512 | -23.0 | -25.5 | -20.5 | 360 | done | measured |
| SnapKV | 1024 | -9.3 | -11.4 | -7.2 | 360 | done | measured |
| SnapKV | 2048 | -3.4 | -4.7 | -2.1 | 360 | done | measured |
| SnapKV | 4096 | +0.0 | -1.0 | +1.2 | 360 | done | measured |

#### Figure 3b. (b) Qwen3.5-9B, 128K (360 items)

**What this figure plots:** x: budget B, KV tokens read per decode step (log scale). y: accuracy minus dense, percentage points; error bars: 95% interval. Qwen3.5-9B, 128K context, 360 items. Twilight-score at 4,096 tokens is its B = T/32 run.

**Shows:** At 128K the same budgets cost more accuracy and the smallest budget that reaches dense moves right; Quest, ShadowKV-score and SnapKV do not reach dense even at 4,096 tokens.

| Method | Budget B (tokens) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 1024 | -21.5 | -25.7 | -17.3 | 360 | done | measured |
| Quest | 2048 | -14.6 | -18.3 | -10.8 | 360 | done | measured |
| Quest | 4096 | -4.9 | -7.4 | -2.6 | 360 | done | measured |
| RocketKV-score | 1024 | -17.2 | -21.2 | -13.2 | 360 | done | measured |
| RocketKV-score | 2048 | -9.2 | -12.5 | -6.0 | 360 | done | measured |
| RocketKV-score | 4096 | -1.6 | -3.4 | +0.1 | 360 | done | measured |
| ShadowKV-score | 1024 | -5.0 | -7.7 | -2.5 | 360 | done | measured |
| ShadowKV-score | 2048 | -4.5 | -6.7 | -2.4 | 360 | done | measured |
| ShadowKV-score | 4096 | -2.7 | -4.6 | -0.9 | 360 | done | measured |
| SnapKV | 1024 | -14.1 | -17.4 | -10.9 | 360 | done | measured |
| SnapKV | 2048 | -7.9 | -10.2 | -5.6 | 360 | done | measured |
| SnapKV | 4096 | -3.0 | -4.5 | -1.5 | 360 | done | measured |
| oracle-page | 1024 | -2.2 | -4.0 | -0.5 | 360 | done | measured |
| oracle-page | 2048 | -0.6 | -2.1 | +0.8 | 360 | done | measured |
| oracle-page | 4096 | -0.1 | -1.4 | +1.2 | 360 | done | measured |
| Twilight-score | 1024 | -1.7 | -3.6 | +0.1 | 360 | done | measured |
| Twilight-score | 4096 | -0.4 | -1.8 | +1.0 | 360 | done | measured |

#### Figure 3c. (c) Qwen3-8B, 32K (360 / 600 items)

**What this figure plots:** x: budget B, KV tokens read per decode step (log scale). y: accuracy minus dense, percentage points; error bars: 95% interval. Qwen3-8B, 32K context: circles 360 items, squares 600 items.

**Shows:** On Qwen3-8B Quest does not reach dense even at 4,096 tokens (-10.3 pp [-13.6, -7.1]), while on Qwen3.5-9B it does from 2,048 tokens.

| Method | Budget B (tokens) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 256 | -71.6 | -75.1 | -68.2 | 360 | done | measured |
| Quest | 512 | -49.5 | -53.2 | -45.8 | 360 | done | measured |
| Quest | 1024 | -28.8 | -32.6 | -25.1 | 360 | done | measured |
| Quest | 2048 | -17.1 | -20.7 | -13.4 | 360 | done | measured |
| Quest | 4096 | -10.3 | -13.6 | -7.1 | 360 | done | measured |
| oracle-page | 256 | -9.7 | -12.4 | -6.9 | 360 | done | measured |
| oracle-page | 1024 | -1.8 | -4.1 | +0.4 | 360 | done | measured |
| oracle-page | 4096 | +0.4 | -1.2 | +2.1 | 360 | done | measured |
| SnapKV | 1024 | -14.8 | -16.8 | -12.8 | 600 | done | measured |
| SnapKV | 4096 | -3.8 | -5.2 | -2.4 | 600 | done | measured |
| RocketKV-score | 4096 | -5.7 | -7.6 | -3.8 | 600 | done | measured |
| ShadowKV-score | 4096 | -4.5 | -6.3 | -2.6 | 600 | done | measured |
| Twilight-score | 4096 | -0.3 | -1.5 | +1.0 | 600 | done | measured |

#### Figure 3d. (d) Llama-3.1-70B, 128K (90 items)

**What this figure plots:** x: budget B, KV tokens read per decode step (log scale). y: accuracy minus dense, percentage points; error bars: 95% interval. Llama-3.1-70B, 128K context, 90-item subset.

**Shows:** On Llama-3.1-70B at 128K (the 90-item subset) neither Quest nor oracle-page reaches dense at 1,024 or 4,096 tokens (at 4,096: Quest -12.2 pp, oracle-page -5.6 pp).

| Method | Budget B (tokens) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 1024 | -30.0 | -37.4 | -22.8 | 90 | done | measured |
| Quest | 4096 | -12.2 | -18.6 | -6.3 | 90 | done | measured |
| oracle-page | 1024 | -13.6 | -19.9 | -7.7 | 90 | done | measured |
| oracle-page | 4096 | -5.6 | -10.9 | -0.3 | 90 | done | measured |

### Figure 4

#### Figure 4a. Fixed budget B = 1,024: accuracy against context length

**What this figure plots:** x: context length T in tokens (32K = 32,768). y: accuracy minus dense, percentage points; error bars: 95% interval. Qwen3.5-9B. Budget B = 1,024 tokens at every context.

**Shows:** With a fixed budget every page-selection score loses more as the context grows (Quest -5.6 pp at 32K, -21.5 pp at 128K).

| Method | Context T | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 32K | -5.6 | -8.0 | -3.1 | 360 | done | measured |
| Quest | 64K | -15.3 | -18.5 | -12.1 | 360 | done | measured |
| Quest | 128K | -21.5 | -24.6 | -18.5 | 360 | done | measured |
| RocketKV-score | 32K | -1.4 | -3.4 | +0.5 | 360 | done | measured |
| RocketKV-score | 64K | -12.2 | -15.0 | -9.4 | 360 | done | measured |
| RocketKV-score | 128K | -17.2 | -20.3 | -14.2 | 360 | done | measured |
| ShadowKV-score | 32K | -1.0 | -2.4 | +0.2 | 360 | done | measured |
| ShadowKV-score | 64K | -1.6 | -3.1 | +0.0 | 360 | done | measured |
| ShadowKV-score | 128K | -5.0 | -7.2 | -2.9 | 360 | done | measured |
| Twilight-score | 32K | -0.3 | -2.0 | +1.4 | 360 | done | measured |
| Twilight-score | 64K | -1.4 | -3.1 | +0.3 | 360 | done | measured |
| Twilight-score | 128K | -1.7 | -3.6 | +0.1 | 360 | done | measured |
| SnapKV | 32K | -9.3 | -11.4 | -7.2 | 360 | done | measured |
| SnapKV | 64K | -13.2 | -15.4 | -11.0 | 360 | done | measured |
| SnapKV | 128K | -14.1 | -16.4 | -11.9 | 360 | done | measured |
| oracle-page | 32K | -0.5 | -2.1 | +1.1 | 360 | done | measured |
| oracle-page | 64K | -1.9 | -3.6 | -0.3 | 360 | done | measured |
| oracle-page | 128K | -2.2 | -3.9 | -0.5 | 360 | done | measured |

#### Figure 4b. Budget growing with the context (B = T/32): accuracy against context length

**What this figure plots:** x: context length T in tokens (32K = 32,768). y: accuracy minus dense, percentage points; error bars: 95% interval. Qwen3.5-9B. Budget B = T/32: 1,024, 2,048 and 4,096 tokens.

**Shows:** A budget that grows with the context (B = T/32) keeps every page-selection score within 5.6 pp of dense up to 128K.

| Method | Context T | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| Quest | 32K | -5.6 | -8.0 | -3.1 | 360 | done | measured |
| Quest | 64K | -5.0 | -7.3 | -2.9 | 360 | done | measured |
| Quest | 128K | -4.9 | -7.3 | -2.7 | 360 | done | measured |
| RocketKV-score | 32K | -1.4 | -3.4 | +0.5 | 360 | done | measured |
| RocketKV-score | 64K | -2.4 | -4.4 | -0.7 | 360 | done | measured |
| RocketKV-score | 128K | -1.6 | -3.4 | +0.1 | 360 | done | measured |
| ShadowKV-score | 32K | -1.0 | -2.4 | +0.2 | 360 | done | measured |
| ShadowKV-score | 64K | -1.0 | -2.5 | +0.5 | 360 | done | measured |
| ShadowKV-score | 128K | -2.7 | -4.4 | -1.0 | 360 | done | measured |
| Twilight-score | 32K | -0.3 | -2.0 | +1.4 | 360 | done | measured |
| Twilight-score | 64K | -1.0 | -2.4 | +0.3 | 360 | done | measured |
| Twilight-score | 128K | -0.4 | -1.8 | +1.0 | 360 | done | measured |
| SnapKV | 32K | -9.3 | -11.4 | -7.2 | 360 | done | measured |
| SnapKV | 64K | -6.9 | -8.8 | -5.1 | 360 | done | measured |
| SnapKV | 128K | -3.0 | -4.3 | -1.7 | 360 | done | measured |
| oracle-page | 32K | -0.5 | -2.1 | +1.1 | 360 | done | measured |
| oracle-page | 64K | -1.2 | -2.6 | +0.3 | 360 | done | measured |
| oracle-page | 128K | -0.1 | -1.3 | +1.2 | 360 | done | measured |

### Figure 5

#### Figure 5a. Accuracy against the share of the KV cache read

**What this figure plots:** x: share of the KV cache read per decode step, B / T in percent (log scale). y: accuracy minus dense, percentage points. Circles: 32K context; open squares: 128K. Dashed line: Pareto front over the non-reference methods (less read and higher accuracy are better); shaded: dominated.

**Shows:** Twilight-score alone forms the accuracy-versus-KV-read front, and oracle-page, the exact-ranking reference, lies at most 0.5 pp below it; pick the leftmost front point above your accuracy floor.

On the front: yes if no other non-reference point reads less with higher accuracy (the front drawn in the panel).

| Method | Context | Budget B (tokens) | KV share read (%) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | On the front | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| Quest | 32K | 512 | 1.56 | -13.9 | -17.1 | -10.6 | 360 | no | derived + measured |
| Quest | 32K | 1024 | 3.13 | -5.6 | -8.0 | -3.1 | 360 | no | derived + measured |
| Quest | 32K | 2048 | 6.25 | -1.7 | -3.5 | +0.1 | 360 | no | derived + measured |
| Quest | 32K | 4096 | 12.50 | -0.3 | -1.8 | +1.2 | 360 | no | derived + measured |
| RocketKV-score | 32K | 512 | 1.56 | -8.9 | -11.7 | -6.1 | 360 | no | derived + measured |
| RocketKV-score | 32K | 1024 | 3.13 | -1.4 | -3.4 | +0.5 | 360 | no | derived + measured |
| RocketKV-score | 32K | 2048 | 6.25 | +0.5 | -0.8 | +1.9 | 360 | no | derived + measured |
| RocketKV-score | 32K | 4096 | 12.50 | +0.0 | -1.7 | +1.4 | 360 | no | derived + measured |
| ShadowKV-score | 32K | 512 | 1.56 | -2.5 | -4.1 | -0.9 | 360 | no | derived + measured |
| ShadowKV-score | 32K | 1024 | 3.13 | -1.0 | -2.4 | +0.2 | 360 | no | derived + measured |
| ShadowKV-score | 32K | 2048 | 6.25 | +0.4 | -0.5 | +1.5 | 360 | no | derived + measured |
| ShadowKV-score | 32K | 4096 | 12.50 | +0.7 | -0.2 | +1.7 | 360 | no | derived + measured |
| Twilight-score | 32K | 512 | 1.56 | -0.8 | -2.5 | +1.0 | 360 | yes | derived + measured |
| Twilight-score | 32K | 1024 | 3.13 | -0.3 | -2.0 | +1.4 | 360 | yes | derived + measured |
| Twilight-score | 32K | 2048 | 6.25 | +0.8 | -0.2 | +1.9 | 360 | yes | derived + measured |
| Twilight-score | 32K | 4096 | 12.50 | +1.1 | +0.3 | +2.2 | 360 | yes | derived + measured |
| SnapKV | 32K | 512 | 1.56 | -23.0 | -25.5 | -20.5 | 360 | no | derived + measured |
| SnapKV | 32K | 1024 | 3.13 | -9.3 | -11.4 | -7.2 | 360 | no | derived + measured |
| SnapKV | 32K | 2048 | 6.25 | -3.4 | -4.7 | -2.1 | 360 | no | derived + measured |
| SnapKV | 32K | 4096 | 12.50 | +0.0 | -1.0 | +1.2 | 360 | no | derived + measured |
| oracle-page | 32K | 512 | 1.56 | -1.3 | -3.2 | +0.7 | 360 | reference, not ranked | derived + measured |
| oracle-page | 32K | 1024 | 3.13 | -0.5 | -2.1 | +1.1 | 360 | reference, not ranked | derived + measured |
| oracle-page | 32K | 2048 | 6.25 | +0.6 | -0.6 | +1.9 | 360 | reference, not ranked | derived + measured |
| oracle-page | 32K | 4096 | 12.50 | +0.8 | +0.0 | +1.9 | 360 | reference, not ranked | derived + measured |
| Quest | 128K | 1024 | 0.78 | -21.5 | -25.7 | -17.3 | 360 | no | derived + measured |
| Quest | 128K | 2048 | 1.56 | -14.6 | -18.3 | -10.8 | 360 | no | derived + measured |
| Quest | 128K | 4096 | 3.13 | -4.9 | -7.4 | -2.6 | 360 | no | derived + measured |
| RocketKV-score | 128K | 1024 | 0.78 | -17.2 | -21.2 | -13.2 | 360 | no | derived + measured |
| RocketKV-score | 128K | 2048 | 1.56 | -9.2 | -12.5 | -6.0 | 360 | no | derived + measured |
| RocketKV-score | 128K | 4096 | 3.13 | -1.6 | -3.4 | +0.1 | 360 | no | derived + measured |
| ShadowKV-score | 128K | 1024 | 0.78 | -5.0 | -7.7 | -2.5 | 360 | no | derived + measured |
| ShadowKV-score | 128K | 2048 | 1.56 | -4.5 | -6.7 | -2.4 | 360 | no | derived + measured |
| ShadowKV-score | 128K | 4096 | 3.13 | -2.7 | -4.6 | -0.9 | 360 | no | derived + measured |
| SnapKV | 128K | 1024 | 0.78 | -14.1 | -17.4 | -10.9 | 360 | no | derived + measured |
| SnapKV | 128K | 2048 | 1.56 | -7.9 | -10.2 | -5.6 | 360 | no | derived + measured |
| SnapKV | 128K | 4096 | 3.13 | -3.0 | -4.5 | -1.5 | 360 | no | derived + measured |
| oracle-page | 128K | 1024 | 0.78 | -2.2 | -4.0 | -0.5 | 360 | reference, not ranked | derived + measured |
| oracle-page | 128K | 2048 | 1.56 | -0.6 | -2.1 | +0.8 | 360 | reference, not ranked | derived + measured |
| oracle-page | 128K | 4096 | 3.13 | -0.1 | -1.4 | +1.2 | 360 | reference, not ranked | derived + measured |
| Twilight-score | 128K | 1024 | 0.78 | -1.7 | -3.6 | +0.1 | 360 | yes | derived + measured |
| Twilight-score | 128K | 4096 | 3.13 | -0.4 | -1.8 | +1.0 | 360 | no | derived + measured |

#### Figure 5b. Accuracy against decode-step speed-up

**What this figure plots:** x: decode-step speed-up against dense (×; above 1 is faster). y: accuracy minus dense, percentage points. Circles: 32K; open squares: 128K. Budget 1,024 tokens, Qwen3.5-9B.

**Shows:** Inside the same decode loop every method speeds up the decode step by at most ×1.052 (about 5%), so accuracy, not speed, separates them.

Not dominated: no other non-reference point is both at least as fast and at least as accurate (the paper's panel draws no front; this column is computed from the same points).

| Method | Context | Decode speed-up vs dense (×) | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Not dominated | Evidence |
|---|---|---|---|---|---|---|---|---|
| Quest | 32K | 0.972 | -5.6 | -8.0 | -3.1 | 360 | no | derived + measured |
| Quest | 128K | 1.009 | -21.5 | -24.6 | -18.5 | 360 | no | derived + measured |
| RocketKV-score | 32K | 0.959 | -1.4 | -3.4 | +0.5 | 360 | no | derived + measured |
| RocketKV-score | 128K | 0.991 | -17.2 | -20.3 | -14.2 | 360 | no | derived + measured |
| ShadowKV-score | 32K | 0.982 | -1.0 | -2.4 | +0.2 | 360 | yes | derived + measured |
| ShadowKV-score | 128K | 1.017 | -5.0 | -7.2 | -2.9 | 360 | yes | derived + measured |
| Twilight-score | 32K | 0.973 | -0.3 | -2.0 | +1.4 | 360 | yes | derived + measured |
| Twilight-score | 128K | 0.983 | -1.7 | -3.6 | +0.1 | 360 | yes | derived + measured |
| oracle-page | 32K | 0.968 | -0.5 | -2.1 | +1.1 | 360 | reference, not ranked | derived + measured |
| oracle-page | 128K | 0.960 | -2.2 | -3.9 | -0.5 | 360 | reference, not ranked | derived + measured |
| SnapKV | 32K | 1.009 | -9.3 | -11.4 | -7.2 | 360 | no | derived + measured |
| SnapKV | 128K | 1.052 | -14.1 | -16.4 | -11.9 | 360 | yes | derived + measured |
| H2O | 32K | 0.995 | -63.0 | -65.9 | -60.1 | 360 | no | derived + measured |
| H2O | 128K | 1.037 | -71.4 | -74.2 | -68.7 | 360 | no | derived + measured |
| StreamingLLM | 32K | 1.009 | -76.9 | -79.9 | -73.8 | 360 | no | derived + measured |
| StreamingLLM | 128K | 1.052 | -79.2 | -81.9 | -76.5 | 360 | no | derived + measured |

### Figure 6

#### Figure 6a. Decode time per output token by serving system

**What this figure plots:** Bars: serving system and attention method; solid 32K, light 128K. y: median decode time per output token (TPOT), milliseconds. Llama-3-8B-1048k on one A100-40GB GPU.

**Shows:** A serving engine with fused sparse kernels halves decode time at 128K (LServe 13.63 ms against vLLM dense 28.17 ms), while sparsity inside a Hugging Face decode loop barely changes it (StreamingLLM ×1.06).

Each value is the median over its timing runs; the fastest and slowest run are given beside it where the source records them. The source does not record the number of items per timing run.

| System | Context | TPOT (ms) | Fastest run (ms) | Slowest run (ms) | Timing runs | Items per run | How measured | Evidence |
|---|---|---|---|---|---|---|---|---|
| HF dense | 32K | 35.29 | -- | -- | 3 | not recorded | median of the timing runs | measured |
| HF dense | 128K | 45.52 | -- | -- | 3 | not recorded | median of the timing runs | measured |
| HF StreamingLLM | 32K | 31.28 | 31.11 | 32.03 | 3 | not recorded | median of the timing runs | measured |
| HF StreamingLLM | 128K | 43.10 | 20.76 | 54.95 | 3 | not recorded | median of the timing runs | measured |
| HF XAttention | 32K | 35.56 | 30.02 | 40.80 | 3 | not recorded | median of the timing runs | measured |
| HF XAttention | 128K | -- | -- | -- | -- | -- | NOT MEASURED | -- |
| vLLM dense | 32K | 16.64 | 16.31 | 16.68 | 3 | not recorded | median of the timing runs | measured |
| vLLM dense | 128K | 28.17 | 13.81 | 28.19 | 3 | not recorded | median of the timing runs | measured |
| OmniServe dense | 32K | 17.71 | 17.61 | 17.75 | 3 | not recorded | median of the timing runs | measured |
| OmniServe dense | 128K | -- | -- | -- | -- | -- | NOT MEASURED | -- |
| LServe B = 4,096 | 32K | 13.32 | 12.60[?] | 17.34 | 3 | not recorded | median of the timing runs | measured |
| LServe B = 4,096 | 128K | 13.63 | 13.62 | 15.36 | 3 | not recorded | median of the timing runs | measured |

#### Figure 6b. Peak GPU memory, dense against KV eviction

**What this figure plots:** Bars: system; solid 32K, light 128K. y: median peak GPU memory, GiB (2^30 bytes); dashed: the 40 GiB A100 limit.

**Shows:** Evicting after a dense prefill barely lowers peak memory, by 0.01 GiB at 32K (StreamingLLM 21.43 against dense 21.44 GiB) and 0.46 GiB at 128K (38.09 against 38.55 GiB), both near the 40 GiB limit at 128K.

Median over the timing runs, with the lowest and highest run where the source gives them. The source does not record the number of items per run.

| System | Context | Peak memory (GiB) | Lowest run (GiB) | Highest run (GiB) | Timing runs | Items per run | Evidence |
|---|---|---|---|---|---|---|---|
| HF dense | 32K | 21.44 | -- | -- | 3 | not recorded | measured |
| HF dense | 128K | 38.55 | -- | -- | 3[?] | not recorded | measured |
| HF StreamingLLM | 32K | 21.43 | 21.43 | 21.43 | 3 | not recorded | measured |
| HF StreamingLLM | 128K | 38.09 | 38.09 | 38.09 | 3 | not recorded | measured |

### Figure 7

#### Figure 7a. Attention mass kept against accuracy

**What this figure plots:** x: share of the dense attention mass on the selected pages (0 to 1), with its 95% interval. y: accuracy minus dense, percentage points, with its 95% interval. Qwen3.5-9B, 32K, budget 1,024 tokens.

**Shows:** Methods that keep more of the true attention mass lose less accuracy.

| Method | Attention mass kept | 95% low | 95% high | Accuracy minus dense (pp) | 95% low (pp) | 95% high (pp) | n (items) | Evidence |
|---|---|---|---|---|---|---|---|---|
| Quest | 0.683 | 0.652 | 0.713 | -5.6 | -8.0 | -3.1 | 360 | measured |
| RocketKV-score | 0.751 | 0.726 | 0.775 | -1.4 | -3.4 | +0.5 | 360 | measured |
| ShadowKV-score | 0.787 | 0.766 | 0.807 | -1.0 | -2.4 | +0.2 | 360 | measured |
| Twilight-score | 0.858 | 0.841 | 0.874 | -0.3 | -2.0 | +1.4 | 360 | measured |
| oracle-page | 0.857 | 0.840 | 0.873 | -0.5 | -2.1 | +1.1 | 360 | measured |
| oracle-token | 0.943 | 0.935 | 0.951 | +0.8 | +0.0 | +1.9 | 360 | measured |

#### Figure 7b. Needle page kept and top-k recall

**What this figure plots:** Solid bars: share of items whose needle page is selected. Hatched bars: top-k recall, the share of the exact top pages that the method selects. Both 0 to 1, with 95% intervals.

**Shows:** Only Twilight-score finds the same pages as the exact ranking.

| Method | Needle page kept | 95% low | 95% high | Top-k recall | 95% low | 95% high | n | Evidence |
|---|---|---|---|---|---|---|---|---|
| Quest | 0.886 | 0.843 | 0.924 | 0.516 | 0.493 | 0.538 | 24 | measured |
| RocketKV-score | 0.906 | 0.863 | 0.942 | 0.556 | 0.534 | 0.576 | 24 | measured |
| ShadowKV-score | 0.915 | 0.891 | 0.936 | 0.520 | 0.498 | 0.544 | 24 | measured |
| Twilight-score | 0.970 | 0.951 | 0.985 | 0.913 | 0.908 | 0.918 | 24 | measured |

### Figure 8

#### Figure 8. Which knobs matter: one factor changed at a time

**What this figure plots:** Bars: one knob changed from the method's default, everything else fixed. x: paired change in accuracy, percentage points, with its 95% interval. 32K context, budget 1,024 tokens; 9B = Qwen3.5-9B, 8B = Qwen3-8B.

**Shows:** The knobs that matter most are page size for coarse scores, sharing pages across key-value groups, and whether the needle page is selected at all.

| Knob changed | Method | Model | Change in accuracy (pp) | 95% low (pp) | 95% high (pp) | n (items) | Evidence |
|---|---|---|---|---|---|---|---|
| 64-token pages | RocketKV-score | Qwen3.5-9B | -23.9 | -27.5 | -20.2 | 360 | measured |
| 64-token pages | ShadowKV-score | Qwen3.5-9B | -7.8 | -10.7 | -5.0 | 360 | measured |
| 64-token pages | Twilight-score | Qwen3.5-9B | -0.1 | -1.5 | +1.3 | 360 | measured |
| 64-token pages | oracle-page | Qwen3.5-9B | +0.3 | -0.7 | +1.3 | 360 | measured |
| 64-token pages | Quest | Qwen3-8B | -37.6 | -41.2 | -34.1 | 360 | measured |
| pages shared by 2 KV groups | Quest | Qwen3-8B | -12.0 | -15.1 | -8.8 | 360 | measured |
| pages per query head | Quest | Qwen3-8B | -21.6 | -25.3 | -18.1 | 360 | measured |
| fp16 page metadata | Quest | Qwen3-8B | -2.2 | -5.0 | +0.6 | 225 | measured |
| 4 dense first layers | RocketKV-score | Qwen3.5-9B | +2.2 | +0.5 | +4.0 | 360 | measured |
| question read densely | Quest | Qwen3-8B | +10.6 | +7.0 | +14.1 | 360 | measured |
| needle page forced in | Quest | Qwen3-8B | +45.0 | +33.0 | +56.0 | 100 | measured |
| SnapKV pooling kernel 7 to 5 (9B) | SnapKV | Qwen3.5-9B | -4.4 | -6.5 | -2.4 | 360 | measured |
| StreamingLLM sinks 4 to 1 (9B) | StreamingLLM | Qwen3.5-9B | -1.5 | -2.9 | -0.2 | 360 | measured |

## Part 3. G1 ablation tables: one setting changed per table

The G1 study is organised as a matrix of one-factor tables: each table changes one factor from the anchor (Qwen3.5-9B, raw prompt, 32K, 1,024 tokens, 16-token pages, 2 dense leading layers, the question decoded with the method active, RULER-9 with 360 items) and lists every cell it planned, including the cells that were not run. There are 17 tables and 1006 cells. A measured cell shows its value with the 95% interval in brackets and n, the number of items (or the timing runs). Values are printed from the source digits, rounded half-up to the precision the paper prints, so they match Part 1. A cell that was not run shows its status (NOT PLANNED, NOT RUNNABLE or NOT APPLICABLE) and a letter that points to its reason under the table. Most tables have two values per cell: the first is the accuracy (or the quantity named), the second is the attention mass kept, from the attention probes.

### Table 3.1. Token budget

**Only this changes:** the token budget B (KV tokens read per query head and decode step).

**What this table shows:** Accuracy minus dense, and the attention mass kept, as the token budget B (KV tokens read per query head and decode step) goes from 256 to 4,096, on the anchor model Qwen3.5-9B with the raw prompt at 32K. Within a row the budgets are paired on the same items. Qwen3-8B rows marked 600 items are the Qwen3-8B grid (10 RULER tasks with 60 items each, every arm paired with that grid's dense); the other Qwen3-8B rows use the 360-item RULER-9 pool, so the two are never mixed in one row. The Llama-3.1-70B rows are at 128K on a 90-item subset.

**Same as:** Table 10 and Table 11 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 3a, Figure 3c, Figure 3d, Figure 5a, Figure 7a.

**First value: accuracy minus dense (pp).** 45 of 85 cells measured; 35 NOT PLANNED; 5 NOT RUNNABLE.

| Method | 256 tokens | 512 tokens | 1,024 tokens | 2,048 tokens | 4,096 tokens |
|---|---|---|---|---|---|
| Quest | NOT PLANNED (a) | -13.9 [-17.1, -10.6] (n = 360) | -5.6 [-8.0, -3.1] (n = 360) | -1.7 [-3.5, +0.1] (n = 360) | -0.3 [-1.8, +1.2] (n = 360) |
| RocketKV-score | NOT PLANNED (a) | -8.9 [-11.7, -6.1] (n = 360) | -1.4 [-3.4, +0.5] (n = 360) | +0.5 [-0.8, +1.9] (n = 360) | +0.0 [-1.7, +1.4] (n = 360) |
| ShadowKV-score | NOT PLANNED (a) | -2.5 [-4.1, -0.9] (n = 360) | -1.0 [-2.4, +0.2] (n = 360) | +0.4 [-0.5, +1.5] (n = 360) | +0.7 [-0.2, +1.7] (n = 360) |
| Twilight-score | NOT PLANNED (a) | -0.8 [-2.5, +1.0] (n = 360) | -0.3 [-2.0, +1.4] (n = 360) | +0.8 [-0.2, +1.9] (n = 360) | +1.1 [+0.3, +2.2] (n = 360) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| oracle-page | NOT PLANNED (a) | -1.3 [-3.2, +0.7] (n = 360) | -0.5 [-2.1, +1.1] (n = 360) | +0.6 [-0.6, +1.9] (n = 360) | +0.8 [+0.0, +1.9] (n = 360) |
| oracle-token | NOT PLANNED (a) | +0.8 [-0.3, +1.9] (n = 360) | +0.8 [+0.0, +1.9] (n = 360) | +0.6 [-0.6, +1.7] (n = 360) | +0.6 [+0.0, +1.4] (n = 360) |
| random pages | NOT PLANNED (a) | -82.1 [-84.5, -79.7] (n = 360) | -81.0 [-83.5, -78.5] (n = 360) | -77.9 [-80.4, -75.2] (n = 360) | -76.1 [-78.6, -73.6] (n = 360) |
| Quest, Qwen3-8B (raw prompt) | -71.6 [-75.1, -68.2] (n = 360) | -49.5 [-53.2, -45.8] (n = 360) | -28.8 [-32.6, -25.1] (n = 360) | -17.1 [-20.7, -13.4] (n = 360) | -10.3 [-13.6, -7.1] (n = 360) |
| oracle-page, Qwen3-8B (raw prompt) | -9.7 [-12.4, -6.9] (n = 360) | NOT PLANNED (c) | -1.8 [-4.1, +0.4] (n = 360) | NOT PLANNED (c) | +0.4 [-1.2, +2.1] (n = 360) |
| RocketKV-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | -5.7 [-7.6, -3.8] (n = 600) |
| ShadowKV-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | -4.5 [-6.3, -2.6] (n = 600) |
| Twilight-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | -0.3 [-1.5, +1.0] (n = 600) |
| oracle-token (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | +0.1 [-0.9, +1.1] (n = 600) |
| random pages (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | -88.0 [-89.8, -86.2] (n = 600) |
| Quest, Llama-3.1-70B (chat), 128K, 90-item subset | NOT PLANNED (e) | NOT PLANNED (e) | -30.0 [-37.4, -22.8] (n = 90) | NOT PLANNED (e) | -12.2 [-18.6, -6.3] (n = 90) |
| oracle-page, Llama-3.1-70B (chat), 128K, 90-item subset | NOT PLANNED (e) | NOT PLANNED (e) | -13.6 [-19.9, -7.7] (n = 90) | NOT PLANNED (e) | -5.6 [-10.9, -0.3] (n = 90) |

**Second value: attention mass kept (fraction of the full softmax mass).** 34 of 85 cells measured; 46 NOT PLANNED; 5 NOT RUNNABLE.

| Method | 256 tokens | 512 tokens | 1,024 tokens | 2,048 tokens | 4,096 tokens |
|---|---|---|---|---|---|
| Quest | NOT PLANNED (a) | 0.588 [0.556, 0.620] (n = 40) | 0.683 [0.652, 0.713] (n = 40) | 0.768 [0.743, 0.793] (n = 40) | 0.843 [0.826, 0.861] (n = 40) |
| RocketKV-score | NOT PLANNED (a) | 0.657 [0.627, 0.686] (n = 40) | 0.751 [0.726, 0.775] (n = 40) | 0.817 [0.796, 0.838] (n = 40) | 0.883 [0.869, 0.897] (n = 40) |
| ShadowKV-score | NOT PLANNED (a) | 0.737 [0.716, 0.759] (n = 40) | 0.787 [0.766, 0.807] (n = 40) | 0.838 [0.821, 0.855] (n = 40) | 0.882 [0.869, 0.895] (n = 40) |
| Twilight-score | NOT PLANNED (a) | 0.802 [0.782, 0.822] (n = 40) | 0.858 [0.841, 0.874] (n = 40) | 0.900 [0.888, 0.912] (n = 40) | 0.939 [0.931, 0.947] (n = 40) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| oracle-page | NOT PLANNED (a) | 0.806 [0.786, 0.826] (n = 40) | 0.857 [0.840, 0.873] (n = 40) | 0.900 [0.888, 0.912] (n = 40) | 0.940 [0.932, 0.948] (n = 40) |
| oracle-token | NOT PLANNED (a) | 0.912 [0.901, 0.922] (n = 40) | 0.943 [0.935, 0.951] (n = 40) | 0.964 [0.958, 0.969] (n = 40) | 0.980 [0.977, 0.983] (n = 40) |
| random pages | NOT PLANNED (a) | 0.016 [0.016, 0.016] (n = 40) | 0.032 [0.031, 0.032] (n = 40) | +0.064 [+0.063, +0.065] (n = 40) | 0.128 [0.127, 0.130] (n = 40) |
| Quest, Qwen3-8B (raw prompt) | 0.661 [0.648, 0.674] (n = 30) | 0.759 [0.751, 0.768] (n = 30) | 0.817 [0.810, 0.823] (n = 30) | 0.863 [0.858, 0.868] (n = 30) | 0.905 [0.901, 0.909] (n = 30) |
| oracle-page, Qwen3-8B (raw prompt) | NOT PLANNED (f) | NOT PLANNED (c) | 0.915 [0.913, 0.916] (n = 30) | NOT PLANNED (c) | NOT PLANNED (f) |
| RocketKV-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (f) |
| ShadowKV-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (f) |
| Twilight-score (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (f) |
| oracle-token (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (f) |
| random pages (600 items), Qwen3-8B (raw prompt) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (d) | NOT PLANNED (f) |
| Quest, Llama-3.1-70B (chat), 128K, 90-item subset | NOT PLANNED (e) | NOT PLANNED (e) | NOT PLANNED (f) | NOT PLANNED (e) | NOT PLANNED (f) |
| oracle-page, Llama-3.1-70B (chat), 128K, 90-item subset | NOT PLANNED (e) | NOT PLANNED (e) | NOT PLANNED (f) | NOT PLANNED (e) | NOT PLANNED (f) |

**Reasons for the cells that were not run:**

- (a) no run uses this budget on the anchor model (its budgets are 512, 1,024, 2,048 and 4,096).
- (b) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU.
- (c) the Qwen3-8B 360-item run has no oracle-page arm at this budget.
- (d) the Qwen3-8B 600-item grid runs 4,096 tokens only.
- (e) the 70B budget test runs 1,024 and 4,096 tokens only.
- (f) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.

### Table 3.2. Context length

**Only this changes:** the context length (budget fixed at 1,024, or B = T/32).

**What this table shows:** Accuracy minus dense, and the attention mass kept, as the context grows from 32K to 256K at a fixed budget of 1,024 tokens on Qwen3.5-9B (raw prompt). Rows marked B/T = 1/32 use a budget that grows with the context (B = T/32). Items are rebuilt at each context length, so the levels within a row are not paired; each cell is paired with dense on its own items.

**Same as:** Table 12 and Table 13 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 1, Figure 2, Figure 3b, Figure 4a, Figure 4b, Figure 5a, Figure 5b, Figure 7a.

**First value: accuracy minus dense (pp).** 46 of 68 cells measured; 18 NOT PLANNED; 4 NOT RUNNABLE.

| Method | 32K | 64K | 128K | 256K |
|---|---|---|---|---|
| Quest | -5.6 [-8.0, -3.1] (n = 360) | -15.3 [-18.5, -12.1] (n = 360) | -21.5 [-24.6, -18.5] (n = 360) | NOT PLANNED (a) |
| RocketKV-score | -1.4 [-3.4, +0.5] (n = 360) | -12.2 [-15.0, -9.4] (n = 360) | -17.2 [-20.3, -14.2] (n = 360) | NOT PLANNED (a) |
| ShadowKV-score | -1.0 [-2.4, +0.2] (n = 360) | -1.6 [-3.1, +0.0] (n = 360) | -5.0 [-7.2, -2.9] (n = 360) | NOT PLANNED (a) |
| Twilight-score | -0.3 [-2.0, +1.4] (n = 360) | -1.4 [-3.1, +0.3] (n = 360) | -1.7 [-3.6, +0.1] (n = 360) | NOT PLANNED (a) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| oracle-page | -0.5 [-2.1, +1.1] (n = 360) | -1.9 [-3.6, -0.3] (n = 360) | -2.2 [-3.9, -0.5] (n = 360) | NOT PLANNED (a) |
| oracle-token | +0.8 [+0.0, +1.9] (n = 360) | -0.2 [-1.5, +1.1] (n = 360) | -0.3 [-1.9, +1.2] (n = 360) | NOT PLANNED (a) |
| random pages | -81.0 [-83.5, -78.5] (n = 360) | -81.4 [-83.8, -78.9] (n = 360) | -81.7 [-84.1, -79.3] (n = 360) | NOT PLANNED (a) |
| Quest, B/T = 1/32 | -5.6 [-8.0, -3.1] (n = 360) | -5.0 [-7.3, -2.9] (n = 360) | -4.9 [-7.3, -2.7] (n = 360) | NOT PLANNED (c) |
| RocketKV-score, B/T = 1/32 | -1.4 [-3.4, +0.5] (n = 360) | -2.4 [-4.4, -0.7] (n = 360) | -1.6 [-3.4, +0.1] (n = 360) | NOT PLANNED (c) |
| ShadowKV-score, B/T = 1/32 | -1.0 [-2.4, +0.2] (n = 360) | -1.0 [-2.5, +0.5] (n = 360) | -2.7 [-4.4, -1.0] (n = 360) | NOT PLANNED (c) |
| Twilight-score, B/T = 1/32 | -0.3 [-2.0, +1.4] (n = 360) | -1.0 [-2.4, +0.3] (n = 360) | -0.4 [-1.8, +1.0] (n = 360) | NOT PLANNED (c) |
| oracle-page, B/T = 1/32 | -0.5 [-2.1, +1.1] (n = 360) | -1.2 [-2.6, +0.3] (n = 360) | -0.1 [-1.3, +1.2] (n = 360) | NOT PLANNED (c) |
| oracle-token, B/T = 1/32 | +0.8 [+0.0, +1.9] (n = 360) | +0.6 [-0.6, +1.7] (n = 360) | +0.5 [-0.5, +1.7] (n = 360) | NOT PLANNED (c) |
| random pages, B/T = 1/32 | -81.0 [-83.5, -78.5] (n = 360) | -80.8 [-83.3, -78.2] (n = 360) | -78.5 [-81.2, -75.7] (n = 360) | NOT PLANNED (c) |
| Quest, Llama-3.1-70B (chat), B1024 | -9.4 [-12.2, -6.7] (n = 360) | NOT PLANNED (d) | -29.9 [-33.9, -26.0] (n = 360) | NOT PLANNED (e) |
| oracle-page, Llama-3.1-70B (chat), B1024 | -1.2 [-3.0, +0.6] (n = 360) | NOT PLANNED (d) | -11.4 [-15.1, -7.8] (n = 360) | NOT PLANNED (e) |

**Second value: attention mass kept (fraction of the full softmax mass).** 26 of 68 cells measured; 38 NOT PLANNED; 4 NOT RUNNABLE.

| Method | 32K | 64K | 128K | 256K |
|---|---|---|---|---|
| Quest | 0.683 [0.652, 0.713] (n = 40) | 0.628 [0.594, 0.662] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| RocketKV-score | 0.751 [0.726, 0.775] (n = 40) | 0.709 [0.677, 0.739] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| ShadowKV-score | 0.787 [0.766, 0.807] (n = 40) | 0.747 [0.724, 0.770] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| Twilight-score | 0.858 [0.841, 0.874] (n = 40) | 0.819 [0.798, 0.841] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| oracle-page | 0.857 [0.840, 0.873] (n = 40) | 0.822 [0.802, 0.843] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| oracle-token | 0.943 [0.935, 0.951] (n = 40) | 0.915 [0.904, 0.927] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| random pages | 0.032 [0.031, 0.032] (n = 40) | 0.016 [0.016, 0.016] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| Quest, B/T = 1/32 | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (f) | NOT PLANNED (c) |
| RocketKV-score, B/T = 1/32 | 0.751 [0.726, 0.775] (n = 40) | 0.778 [0.751, 0.806] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| ShadowKV-score, B/T = 1/32 | 0.787 [0.766, 0.807] (n = 40) | 0.792 [0.770, 0.814] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| Twilight-score, B/T = 1/32 | 0.858 [0.841, 0.874] (n = 40) | 0.866 [0.849, 0.882] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| oracle-page, B/T = 1/32 | 0.857 [0.840, 0.873] (n = 40) | 0.867 [0.851, 0.883] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| oracle-token, B/T = 1/32 | 0.943 [0.935, 0.951] (n = 40) | 0.942 [0.934, 0.950] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| random pages, B/T = 1/32 | 0.032 [0.031, 0.032] (n = 40) | 0.031 [0.031, 0.032] (n = 40) | NOT PLANNED (f) | NOT PLANNED (c) |
| Quest, Llama-3.1-70B (chat), B1024 | NOT PLANNED (h) | NOT PLANNED (d) | NOT PLANNED (h) | NOT PLANNED (e) |
| oracle-page, Llama-3.1-70B (chat), B1024 | NOT PLANNED (h) | NOT PLANNED (d) | NOT PLANNED (h) | NOT PLANNED (e) |

**Reasons for the cells that were not run:**

- (a) 256K is closed for the 360-item grid; a two-task 256K Quest ladder is reported with the budget-fraction study.
- (b) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU.
- (c) 256K is closed for the 360-item grid.
- (d) the 70B run covers 32K and 128K only.
- (e) 256K does not apply to the 70B.
- (f) the attention probes cover the 32K and 64K runs, not 128K or 256K.
- (g) the attention probes cover the anchor runs' own configurations on the raw prompt; this arm, prompt or setting is not among them.
- (h) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.

### Table 3.3. Model

**Only this changes:** the model (each column is its own anchor).

**What this table shows:** Accuracy minus dense, and the attention mass kept, for each method on each model at 1,024 tokens and 32K. Each column is its own anchor (the prompt is in the label): cells are paired within a column, not across columns. The LServe cell on Llama-3-8B-1048k is LServe minus the same engine's dense run (sparsity off) on 181 items, not the Hugging Face dense. Cells marked absolute are absolute scores on a 181-item set, not differences.

**Same as:** Table 14 and Table 15 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 1, Figure 2, Figure 7a.

**First value: accuracy minus dense (pp).** 45 of 64 cells measured; 10 NOT RUNNABLE; 9 NOT PLANNED.

| Method | Qwen3.5-9B (raw prompt) | Qwen3-8B (raw prompt) | Llama-3.1-8B | Llama-3-8B-1048k | Llama-3.1-70B (chat) | Qwen4-35B-A3B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|---|---|---|---|---|
| Quest | -5.6 [-8.0, -3.1] (n = 360) | -28.8 [-32.6, -25.1] (n = 360) | -16.5 [-21.2, -11.9] (n = 181) | absolute 70.7 [64.8, 76.4] % (n = 181) | -9.4 [-12.2, -6.7] (n = 360) | -0.5 [-2.4, +1.5] (n = 360) | -0.9 [-2.6, +0.7] (n = 360) | -3.2 [-5.5, -0.8] (n = 360) |
| RocketKV-score | -1.4 [-3.4, +0.5] (n = 360) | absolute 68.7 [62.7, 74.5] % (n = 181) | -12.3 [-16.1, -8.5] (n = 181) | absolute 71.3 [65.7, 76.8] % (n = 181) | NOT RUNNABLE (a) | NOT PLANNED (b) | -0.8 [-2.4, +0.7] (n = 360) | -1.7 [-4.1, +0.7] (n = 360) |
| ShadowKV-score | -1.0 [-2.4, +0.2] (n = 360) | absolute 68.3 [62.1, 74.4] % (n = 181) | -52.9 [-57.7, -48.1] (n = 181) | absolute 15.2 [11.0, 19.7] % (n = 181) | NOT RUNNABLE (a) | NOT PLANNED (b) | -0.9 [-2.5, +0.6] (n = 360) | -6.3 [-8.7, -3.9] (n = 360) |
| Twilight-score | -0.3 [-2.0, +1.4] (n = 360) | absolute 83.9 [79.0, 88.4] % (n = 181) | -5.5 [-9.2, -2.0] (n = 181) | absolute 76.3 [71.0, 81.2] % (n = 181) | NOT RUNNABLE (a) | NOT PLANNED (b) | -0.8 [-2.2, +0.5] (n = 360) | +0.5 [-1.0, +2.1] (n = 360) |
| LServe (engine) | NOT RUNNABLE (c) | NOT RUNNABLE (d) | NOT RUNNABLE (e) | -7.2 [-11.2, -3.5] (n = 181) | NOT RUNNABLE (f) | NOT RUNNABLE (c) | NOT RUNNABLE (c) | NOT RUNNABLE (c) |
| oracle-page | -0.5 [-2.1, +1.1] (n = 360) | -1.8 [-4.1, +0.4] (n = 360) | -5.6 [-9.3, -1.9] (n = 181) | absolute 76.8 [71.6, 81.8] % (n = 181) | -1.2 [-3.0, +0.6] (n = 360) | -0.4 [-1.8, +1.0] (n = 360) | -0.4 [-1.7, +0.8] (n = 360) | +1.0 [-0.2, +2.4] (n = 360) |
| oracle-token | +0.8 [+0.0, +1.9] (n = 360) | +0.8 [-1.0, +2.7] (n = 360) | -2.6 [-5.1, -0.3] (n = 181) | NOT PLANNED (g) | NOT PLANNED (h) | NOT PLANNED (i); measured at B = 2,048: +0.6 [-0.3, +1.6] (n = 360), as in Part 1 | -0.3 [-1.4, +0.6] (n = 360) | +1.0 [-0.1, +2.2] (n = 360) |
| random pages | -81.0 [-83.5, -78.5] (n = 360) | -85.6 [-88.2, -83.0] (n = 360) | -87.0 [-90.5, -83.5] (n = 181) | NOT PLANNED (g) | NOT PLANNED (h) | NOT PLANNED (i); measured at B = 2,048: -67.4 [-70.0, -64.8] (n = 360), as in Part 1 | -79.1 [-81.7, -76.3] (n = 360) | -65.1 [-68.1, -61.9] (n = 360) |

**Second value: attention mass kept (fraction of the full softmax mass).** 22 of 64 cells measured; 31 NOT PLANNED; 11 NOT RUNNABLE.

| Method | Qwen3.5-9B (raw prompt) | Qwen3-8B (raw prompt) | Llama-3.1-8B | Llama-3-8B-1048k | Llama-3.1-70B (chat) | Qwen4-35B-A3B | Qwen3.5-122B-A10B | Llama-4-Scout |
|---|---|---|---|---|---|---|---|---|
| Quest | 0.683 [0.652, 0.713] (n = 40) | 0.817 [0.810, 0.823] (n = 30) | NOT PLANNED (j) | NOT PLANNED (j) | NOT PLANNED (j) | 0.526 [0.500, 0.556] (n = 45) | 0.663 [0.643, 0.683] (n = 45) | NOT PLANNED (j) |
| RocketKV-score | 0.751 [0.726, 0.775] (n = 40) | NOT PLANNED (j) | NOT PLANNED (j) | NOT PLANNED (j) | NOT RUNNABLE (a) | NOT PLANNED (b) | 0.729 [0.711, 0.747] (n = 45) | NOT PLANNED (j) |
| ShadowKV-score | 0.787 [0.766, 0.807] (n = 40) | NOT PLANNED (j) | NOT PLANNED (j) | NOT PLANNED (j) | NOT RUNNABLE (a) | NOT PLANNED (b) | 0.780 [0.766, 0.795] (n = 45) | NOT PLANNED (j) |
| Twilight-score | 0.858 [0.841, 0.874] (n = 40) | NOT PLANNED (j) | NOT PLANNED (j) | NOT PLANNED (j) | NOT RUNNABLE (a) | NOT PLANNED (b) | 0.814 [0.801, 0.827] (n = 45) | NOT PLANNED (j) |
| LServe (engine) | NOT RUNNABLE (c) | NOT RUNNABLE (d) | NOT RUNNABLE (e) | NOT RUNNABLE (k) | NOT RUNNABLE (f) | NOT RUNNABLE (c) | NOT RUNNABLE (c) | NOT RUNNABLE (c) |
| oracle-page | 0.857 [0.840, 0.873] (n = 40) | 0.915 [0.913, 0.916] (n = 30) | NOT PLANNED (j) | NOT PLANNED (j) | NOT PLANNED (j) | 0.700 [0.681, 0.721] (n = 45) | 0.816 [0.803, 0.829] (n = 45) | NOT PLANNED (j) |
| oracle-token | 0.943 [0.935, 0.951] (n = 40) | 0.961 [0.960, 0.962] (n = 30) | NOT PLANNED (j) | NOT PLANNED (g) | NOT PLANNED (h) | 0.844 [0.834, 0.855] (n = 45) | 0.900 [0.893, 0.908] (n = 45) | NOT PLANNED (j) |
| random pages | 0.032 [0.031, 0.032] (n = 40) | 0.085 [0.085, 0.085] (n = 30) | NOT PLANNED (j) | NOT PLANNED (g) | NOT PLANNED (h) | 0.032 [0.032, 0.032] (n = 45) | 0.032 [0.032, 0.032] (n = 45) | NOT PLANNED (j) |

**Reasons for the cells that were not run:**

- (a) the 70B multi-GPU runner has no page scores (RocketKV-, ShadowKV- and Twilight-score).
- (b) the Qwen4 run uses the page scores (RocketKV-, ShadowKV- and Twilight-score) at 2,048 tokens, not 1,024.
- (c) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU.
- (d) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU; a 64/16 paging simulation exists but is never called LServe.
- (e) the real LServe engine runs only the LServe w8a8 checkpoints on one GPU.
- (f) the engine runs on one GPU; the 70B needs 8.
- (g) not in any approved run for this model (the approved runs cover the Quest kernel, StreamingLLM and XAttention).
- (h) the 70B oracle-token and random arms could be added (6.2 GPU-h per budget) but were not approved.
- (i) the Qwen4 add-on run used oracle-token and random at 2,048 tokens, not 1,024.
- (j) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.
- (k) the engine kernels expose no attention weights.

### Table 3.4. Model size within a family

**Only this changes:** the model size within a family (chat prompt).

**What this table shows:** Accuracy minus dense, and the attention mass kept, across sizes within two families (Qwen3.5 2B, 9B, 27B and Qwen3 8B, 14B, 32B), chat prompt, 32K, 1,024 tokens. Within a family the sizes share items and tokenizer; across families the comparison is descriptive.

**Same as:** Table 16 and Table 17 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** no figure.

**First value: accuracy minus dense (pp).** 12 of 30 cells measured; 18 NOT PLANNED.

| Method | Qwen3.5-2B | Qwen3.5-9B | Qwen3.5-27B | Qwen3-8B | Qwen3-14B | Qwen3-32B |
|---|---|---|---|---|---|---|
| Quest | -5.1 [-6.7, -3.6] (n = 360) | -2.4 [-4.1, -0.7] (n = 360) | -0.3 [-1.8, +1.2] (n = 360) | -23.7 [-27.2, -20.2] (n = 360) | -16.3 [-19.5, -13.1] (n = 360) | -20.1 [-23.7, -16.6] (n = 360) |
| oracle-page | -2.8 [-4.2, -1.4] (n = 360) | +0.2 [-0.3, +0.8] (n = 360) | -0.1 [-0.9, +0.7] (n = 360) | -1.6 [-3.6, +0.4] (n = 360) | -1.1 [-2.9, +0.6] (n = 360) | -2.0 [-3.5, -0.6] (n = 360) |
| RocketKV-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |
| ShadowKV-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |
| Twilight-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |

**Second value: attention mass kept (fraction of the full softmax mass).** 1 of 30 cells measured; 29 NOT PLANNED.

| Method | Qwen3.5-2B | Qwen3.5-9B | Qwen3.5-27B | Qwen3-8B | Qwen3-14B | Qwen3-32B |
|---|---|---|---|---|---|---|
| Quest | NOT PLANNED (b) | NOT PLANNED (c) | NOT PLANNED (b) | NOT PLANNED (b) | +0.008 [+0.004, +0.013] vs Qwen3-8B (n = 80) | NOT PLANNED (b) |
| oracle-page | NOT PLANNED (b) | NOT PLANNED (c) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |
| RocketKV-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |
| ShadowKV-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |
| Twilight-score | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) | NOT PLANNED (a) |

**Reasons for the cells that were not run:**

- (a) the size ladders run dense, Quest and oracle-page only.
- (b) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.
- (c) the attention probes cover the anchor runs' own configurations on the raw prompt; this arm, prompt or setting is not among them.

### Table 3.5. Page size

**Only this changes:** the page size (tokens per page).

**What this table shows:** Accuracy minus dense (or the change against 16-token pages, where the row says so), and the attention mass, for 16-, 32- and 64-token pages at a fixed budget of 1,024 tokens. Quest's chat-prompt row and the raw-prompt rows use different prompts, so compare within a row.

**Same as:** Table 18 and Table 19 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: accuracy minus dense (pp).** 18 of 30 cells measured; 9 NOT PLANNED; 3 NOT RUNNABLE.

| Method | 16 tokens | 32 tokens | 64 tokens |
|---|---|---|---|
| Quest, Qwen3.5-9B chat | -2.4 [-4.1, -0.7] (n = 360) | -12.7 [-15.9, -9.4] (n = 360) | -24.5 [-27.9, -21.1] (n = 360) |
| Quest, Qwen3.5-9B raw | -5.6 [-8.0, -3.1] (n = 360) | -17.0 [-20.6, -13.4] (n = 360) | NOT PLANNED (a) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| RocketKV-score, raw: change vs 16 | NOT PLANNED (c) | -11.2 [-14.4, -7.9] (n = 360) | -23.9 [-27.5, -20.2] (n = 360) |
| ShadowKV-score, raw: change vs 16 | NOT PLANNED (c) | -0.8 [-2.1, +0.5] (n = 360) | -7.8 [-10.7, -5.0] (n = 360) |
| Twilight-score, raw: change vs 16 | NOT PLANNED (c) | +0.3 [-0.5, +1.3] (n = 360) | -0.1 [-1.5, +1.3] (n = 360) |
| oracle-page, raw: change vs 16 | NOT PLANNED (c) | +0.2 [-1.0, +1.4] (n = 360) | +0.3 [-0.7, +1.3] (n = 360) |
| Quest, Qwen3-8B (raw prompt): change vs 16 | NOT PLANNED (c) | -20.9 [-24.6, -17.3] (n = 360) | -37.6 [-41.2, -34.1] (n = 360) |
| oracle-page, Qwen3-8B (raw prompt): change vs 16 | NOT PLANNED (c) | -0.9 [-2.6, +0.8] (n = 360) | -2.1 [-4.2, -0.1] (n = 360) |
| Quest, Llama-3.1-70B chat: 64-token pages at 4,096 tokens (64 pages held) minus 16-token pages at 1,024 | NOT PLANNED (c) | NOT PLANNED (d) | -6.7 [-10.2, -3.3] (n = 360) |

**Second value: attention mass kept (fraction of the full softmax mass).** 9 of 30 cells measured; 18 NOT PLANNED; 3 NOT RUNNABLE.

| Method | 16 tokens | 32 tokens | 64 tokens |
|---|---|---|---|
| Quest, Qwen3.5-9B chat | NOT PLANNED (e) | NOT PLANNED (e) | NOT PLANNED (e) |
| Quest, Qwen3.5-9B raw | 0.683 [0.652, 0.713] (n = 40) | NOT PLANNED (f) | NOT PLANNED (a) |
| LServe (engine) | NOT RUNNABLE (b) | NOT RUNNABLE (b) | NOT RUNNABLE (b) |
| RocketKV-score, raw: change vs 16 | NOT PLANNED (c) | -0.067 [-0.081, -0.054] (n = 40) | -0.152 [-0.172, -0.132] (n = 40) |
| ShadowKV-score, raw: change vs 16 | NOT PLANNED (c) | -0.022 [-0.031, -0.012] (n = 40) | -0.067 [-0.082, -0.051] (n = 40) |
| Twilight-score, raw: change vs 16 | NOT PLANNED (c) | -0.031 [-0.036, -0.026] (n = 40) | -0.064 [-0.071, -0.058] (n = 40) |
| oracle-page, raw: change vs 16 | NOT PLANNED (c) | -0.028 [-0.032, -0.024] (n = 40) | -0.059 [-0.068, -0.048] (n = 40) |
| Quest, Qwen3-8B (raw prompt): change vs 16 | NOT PLANNED (c) | NOT PLANNED (e) | NOT PLANNED (e) |
| oracle-page, Qwen3-8B (raw prompt): change vs 16 | NOT PLANNED (c) | NOT PLANNED (e) | NOT PLANNED (e) |
| Quest, Llama-3.1-70B chat: 64-token pages at 4,096 tokens (64 pages held) minus 16-token pages at 1,024 | NOT PLANNED (c) | NOT PLANNED (d) | NOT PLANNED (e) |

**Reasons for the cells that were not run:**

- (a) no run uses Quest with the raw prompt at 64-token pages (its page sweep uses the chat prompt, row above).
- (b) the real LServe engine runs only Llama, Mistral and Mixtral checkpoints on one GPU.
- (c) the anchor level of this change (the level the change is measured from).
- (d) the 70B lever run uses 16- and 64-token pages only.
- (e) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.
- (f) the attention probes cover the anchor runs' own configurations on the raw prompt; this arm, prompt or setting is not among them.

### Table 3.6. Dense leading layers

**Only this changes:** the number of dense leading layers.

**What this table shows:** Accuracy minus dense (or the change against 2 dense layers, where the row says so), and the attention mass, as the number of dense leading layers (layers kept as full attention before selection starts) goes from 0 to 8, at 1,024 tokens and 32K. The 70B change, 7 minus 2 dense layers, is in the last column.

**Same as:** Table 20 and Table 21 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: accuracy minus dense (pp).** 25 of 48 cells measured; 23 NOT PLANNED.

| Method (columns: number of dense leading layers) | 0 | 1 | 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| Quest, Qwen3.5-9B chat | -2.2 [-4.5, +0.1] (n = 360) | -2.3 [-4.4, -0.2] (n = 360) | -2.4 [-4.1, -0.7] (n = 360) | -0.5 [-1.8, +0.8] (n = 360) | NOT PLANNED (a) | +0.0 [+0.0, +0.0] (n = 360) |
| Quest, Qwen3.5-9B raw | NOT PLANNED (b) | NOT PLANNED (b) | -5.6 [-8.0, -3.1] (n = 360) | -2.3 [-4.1, -0.3] (n = 360) | NOT PLANNED (b) | NOT PLANNED (c) |
| RocketKV-score, raw: change vs 2 dense layers | -0.6 [-2.5, +1.4] (n = 360) | NOT PLANNED (d) | NOT PLANNED (e) | +2.2 [+0.5, +4.0] (n = 360) | +0.9 [-0.9, +2.6] (n = 360) | NOT PLANNED (c) |
| ShadowKV-score, raw: change vs 2 dense layers | -0.4 [-2.0, +1.2] (n = 360) | NOT PLANNED (d) | NOT PLANNED (e) | +0.9 [-0.4, +2.2] (n = 360) | +0.9 [-0.7, +2.5] (n = 360) | NOT PLANNED (c) |
| Twilight-score, raw: change vs 2 dense layers | -0.2 [-1.9, +1.5] (n = 360) | NOT PLANNED (d) | NOT PLANNED (e) | -0.1 [-1.6, +1.3] (n = 360) | +0.0 [-1.8, +1.8] (n = 360) | NOT PLANNED (c) |
| oracle-page, raw: change vs 2 dense layers | -0.1 [-1.9, +1.6] (n = 360) | NOT PLANNED (d) | NOT PLANNED (e) | +0.5 [-1.1, +2.1] (n = 360) | +0.3 [-1.5, +2.1] (n = 360) | NOT PLANNED (c) |
| Quest, Qwen3-8B chat | -41.9 [-45.6, -38.2] (n = 360) | -29.1 [-32.5, -25.6] (n = 360) | -23.7 [-27.1, -20.2] (n = 360) | -22.0 [-25.3, -18.8] (n = 360) | NOT PLANNED (a) | -17.7 [-20.8, -14.5] (n = 360) |
| Quest, Llama-3.1-70B chat: 7 minus 2 dense layers (paired change) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | +2.5 [+0.2, +4.8] (n = 360) |

**Second value: attention mass kept (fraction of the full softmax mass).** 13 of 48 cells measured; 35 NOT PLANNED.

| Method (columns: number of dense leading layers) | 0 | 1 | 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| Quest, Qwen3.5-9B chat | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (a) | NOT PLANNED (g) |
| Quest, Qwen3.5-9B raw | NOT PLANNED (b) | NOT PLANNED (b) | 0.683 [0.652, 0.713] (n = 40) | NOT PLANNED (h) | NOT PLANNED (b) | NOT PLANNED (c) |
| RocketKV-score, raw: change vs 2 dense layers | -0.002 [-0.012, +0.007] (n = 40) | NOT PLANNED (d) | NOT PLANNED (e) | +0.004 [-0.007, +0.015] (n = 40) | +0.002 [-0.012, +0.017] (n = 40) | NOT PLANNED (c) |
| ShadowKV-score, raw: change vs 2 dense layers | -0.004 [-0.014, +0.006] (n = 40) | NOT PLANNED (d) | NOT PLANNED (e) | -0.012 [-0.020, -0.004] (n = 40) | -0.024 [-0.035, -0.012] (n = 40) | NOT PLANNED (c) |
| Twilight-score, raw: change vs 2 dense layers | -0.012 [-0.019, -0.006] (n = 40) | NOT PLANNED (d) | NOT PLANNED (e) | +0.005 [-0.002, +0.012] (n = 40) | -0.001 [-0.009, +0.008] (n = 40) | NOT PLANNED (c) |
| oracle-page, raw: change vs 2 dense layers | -0.010 [-0.016, -0.006] (n = 40) | NOT PLANNED (d) | NOT PLANNED (e) | +0.005 [+0.001, +0.009] (n = 40) | +0.001 [-0.006, +0.009] (n = 40) | NOT PLANNED (c) |
| Quest, Qwen3-8B chat | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (g) | NOT PLANNED (a) | NOT PLANNED (g) |
| Quest, Llama-3.1-70B chat: 7 minus 2 dense layers (paired change) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (f) | NOT PLANNED (g) |

**Reasons for the cells that were not run:**

- (a) no run uses Quest at 6 dense layers.
- (b) no run uses Quest with the raw prompt at this level.
- (c) 8 dense leading layers make every attention layer of the 9B dense.
- (d) not in the anchor run's design.
- (e) the anchor level of this change (the level the change is measured from).
- (f) the 70B lever run uses 2 and 7 dense layers only.
- (g) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.
- (h) the attention probes cover the anchor runs' own configurations on the raw prompt; this arm, prompt or setting is not among them.

### Table 3.7. How the question is read

**Only this changes:** how the question is read (sparse tail-32 or dense).

**What this table shows:** How the question is read: tail-32 (the last 32 prompt tokens, the question, decoded with the method active) against the question prefilled densely. Cells are accuracy minus dense, or the change dense question minus tail-32 where the row says so, with the attention mass.

**Same as:** Table 22 and Table 23 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: accuracy minus dense (pp).** 7 of 14 cells measured; 7 NOT PLANNED.

| Method | tail-32 (sparse question) | dense question |
|---|---|---|
| Quest, Qwen3.5-9B raw | -5.6 [-8.0, -3.1] (n = 360) | NOT PLANNED (a) |
| RocketKV-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.9 [-0.9, +2.8] (n = 360) |
| ShadowKV-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.6 [-0.7, +2.0] (n = 360) |
| Twilight-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.4 [-0.6, +1.5] (n = 360) |
| oracle-page, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.7 [-0.4, +1.9] (n = 360) |
| Quest, Qwen3-8B (raw prompt): dense question minus tail-32 | NOT PLANNED (b) | +10.6 [+7.0, +14.1] (n = 360) |
| oracle-page, Qwen3-8B (raw prompt): dense question minus tail-32 | NOT PLANNED (b) | +1.3 [-0.5, +3.2] (n = 360) |

**Second value: attention mass kept (fraction of the full softmax mass).** 5 of 14 cells measured; 9 NOT PLANNED.

| Method | tail-32 (sparse question) | dense question |
|---|---|---|
| Quest, Qwen3.5-9B raw | 0.683 [0.652, 0.713] (n = 40) | NOT PLANNED (a) |
| RocketKV-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.102 [+0.076, +0.131] (n = 40) |
| ShadowKV-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.089 [+0.068, +0.113] (n = 40) |
| Twilight-score, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.060 [+0.044, +0.078] (n = 40) |
| oracle-page, raw: dense question minus tail-32 | NOT PLANNED (b) | +0.062 [+0.045, +0.080] (n = 40) |
| Quest, Qwen3-8B (raw prompt): dense question minus tail-32 | NOT PLANNED (b) | NOT PLANNED (c) |
| oracle-page, Qwen3-8B (raw prompt): dense question minus tail-32 | NOT PLANNED (b) | NOT PLANNED (c) |

**Reasons for the cells that were not run:**

- (a) not in the anchor run's design (the dense-question arms are for the page scores (RocketKV-, ShadowKV- and Twilight-score) and oracle-page).
- (b) the reference level of this change (the level the change is measured from).
- (c) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.

### Table 3.8. Page-score precision

**Only this changes:** the page-score precision (fp32, or fp16 / half2).

**What this table shows:** Page-score precision: the fp32 scores of the evaluation path against the fp16 or half2 scores of the kernels (the Quest kernel stores fp16; LServe's selector uses half2), at 1,024 tokens. The Quest rows on Qwen3-8B are paired changes against fp32 scores.

**Same as:** Table 24 and Table 25 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: accuracy minus dense (pp).** 5 of 10 cells measured; 5 NOT PLANNED.

| Method | fp32 scores | fp16 / half2 scores |
|---|---|---|
| Quest, Qwen3-8B, 1,024 tokens: fp16 storage (the Quest kernel) minus fp32 scores, paired | NOT PLANNED (a) | -2.2 [-5.0, +0.6] (n = 225) |
| Quest, Qwen3-8B, 1,024 tokens: half2 scores (LServe's selector) minus fp32 scores, paired | NOT PLANNED (a) | -2.1 [-4.6, +0.4] (n = 225) |
| RocketKV-score | -1.4 [-3.4, +0.5] (n = 360) | NOT PLANNED (b) |
| ShadowKV-score | -1.0 [-2.4, +0.2] (n = 360) | NOT PLANNED (b) |
| Twilight-score | -0.3 [-2.0, +1.4] (n = 360) | NOT PLANNED (b) |

**Second value: attention mass kept (fraction of the full softmax mass).** 3 of 10 cells measured; 6 NOT PLANNED; 1 NOT RUNNABLE.

| Method | fp32 scores | fp16 / half2 scores |
|---|---|---|
| Quest, Qwen3-8B, 1,024 tokens: fp16 storage (the Quest kernel) minus fp32 scores, paired | NOT PLANNED (a) | NOT PLANNED (c) |
| Quest, Qwen3-8B, 1,024 tokens: half2 scores (LServe's selector) minus fp32 scores, paired | NOT PLANNED (a) | NOT RUNNABLE (d) |
| RocketKV-score | 0.751 [0.726, 0.775] (n = 40) | NOT PLANNED (b) |
| ShadowKV-score | 0.787 [0.766, 0.807] (n = 40) | NOT PLANNED (b) |
| Twilight-score | 0.858 [0.841, 0.874] (n = 40) | NOT PLANNED (b) |

**Reasons for the cells that were not run:**

- (a) the reference level of this change (the level the change is measured from).
- (b) no run varies the score precision for this method.
- (c) the attention probes ran only with the Qwen3.5-9B method-by-budget runs at 32K and 64K; no probe covers this model or prompt.
- (d) the engine kernels expose no attention weights.

### Table 3.9. Page sharing under grouped-query attention

**Only this changes:** the page-sharing rule under grouped-query attention.

**What this table shows:** The rule for sharing pages across the query heads of a KV group, at 1,024 tokens: G1 ranks pages per KV group, G2 sums the scores over the query heads, G3 takes their maximum, G1m makes traffic-matched per-head picks. Only Quest has this lever. In the Quest row the first value is the paired accuracy change against G1 and the second value is the absolute attention mass at each rule.

**Same as:** Table 26 and Table 27 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: accuracy change against G1 (pp), Quest row.** 3 of 16 cells measured; 13 NOT PLANNED.

| Method | G1 | G2 | G3 | G1m |
|---|---|---|---|---|
| Quest, Qwen3-8B (raw prompt): change vs one page set per KV group (pp), paired | NOT PLANNED (a) | -12.0 [-15.1, -8.8] (n = 360) | -21.9 [-25.6, -18.2] (n = 360) | -21.6 [-25.3, -18.1] (n = 360) |
| RocketKV-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |
| ShadowKV-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |
| Twilight-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |

**Second value: attention mass kept (absolute fraction at each rule).** 4 of 16 cells measured; 12 NOT PLANNED.

| Method | G1 | G2 | G3 | G1m |
|---|---|---|---|---|
| Quest, Qwen3-8B (raw prompt): change vs one page set per KV group (pp), paired | absolute 0.817 [0.810, 0.823] (n = 30) | absolute 0.807 [0.801, 0.814] (n = 30) | absolute 0.779 [0.771, 0.787] (n = 30) | absolute 0.769 [0.762, 0.777] (n = 30) |
| RocketKV-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |
| ShadowKV-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |
| Twilight-score | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) | NOT PLANNED (b) |

**Reasons for the cells that were not run:**

- (a) the anchor level (G1 = per-KV-group ranking).
- (b) no run varies the GQA rule for this method.

### Table 3.10. Attention mass and page recall by budget (Qwen3-8B)

**Only this changes:** the budget; measured: attention mass and page recall (Qwen3-8B).

**What this table shows:** The attention mass in the selected pages and Quest's top-k page recall against oracle-page, at budgets of 64 to 4,096 tokens, on Qwen3-8B (evaluation path). Fractions from 0 to 1 with a 95% item bootstrap; the mass is averaged over all 36 layers.

**Same as:** Table 32 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** no figure.

**First value: fraction (attention mass, or top-k page recall where the row says so).** 11 of 20 cells measured; 9 NOT PLANNED.

| Method | 64 tokens | 256 tokens | 1,024 tokens | 4,096 tokens |
|---|---|---|---|---|
| Quest, Qwen3-8B: mass captured | 0.413 [0.399, 0.428] (n = 30) | 0.661 [0.648, 0.674] (n = 30) | 0.817 [0.810, 0.823] (n = 30) | 0.905 [0.901, 0.909] (n = 30) |
| Quest, Qwen3-8B: top-k page recall vs oracle-page | 0.400 [0.382, 0.419] (n = 30) | 0.563 [0.550, 0.578] (n = 30) | 0.513 [0.505, 0.523] (n = 30) | 0.592 [0.585, 0.598] (n = 30) |
| oracle-page, Qwen3-8B: mass captured | NOT PLANNED (a) | NOT PLANNED (a) | 0.915 [0.913, 0.916] (n = 30) | NOT PLANNED (a) |
| oracle-token, Qwen3-8B: mass captured | NOT PLANNED (b) | NOT PLANNED (b) | 0.961 [0.960, 0.962] (n = 30) | NOT PLANNED (b) |
| random pages, Qwen3-8B: mass captured | NOT PLANNED (c) | NOT PLANNED (c) | 0.085 [0.085, 0.085] (n = 30) | NOT PLANNED (c) |

**Reasons for the cells that were not run:**

- (a) the probe ran oracle-page at 1,024 tokens only.
- (b) the probe ran oracle-token at 1,024 tokens only.
- (c) the probe ran random pages at 1,024 tokens only.

### Table 3.11. Needle-page interventions

**Only this changes:** the needle page (removed, forced in) or the question read densely.

**What this table shows:** Needle-page interventions on Qwen3-8B at 1,024 tokens: paired accuracy changes on the same items when the page holding the needle is removed from oracle-page's selection, forced into Quest's selection, or when the question is read densely.

**Same as:** Table 28 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 8.

**First value: paired change in accuracy (pp).** 3 of 6 cells measured; 3 NOT PLANNED.

| Method | change (pp) |
|---|---|
| oracle-page minus oracle-page with the needle page removed | +95.0 [+91.0, +98.0] (n = 100) |
| Quest with the needle page forced in minus Quest | +45.0 [+33.0, +56.0] (n = 100) |
| Quest with the question read densely minus Quest | +50.0 [+34.0, +66.0] (n = 100) |
| RocketKV-score: needle-page intervention | NOT PLANNED (a) |
| ShadowKV-score: needle-page intervention | NOT PLANNED (a) |
| Twilight-score: needle-page intervention | NOT PLANNED (a) |

**Reasons for the cells that were not run:**

- (a) no run applies the needle-page intervention to the page scores (RocketKV-, ShadowKV- and Twilight-score).

### Table 3.12. Quest's CUDA kernel path

**Only this changes:** Quest's code path (its CUDA kernel instead of the evaluation path).

**What this table shows:** Quest's CUDA kernel path (the path a timed Quest row runs) on Llama-3-8B-Instruct-Gradient-1048k at 32K and 1,024 tokens: kernel accuracy minus the same run's dense on 181 RULER-9 items. The model table keeps the simulated Quest selection for every column.

**Same as:** Table 29 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 1.

**First value: accuracy minus dense (pp).** 1 of 1 cells measured.

| Method | Gradient-1048k, 32K, 1,024 tokens |
|---|---|
| Quest kernel (page 16) minus dense | -3.9 [-7.6, -0.4] (n = 181) |

### Table 3.13. Engine decode time (Llama-3-8B-1048k)

**Only this changes:** the serving system and the context; measured: decode time per token.

**What this table shows:** Decode time per output token (TPOT) on Llama-3-8B-Instruct-Gradient-1048k, one A100-40GB, batch 1: the LServe engine (budget 4,096, selection every 4 steps), the same engine's dense run and vLLM dense, at 32K and 128K. Median with [min, max] over the timing runs (a range, not an interval).

**Same as:** Table 30 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 6a.

**First value: TPOT, ms (median [min, max] over timing runs).** 5 of 6 cells measured; 1 NOT PLANNED.

| Method | TPOT |
|---|---|
| LServe (B4096, interval 4), 32K | 13.32 [12.60, 17.34] ms (3 timing runs) |
| OmniServe dense (same engine), 32K | 17.71 [17.61, 17.75] ms (3 timing runs) |
| vLLM dense, 32K | 16.64 [16.31, 16.68] ms (3 timing runs) |
| LServe (B4096, interval 4), 128K | 13.63 [13.62, 15.36] ms (3 timing runs) |
| OmniServe dense (same engine), 128K | NOT PLANNED (a) |
| vLLM dense, 128K | 28.17 [13.81, 28.19] ms (3 timing runs) |

**Reasons for the cells that were not run:**

- (a) the timing run has no same-engine dense row at 128K.

### Table 3.14. Decode-step time on the anchor model (Qwen3.5-9B)

**Only this changes:** the method and the context; measured: composed decode time per token (Qwen3.5-9B).

**What this table shows:** Decode cost on the anchor Qwen3.5-9B, one A100-SXM4-40GB, composed from measured kernels (page gather plus FlashAttention-2), budget 1,024, 16-token pages, 2 dense layers: TPOT in ms and its speed-up against the measured Hugging Face dense step. The dense row gives the measured Hugging Face decode step and the share of it spent in the attention of the 8 full-attention layers.

**Same as:** Table 31 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 5b.

**First value: TPOT, ms, with the speed-up against dense (or, for dense, the attention share).** 21 of 21 cells measured.

| Method | 32K | 64K | 128K |
|---|---|---|---|
| dense: HF decode step (measured); share = the 8 full-attention layers' SDPA share of the step | 40.39 ms, share 0.0262 (measured, median of 3 timing runs) | 40.79 ms, share 0.0446 (measured, median of 3 timing runs) | 41.67 ms, share 0.0794 (measured, median of 3 timing runs) |
| Quest | 41.57 ms, ×0.9717 (composed from kernel timings) | 41.38 ms, ×0.9856 (composed from kernel timings) | 41.31 ms, ×1.0086 (composed from kernel timings) |
| RocketKV-score | 42.11 ms, ×0.9593 (composed from kernel timings) | 41.92 ms, ×0.9729 (composed from kernel timings) | 42.06 ms, ×0.9907 (composed from kernel timings) |
| ShadowKV-score | 41.12 ms, ×0.9823 (composed from kernel timings) | 40.97 ms, ×0.9955 (composed from kernel timings) | 40.97 ms, ×1.0171 (composed from kernel timings) |
| Twilight-score | 41.52 ms, ×0.9728 (composed from kernel timings) | 41.77 ms, ×0.9766 (composed from kernel timings) | 42.41 ms, ×0.9826 (composed from kernel timings) |
| oracle-page | 41.74 ms, ×0.9678 (composed from kernel timings) | 42.29 ms, ×0.9645 (composed from kernel timings) | 43.41 ms, ×0.9599 (composed from kernel timings) |
| random pages | 41.03 ms, ×0.9846 (composed from kernel timings) | 40.93 ms, ×0.9967 (composed from kernel timings) | 40.85 ms, ×1.0201 (composed from kernel timings) |

### Table 3.15. Attention mass kept per layer

**Only this changes:** the layer; measured: attention mass kept per full-attention layer.

**What this table shows:** Attention mass kept, per layer, for the anchor model's 8 full-attention layers (Qwen3.5-9B, 32K). The Quest columns use the chat prompt, logged per layer where Quest is active; the other columns use the attention probes (raw prompt, 40 probe items, 1,024 tokens, 16-token pages), a different prompt and item set. Layers 3 and 7 are dense leading layers.

**Same as:** Table 35 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** no figure.

**First value: attention mass kept (fraction), or the change where the column says so.** 48 of 64 cells measured; 16 NOT APPLICABLE.

| Method | Quest, 16-token pages, 1,024 tokens (chat) | Quest change: 64-token pages at 4,096 tokens minus 16-token pages (chat) | RocketKV-score, 1,024 tokens (raw, probe set A) | ShadowKV-score, 1,024 tokens (raw, probe set A) | Twilight-score, 1,024 tokens (raw, probe set A) | oracle-page, 1,024 tokens (raw, probe set A) | oracle-token, 1,024 tokens (raw, probe set A) | random pages, 1,024 tokens (raw, probe set A) |
|---|---|---|---|---|---|---|---|---|
| layer 3 | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) |
| layer 7 | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) | NOT APPLICABLE (a) |
| layer 11 | 0.63 (n = 40; the read prints no interval) | +0.031 [+0.009, +0.052] (n = 40) | 0.794 (n = 40; the read prints no interval) | 0.849 (n = 40; the read prints no interval) | 0.895 (n = 40; the read prints no interval) | 0.892 (n = 40; the read prints no interval) | 0.958 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |
| layer 15 | 0.56 (n = 40; the read prints no interval) | +0.059 [+0.036, +0.082] (n = 40) | 0.780 (n = 40; the read prints no interval) | 0.829 (n = 40; the read prints no interval) | 0.879 (n = 40; the read prints no interval) | 0.879 (n = 40; the read prints no interval) | 0.954 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |
| layer 19 | 0.52 (n = 40; the read prints no interval) | +0.079 [+0.052, +0.107] (n = 40) | 0.789 (n = 40; the read prints no interval) | 0.850 (n = 40; the read prints no interval) | 0.895 (n = 40; the read prints no interval) | 0.895 (n = 40; the read prints no interval) | 0.959 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |
| layer 23 | 0.47 (n = 40; the read prints no interval) | +0.094 [+0.073, +0.116] (n = 40) | 0.713 (n = 40; the read prints no interval) | 0.742 (n = 40; the read prints no interval) | 0.831 (n = 40; the read prints no interval) | 0.830 (n = 40; the read prints no interval) | 0.937 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |
| layer 27 | 0.57 (n = 40; the read prints no interval) | +0.076 [+0.057, +0.095] (n = 40) | 0.694 (n = 40; the read prints no interval) | 0.645 (n = 40; the read prints no interval) | 0.795 (n = 40; the read prints no interval) | 0.795 (n = 40; the read prints no interval) | 0.921 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |
| layer 31 | 0.59 (n = 40; the read prints no interval) | +0.068 [+0.043, +0.093] (n = 40) | 0.736 (n = 40; the read prints no interval) | 0.804 (n = 40; the read prints no interval) | 0.852 (n = 40; the read prints no interval) | 0.851 (n = 40; the read prints no interval) | 0.929 (n = 40; the read prints no interval) | 0.032 (n = 40; the read prints no interval) |

**Reasons for the cells that were not run:**

- (a) a dense leading layer (full attention, so nothing is selected).

### Table 3.16. Needle kept and page recall by budget (needle-attention probe)

**Only this changes:** the budget; measured: needle kept and page recall (needle-attention probe).

**What this table shows:** The needle-attention probe by budget, Qwen3.5-9B, 32K: needle kept on the 6 sparse layers (the share of the dense needle-line attention mass the method keeps) in the rows without a suffix, and top-k page recall in the rows marked top-k recall. The second value is the attention mass in the selected KV. Probe items, attention measures only.

**Same as:** Table 33 and Table 34 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** Figure 7b.

**First value: needle kept, or top-k page recall (fraction).** 46 of 52 cells measured; 6 NOT PLANNED.

| Method | 512 tokens | 1,024 tokens | 2,048 tokens | 4,096 tokens |
|---|---|---|---|---|
| Quest | NOT PLANNED (a) | 0.886 [0.843, 0.924] (n = 24) | NOT PLANNED (b) | NOT PLANNED (c) |
| RocketKV-score | 0.788 [0.706, 0.855] (n = 24) | 0.906 [0.863, 0.942] (n = 24) | 0.954 [0.926, 0.977] (n = 24) | 0.982 [0.969, 0.993] (n = 24) |
| ShadowKV-score | 0.861 [0.827, 0.891] (n = 24) | 0.915 [0.891, 0.936] (n = 24) | 0.954 [0.939, 0.968] (n = 24) | 0.975 [0.964, 0.985] (n = 24) |
| Twilight-score | 0.941 [0.918, 0.959] (n = 24) | 0.970 [0.951, 0.985] (n = 24) | 0.981 [0.967, 0.992] (n = 24) | 0.989 [0.980, 0.996] (n = 24) |
| oracle-page | 0.941 [0.918, 0.959] (n = 24) | 0.969 [0.952, 0.984] (n = 24) | 0.982 [0.968, 0.992] (n = 24) | 0.991 [0.983, 0.997] (n = 24) |
| oracle-token | 0.980 [0.968, 0.989] (n = 24) | 0.987 [0.979, 0.994] (n = 24) | 0.993 [0.987, 0.997] (n = 24) | 0.996 [0.993, 0.999] (n = 24) |
| random pages | 0.014 [0.012, 0.015] (n = 24) | 0.028 [0.025, 0.030] (n = 24) | 0.058 [0.054, 0.062] (n = 24) | 0.125 [0.121, 0.129] (n = 24) |
| Quest: top-k recall | NOT PLANNED (d) | 0.516 [0.493, 0.538] (n = 24) | NOT PLANNED (e) | NOT PLANNED (f) |
| RocketKV-score: top-k recall | 0.523 [0.491, 0.550] (n = 24) | 0.556 [0.534, 0.576] (n = 24) | 0.572 [0.553, 0.589] (n = 24) | 0.609 [0.595, 0.622] (n = 24) |
| ShadowKV-score: top-k recall | 0.513 [0.494, 0.533] (n = 24) | 0.520 [0.498, 0.544] (n = 24) | 0.550 [0.527, 0.571] (n = 24) | 0.601 [0.581, 0.618] (n = 24) |
| Twilight-score: top-k recall | 0.902 [0.896, 0.908] (n = 24) | 0.913 [0.908, 0.918] (n = 24) | 0.917 [0.913, 0.920] (n = 24) | 0.924 [0.922, 0.926] (n = 24) |
| oracle-page: top-k recall | 1.0 [1.0, 1.0] (n = 24) | 1.0 [1.0, 1.0] (n = 24) | 1.0 [1.0, 1.0] (n = 24) | 1.0 [1.0, 1.0] (n = 24) |
| random pages: top-k recall | 0.016 [0.016, 0.016] (n = 24) | 0.031 [0.031, 0.032] (n = 24) | 0.063 [0.063, 0.063] (n = 24) | 0.126 [0.125, 0.126] (n = 24) |

**Second value: attention mass in the selected KV (fraction).** 25 of 28 cells measured; 3 NOT PLANNED.

| Method | 512 tokens | 1,024 tokens | 2,048 tokens | 4,096 tokens |
|---|---|---|---|---|
| Quest | NOT PLANNED (a) | 0.793 [0.769, 0.814] (n = 24) | NOT PLANNED (b) | NOT PLANNED (c) |
| RocketKV-score | 0.767 [0.739, 0.792] (n = 24) | 0.842 [0.824, 0.859] (n = 24) | 0.887 [0.870, 0.902] (n = 24) | 0.928 [0.915, 0.939] (n = 24) |
| ShadowKV-score | 0.830 [0.816, 0.843] (n = 24) | 0.869 [0.855, 0.884] (n = 24) | 0.904 [0.893, 0.916] (n = 24) | 0.932 [0.923, 0.941] (n = 24) |
| Twilight-score | 0.876 [0.862, 0.890] (n = 24) | 0.914 [0.902, 0.926] (n = 24) | 0.938 [0.928, 0.948] (n = 24) | 0.963 [0.956, 0.969] (n = 24) |
| oracle-page | 0.879 [0.865, 0.892] (n = 24) | 0.911 [0.898, 0.924] (n = 24) | 0.938 [0.928, 0.948] (n = 24) | 0.963 [0.956, 0.969] (n = 24) |
| oracle-token | 0.944 [0.936, 0.952] (n = 24) | 0.965 [0.960, 0.970] (n = 24) | 0.977 [0.974, 0.981] (n = 24) | 0.988 [0.986, 0.990] (n = 24) |
| random pages | 0.262 [0.262, 0.262] (n = 24) | 0.273 [0.273, 0.274] (n = 24) | 0.297 [0.297, 0.297] (n = 24) | 0.344 [0.344, 0.344] (n = 24) |
| Quest: top-k recall | no cell | no cell | no cell | no cell |
| RocketKV-score: top-k recall | no cell | no cell | no cell | no cell |
| ShadowKV-score: top-k recall | no cell | no cell | no cell | no cell |
| Twilight-score: top-k recall | no cell | no cell | no cell | no cell |
| oracle-page: top-k recall | no cell | no cell | no cell | no cell |
| random pages: top-k recall | no cell | no cell | no cell | no cell |

**Reasons for the cells that were not run:**

- (a) the needle-attention probe has no Quest configuration at 512 tokens.
- (b) the needle-attention probe has no Quest configuration at 2,048 tokens.
- (c) the needle-attention probe has no Quest configuration at 4,096 tokens.
- (d) the needle-attention probe has no Quest top-k recall at 512 tokens.
- (e) the needle-attention probe has no Quest top-k recall at 2,048 tokens.
- (f) the needle-attention probe has no Quest top-k recall at 4,096 tokens.

### Table 3.17. Needle kept and page recall by layer (needle-attention probe)

**Only this changes:** the layer; measured: needle kept and page recall (needle-attention probe).

**What this table shows:** The needle-attention probe by sparse full-attention layer (L11 to L31), Qwen3.5-9B, 32K, 1,024 tokens: needle kept in the rows without a suffix and top-k page recall in the rows marked top-k recall. The probe prints no per-layer interval.

**Same as:** Table 36 of Part 1 for the measured values; this table adds every cell that was not run, with its reason.

**Leads to figure:** no figure.

**First value: needle kept, or top-k page recall (fraction).** 78 of 78 cells measured.

| Method | L11 (layer) | L15 (layer) | L19 (layer) | L23 (layer) | L27 (layer) | L31 (layer) |
|---|---|---|---|---|---|---|
| Quest | 0.877 (n = 24; the read prints no interval) | 0.879 (n = 24; the read prints no interval) | 0.918 (n = 24; the read prints no interval) | 0.943 (n = 24; the read prints no interval) | 0.883 (n = 24; the read prints no interval) | 0.815 (n = 24; the read prints no interval) |
| RocketKV-score | 0.880 (n = 24; the read prints no interval) | 0.912 (n = 24; the read prints no interval) | 0.944 (n = 24; the read prints no interval) | 0.964 (n = 24; the read prints no interval) | 0.901 (n = 24; the read prints no interval) | 0.838 (n = 24; the read prints no interval) |
| ShadowKV-score | 0.883 (n = 24; the read prints no interval) | 0.929 (n = 24; the read prints no interval) | 0.948 (n = 24; the read prints no interval) | 0.955 (n = 24; the read prints no interval) | 0.916 (n = 24; the read prints no interval) | 0.857 (n = 24; the read prints no interval) |
| Twilight-score | 0.961 (n = 24; the read prints no interval) | 0.978 (n = 24; the read prints no interval) | 0.980 (n = 24; the read prints no interval) | 0.990 (n = 24; the read prints no interval) | 0.967 (n = 24; the read prints no interval) | 0.941 (n = 24; the read prints no interval) |
| oracle-page | 0.962 (n = 24; the read prints no interval) | 0.975 (n = 24; the read prints no interval) | 0.981 (n = 24; the read prints no interval) | 0.989 (n = 24; the read prints no interval) | 0.968 (n = 24; the read prints no interval) | 0.941 (n = 24; the read prints no interval) |
| oracle-token | 0.983 (n = 24; the read prints no interval) | 0.995 (n = 24; the read prints no interval) | 0.998 (n = 24; the read prints no interval) | 0.997 (n = 24; the read prints no interval) | 0.991 (n = 24; the read prints no interval) | 0.961 (n = 24; the read prints no interval) |
| random pages | 0.032 (n = 24; the read prints no interval) | 0.026 (n = 24; the read prints no interval) | 0.028 (n = 24; the read prints no interval) | 0.027 (n = 24; the read prints no interval) | 0.026 (n = 24; the read prints no interval) | 0.027 (n = 24; the read prints no interval) |
| Quest: top-k recall | 0.556 (n = 24; the read prints no interval) | 0.521 (n = 24; the read prints no interval) | 0.517 (n = 24; the read prints no interval) | 0.488 (n = 24; the read prints no interval) | 0.518 (n = 24; the read prints no interval) | 0.498 (n = 24; the read prints no interval) |
| RocketKV-score: top-k recall | 0.586 (n = 24; the read prints no interval) | 0.568 (n = 24; the read prints no interval) | 0.560 (n = 24; the read prints no interval) | 0.532 (n = 24; the read prints no interval) | 0.554 (n = 24; the read prints no interval) | 0.535 (n = 24; the read prints no interval) |
| ShadowKV-score: top-k recall | 0.562 (n = 24; the read prints no interval) | 0.531 (n = 24; the read prints no interval) | 0.520 (n = 24; the read prints no interval) | 0.505 (n = 24; the read prints no interval) | 0.472 (n = 24; the read prints no interval) | 0.531 (n = 24; the read prints no interval) |
| Twilight-score: top-k recall | 0.899 (n = 24; the read prints no interval) | 0.908 (n = 24; the read prints no interval) | 0.907 (n = 24; the read prints no interval) | 0.920 (n = 24; the read prints no interval) | 0.927 (n = 24; the read prints no interval) | 0.918 (n = 24; the read prints no interval) |
| oracle-page: top-k recall | 1.0 (n = 24; the read prints no interval) | 1.0 (n = 24; the read prints no interval) | 1.0 (n = 24; the read prints no interval) | 1.0 (n = 24; the read prints no interval) | 1.0 (n = 24; the read prints no interval) | 1.0 (n = 24; the read prints no interval) |
| random pages: top-k recall | 0.032 (n = 24; the read prints no interval) | 0.031 (n = 24; the read prints no interval) | 0.031 (n = 24; the read prints no interval) | 0.031 (n = 24; the read prints no interval) | 0.031 (n = 24; the read prints no interval) | 0.032 (n = 24; the read prints no interval) |

## Part 4. Every G1 experiment in detail

Every read behind the G1 matrix, one experiment per section, named by model, context, budget and methods. Each read's result tables are copied in full, at the read's own precision (often 4 decimals); the paper rounds half-up to fewer digits. Accuracy is the RULER score (x100, or %) and differences are in percentage points (pp) with the 95% interval in brackets; [est, lo, hi, n] lists the estimate, its interval and the number of items.

Task families in the per-task tables: retrieval needle tasks (niah_single_2), multi-key, multi-value and multi-query needles (niah_multikey_2, niah_multivalue, niah_multiquery), variable tracking (vt), aggregation (cwe, fwe) and question answering (qa_1, qa_2).

Configuration names: B = budget in tokens, P = page size in tokens, G1 / G2 / G3 / G1m = the page-sharing rule under grouped-query attention, eval path = Quest's evaluation code (pages selected exactly by score), kernel path = Quest's CUDA kernel (the current page always kept), (probe) = the needle-attention probe configuration, nd N = N dense leading layers, du31 = the question read densely, evict at prompt end = the eviction window fixed at the end of the prompt, hier = hierarchical (two-level) page selection. Metric names: mass_sel = attention mass in the selected KV, topk_recall = share of oracle-page's pages that the method's top-k ranking keeps, top10 = share of the top-10 attention tokens kept, frac_tok = share of tokens read, nsel_any / nsel_val = the needle page held by any head / by the value heads, rho = rank correlation of the page score with the true page maximum.

### Experiment 4.1. Every method by budget (512 to 4,096 tokens) on Qwen3.5-9B, raw prompt, 32K, RULER-9, 360 items: the page-selection scores, the references and the eviction baselines

#### Table 4.1.1. Accuracy and gap to in-run dense, by method and budget

Note from the read: In-run dense: 94.4 [92.1, 96.4]. Per task: niah_single_2 100.0, niah_multikey_2 100.0, niah_multivalue 100.0, niah_multiquery 97.5, vt 100.0, cwe 100.0, fwe 99.2, qa_1 87.5, qa_2 65.0.

**What it shows:** rows are the method; the columns are B512, B1024, B2048, B4096.

| method | B512 | B1024 | B2048 | B4096 |
|---|---|---|---|---|
| oracle-page acc | 93.1 [90.9, 95.1] | 93.8 [91.7, 95.8] | 95.0 [92.9, 96.9] | 95.2 [93.1, 97.1] |
| oracle-page minus dense | -1.3 [-3.2, +0.7] | -0.5 [-2.1, +1.1] | +0.6 [-0.6, +1.9] | +0.8 [+0.0, +1.9] |
| Oracle-token acc | 95.2 [93.1, 97.1] | 95.2 [93.1, 97.1] | 94.9 [92.8, 96.9] | 94.9 [92.8, 96.9] |
| Oracle-token minus dense | +0.8 [-0.3, +1.9] | +0.8 [+0.0, +1.9] | +0.6 [-0.6, +1.7] | +0.6 [+0.0, +1.4] |
| Twilight-score acc | 93.6 [91.5, 95.6] | 94.1 [92.0, 96.1] | 95.1 [93.1, 97.0] | 95.5 [93.4, 97.3] |
| Twilight-score minus dense | -0.8 [-2.5, +1.0] | -0.3 [-2.0, +1.4] | +0.8 [-0.2, +1.9] | +1.1 [+0.3, +2.2] |
| ShadowKV-score acc | 91.9 [89.6, 94.0] | 93.3 [91.1, 95.3] | 94.8 [92.7, 96.7] | 95.0 [93.0, 96.9] |
| ShadowKV-score minus dense | -2.5 [-4.1, -0.9] | -1.0 [-2.4, +0.2] | +0.4 [-0.5, +1.5] | +0.7 [-0.2, +1.7] |
| RocketKV-score acc | 85.5 [82.7, 88.2] | 92.9 [90.5, 95.2] | 94.9 [92.9, 96.7] | 94.4 [92.2, 96.3] |
| RocketKV-score minus dense | -8.9 [-11.7, -6.1] | -1.4 [-3.4, +0.5] | +0.5 [-0.8, +1.9] | +0.0 [-1.7, +1.4] |
| SnapKV acc | 71.4 [68.3, 74.4] | 85.1 [82.4, 87.7] | 90.9 [88.5, 93.1] | 94.4 [92.2, 96.4] |
| SnapKV minus dense | -23.0 [-25.5, -20.5] | -9.3 [-11.4, -7.2] | -3.4 [-4.7, -2.1] | +0.0 [-1.0, +1.2] |
| H2O acc | 22.9 [20.4, 25.5] | 31.3 [28.6, 34.1] | 39.2 [36.5, 41.8] | 44.6 [41.8, 47.6] |
| H2O minus dense | -71.4 [-74.3, -68.6] | -63.0 [-65.9, -60.1] | -55.2 [-58.0, -52.5] | -49.8 [-52.8, -46.6] |
| StreamingLLM acc | 12.7 [10.3, 15.4] | 17.5 [15.0, 20.1] | 24.7 [21.8, 27.8] | 35.6 [32.6, 38.8] |
| StreamingLLM minus dense | -81.6 [-84.5, -78.6] | -76.9 [-79.9, -73.8] | -69.6 [-73.1, -66.1] | -58.8 [-62.2, -55.1] |
| Random acc | 12.2 [10.8, 13.7] | 13.3 [11.6, 15.1] | 16.5 [14.8, 18.3] | 18.2 [16.3, 20.3] |
| Random minus dense | -82.1 [-84.5, -79.7] | -81.0 [-83.5, -78.5] | -77.9 [-80.4, -75.2] | -76.1 [-78.6, -73.6] |
| Quest acc | - | 88.9 [86.2, 91.6] | - | - |
| Quest minus dense | - | -5.4 [-7.9, -3.1] | - | - |

#### Table 4.1.2. Knee, plateau, divergence

Note from the read: - Knee: the paired budget step with the largest gain, chosen on the unrounded estimate.

**What it shows:** rows are the method; the columns are match budget, within-2 budget, plateau from, knee step (paired gain), steps 512-1024 / 1024-2048 / 2048-4096.

| method | match budget | within-2 budget | plateau from | knee step (paired gain) | steps 512-1024 / 1024-2048 / 2048-4096 |
|---|---|---|---|---|---|
| oracle-page | B512 | B512 | B512 | flat (every step contains 0) | +0.8 [-0.8, +2.2] / +1.2 [-0.0, +2.5] / +0.2 [-0.9, +1.3] |
| Oracle-token | B512 | B512 | B512 | flat (every step contains 0) | +0.0 [-1.1, +1.1] / -0.3 [-1.1, +0.6] / +0.0 [-1.1, +1.1] |
| Twilight-score | B512 | B512 | B512 | flat (every step contains 0) | +0.5 [-1.1, +2.0] / +1.0 [-0.2, +2.4] / +0.3 [-0.5, +1.2] |
| ShadowKV-score | B1024 | B1024 | not by B4096 | B1024 to B2048: +1.4 [+0.6, +2.5] | +1.4 [+0.2, +2.7] / +1.4 [+0.6, +2.5] / +0.3 [+0.1, +0.5] |
| RocketKV-score | B1024 | B1024 | B2048 | B512 to B1024: +7.5 [+4.6, +10.3] | +7.5 [+4.6, +10.3] / +2.0 [+0.4, +3.6] / -0.5 [-1.7, +0.6] |
| SnapKV | B4096 | B4096 | not by B4096 | B512 to B1024: +13.7 [+11.4, +16.1] | +13.7 [+11.4, +16.1] / +5.9 [+3.8, +8.0] / +3.5 [+2.3, +4.7] |
| H2O | not by B4096 | not by B4096 | not by B4096 | B512 to B1024: +8.4 [+6.4, +10.4] | +8.4 [+6.4, +10.4] / +7.8 [+5.5, +10.1] / +5.4 [+3.1, +7.8] |
| StreamingLLM | not by B4096 | not by B4096 | not by B4096 | B2048 to B4096: +10.9 [+8.0, +13.8] | +4.8 [+3.1, +6.4] / +7.2 [+5.1, +9.5] / +10.9 [+8.0, +13.8] |
| Random | not by B4096 | not by B4096 | B2048 | B1024 to B2048: +3.1 [+1.3, +5.1] | +1.1 [-0.7, +3.0] / +3.1 [+1.3, +5.1] / +1.8 [-0.3, +3.9] |

#### Table 4.1.3. Per-task gap at B1024 (divergence across tasks)

**What it shows:** rows are the method; the columns are niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt, cwe, fwe, qa_1, qa_2, range.

| method | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt | cwe | fwe | qa_1 | qa_2 | range |
|---|---|---|---|---|---|---|---|---|---|---|
| Quest | +0.0 | -12.5 | +0.0 | +2.5 | -0.5 | -30.0 | -0.8 | -2.5 | -5.0 | 32.5 |
| SnapKV | +0.0 | -20.0 | -8.1 | -1.9 | +0.0 | -42.8 | -13.3 | +0.0 | +2.5 | 45.3 |
| RocketKV-score | +0.0 | -10.0 | +0.0 | +2.5 | +0.0 | -7.0 | -3.3 | +5.0 | +0.0 | 15.0 |
| ShadowKV-score | +0.0 | +0.0 | -0.6 | +1.9 | +0.0 | -6.5 | -1.7 | +0.0 | -2.5 | 8.4 |
| Twilight-score | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | -6.5 | -0.8 | +5.0 | +0.0 | 11.5 |
| oracle-page | +0.0 | +0.0 | +0.0 | +0.0 | +0.0 | -6.5 | -0.8 | +5.0 | -2.5 | 11.5 |
| H2O | -100.0 | -100.0 | -98.8 | -95.6 | -57.5 | -29.5 | -10.8 | -45.0 | -30.0 | 89.2 |

#### Table 4.1.4. One-factor contrasts at B1024 (same items, same harness, one factor changed)

**What it shows:** rows are the contrast; the columns are pp [95%], n.

| contrast | pp [95%] | n |
|---|---|---|
| oracle-page B1024 - Quest B1024 (scorer swap: same P16, B1024, dense layers 0-1) | +4.9 [+2.3, +7.5] | 360 |
| Oracle-token B1024 - oracle-page B1024 (page granularity at the oracle) | +1.4 [-0.3, +3.0] | 360 |
| Twilight-score B1024 - Quest B1024 | +5.2 [+2.5, +7.8] | 360 |
| ShadowKV-score B1024 - Quest B1024 | +4.4 [+1.9, +7.0] | 360 |
| RocketKV-score B1024 - Quest B1024 | +4.0 [+1.6, +6.4] | 360 |
| SnapKV B1024 - Quest B1024 | -3.9 [-7.0, -0.7] | 360 |

#### Table 4.1.5. Levers, each against its own B1024 anchor (from the reader)

**What it shows:** rows are the contrast; the columns are pp [95%].

| contrast | pp [95%] |
|---|---|
| oracle-page question dense - oracle-page B1024 | +0.7 [-0.4, +1.9] |
| oracle-page nd0 - oracle-page B1024 | -0.1 [-1.9, +1.6] |
| oracle-page nd4 - oracle-page B1024 | +0.5 [-1.1, +2.1] |
| oracle-page nd6 - oracle-page B1024 | +0.3 [-1.5, +2.1] |
| oracle-page P32 - oracle-page B1024 | +0.2 [-1.0, +1.4] |
| oracle-page P64 - oracle-page B1024 | +0.3 [-0.7, +1.3] |
| RocketKV-score question dense - RocketKV-score B1024 | +0.9 [-0.9, +2.8] |
| RocketKV-score nd0 - RocketKV-score B1024 | -0.6 [-2.5, +1.4] |
| RocketKV-score nd4 - RocketKV-score B1024 | +2.2 [+0.5, +4.0] |
| RocketKV-score nd6 - RocketKV-score B1024 | +0.9 [-0.9, +2.6] |
| RocketKV-score P32 - RocketKV-score B1024 | -11.2 [-14.4, -7.9] |
| RocketKV-score P64 - RocketKV-score B1024 | -23.9 [-27.5, -20.2] |
| ShadowKV-score question dense - ShadowKV-score B1024 | +0.6 [-0.7, +2.0] |
| ShadowKV-score nd0 - ShadowKV-score B1024 | -0.4 [-2.0, +1.2] |
| ShadowKV-score nd4 - ShadowKV-score B1024 | +0.9 [-0.4, +2.2] |
| ShadowKV-score nd6 - ShadowKV-score B1024 | +0.9 [-0.7, +2.5] |
| ShadowKV-score P32 - ShadowKV-score B1024 | -0.8 [-2.1, +0.5] |
| ShadowKV-score P64 - ShadowKV-score B1024 | -7.8 [-10.7, -5.0] |
| SnapKV kernel 5 - SnapKV B1024 | -4.4 [-6.5, -2.4] |
| SnapKV window 64 - SnapKV B1024 | +0.0 [+0.0, +0.0] |
| StreamingLLM n_sink 1 - StreamingLLM B1024 | -1.5 [-2.9, -0.2] |
| StreamingLLM n_sink 8 - StreamingLLM B1024 | -0.5 [-1.6, +0.5] |
| Twilight-score question dense - Twilight-score B1024 | +0.4 [-0.6, +1.5] |
| Twilight-score nd0 - Twilight-score B1024 | -0.2 [-1.9, +1.5] |
| Twilight-score nd4 - Twilight-score B1024 | -0.1 [-1.6, +1.3] |
| Twilight-score nd6 - Twilight-score B1024 | -0.0 [-1.8, +1.8] |
| Twilight-score P32 - Twilight-score B1024 | +0.3 [-0.5, +1.3] |
| Twilight-score P64 - Twilight-score B1024 | -0.1 [-1.5, +1.3] |

### Experiment 4.2. Quest added to the same Qwen3.5-9B 32K items: budgets 512 to 4,096 tokens and page sizes, 360 items

#### Table 4.2.1. Quest result versus the same-item dense anchor

**What it shows:** rows are the config; the columns are Quest acc ALL [95% CI, n], Quest - dense ALL [95% CI, n], Quest - dense POOLED [95% CI, n].

| config | Quest acc ALL [95% CI, n] | Quest - dense ALL [95% CI, n] | Quest - dense POOLED [95% CI, n] |
|---|---|---|---|
| B512 P16 | `80.0 [76.2, 83.7, 360]` | `-14.3 [-18.1, -10.7, 360]` | `-14.3 [-17.5, -11.2, 360]` |
| B1024 P16 | `89.3 [86.1, 92.1, 360]` | `-5.1 [-7.7, -2.6, 360]` | `-5.1 [-7.4, -2.8, 360]` |
| B2048 P16 | `92.8 [90.2, 95.2, 360]` | `-1.5 [-3.5, 0.4, 360]` | `-1.5 [-3.3, 0.3, 360]` |
| B4096 P16 | `93.8 [91.2, 96.0, 360]` | `-0.6 [-2.2, 1.1, 360]` | `-0.6 [-2.1, 1.0, 360]` |
| B1024 P16 nd4 | `92.1 [89.3, 94.6, 360]` | `-2.3 [-4.4, -0.2, 360]` | `-2.3 [-4.1, -0.3, 360]` |
| B1024 P32 | `77.3 [73.2, 81.3, 360]` | `-17.0 [-21.1, -12.9, 360]` | `-17.0 [-20.6, -13.4, 360]` |

#### Table 4.2.2. scorer swap, holding budget fixed and swapping only oracle-page for Quest page selection

**What it shows:** rows are the contrast; the columns are ALL [95% CI, n], POOLED [95% CI, n].

| contrast | ALL [95% CI, n] | POOLED [95% CI, n] |
|---|---|---|
| oracle-page `B512` - Quest `B512` | `+13.0 [9.3, 16.7, 360]` | `+13.0 [9.7, 16.2, 360]` |
| oracle-page `B1024` - Quest `B1024` | `+4.5 [1.9, 7.4, 360]` | `+4.5 [1.9, 7.2, 360]` |
| oracle-page `B2048` - Quest `B2048` | `+2.2 [0.3, 4.1, 360]` | `+2.2 [0.4, 3.9, 360]` |
| oracle-page `B4096` - Quest `B4096` | `+1.4 [-0.1, 2.9, 360]` | `+1.4 [-0.0, 2.9, 360]` |

#### Table 4.2.3. Table 1: score x100 [item-bootstrap 95% CI, n]; ALL = all items, POOLED = equal-weight task means (panel items excluded)

**What it shows:** rows are the config; the columns are ALL, POOLED, rows.

| config | ALL | POOLED | rows |
|---|---|---|---|
| Quest B1024 P16 G1 eval path | [89.3, 86.1, 92.1, 360] | [89.3, 86.6, 91.8, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| Quest B512 P16 G1 eval path | [80.0, 76.2, 83.7, 360] | [80.0, 76.9, 83.1, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| Quest B2048 P16 G1 eval path | [92.8, 90.2, 95.2, 360] | [92.8, 90.6, 95.0, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| Quest B4096 P16 G1 eval path | [93.8, 91.2, 96.0, 360] | [93.8, 91.6, 95.8, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| Quest B1024 P16 G1 eval path nd4 | [92.1, 89.3, 94.6, 360] | [92.1, 89.7, 94.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| Quest B1024 P32 G1 eval path | [77.3, 73.2, 81.3, 360] | [77.3, 74.2, 80.5, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |

#### Table 4.2.4. Table 2: contrasts, pp [95% CI, n], item-paired

**What it shows:** rows are the contrast; the columns are ALL, POOLED, rows.

| contrast | ALL | POOLED | rows |
|---|---|---|---|
| 9B 32K: Quest B1024 - dense | [-5.1, -7.7, -2.6, 360] | [-5.1, -7.4, -2.8, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B512 - dense | [-14.3, -18.1, -10.7, 360] | [-14.3, -17.5, -11.2, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B2048 - dense | [-1.5, -3.5, 0.4, 360] | [-1.5, -3.3, 0.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B4096 - dense | [-0.6, -2.2, 1.1, 360] | [-0.6, -2.1, 1.0, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B1024 nd4 - dense | [-2.3, -4.4, -0.2, 360] | [-2.3, -4.1, -0.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B1024 P32 - dense | [-17.0, -21.1, -12.9, 360] | [-17.0, -20.6, -13.4, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B512 - Quest B1024 (in-run anchor) | [-9.2, -12.4, -6.1, 360] | [-9.2, -12.3, -6.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B2048 - Quest B1024 (in-run anchor) | [3.5, 1.2, 6.1, 360] | [3.5, 1.2, 6.0, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B4096 - Quest B1024 (in-run anchor) | [4.5, 2.3, 6.8, 360] | [4.5, 2.4, 6.8, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B1024 nd4 - Quest B1024 (in-run anchor) | [2.8, 0.4, 5.3, 360] | [2.8, 0.5, 5.2, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B1024 P32 - Quest B1024 (in-run anchor) | [-11.9, -15.7, -8.2, 360] | [-11.9, -15.5, -8.4, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B512 (the 9B 32K method-by-budget run) - Quest B512 (scorer swap, same items) | [13.0, 9.3, 16.7, 360] | [13.0, 9.7, 16.2, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B1024 (the 9B 32K method-by-budget run) - Quest B1024 (scorer swap, same items) | [4.5, 1.9, 7.4, 360] | [4.5, 1.9, 7.2, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B2048 (the 9B 32K method-by-budget run) - Quest B2048 (scorer swap, same items) | [2.2, 0.3, 4.1, 360] | [2.2, 0.4, 3.9, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B4096 (the 9B 32K method-by-budget run) - Quest B4096 (scorer swap, same items) | [1.4, -0.1, 2.9, 360] | [1.4, -0.0, 2.9, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B1024 nd4 (the 9B 32K method-by-budget run) - Quest B1024 nd4 (scorer swap, same items) | [2.2, 0.0, 4.4, 360] | [2.2, 0.1, 4.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: oracle-page B1024 P32 (the 9B 32K method-by-budget run) - Quest B1024 P32 (scorer swap, same items) | [16.6, 12.6, 20.8, 360] | [16.6, 13.1, 20.2, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |
| 9B 32K: Quest B1024 in-run anchor - Quest B1024 (the 9B 32K method-by-budget run) [reproducibility] | [0.4, -0.4, 1.2, 360] | [0.4, -0.4, 1.3, 360] | Qwen3.5-9B, the 9B raw-prompt run 32K items (RULER-9 x 40), Quest add-on to the 9B 32K method-by-budget run (same items) |

### Experiment 4.3. Quest by budget (512 to 4,096 tokens) on Qwen3.5-9B against Qwen3-8B, raw prompt, 32K, 360 items

#### Table 4.3.1. Table 1. Accuracy, RULER-9 pooled %, n = 360 per cell

**What it shows:** rows are the model; the columns are dense, B512, B1024, B2048, B4096.

| model | dense | B512 | B1024 | B2048 | B4096 |
|---|---|---|---|---|---|
| Qwen3.5-9B (hybrid) | 94.4 | 80.5 | 88.8 | 92.6 | 94.0 |
| Qwen3-8B | 88.1 | 38.6 | 59.2 | 71.0 | 77.8 |

#### Table 4.3.2. Table 2. Quest - dense, pp [95% CI]

**What it shows:** rows are the budget; the columns are Qwen3.5-9B (paired), Qwen3-8B (paired), change 9B - 8B (unpaired).

| budget | Qwen3.5-9B (paired) | Qwen3-8B (paired) | change 9B - 8B (unpaired) |
|---|---|---|---|
| B512 | -13.9 [-17.1, -10.6] | -49.5 [-53.2, -45.8] | +35.6 [+30.9, +40.5] |
| B1024 | -5.6 [-8.0, -3.1] | -28.8 [-32.6, -25.1] | +23.3 [+18.8, +27.8] |
| B2048 | -1.7 [-3.5, +0.1] | -17.1 [-20.7, -13.4] | +15.4 [+11.3, +19.5] |
| B4096 | -0.3 [-1.8, +1.2] | -10.3 [-13.6, -7.1] | +10.0 [+6.5, +13.6] |

### Experiment 4.4. Quest at 1,024 tokens on Qwen3.5-9B against Qwen3-8B (with 2 and 0 dense layers, and oracle-page), raw prompt, 32K, 360 items

#### Table 4.4.1. Table 1. Accuracy, RULER-9 pooled % (equal-weight task means), n = 360 per cell

**What it shows:** rows are the model; the columns are dense, Quest B1024 (n_dense 2), Quest B1024 n_dense 0, oracle-page B1024.

| model | dense | Quest B1024 (n_dense 2) | Quest B1024 n_dense 0 | oracle-page B1024 |
|---|---|---|---|---|
| Qwen3.5-9B (hybrid: 8 full / 24 Gated DeltaNet layers, 4 KV heads, head_dim 256) | 94.4 | 88.8 | 90.8 | 93.8 |
| Qwen3-8B (36 full layers, 8 KV heads, head_dim 128; the Qwen3-8B 360-item rows) | 88.1 | 59.2 | - | 86.3 |

#### Table 4.4.2. Table 2. Contrasts (pp [95% CI]; items resampled within task; 10,000 draws, numpy default_rng(0))

Note from the read: - Why unpaired : the tokenizer-specific rebuild changes the gold in 217 of 360 items.

**What it shows:** rows are the contrast; the columns are Qwen3.5-9B, Qwen3-8B, change (9B - 8B).

| contrast | Qwen3.5-9B | Qwen3-8B | change (9B - 8B) |
|---|---|---|---|
| Quest B1024 - dense | -5.6 [-8.0, -3.1] | -28.8 [-32.6, -25.1] | +23.3 [+18.8, +27.8] |
| Quest B1024 - oracle-page (selection gap) | -5.0 [-7.6, -2.4] | -27.0 [-30.5, -23.5] | +22.0 [+17.7, +26.5] |
| oracle-page - dense | -0.5 [-2.1, +1.1] | -1.8 [-4.1, +0.4] |  |
| Quest n_dense 0 - n_dense 2 | +2.0 [-0.3, +4.4] | - |  |
| dense |  |  | +6.3 [+3.1, +9.5] |

### Experiment 4.5. Quest by budget on Qwen3-8B, raw prompt, 32K, RULER-9 (360 items) and LongBench, with the strict-match and first-line scoring checks

#### Table 4.5.1. Budget curve (Quest G1, vs dense, pp [95% CI], n)

**What it shows:** rows are the B; the columns are RULER-9 pooled (n 360), niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt, cwe, fwe, qa_1, qa_2.

| B | RULER-9 pooled (n 360) | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt | cwe | fwe | qa_1 | qa_2 |
|---|---|---|---|---|---|---|---|---|---|---|
| 256 | -71.6 [-75.1, -68.2] | -75.0 [-87.5, -62.5] | -97.5 [-100, -92.5] | -90.0 [-94.4, -85.0] | -93.8 [-97.5, -89.4] | -60.5 [-70.0, -50.5] | -72.8 [-78.0, -67.2] | -52.5 [-61.7, -43.3] | -62.5 [-77.5, -47.5] | -40.0 [-57.5, -22.5] |
| 512 | -49.5 [-53.1, -45.8] | -35.0 [-50.0, -20.0] | -97.5 [-100, -92.5] | -68.8 [-75.0, -62.5] | -61.9 [-70.6, -53.1] | -8.0 [-15.0, -2.5] | -58.5 [-65.5, -51.2] | -25.8 [-35.8, -15.8] | -57.5 [-72.5, -42.5] | -32.5 [-50.0, -15.0] |
| 1024 | -28.8 [-32.5, -25.1] | -10.0 [-20.0, -2.5] | -72.5 [-85.0, -57.5] | -33.1 [-41.2, -25.0] | -17.5 [-24.4, -10.6] | -4.5 [-9.5, -1.0] | -37.8 [-44.5, -31.0] | -9.2 [-15.8, -2.5] | -47.5 [-65.0, -30.0] | -27.5 [-45.0, -10.0] |
| 2048 | -17.1 [-20.8, -13.5] | -2.5 [-7.5, 0.0] | -55.0 [-70.0, -40.0] | -7.5 [-13.1, -3.1] | -5.0 [-10.0, -1.2] | -5.5 [-11.5, -0.5] | -24.8 [-31.5, -18.0] | -8.3 [-15.8, -1.7] | -35.0 [-55.0, -15.0] | -10.0 [-27.5, 7.5] |
| 4096 | -10.3 [-13.6, -7.1] | -7.5 [-17.5, 0.0] | -45.0 [-60.0, -30.0] | -2.5 [-5.6, 0.6] | -5.6 [-9.4, -2.5] | 0.0 [0, 0] | -13.0 [-18.0, -8.0] | -6.7 [-13.3, -0.8] | -7.5 [-22.5, 7.5] | -5.0 [-20.0, 10.0] |

#### Table 4.5.2. RULER strict match

Note from the read: The official RULER string match is a case-insensitive substring, so a garbled digit run that contains the gold counts as correct (e.g. 28396070707 for 2839607). STRICT requires the gold as its own token (no letter / digit on either side), with each task's own 'all' / 'part' aggregation. RULER-9 P1, pooled, pp vs dense:

**What it shows:** rows are the config; the columns are official, strict, rows the strict rule lowers.

| config | official | strict | rows the strict rule lowers |
|---|---|---|---|
| Quest B256 | -71.6 | -72.9 | 10 / 360 |
| Quest B512 | -49.5 | -52.8 | 23 / 360 |
| Quest B1024 | -28.8 | -33.1 | 33 / 360 |
| Quest B2048 | -17.1 | -20.9 | 24 / 360 |
| Quest B4096 | -10.3 | -12.3 | 14 / 360 |
| oracle-page B1024 | -1.8 | -2.1 | 1 / 360 |
| Quest B1024 G2 | -40.8 | -45.2 | 32 / 360 |
| Quest B1024 G3 | -50.7 | -53.4 | 21 / 360 |
| Quest B1024 G1m | -50.5 | -53.5 | 24 / 360 |

#### Table 4.5.3. LongBench triviaqa first-line rule

Note from the read: The official rule scores only the first line. Quest often opens with a bare "Answer:" line and puts the answer on the next line; dense never does. SENS = the first non-empty line that is not a bare "Answer:", scored with the official qa_f1_score:

**What it shows:** rows are the config; the columns are official, sens (first real line), bare "Answer:" first line, items gaining.

| config | official | sens (first real line) | bare "Answer:" first line | items gaining |
|---|---|---|---|---|
| dense | 93.53 | 93.53 | 0 / 50 | 0 |
| Quest B256 | 41.31 | 60.16 | 17 / 50 | 12 |
| Quest B512 | 56.63 | 80.23 | 12 / 50 | 12 |
| Quest B1024 | 72.67 | 88.53 | 10 / 50 | 9 |
| Quest B2048 | 78.67 | 92.67 | 8 / 50 | 8 |
| Quest B4096 | 81.33 | 93.93 | 7 / 50 | 7 |
| oracle-page B1024 | 91.53 | 91.53 | 0 / 50 | 0 |
| StreamingLLM B1024 | 68.63 | 68.63 | 0 / 50 | 0 |

### Experiment 4.6. Qwen3-8B, raw prompt, 32K, the complete subset (14291 rows): Quest at 256 to 4,096 tokens (64 to 256 on passkey) against dense, oracle-page, oracle-token, random pages and StreamingLLM, with the GQA rules at 1,024 tokens, on RULER-9, LongBench-6 and passkey; per-task contrasts and their power (this read is a list of numbers; shown here as tables)

#### Table 4.6.1. Completeness: items and missing pairs per task

**What it shows:** rows are the task; the columns are items, missing pairs.

| task | items | missing pairs |
|---|---|---|
| passkey | 100 | 0 |
| lb_gov_report | 50 | 0 |
| lb_hotpotqa | 50 | 0 |
| lb_multifieldqa_en | 50 | 0 |
| lb_narrativeqa | 50 | 0 |
| lb_qasper | 50 | 0 |
| lb_triviaqa | 50 | 0 |
| niah_single_2 | 40 | 0 |
| niah_multikey_2 | 40 | 0 |
| niah_multivalue | 40 | 0 |
| niah_multiquery | 40 | 0 |
| vt | 40 | 0 |
| cwe | 40 | 0 |
| fwe | 40 | 0 |
| qa_1 | 40 | 0 |
| qa_2 | 40 | 0 |

#### Table 4.6.2. RULER-9 P1 (N = 40 per task), paired contrasts in pp [95% CI] (n)

**What it shows:** rows are the contrast; the columns are task, estimate, 95% low, 95% high, n.

| contrast | task | estimate | 95% low | 95% high | n |
|---|---|---|---|---|---|
| budget Quest B256 - dense | pooled | -71.6 | -75.1 | -68.2 | 360 |
| budget Quest B256 - dense | niah_single_2 | -75.0 | -87.5 | -62.5 | 40 |
| budget Quest B256 - dense | niah_multikey_2 | -97.5 | -100.0 | -92.5 | 40 |
| budget Quest B256 - dense | niah_multivalue | -90.0 | -94.4 | -85.0 | 40 |
| budget Quest B256 - dense | niah_multiquery | -93.8 | -97.5 | -89.4 | 40 |
| budget Quest B256 - dense | vt | -60.5 | -70.0 | -50.5 | 40 |
| budget Quest B256 - dense | cwe | -72.8 | -78.0 | -67.2 | 40 |
| budget Quest B256 - dense | fwe | -52.5 | -61.7 | -43.3 | 40 |
| budget Quest B256 - dense | qa_1 | -62.5 | -77.5 | -47.5 | 40 |
| budget Quest B256 - dense | qa_2 | -40.0 | -57.5 | -22.5 | 40 |
| budget Quest B512 - dense | pooled | -49.5 | -53.1 | -45.8 | 360 |
| budget Quest B512 - dense | niah_single_2 | -35.0 | -50.0 | -20.0 | 40 |
| budget Quest B512 - dense | niah_multikey_2 | -97.5 | -100.0 | -92.5 | 40 |
| budget Quest B512 - dense | niah_multivalue | -68.8 | -75.0 | -62.5 | 40 |
| budget Quest B512 - dense | niah_multiquery | -61.9 | -70.6 | -53.1 | 40 |
| budget Quest B512 - dense | vt | -8.0 | -15.0 | -2.5 | 40 |
| budget Quest B512 - dense | cwe | -58.5 | -65.5 | -51.2 | 40 |
| budget Quest B512 - dense | fwe | -25.8 | -35.8 | -15.8 | 40 |
| budget Quest B512 - dense | qa_1 | -57.5 | -72.5 | -42.5 | 40 |
| budget Quest B512 - dense | qa_2 | -32.5 | -50.0 | -15.0 | 40 |
| budget Quest B1024 - dense | pooled | -28.8 | -32.5 | -25.1 | 360 |
| budget Quest B1024 - dense | niah_single_2 | -10.0 | -20.0 | -2.5 | 40 |
| budget Quest B1024 - dense | niah_multikey_2 | -72.5 | -85.0 | -57.5 | 40 |
| budget Quest B1024 - dense | niah_multivalue | -33.1 | -41.2 | -25.0 | 40 |
| budget Quest B1024 - dense | niah_multiquery | -17.5 | -24.4 | -10.6 | 40 |
| budget Quest B1024 - dense | vt | -4.5 | -9.5 | -1.0 | 40 |
| budget Quest B1024 - dense | cwe | -37.8 | -44.5 | -31.0 | 40 |
| budget Quest B1024 - dense | fwe | -9.2 | -15.8 | -2.5 | 40 |
| budget Quest B1024 - dense | qa_1 | -47.5 | -65.0 | -30.0 | 40 |
| budget Quest B1024 - dense | qa_2 | -27.5 | -45.0 | -10.0 | 40 |
| budget Quest B2048 - dense | pooled | -17.1 | -20.8 | -13.5 | 360 |
| budget Quest B2048 - dense | niah_single_2 | -2.5 | -7.5 | 0.0 | 40 |
| budget Quest B2048 - dense | niah_multikey_2 | -55.0 | -70.0 | -40.0 | 40 |
| budget Quest B2048 - dense | niah_multivalue | -7.5 | -13.1 | -3.1 | 40 |
| budget Quest B2048 - dense | niah_multiquery | -5.0 | -10.0 | -1.2 | 40 |
| budget Quest B2048 - dense | vt | -5.5 | -11.5 | -0.5 | 40 |
| budget Quest B2048 - dense | cwe | -24.8 | -31.5 | -18.0 | 40 |
| budget Quest B2048 - dense | fwe | -8.3 | -15.8 | -1.7 | 40 |
| budget Quest B2048 - dense | qa_1 | -35.0 | -55.0 | -15.0 | 40 |
| budget Quest B2048 - dense | qa_2 | -10.0 | -27.5 | 7.5 | 40 |
| budget Quest B4096 - dense | pooled | -10.3 | -13.6 | -7.1 | 360 |
| budget Quest B4096 - dense | niah_single_2 | -7.5 | -17.5 | 0.0 | 40 |
| budget Quest B4096 - dense | niah_multikey_2 | -45.0 | -60.0 | -30.0 | 40 |
| budget Quest B4096 - dense | niah_multivalue | -2.5 | -5.6 | 0.6 | 40 |
| budget Quest B4096 - dense | niah_multiquery | -5.6 | -9.4 | -2.5 | 40 |
| budget Quest B4096 - dense | vt | 0.0 | 0.0 | 0.0 | 40 |
| budget Quest B4096 - dense | cwe | -13.0 | -18.0 | -8.0 | 40 |
| budget Quest B4096 - dense | fwe | -6.7 | -13.3 | -0.8 | 40 |
| budget Quest B4096 - dense | qa_1 | -7.5 | -22.5 | 7.5 | 40 |
| budget Quest B4096 - dense | qa_2 | -5.0 | -20.0 | 10.0 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | pooled | -61.9 | -65.6 | -58.3 | 360 |
| oracle_gap Quest B256 - oracle-page B256 | niah_single_2 | -75.0 | -87.5 | -60.0 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | niah_multikey_2 | -55.0 | -70.0 | -40.0 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | niah_multivalue | -91.2 | -95.6 | -86.2 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | niah_multiquery | -93.8 | -97.5 | -90.0 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | vt | -60.5 | -70.0 | -50.5 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | cwe | -55.2 | -61.0 | -50.0 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | fwe | -44.2 | -52.5 | -35.8 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | qa_1 | -52.5 | -67.5 | -37.5 | 40 |
| oracle_gap Quest B256 - oracle-page B256 | qa_2 | -30.0 | -45.0 | -15.0 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | pooled | -27.0 | -30.5 | -23.4 | 360 |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_single_2 | -10.0 | -20.0 | -2.5 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_multikey_2 | -70.0 | -85.0 | -55.0 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_multivalue | -34.4 | -41.9 | -26.9 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_multiquery | -17.5 | -24.4 | -11.2 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | vt | -4.5 | -9.5 | -1.0 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | cwe | -30.2 | -36.5 | -24.2 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | fwe | -6.7 | -13.3 | -0.8 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | qa_1 | -45.0 | -62.5 | -27.5 | 40 |
| oracle_gap Quest B1024 - oracle-page B1024 | qa_2 | -25.0 | -40.0 | -10.0 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | pooled | -10.7 | -13.8 | -7.6 | 360 |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_single_2 | -7.5 | -17.5 | 0.0 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_multikey_2 | -45.0 | -60.0 | -30.0 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_multivalue | -3.8 | -6.9 | -1.2 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_multiquery | -5.6 | -9.4 | -2.5 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | vt | 0.0 | 0.0 | 0.0 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | cwe | -14.0 | -19.0 | -9.3 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | fwe | -3.3 | -9.2 | 2.5 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | qa_1 | -10.0 | -25.0 | 5.0 | 40 |
| oracle_gap Quest B4096 - oracle-page B4096 | qa_2 | -7.5 | -20.0 | 5.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | pooled | -2.6 | -4.4 | -0.9 | 360 |
| granularity oracle-page B1024 - oracle-token B1024 | niah_single_2 | 0.0 | 0.0 | 0.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | niah_multikey_2 | -2.5 | -7.5 | 0.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | niah_multivalue | 0.0 | 0.0 | 0.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | niah_multiquery | 0.6 | 0.0 | 1.9 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | vt | 0.0 | 0.0 | 0.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | cwe | -10.2 | -14.3 | -6.5 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | fwe | -1.7 | -5.8 | 3.3 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | qa_1 | -5.0 | -12.5 | 0.0 | 40 |
| granularity oracle-page B1024 - oracle-token B1024 | qa_2 | -5.0 | -17.5 | 7.5 | 40 |
| gqa G2 - G1 (B1024) | pooled | -12.0 | -15.1 | -8.8 | 360 |
| gqa G2 - G1 (B1024) | niah_single_2 | 2.5 | -10.0 | 15.0 | 40 |
| gqa G2 - G1 (B1024) | niah_multikey_2 | -20.0 | -32.5 | -7.5 | 40 |
| gqa G2 - G1 (B1024) | niah_multivalue | 0.0 | -8.8 | 8.1 | 40 |
| gqa G2 - G1 (B1024) | niah_multiquery | -1.2 | -8.8 | 6.2 | 40 |
| gqa G2 - G1 (B1024) | vt | -8.0 | -16.5 | -0.0 | 40 |
| gqa G2 - G1 (B1024) | cwe | -32.5 | -39.0 | -25.8 | 40 |
| gqa G2 - G1 (B1024) | fwe | -48.3 | -55.8 | -40.8 | 40 |
| gqa G2 - G1 (B1024) | qa_1 | 0.0 | -7.5 | 7.5 | 40 |
| gqa G2 - G1 (B1024) | qa_2 | 0.0 | -12.5 | 12.5 | 40 |
| gqa G3 - G1 (B1024) | pooled | -21.9 | -25.6 | -18.2 | 360 |
| gqa G3 - G1 (B1024) | niah_single_2 | -7.5 | -17.5 | 2.5 | 40 |
| gqa G3 - G1 (B1024) | niah_multikey_2 | -25.0 | -40.0 | -12.5 | 40 |
| gqa G3 - G1 (B1024) | niah_multivalue | -32.5 | -41.9 | -23.1 | 40 |
| gqa G3 - G1 (B1024) | niah_multiquery | -28.7 | -40.6 | -16.9 | 40 |
| gqa G3 - G1 (B1024) | vt | -8.0 | -16.0 | 0.0 | 40 |
| gqa G3 - G1 (B1024) | cwe | -38.8 | -45.0 | -32.2 | 40 |
| gqa G3 - G1 (B1024) | fwe | -56.7 | -65.0 | -48.3 | 40 |
| gqa G3 - G1 (B1024) | qa_1 | -5.0 | -17.5 | 7.5 | 40 |
| gqa G3 - G1 (B1024) | qa_2 | 5.0 | -10.0 | 20.0 | 40 |
| gqa G1m - G1 (B1024) | pooled | -21.6 | -25.3 | -18.1 | 360 |
| gqa G1m - G1 (B1024) | niah_single_2 | -35.0 | -50.0 | -17.5 | 40 |
| gqa G1m - G1 (B1024) | niah_multikey_2 | -22.5 | -35.0 | -10.0 | 40 |
| gqa G1m - G1 (B1024) | niah_multivalue | -32.5 | -41.2 | -24.4 | 40 |
| gqa G1m - G1 (B1024) | niah_multiquery | -30.6 | -40.6 | -21.2 | 40 |
| gqa G1m - G1 (B1024) | vt | -12.0 | -23.0 | -2.0 | 40 |
| gqa G1m - G1 (B1024) | cwe | -28.0 | -34.5 | -21.7 | 40 |
| gqa G1m - G1 (B1024) | fwe | -21.7 | -29.2 | -15.0 | 40 |
| gqa G1m - G1 (B1024) | qa_1 | -10.0 | -22.5 | 0.0 | 40 |
| gqa G1m - G1 (B1024) | qa_2 | -2.5 | -12.5 | 7.5 | 40 |
| baseline Quest B1024 - random-pages B1024 | pooled | 56.8 | 53.6 | 59.9 | 360 |
| baseline Quest B1024 - random-pages B1024 | niah_single_2 | 90.0 | 80.0 | 97.5 | 40 |
| baseline Quest B1024 - random-pages B1024 | niah_multikey_2 | 25.0 | 12.5 | 40.0 | 40 |
| baseline Quest B1024 - random-pages B1024 | niah_multivalue | 65.6 | 57.5 | 73.1 | 40 |
| baseline Quest B1024 - random-pages B1024 | niah_multiquery | 82.5 | 75.6 | 88.8 | 40 |
| baseline Quest B1024 - random-pages B1024 | vt | 95.5 | 90.5 | 99.0 | 40 |
| baseline Quest B1024 - random-pages B1024 | cwe | 47.2 | 41.5 | 52.8 | 40 |
| baseline Quest B1024 - random-pages B1024 | fwe | 60.0 | 51.7 | 67.5 | 40 |
| baseline Quest B1024 - random-pages B1024 | qa_1 | 22.5 | 10.0 | 35.0 | 40 |
| baseline Quest B1024 - random-pages B1024 | qa_2 | 22.5 | 10.0 | 35.0 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | pooled | 47.8 | 44.3 | 51.1 | 360 |
| baseline Quest B1024 - StreamingLLM B1024 | niah_single_2 | 90.0 | 80.0 | 97.5 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | niah_multikey_2 | 25.0 | 12.5 | 37.5 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | niah_multivalue | 63.1 | 54.4 | 71.2 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | niah_multiquery | 78.8 | 70.6 | 86.2 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | vt | 90.5 | 84.5 | 95.5 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | cwe | 47.5 | 41.5 | 53.0 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | fwe | 22.5 | 9.2 | 35.8 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | qa_1 | 12.5 | 0.0 | 25.0 | 40 |
| baseline Quest B1024 - StreamingLLM B1024 | qa_2 | 0.0 | -12.5 | 12.5 | 40 |
| baseline StreamingLLM B1024 - dense | pooled | -76.6 | -79.8 | -73.4 | 360 |
| baseline StreamingLLM B1024 - dense | niah_single_2 | -100.0 | -100.0 | -100.0 | 40 |
| baseline StreamingLLM B1024 - dense | niah_multikey_2 | -97.5 | -100.0 | -92.5 | 40 |
| baseline StreamingLLM B1024 - dense | niah_multivalue | -96.2 | -99.4 | -92.5 | 40 |
| baseline StreamingLLM B1024 - dense | niah_multiquery | -96.2 | -98.8 | -93.1 | 40 |
| baseline StreamingLLM B1024 - dense | vt | -95.0 | -99.0 | -91.0 | 40 |
| baseline StreamingLLM B1024 - dense | cwe | -85.2 | -89.5 | -80.7 | 40 |
| baseline StreamingLLM B1024 - dense | fwe | -31.7 | -45.0 | -18.3 | 40 |
| baseline StreamingLLM B1024 - dense | qa_1 | -60.0 | -75.0 | -42.5 | 40 |
| baseline StreamingLLM B1024 - dense | qa_2 | -27.5 | -45.0 | -10.0 | 40 |

#### Table 4.6.3. passkey (N = 100) contrasts in pp

**What it shows:** rows are the contrast; the columns are task, estimate, 95% low, 95% high, n.

| contrast | task | estimate | 95% low | 95% high | n |
|---|---|---|---|---|---|
| Quest B1024 P16 G1 eval path streaming only - Quest B1024 P16 G1 eval path retrieval only | all items | 0.0 | 0.0 | 0.0 | 100 |
| StreamingLLM B1024 streaming only - StreamingLLM B1024 retrieval only | all items | 96.0 | 92.0 | 99.0 | 100 |
| Quest B256 P16 G1 eval path streaming only - Quest B256 P16 G1 eval path retrieval only | all items | 2.0 | 0.0 | 5.0 | 100 |
| StreamingLLM B256 streaming only - StreamingLLM B256 retrieval only | all items | 99.0 | 97.0 | 100.0 | 100 |
| Quest B64 P16 G1 eval path - dense | all items | -82.0 | -89.0 | -74.0 | 100 |
| Quest B128 P16 G1 eval path - dense | all items | -50.0 | -60.0 | -40.0 | 100 |
| Quest B256 P16 G1 eval path - dense | all items | -12.0 | -19.0 | -6.0 | 100 |

#### Table 4.6.4. LongBench-6 (N = 50 per task), task-metric points vs dense

**What it shows:** rows are the contrast; the columns are task, estimate, 95% low, 95% high, n.

| contrast | task | estimate | 95% low | 95% high | n |
|---|---|---|---|---|---|
| Quest B256 P16 G1 eval path - dense | pooled | -29.2 | -33.2 | -25.2 | 300 |
| Quest B256 P16 G1 eval path - dense | lb_gov_report | -12.7 | -15.3 | -10.1 | 50 |
| Quest B256 P16 G1 eval path - dense | lb_hotpotqa | -45.3 | -57.9 | -32.6 | 50 |
| Quest B256 P16 G1 eval path - dense | lb_multifieldqa_en | -25.9 | -36.0 | -15.8 | 50 |
| Quest B256 P16 G1 eval path - dense | lb_narrativeqa | -16.8 | -23.9 | -10.1 | 50 |
| Quest B256 P16 G1 eval path - dense | lb_qasper | -22.5 | -31.7 | -13.6 | 50 |
| Quest B256 P16 G1 eval path - dense | lb_triviaqa | -52.2 | -65.6 | -38.8 | 50 |
| Quest B512 P16 G1 eval path - dense | pooled | -17.1 | -20.6 | -13.6 | 300 |
| Quest B512 P16 G1 eval path - dense | lb_gov_report | -5.3 | -7.4 | -3.2 | 50 |
| Quest B512 P16 G1 eval path - dense | lb_hotpotqa | -22.6 | -33.0 | -12.6 | 50 |
| Quest B512 P16 G1 eval path - dense | lb_multifieldqa_en | -15.3 | -24.1 | -7.0 | 50 |
| Quest B512 P16 G1 eval path - dense | lb_narrativeqa | -3.2 | -9.5 | 2.4 | 50 |
| Quest B512 P16 G1 eval path - dense | lb_qasper | -19.3 | -27.0 | -11.8 | 50 |
| Quest B512 P16 G1 eval path - dense | lb_triviaqa | -36.9 | -49.8 | -24.4 | 50 |
| Quest B1024 P16 G1 eval path - dense | pooled | -9.9 | -13.2 | -6.6 | 300 |
| Quest B1024 P16 G1 eval path - dense | lb_gov_report | -1.9 | -3.2 | -0.6 | 50 |
| Quest B1024 P16 G1 eval path - dense | lb_hotpotqa | -12.1 | -23.8 | -0.8 | 50 |
| Quest B1024 P16 G1 eval path - dense | lb_multifieldqa_en | -7.3 | -15.3 | -0.1 | 50 |
| Quest B1024 P16 G1 eval path - dense | lb_narrativeqa | -4.5 | -10.3 | 0.8 | 50 |
| Quest B1024 P16 G1 eval path - dense | lb_qasper | -12.6 | -21.3 | -4.6 | 50 |
| Quest B1024 P16 G1 eval path - dense | lb_triviaqa | -20.9 | -31.9 | -10.7 | 50 |
| Quest B2048 P16 G1 eval path - dense | pooled | -5.4 | -8.0 | -2.8 | 300 |
| Quest B2048 P16 G1 eval path - dense | lb_gov_report | 0.1 | -0.9 | 1.2 | 50 |
| Quest B2048 P16 G1 eval path - dense | lb_hotpotqa | -5.1 | -13.7 | 3.5 | 50 |
| Quest B2048 P16 G1 eval path - dense | lb_multifieldqa_en | -3.3 | -7.8 | 0.4 | 50 |
| Quest B2048 P16 G1 eval path - dense | lb_narrativeqa | -3.4 | -9.7 | 2.1 | 50 |
| Quest B2048 P16 G1 eval path - dense | lb_qasper | -5.8 | -12.2 | -0.1 | 50 |
| Quest B2048 P16 G1 eval path - dense | lb_triviaqa | -14.9 | -24.7 | -6.3 | 50 |
| Quest B4096 P16 G1 eval path - dense | pooled | -3.0 | -5.4 | -0.8 | 300 |
| Quest B4096 P16 G1 eval path - dense | lb_gov_report | -0.6 | -1.4 | 0.3 | 50 |
| Quest B4096 P16 G1 eval path - dense | lb_hotpotqa | -5.0 | -12.6 | 2.4 | 50 |
| Quest B4096 P16 G1 eval path - dense | lb_multifieldqa_en | -2.2 | -6.1 | 1.1 | 50 |
| Quest B4096 P16 G1 eval path - dense | lb_narrativeqa | 0.3 | -2.7 | 3.1 | 50 |
| Quest B4096 P16 G1 eval path - dense | lb_qasper | 1.4 | -2.8 | 6.7 | 50 |
| Quest B4096 P16 G1 eval path - dense | lb_triviaqa | -12.2 | -21.8 | -4.0 | 50 |
| StreamingLLM B1024 - dense | pooled | -20.0 | -23.8 | -16.2 | 300 |
| StreamingLLM B1024 - dense | lb_gov_report | -9.6 | -11.4 | -7.8 | 50 |
| StreamingLLM B1024 - dense | lb_hotpotqa | -26.1 | -40.1 | -11.4 | 50 |
| StreamingLLM B1024 - dense | lb_multifieldqa_en | -30.0 | -39.2 | -21.1 | 50 |
| StreamingLLM B1024 - dense | lb_narrativeqa | -5.7 | -13.4 | 1.2 | 50 |
| StreamingLLM B1024 - dense | lb_qasper | -23.4 | -33.6 | -13.3 | 50 |
| StreamingLLM B1024 - dense | lb_triviaqa | -24.9 | -35.4 | -15.2 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | pooled | -0.5 | -2.0 | 1.0 | 300 |
| oracle-page B1024 P16 G1 eval path - dense | lb_gov_report | 0.3 | -0.6 | 1.1 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | lb_hotpotqa | 0.4 | -4.8 | 6.0 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | lb_multifieldqa_en | -1.1 | -3.6 | 1.1 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | lb_narrativeqa | 1.2 | -4.6 | 6.2 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | lb_qasper | -1.5 | -3.7 | 0.5 | 50 |
| oracle-page B1024 P16 G1 eval path - dense | lb_triviaqa | -2.0 | -6.0 | 0.0 | 50 |
| random-pages B1024 P16 G1 eval path - dense | pooled | -47.5 | -51.1 | -44.0 | 300 |
| random-pages B1024 P16 G1 eval path - dense | lb_gov_report | -26.7 | -28.2 | -25.1 | 50 |
| random-pages B1024 P16 G1 eval path - dense | lb_hotpotqa | -52.7 | -64.1 | -41.0 | 50 |
| random-pages B1024 P16 G1 eval path - dense | lb_multifieldqa_en | -49.4 | -59.5 | -39.2 | 50 |
| random-pages B1024 P16 G1 eval path - dense | lb_narrativeqa | -23.3 | -31.3 | -15.8 | 50 |
| random-pages B1024 P16 G1 eval path - dense | lb_qasper | -43.9 | -54.4 | -33.5 | 50 |
| random-pages B1024 P16 G1 eval path - dense | lb_triviaqa | -89.3 | -95.7 | -81.5 | 50 |
| Quest B1024 P16 G3 eval path - dense | pooled | -14.4 | -17.8 | -11.0 | 300 |
| Quest B1024 P16 G3 eval path - dense | lb_gov_report | -2.9 | -4.6 | -1.2 | 50 |
| Quest B1024 P16 G3 eval path - dense | lb_hotpotqa | -22.3 | -32.7 | -13.0 | 50 |
| Quest B1024 P16 G3 eval path - dense | lb_multifieldqa_en | -15.3 | -23.4 | -7.3 | 50 |
| Quest B1024 P16 G3 eval path - dense | lb_narrativeqa | -8.0 | -15.1 | -1.2 | 50 |
| Quest B1024 P16 G3 eval path - dense | lb_qasper | -13.1 | -20.6 | -6.2 | 50 |
| Quest B1024 P16 G3 eval path - dense | lb_triviaqa | -24.9 | -37.3 | -12.7 | 50 |
| Quest B1024 P16 G1M eval path - dense | pooled | -15.9 | -19.6 | -12.2 | 300 |
| Quest B1024 P16 G1M eval path - dense | lb_gov_report | -3.8 | -5.6 | -2.1 | 50 |
| Quest B1024 P16 G1M eval path - dense | lb_hotpotqa | -21.2 | -33.9 | -8.7 | 50 |
| Quest B1024 P16 G1M eval path - dense | lb_multifieldqa_en | -16.5 | -25.4 | -7.8 | 50 |
| Quest B1024 P16 G1M eval path - dense | lb_narrativeqa | -10.9 | -17.5 | -4.6 | 50 |
| Quest B1024 P16 G1M eval path - dense | lb_qasper | -17.2 | -25.8 | -8.8 | 50 |
| Quest B1024 P16 G1M eval path - dense | lb_triviaqa | -25.8 | -37.5 | -14.9 | 50 |

#### Table 4.6.5. Power of each per-task contrast (n@8pp > 40 = needs N >= 60)

**What it shows:** rows are the contrast; the columns are task, items for 8 pp (n@8pp), power at 40 items (power@40), power at 60 items (power@60), needs 60 or more items.

| contrast | task | items for 8 pp (n@8pp) | power at 40 items (power@40) | power at 60 items (power@60) | needs 60 or more items |
|---|---|---|---|---|---|
| budget Quest B256 - dense | niah_single_2 | 116.0 | 30.3% | 42.3% | True |
| budget Quest B256 - dense | niah_multikey_2 | 16.0 | 97.7% | 99.8% | False |
| budget Quest B512 - dense | niah_single_2 | 141.0 | 25.8% | 36.1% | True |
| budget Quest B512 - dense | niah_multikey_2 | 16.0 | 97.7% | 99.8% | False |
| budget Quest B1024 - dense | niah_single_2 | 56.0 | 54.8% | 72.2% | True |
| budget Quest B1024 - dense | niah_multikey_2 | 118.0 | 29.8% | 41.7% | True |
| budget Quest B2048 - dense | niah_single_2 | 16.0 | 97.9% | 99.8% | False |
| budget Quest B2048 - dense | niah_multikey_2 | 152.0 | 24.2% | 33.8% | True |
| budget Quest B4096 - dense | niah_single_2 | 43.0 | 65.9% | 82.7% | True |
| budget Quest B4096 - dense | niah_multikey_2 | 154.0 | 24.0% | 33.5% | True |
| oracle_gap Quest B256 - oracle-page B256 | niah_single_2 | 116.0 | 30.3% | 42.3% | True |
| oracle_gap Quest B256 - oracle-page B256 | niah_multikey_2 | 152.0 | 24.2% | 33.8% | True |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_single_2 | 56.0 | 54.8% | 72.2% | True |
| oracle_gap Quest B1024 - oracle-page B1024 | niah_multikey_2 | 125.0 | 28.4% | 39.7% | True |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_single_2 | 43.0 | 65.9% | 82.7% | True |
| oracle_gap Quest B4096 - oracle-page B4096 | niah_multikey_2 | 154.0 | 24.0% | 33.5% | True |
| gqa G2 - G1 (B1024) | niah_single_2 | 108.0 | 32.1% | 44.9% | True |
| gqa G2 - G1 (B1024) | niah_multikey_2 | 91.0 | 37.0% | 51.3% | True |
| gqa G3 - G1 (B1024) | niah_single_2 | 74.0 | 43.9% | 60.0% | True |
| gqa G3 - G1 (B1024) | niah_multikey_2 | 110.0 | 31.7% | 44.2% | True |
| gqa G1m - G1 (B1024) | niah_single_2 | 171.0 | 22.0% | 30.6% | True |
| gqa G1m - G1 (B1024) | niah_multikey_2 | 101.0 | 34.0% | 47.4% | True |

#### Table 4.6.6. accuracy tables

**What it shows:** rows are the task; the columns are configuration, accuracy (fraction of items).

| task | configuration | accuracy (fraction of items) |
|---|---|---|
| niah_single_2 | dense | 1.0 |
| niah_single_2 | Quest B256 P16 G1 eval path | 0.25 |
| niah_single_2 | Quest B512 P16 G1 eval path | 0.65 |
| niah_single_2 | Quest B1024 P16 G1 eval path | 0.9 |
| niah_single_2 | Quest B2048 P16 G1 eval path | 0.975 |
| niah_single_2 | Quest B4096 P16 G1 eval path | 0.925 |
| niah_single_2 | oracle-page B256 P16 G1 eval path | 1.0 |
| niah_single_2 | oracle-page B1024 P16 G1 eval path | 1.0 |
| niah_single_2 | oracle-page B4096 P16 G1 eval path | 1.0 |
| niah_single_2 | oracle-token B1024 | 1.0 |
| niah_single_2 | random-pages B1024 P16 G1 eval path | 0.0 |
| niah_single_2 | StreamingLLM B1024 | 0.0 |
| niah_single_2 | SnapKV B1024 | 0.0 |
| niah_single_2 | H2O B1024 | 0.0 |
| niah_single_2 | Quest B1024 P16 G2 eval path | 0.925 |
| niah_single_2 | Quest B1024 P16 G3 eval path | 0.825 |
| niah_single_2 | Quest B1024 P16 G1M eval path | 0.55 |
| niah_multikey_2 | dense | 0.975 |
| niah_multikey_2 | Quest B256 P16 G1 eval path | 0.0 |
| niah_multikey_2 | Quest B512 P16 G1 eval path | 0.0 |
| niah_multikey_2 | Quest B1024 P16 G1 eval path | 0.25 |
| niah_multikey_2 | Quest B2048 P16 G1 eval path | 0.425 |
| niah_multikey_2 | Quest B4096 P16 G1 eval path | 0.525 |
| niah_multikey_2 | oracle-page B256 P16 G1 eval path | 0.55 |
| niah_multikey_2 | oracle-page B1024 P16 G1 eval path | 0.95 |
| niah_multikey_2 | oracle-page B4096 P16 G1 eval path | 0.975 |
| niah_multikey_2 | oracle-token B1024 | 0.975 |
| niah_multikey_2 | random-pages B1024 P16 G1 eval path | 0.0 |
| niah_multikey_2 | StreamingLLM B1024 | 0.0 |
| niah_multikey_2 | SnapKV B1024 | 0.0 |
| niah_multikey_2 | H2O B1024 | 0.0 |
| niah_multikey_2 | Quest B1024 P16 G2 eval path | 0.05 |
| niah_multikey_2 | Quest B1024 P16 G3 eval path | 0.0 |
| niah_multikey_2 | Quest B1024 P16 G1M eval path | 0.025 |
| niah_multivalue | dense | 0.988 |
| niah_multivalue | Quest B256 P16 G1 eval path | 0.087 |
| niah_multivalue | Quest B512 P16 G1 eval path | 0.3 |
| niah_multivalue | Quest B1024 P16 G1 eval path | 0.656 |
| niah_multivalue | Quest B2048 P16 G1 eval path | 0.912 |
| niah_multivalue | Quest B4096 P16 G1 eval path | 0.963 |
| niah_multivalue | oracle-page B256 P16 G1 eval path | 1.0 |
| niah_multivalue | oracle-page B1024 P16 G1 eval path | 1.0 |
| niah_multivalue | oracle-page B4096 P16 G1 eval path | 1.0 |
| niah_multivalue | oracle-token B1024 | 1.0 |
| niah_multivalue | random-pages B1024 P16 G1 eval path | 0.0 |
| niah_multivalue | StreamingLLM B1024 | 0.025 |
| niah_multivalue | SnapKV B1024 | 0.1 |
| niah_multivalue | H2O B1024 | 0.019 |
| niah_multivalue | Quest B1024 P16 G2 eval path | 0.656 |
| niah_multivalue | Quest B1024 P16 G3 eval path | 0.331 |
| niah_multivalue | Quest B1024 P16 G1M eval path | 0.331 |
| niah_multiquery | dense | 1.0 |
| niah_multiquery | Quest B256 P16 G1 eval path | 0.062 |
| niah_multiquery | Quest B512 P16 G1 eval path | 0.381 |
| niah_multiquery | Quest B1024 P16 G1 eval path | 0.825 |
| niah_multiquery | Quest B2048 P16 G1 eval path | 0.95 |
| niah_multiquery | Quest B4096 P16 G1 eval path | 0.944 |
| niah_multiquery | oracle-page B256 P16 G1 eval path | 1.0 |
| niah_multiquery | oracle-page B1024 P16 G1 eval path | 1.0 |
| niah_multiquery | oracle-page B4096 P16 G1 eval path | 1.0 |
| niah_multiquery | oracle-token B1024 | 0.994 |
| niah_multiquery | random-pages B1024 P16 G1 eval path | 0.0 |
| niah_multiquery | StreamingLLM B1024 | 0.037 |
| niah_multiquery | SnapKV B1024 | 0.994 |
| niah_multiquery | H2O B1024 | 0.037 |
| niah_multiquery | Quest B1024 P16 G2 eval path | 0.812 |
| niah_multiquery | Quest B1024 P16 G3 eval path | 0.537 |
| niah_multiquery | Quest B1024 P16 G1M eval path | 0.519 |
| vt | dense | 1.0 |
| vt | Quest B256 P16 G1 eval path | 0.395 |
| vt | Quest B512 P16 G1 eval path | 0.92 |
| vt | Quest B1024 P16 G1 eval path | 0.955 |
| vt | Quest B2048 P16 G1 eval path | 0.945 |
| vt | Quest B4096 P16 G1 eval path | 1.0 |
| vt | oracle-page B256 P16 G1 eval path | 1.0 |
| vt | oracle-page B1024 P16 G1 eval path | 1.0 |
| vt | oracle-page B4096 P16 G1 eval path | 1.0 |
| vt | oracle-token B1024 | 1.0 |
| vt | random-pages B1024 P16 G1 eval path | 0.0 |
| vt | StreamingLLM B1024 | 0.05 |
| vt | SnapKV B1024 | 0.98 |
| vt | H2O B1024 | 0.17 |
| vt | Quest B1024 P16 G2 eval path | 0.875 |
| vt | Quest B1024 P16 G3 eval path | 0.875 |
| vt | Quest B1024 P16 G1M eval path | 0.835 |
| cwe | dense | 0.855 |
| cwe | Quest B256 P16 G1 eval path | 0.128 |
| cwe | Quest B512 P16 G1 eval path | 0.27 |
| cwe | Quest B1024 P16 G1 eval path | 0.477 |
| cwe | Quest B2048 P16 G1 eval path | 0.608 |
| cwe | Quest B4096 P16 G1 eval path | 0.725 |
| cwe | oracle-page B256 P16 G1 eval path | 0.68 |
| cwe | oracle-page B1024 P16 G1 eval path | 0.78 |
| cwe | oracle-page B4096 P16 G1 eval path | 0.865 |
| cwe | oracle-token B1024 | 0.882 |
| cwe | random-pages B1024 P16 G1 eval path | 0.005 |
| cwe | StreamingLLM B1024 | 0.003 |
| cwe | SnapKV B1024 | 0.08 |
| cwe | H2O B1024 | 0.177 |
| cwe | Quest B1024 P16 G2 eval path | 0.153 |
| cwe | Quest B1024 P16 G3 eval path | 0.09 |
| cwe | Quest B1024 P16 G1M eval path | 0.198 |
| fwe | dense | 0.908 |
| fwe | Quest B256 P16 G1 eval path | 0.383 |
| fwe | Quest B512 P16 G1 eval path | 0.65 |
| fwe | Quest B1024 P16 G1 eval path | 0.817 |
| fwe | Quest B2048 P16 G1 eval path | 0.825 |
| fwe | Quest B4096 P16 G1 eval path | 0.842 |
| fwe | oracle-page B256 P16 G1 eval path | 0.825 |
| fwe | oracle-page B1024 P16 G1 eval path | 0.883 |
| fwe | oracle-page B4096 P16 G1 eval path | 0.875 |
| fwe | oracle-token B1024 | 0.9 |
| fwe | random-pages B1024 P16 G1 eval path | 0.217 |
| fwe | StreamingLLM B1024 | 0.592 |
| fwe | SnapKV B1024 | 0.558 |
| fwe | H2O B1024 | 0.783 |
| fwe | Quest B1024 P16 G2 eval path | 0.333 |
| fwe | Quest B1024 P16 G3 eval path | 0.25 |
| fwe | Quest B1024 P16 G1M eval path | 0.6 |
| qa_1 | dense | 0.7 |
| qa_1 | Quest B256 P16 G1 eval path | 0.075 |
| qa_1 | Quest B512 P16 G1 eval path | 0.125 |
| qa_1 | Quest B1024 P16 G1 eval path | 0.225 |
| qa_1 | Quest B2048 P16 G1 eval path | 0.35 |
| qa_1 | Quest B4096 P16 G1 eval path | 0.625 |
| qa_1 | oracle-page B256 P16 G1 eval path | 0.6 |
| qa_1 | oracle-page B1024 P16 G1 eval path | 0.675 |
| qa_1 | oracle-page B4096 P16 G1 eval path | 0.725 |
| qa_1 | oracle-token B1024 | 0.725 |
| qa_1 | random-pages B1024 P16 G1 eval path | 0.0 |
| qa_1 | StreamingLLM B1024 | 0.1 |
| qa_1 | SnapKV B1024 | 0.2 |
| qa_1 | H2O B1024 | 0.225 |
| qa_1 | Quest B1024 P16 G2 eval path | 0.225 |
| qa_1 | Quest B1024 P16 G3 eval path | 0.175 |
| qa_1 | Quest B1024 P16 G1M eval path | 0.125 |
| qa_2 | dense | 0.5 |
| qa_2 | Quest B256 P16 G1 eval path | 0.1 |
| qa_2 | Quest B512 P16 G1 eval path | 0.175 |
| qa_2 | Quest B1024 P16 G1 eval path | 0.225 |
| qa_2 | Quest B2048 P16 G1 eval path | 0.4 |
| qa_2 | Quest B4096 P16 G1 eval path | 0.45 |
| qa_2 | oracle-page B256 P16 G1 eval path | 0.4 |
| qa_2 | oracle-page B1024 P16 G1 eval path | 0.475 |
| qa_2 | oracle-page B4096 P16 G1 eval path | 0.525 |
| qa_2 | oracle-token B1024 | 0.525 |
| qa_2 | random-pages B1024 P16 G1 eval path | 0.0 |
| qa_2 | StreamingLLM B1024 | 0.225 |
| qa_2 | SnapKV B1024 | 0.25 |
| qa_2 | H2O B1024 | 0.25 |
| qa_2 | Quest B1024 P16 G2 eval path | 0.225 |
| qa_2 | Quest B1024 P16 G3 eval path | 0.275 |
| qa_2 | Quest B1024 P16 G1M eval path | 0.2 |
| passkey | dense | 1.0 |
| passkey | Quest B64 P16 G1 eval path | 0.18 |
| passkey | Quest B128 P16 G1 eval path | 0.5 |
| passkey | Quest B256 P16 G1 eval path | 0.88 |
| passkey | Quest B512 P16 G1 eval path | 1.0 |
| passkey | Quest B1024 P16 G1 eval path | 1.0 |
| passkey | Quest B2048 P16 G1 eval path | 1.0 |
| passkey | Quest B4096 P16 G1 eval path | 1.0 |
| passkey | StreamingLLM B256 | 0.01 |
| passkey | StreamingLLM B1024 | 0.04 |
| passkey | StreamingLLM B4096 | 0.13 |
| passkey | SnapKV B256 | 0.32 |
| passkey | SnapKV B1024 | 0.98 |
| passkey | SnapKV B4096 | 1.0 |
| passkey | H2O B1024 | 0.21 |
| passkey | oracle-token B1024 | 1.0 |
| passkey | oracle-page B1024 P16 G1 eval path | 1.0 |
| passkey | random-pages B1024 P16 G1 eval path | 0.0 |
| passkey | oracle-page B256 P16 G1 eval path | 1.0 |
| passkey | oracle-page B4096 P16 G1 eval path | 1.0 |
| passkey | Quest B1024 P16 G2 eval path | 1.0 |
| passkey | Quest B1024 P16 G3 eval path | 1.0 |
| passkey | Quest B1024 P16 G1M eval path | 1.0 |
| passkey | StreamingLLM B1024 streaming only | 1.0 |
| passkey | Quest B1024 P16 G1 eval path streaming only | 1.0 |
| passkey | StreamingLLM B1024 retrieval only | 0.04 |
| passkey | Quest B1024 P16 G1 eval path retrieval only | 1.0 |
| passkey | Quest B256 P16 G1 eval path streaming only | 1.0 |
| passkey | Quest B256 P16 G1 eval path retrieval only | 0.98 |
| passkey | StreamingLLM B256 streaming only | 1.0 |
| passkey | StreamingLLM B256 retrieval only | 0.01 |
| lb_gov_report | dense | 0.3404 |
| lb_gov_report | Quest B256 P16 G1 eval path | 0.2132 |
| lb_gov_report | Quest B512 P16 G1 eval path | 0.2878 |
| lb_gov_report | Quest B1024 P16 G1 eval path | 0.3211 |
| lb_gov_report | Quest B2048 P16 G1 eval path | 0.3413 |
| lb_gov_report | Quest B4096 P16 G1 eval path | 0.3349 |
| lb_gov_report | StreamingLLM B1024 | 0.2444 |
| lb_gov_report | SnapKV B1024 | 0.2637 |
| lb_gov_report | oracle-page B1024 P16 G1 eval path | 0.3433 |
| lb_gov_report | random-pages B1024 P16 G1 eval path | 0.0735 |
| lb_gov_report | Quest B1024 P16 G3 eval path | 0.3117 |
| lb_gov_report | Quest B1024 P16 G1M eval path | 0.3023 |
| lb_hotpotqa | dense | 0.5443 |
| lb_hotpotqa | Quest B256 P16 G1 eval path | 0.091 |
| lb_hotpotqa | Quest B512 P16 G1 eval path | 0.3187 |
| lb_hotpotqa | Quest B1024 P16 G1 eval path | 0.4232 |
| lb_hotpotqa | Quest B2048 P16 G1 eval path | 0.4936 |
| lb_hotpotqa | Quest B4096 P16 G1 eval path | 0.494 |
| lb_hotpotqa | StreamingLLM B1024 | 0.2836 |
| lb_hotpotqa | SnapKV B1024 | 0.4296 |
| lb_hotpotqa | oracle-page B1024 P16 G1 eval path | 0.5483 |
| lb_hotpotqa | random-pages B1024 P16 G1 eval path | 0.0176 |
| lb_hotpotqa | Quest B1024 P16 G3 eval path | 0.3216 |
| lb_hotpotqa | Quest B1024 P16 G1M eval path | 0.3327 |
| lb_multifieldqa_en | dense | 0.5726 |
| lb_multifieldqa_en | Quest B256 P16 G1 eval path | 0.314 |
| lb_multifieldqa_en | Quest B512 P16 G1 eval path | 0.4194 |
| lb_multifieldqa_en | Quest B1024 P16 G1 eval path | 0.4996 |
| lb_multifieldqa_en | Quest B2048 P16 G1 eval path | 0.5395 |
| lb_multifieldqa_en | Quest B4096 P16 G1 eval path | 0.5511 |
| lb_multifieldqa_en | StreamingLLM B1024 | 0.2724 |
| lb_multifieldqa_en | SnapKV B1024 | 0.3189 |
| lb_multifieldqa_en | oracle-page B1024 P16 G1 eval path | 0.5619 |
| lb_multifieldqa_en | random-pages B1024 P16 G1 eval path | 0.0789 |
| lb_multifieldqa_en | Quest B1024 P16 G3 eval path | 0.4201 |
| lb_multifieldqa_en | Quest B1024 P16 G1M eval path | 0.4076 |
| lb_narrativeqa | dense | 0.2552 |
| lb_narrativeqa | Quest B256 P16 G1 eval path | 0.0872 |
| lb_narrativeqa | Quest B512 P16 G1 eval path | 0.2235 |
| lb_narrativeqa | Quest B1024 P16 G1 eval path | 0.21 |
| lb_narrativeqa | Quest B2048 P16 G1 eval path | 0.2215 |
| lb_narrativeqa | Quest B4096 P16 G1 eval path | 0.2584 |
| lb_narrativeqa | StreamingLLM B1024 | 0.1982 |
| lb_narrativeqa | SnapKV B1024 | 0.187 |
| lb_narrativeqa | oracle-page B1024 P16 G1 eval path | 0.2667 |
| lb_narrativeqa | random-pages B1024 P16 G1 eval path | 0.0227 |
| lb_narrativeqa | Quest B1024 P16 G3 eval path | 0.1753 |
| lb_narrativeqa | Quest B1024 P16 G1M eval path | 0.1466 |
| lb_qasper | dense | 0.4722 |
| lb_qasper | Quest B256 P16 G1 eval path | 0.2475 |
| lb_qasper | Quest B512 P16 G1 eval path | 0.2795 |
| lb_qasper | Quest B1024 P16 G1 eval path | 0.3461 |
| lb_qasper | Quest B2048 P16 G1 eval path | 0.4138 |
| lb_qasper | Quest B4096 P16 G1 eval path | 0.4862 |
| lb_qasper | StreamingLLM B1024 | 0.2381 |
| lb_qasper | SnapKV B1024 | 0.224 |
| lb_qasper | oracle-page B1024 P16 G1 eval path | 0.4571 |
| lb_qasper | random-pages B1024 P16 G1 eval path | 0.0333 |
| lb_qasper | Quest B1024 P16 G3 eval path | 0.3416 |
| lb_qasper | Quest B1024 P16 G1M eval path | 0.3003 |
| lb_triviaqa | dense | 0.9353 |
| lb_triviaqa | Quest B256 P16 G1 eval path | 0.4131 |
| lb_triviaqa | Quest B512 P16 G1 eval path | 0.5663 |
| lb_triviaqa | Quest B1024 P16 G1 eval path | 0.7267 |
| lb_triviaqa | Quest B2048 P16 G1 eval path | 0.7867 |
| lb_triviaqa | Quest B4096 P16 G1 eval path | 0.8133 |
| lb_triviaqa | StreamingLLM B1024 | 0.6863 |
| lb_triviaqa | SnapKV B1024 | 0.8168 |
| lb_triviaqa | oracle-page B1024 P16 G1 eval path | 0.9153 |
| lb_triviaqa | random-pages B1024 P16 G1 eval path | 0.0419 |
| lb_triviaqa | Quest B1024 P16 G3 eval path | 0.6867 |
| lb_triviaqa | Quest B1024 P16 G1M eval path | 0.6778 |

### Experiment 4.7. G1 matrix contrasts computed from rows of checked runs, 32K: oracle-page at 256 and 4,096 tokens, oracle-token and random pages at 1,024 tokens on Qwen3-8B (raw prompt); oracle-page at 1,024 tokens on Qwen3-8B, 14B and 32B (chat prompt); Quest with fp16 storage or half2 scores against fp32 scores at 1,024 and 2,048 tokens on Qwen3-8B

#### Table 4.7.1. Validation (all passed, else no output): each source reproduces a number its read already prints; see validation in the numbers JSON

**What it shows:** rows are the G1 cell; the columns are contrast key, pooled pp [95% CI], n, per task.

| G1 cell | contrast key | pooled pp [95% CI] | n | per task |
|---|---|---|---|---|
| budget / oracle-page, Qwen3-8B (raw prompt) / 256 | Qwen3-8B raw: oracle-page B256 - dense | -9.7 [-12.4, -6.9] | 360 | niah_single_2 +0.0, niah_multikey_2 -42.5, niah_multivalue +1.2, niah_multiquery +0.0, vt +0.0, cwe -17.5, fwe -8.3, qa_1 -10.0, qa_2 -10.0 |
| budget / oracle-page, Qwen3-8B (raw prompt) / 4,096 | Qwen3-8B raw: oracle-page B4096 - dense | +0.4 [-1.2, +2.1] | 360 | niah_single_2 +0.0, niah_multikey_2 +0.0, niah_multivalue +1.2, niah_multiquery +0.0, vt +0.0, cwe +1.0, fwe -3.3, qa_1 +2.5, qa_2 +2.5 |
| model / oracle-token / Qwen3-8B (raw prompt) | Qwen3-8B raw: Oracle-token B1024 - dense | +0.8 [-1.0, +2.7] | 360 | niah_single_2 +0.0, niah_multikey_2 +0.0, niah_multivalue +1.2, niah_multiquery -0.6, vt +0.0, cwe +2.8, fwe -0.8, qa_1 +2.5, qa_2 +2.5 |
| model / random pages / Qwen3-8B (raw prompt) | Qwen3-8B raw: Random B1024 - dense | -85.6 [-88.2, -83.0] | 360 | niah_single_2 -100.0, niah_multikey_2 -97.5, niah_multivalue -98.8, niah_multiquery -100.0, vt -100.0, cwe -85.0, fwe -69.2, qa_1 -70.0, qa_2 -50.0 |
| size / oracle-page / Qwen3-8B | NEWQ Qwen3-8B (chat): oracle-page B1024 - dense | -1.6 [-3.6, +0.4] | 360 | niah_single_2 +0.0, niah_multikey_2 -5.0, niah_multivalue +1.2, niah_multiquery +0.0, vt +0.0, cwe -11.5, fwe -1.7, qa_1 -2.5, qa_2 +5.0 |
| size / oracle-page / Qwen3-14B | NEWQ Qwen3-14B (chat): oracle-page B1024 - dense | -1.1 [-2.9, +0.6] | 360 | niah_single_2 +0.0, niah_multikey_2 +0.0, niah_multivalue +0.0, niah_multiquery +0.0, vt +0.0, cwe -7.7, fwe -5.0, qa_1 +0.0, qa_2 +2.5 |
| size / oracle-page / Qwen3-32B | NEWQ Qwen3-32B (chat): oracle-page B1024 - dense | -2.0 [-3.5, -0.6] | 360 | niah_single_2 +0.0, niah_multikey_2 +0.0, niah_multivalue +0.0, niah_multiquery +0.0, vt +0.0, cwe -7.5, fwe -13.3, qa_1 -2.5, qa_2 +5.0 |
| precision / Quest / fp16 / half2 scores | the precision run Qwen3-8B: Quest B1024 fp16store - Quest B1024 fp32 | -2.2 [-5.0, +0.6] | 225 | niah_single_2 +0.0, niah_multikey_2 -4.0, niah_multivalue -7.0, niah_multiquery -4.0, vt -2.4, cwe -2.4, fwe +0.0, qa_1 +0.0, qa_2 +0.0 |
| precision / Quest / fp16 / half2 scores | the precision run Qwen3-8B: Quest B1024 half2 - Quest B1024 fp32 | -2.1 [-4.6, +0.4] | 225 | niah_single_2 +4.0, niah_multikey_2 +0.0, niah_multivalue -6.0, niah_multiquery -5.0, vt +0.0, cwe -7.6, fwe +0.0, qa_1 -4.0, qa_2 +0.0 |
| precision / Quest / fp16 / half2 scores | the precision run Qwen3-8B: Quest B2048 fp16store - Quest B2048 fp32 | -1.1 [-4.1, +1.6] | 225 | niah_single_2 +0.0, niah_multikey_2 +4.0, niah_multivalue -4.0, niah_multiquery -5.0, vt +0.8, cwe +2.0, fwe +4.0, qa_1 -4.0, qa_2 -8.0 |
| precision / Quest / fp16 / half2 scores | the precision run Qwen3-8B: Quest B2048 half2 - Quest B2048 fp32 | -0.8 [-3.2, +1.6] | 225 | niah_single_2 -4.0, niah_multikey_2 +4.0, niah_multivalue +0.0, niah_multiquery -6.0, vt +0.8, cwe -2.0, fwe +4.0, qa_1 +4.0, qa_2 -8.0 |

### Experiment 4.8. The Qwen3-8B grid at 4,096 tokens: page-selection scores, references and eviction baselines, 32K, 600 items (10 RULER tasks with 60 items each)

#### Table 4.8.1. Table 1: score x100 [item-bootstrap 95% CI, n]; ALL = all items, POOLED = equal-weight task means (panel items excluded)

**What it shows:** rows are the config; the columns are ALL, POOLED, rows.

| config | ALL | POOLED | rows |
|---|---|---|---|
| dense | [90.0, 87.8, 92.0, 600] | [90.0, 88.2, 91.7, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| H2O B4096 evict at prompt end | [42.3, 38.8, 45.7, 600] | [42.3, 40.0, 44.6, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| oracle-token B4096 | [90.1, 87.9, 92.1, 600] | [90.1, 88.3, 91.8, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| random-pages B4096 P16 G1 eval path | [2.0, 1.4, 2.6, 600] | [2.0, 1.5, 2.4, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| RocketKV-score B4096 P16 G1 eval path | [84.3, 81.6, 86.9, 600] | [84.3, 82.1, 86.4, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| ShadowKV-score B4096 P16 G1 eval path | [85.5, 83.0, 87.9, 600] | [85.5, 83.5, 87.5, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Twilight-score B4096 P16 G1 eval path | [89.7, 87.5, 91.8, 600] | [89.7, 87.9, 91.5, 600] | Qwen3-8B, the Qwen3-8B 600 items |

#### Table 4.8.2. Table 2: contrasts, pp [95% CI, n], item-paired

**What it shows:** rows are the contrast; the columns are ALL, POOLED, rows.

| contrast | ALL | POOLED | rows |
|---|---|---|---|
| Qwen3-8B (600 items): H2O B4096 - dense | [-47.7, -51.5, -43.8, 600] | [-47.7, -50.0, -45.4, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Qwen3-8B (600 items): Oracle-token B4096 - dense | [0.1, -0.9, 1.1, 600] | [0.1, -0.9, 1.1, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Qwen3-8B (600 items): Random B4096 - dense | [-88.0, -90.1, -85.7, 600] | [-88.0, -89.8, -86.2, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Qwen3-8B (600 items): RocketKV-score B4096 - dense | [-5.7, -7.7, -3.8, 600] | [-5.7, -7.6, -3.8, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Qwen3-8B (600 items): ShadowKV-score B4096 - dense | [-4.5, -6.4, -2.6, 600] | [-4.5, -6.3, -2.6, 600] | Qwen3-8B, the Qwen3-8B 600 items |
| Qwen3-8B (600 items): Twilight-score B4096 - dense | [-0.3, -1.5, 0.9, 600] | [-0.3, -1.5, 1.0, 600] | Qwen3-8B, the Qwen3-8B 600 items |

### Experiment 4.9. What Quest's selection captures on Qwen3-8B at 64 to 4,096 tokens: attention mass in the selected pages and page recall, 30 calibration items

#### Table 4.9.1. Table (mean over 30 items of the layer-mean, 34 sparse layers; 95% item bootstrap, 10,000 draws)

**What it shows:** rows are the config; the columns are mass_sel (attention mass in the selected pages), topk_recall (share of oracle-page's pages in Quest's per-head top-k by U), bound_ok.

| config | mass_sel (attention mass in the selected pages) | topk_recall (share of oracle-page's pages in Quest's per-head top-k by U) | bound_ok |
|---|---|---|---|
| Quest B64 | 0.413 [0.399, 0.428] | 0.400 [0.382, 0.419] | 1.000 [1.000, 1.000] |
| Quest B128 | 0.529 [0.515, 0.545] | 0.492 [0.475, 0.511] | 1.000 [1.000, 1.000] |
| Quest B256 | 0.661 [0.648, 0.674] | 0.563 [0.550, 0.578] | 1.000 [1.000, 1.000] |
| Quest B512 | 0.759 [0.751, 0.768] | 0.543 [0.528, 0.558] | 1.000 [1.000, 1.000] |
| Quest B1024 | 0.817 [0.810, 0.823] | 0.513 [0.505, 0.523] | 1.000 [1.000, 1.000] |
| Quest B2048 | 0.863 [0.858, 0.868] | 0.532 [0.525, 0.539] | 1.000 [1.000, 1.000] |
| Quest B4096 | 0.905 [0.901, 0.908] | 0.592 [0.585, 0.598] | 1.000 [1.000, 1.000] |
| Quest B1024 G2 | 0.807 [0.801, 0.814] | 0.513 [0.504, 0.523] (same as G1 by definition) | 1.000 [1.000, 1.000] |
| Quest B1024 G3 | 0.779 [0.771, 0.787] | 0.513 [0.504, 0.523] (same as G1 by definition) | 1.000 [1.000, 1.000] |
| Quest B1024 G1m | 0.769 [0.762, 0.777] | 0.513 [0.504, 0.523] (same as G1 by definition) | 1.000 [1.000, 1.000] |
| oracle-page B1024 | 0.915 [0.913, 0.916] | n/a | n/a |
| oracle-token B1024 | 0.961 [0.960, 0.962] | n/a | n/a |
| random-page B1024 | 0.085 [0.085, 0.085] | n/a | n/a |

### Experiment 4.10. Needle-page interventions on Qwen3-8B at 1,024 tokens (oracle-page with the needle page removed, Quest with it forced in), 100 item-depths

#### Table 4.10.1. Numbers (n = 100 item-depths)

**What it shows:** rows are the arm; the columns are accuracy [Wilson 95%], by depth d05 / d25 / d50 / d75 / d95, wrong answers: distractor / not in text, value page held at step 31 (share of heads), captured mass.

| arm | accuracy [Wilson 95%] | by depth d05 / d25 / d50 / d75 / d95 | wrong answers: distractor / not in text | value page held at step 31 (share of heads) | captured mass |
|---|---|---|---|---|---|
| Q | 12% [7, 20] | 10 / 10 / 0 / 10 / 30 | 17 / 71 | 0.054 | 0.680 |
| QF | 57% [47, 66] | 55 / 35 / 45 / 60 / 90 | 6 / 37 | 1.000 (forced) | 0.679 |
| QD | 62% [52, 71] | 70 / 60 / 50 / 60 / 70 | 2 / 28 (+8 no number) | 0.102 | 0.809 |
| OP | 95% [89, 98] | 100 / 75 / 100 / 100 / 100 | 4 / 1 | 0.101 | 0.857 |
| OPX | 0% [0, 4] | 0 / 0 / 0 / 0 / 0 | 65 / 35 | 0.000 | 0.853 |

#### Table 4.10.2. Rivals in / out

**What it shows:** rows are the rival; the columns are status, evidence.

| rival | status | evidence |
|---|---|---|
| (a) the bound misranks the needle page at the answer | IN, partial | QF - Q +45; OP - QF +38 left |
| rival 7 query damage while the question is read sparsely | IN, partial | QD - Q +50; value-page selection 0.054 -> 0.102 (oracle level) |
| total captured mass | OUT | mass shifts 0.1-0.4 pp vs accuracy shifts 45-95 pp |
| needle depth / page position | OUT | the needle-depth run; QD flat over depth (50-70%) |
| answer-span drift (needle lost across the 7 digit steps) | still IN for the residual | QF holds the value page at every step yet 37 answers are invented numbers: the other selected pages (and the damaged query, since QF still reads the question sparsely) matter |
| harness version | OUT | Q and OP identical to the needle-depth run on another version |

### Experiment 4.11. Page size (16, 32, 64 tokens) for Quest and oracle-page at 1,024 tokens on Qwen3-8B, with the question read sparsely or densely, 32K, 360 items

#### Table 4.11.1. Table 1. Accuracy, RULER-9 pooled (% of 9 task means), n = 360, B1024, G1, eval path

**What it shows:** rows are the statistic; the columns are protocol, S16, S32, S64, S32 - S16, pp [95% CI], S64 - S16, pp [95% CI].

| statistic | protocol | S16 | S32 | S64 | S32 - S16, pp [95% CI] | S64 - S16, pp [95% CI] |
|---|---|---|---|---|---|---|
| Quest bound | tail-32 | 59.2 | 38.3 | 21.6 | -20.9 [-24.6, -17.3] | -37.6 [-41.2, -34.1] |
| Quest bound | du31 | 69.8 | 48.4 | 24.6 | -21.4 [-25.4, -17.5] | -45.2 [-49.3, -41.0] |
| oracle-page (true page max) | tail-32 | 86.3 | 85.4 | 84.1 | -0.9 [-2.6, +0.8] | -2.1 [-4.2, -0.1] |
| oracle-page (true page max) | du31 | 87.6 | 87.0 | 87.0 | -0.6 [-1.6, +0.4] | -0.5 [-2.3, +1.2] |
| dense | - | 88.1 |  |  |  |  |

#### Table 4.11.2. Table 2. Selection gap, Quest - oracle-page at the same S

**What it shows:** rows are the protocol; the columns are S16, S32, S64, change S32 - S16, change S64 - S16.

| protocol | S16 | S32 | S64 | change S32 - S16 | change S64 - S16 |
|---|---|---|---|---|---|
| tail-32 | -27.0 [-30.5, -23.5] | -47.1 [-50.6, -43.6] | -62.5 [-65.9, -59.0] | -20.1 [-24.0, -16.2] | -35.5 [-39.6, -31.4] |
| du31 | -17.7 [-21.3, -14.4] | -38.6 [-42.6, -34.8] | -62.4 [-66.0, -58.7] | -20.9 [-25.0, -16.7] | -44.6 [-49.1, -40.0] |

#### Table 4.11.3. Table 3. Protocol effect (du31 - tail-32) at each S

**What it shows:** rows are the statistic; the columns are S16, S32, S64.

| statistic | S16 | S32 | S64 |
|---|---|---|---|
| Quest | +10.6 [+7.0, +14.1] | +10.1 [+6.3, +13.8] | +3.0 [-0.3, +6.4] |
| oracle-page | +1.3 [-0.5, +3.2] | +1.6 [-0.5, +3.8] | +2.9 [+0.9, +5.0] |

### Experiment 4.12. Attention probes on Qwen3.5-9B at 32K and 64K, budgets 512 to 4,096 tokens (per-layer values and levers at 1,024): attention mass and top-10 kept, and page recall, for Quest, the page scores, SnapKV, H2O, StreamingLLM and the references, 40 probe items

#### Table 4.12.1. 32K

**What it shows:** rows are the config; the columns are acc %, mass kept (all steps), top-10 kept (all steps), mass kept (answer steps), top-10 kept (answer steps), token fraction (answer steps), token fraction (question tail), KV-group page Jaccard.

| config | acc % | mass kept (all steps) | top-10 kept (all steps) | mass kept (answer steps) | top-10 kept (answer steps) | token fraction (answer steps) | token fraction (question tail) | KV-group page Jaccard |
|---|---|---|---|---|---|---|---|---|
| H2O B1024 | 32.4 [19.7, 45.8] | 0.784 [0.760, 0.809] | 0.865 [0.845, 0.886] | 0.661 [0.635, 0.686] | 0.790 [0.764, 0.814] | 0.032 [0.032, 0.032] | 1.000 [1.000, 1.000] | - |
| H2O B2048 | 34.2 [20.6, 48.4] | 0.817 [0.793, 0.840] | 0.890 [0.872, 0.908] | 0.710 [0.684, 0.736] | 0.827 [0.803, 0.850] | 0.064 [0.063, 0.065] | 1.000 [1.000, 1.000] | - |
| H2O B4096 | 44.5 [29.5, 59.5] | 0.856 [0.837, 0.876] | 0.915 [0.899, 0.931] | 0.773 [0.747, 0.799] | 0.868 [0.844, 0.892] | 0.128 [0.127, 0.130] | 1.000 [1.000, 1.000] | - |
| H2O B512 | 24.1 [12.7, 36.5] | 0.763 [0.739, 0.789] | 0.852 [0.833, 0.871] | 0.623 [0.597, 0.648] | 0.764 [0.738, 0.788] | 0.016 [0.016, 0.016] | 1.000 [1.000, 1.000] | - |
| oracle-page B1024 | 94.5 [87.0, 100.0] | 0.857 [0.840, 0.873] | 1.000 [1.000, 1.000] | 0.861 [0.845, 0.877] | 1.000 [1.000, 1.000] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | 0.256 [0.239, 0.275] |
| oracle-page B2048 | 95.0 [87.5, 100.0] | 0.900 [0.888, 0.912] | 1.000 [1.000, 1.000] | 0.903 [0.892, 0.915] | 1.000 [1.000, 1.000] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.247 [0.229, 0.266] |
| oracle-page B4096 | 92.5 [82.5, 100.0] | 0.940 [0.932, 0.948] | 1.000 [1.000, 1.000] | 0.943 [0.935, 0.950] | 1.000 [1.000, 1.000] | 0.128 [0.127, 0.129] | 0.128 [0.127, 0.130] | 0.262 [0.247, 0.280] |
| oracle-page B512 | 95.0 [87.5, 100.0] | 0.806 [0.786, 0.826] | 1.000 [1.000, 1.000] | 0.812 [0.793, 0.831] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.267 [0.249, 0.286] |
| Oracle-token B1024 | 92.5 [82.5, 100.0] | 0.943 [0.935, 0.951] | 1.000 [1.000, 1.000] | 0.945 [0.938, 0.952] | 1.000 [1.000, 1.000] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | - |
| Oracle-token B2048 | 95.0 [87.5, 100.0] | 0.964 [0.958, 0.969] | 1.000 [1.000, 1.000] | 0.965 [0.960, 0.970] | 1.000 [1.000, 1.000] | 0.064 [0.063, 0.065] | 0.064 [0.064, 0.065] | - |
| Oracle-token B4096 | 92.5 [82.5, 100.0] | 0.980 [0.977, 0.983] | 1.000 [1.000, 1.000] | 0.981 [0.978, 0.984] | 1.000 [1.000, 1.000] | 0.128 [0.127, 0.130] | 0.128 [0.127, 0.130] | - |
| Oracle-token B512 | 95.0 [87.5, 100.0] | 0.912 [0.901, 0.922] | 1.000 [1.000, 1.000] | 0.914 [0.904, 0.924] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | - |
| Quest B1024 | 89.2 [79.5, 97.0] | 0.683 [0.652, 0.713] | 0.801 [0.775, 0.827] | 0.678 [0.644, 0.710] | 0.800 [0.773, 0.827] | 0.032 [0.032, 0.032] | same inputs (Quest) | 0.337 [0.322, 0.352] |
| Quest B2048 | 94.8 [87.2, 100.0] | 0.768 [0.743, 0.793] | 0.874 [0.856, 0.891] | 0.768 [0.742, 0.793] | 0.876 [0.860, 0.892] | 0.064 [0.063, 0.065] | same inputs (Quest) | 0.378 [0.358, 0.400] |
| Quest B4096 | 92.5 [82.5, 100.0] | 0.843 [0.826, 0.861] | 0.926 [0.916, 0.935] | 0.844 [0.826, 0.861] | 0.928 [0.918, 0.937] | 0.128 [0.127, 0.130] | same inputs (Quest) | 0.436 [0.410, 0.464] |
| Quest B512 | 84.7 [74.4, 93.8] | 0.588 [0.555, 0.620] | 0.707 [0.675, 0.739] | 0.580 [0.544, 0.616] | 0.701 [0.666, 0.736] | 0.016 [0.016, 0.016] | same inputs (Quest) | 0.316 [0.300, 0.333] |
| Random B1024 | 17.4 [7.3, 28.7] | 0.032 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.033] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | 0.000 [0.000, 0.000] |
| Random B2048 | 18.8 [9.0, 29.4] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.064 [0.064, 0.065] | 0.000 [0.000, 0.000] |
| Random B4096 | 19.3 [9.2, 30.8] | 0.128 [0.127, 0.130] | 0.128 [0.127, 0.130] | 0.128 [0.126, 0.129] | 0.128 [0.126, 0.129] | 0.128 [0.127, 0.130] | 0.128 [0.127, 0.130] | 0.001 [0.001, 0.001] |
| Random B512 | 13.3 [4.8, 23.4] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.017] | 0.016 [0.016, 0.017] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.000 [0.000, 0.000] |
| RocketKV-score B1024 | 95.0 [87.5, 100.0] | 0.751 [0.726, 0.775] | 0.881 [0.865, 0.897] | 0.752 [0.728, 0.776] | 0.887 [0.873, 0.900] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | 0.329 [0.314, 0.344] |
| RocketKV-score B2048 | 92.5 [82.5, 100.0] | 0.817 [0.796, 0.838] | 0.927 [0.916, 0.937] | 0.820 [0.799, 0.840] | 0.931 [0.922, 0.940] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.346 [0.329, 0.366] |
| RocketKV-score B4096 | 92.5 [82.5, 100.0] | 0.883 [0.869, 0.897] | 0.963 [0.957, 0.968] | 0.886 [0.870, 0.900] | 0.965 [0.960, 0.971] | 0.128 [0.127, 0.129] | 0.128 [0.127, 0.130] | 0.395 [0.373, 0.420] |
| RocketKV-score B512 | 90.3 [81.2, 97.6] | 0.657 [0.627, 0.686] | 0.800 [0.777, 0.823] | 0.650 [0.620, 0.680] | 0.800 [0.777, 0.822] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.328 [0.311, 0.346] |
| ShadowKV-score B1024 | 91.4 [82.2, 98.9] | 0.787 [0.766, 0.807] | 0.900 [0.889, 0.910] | 0.797 [0.777, 0.817] | 0.905 [0.895, 0.915] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | 0.295 [0.261, 0.334] |
| ShadowKV-score B2048 | 92.2 [82.5, 99.8] | 0.838 [0.821, 0.855] | 0.930 [0.921, 0.938] | 0.847 [0.830, 0.864] | 0.934 [0.926, 0.942] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.290 [0.263, 0.322] |
| ShadowKV-score B4096 | 92.2 [82.5, 99.8] | 0.882 [0.869, 0.895] | 0.953 [0.947, 0.958] | 0.888 [0.875, 0.901] | 0.954 [0.949, 0.960] | 0.128 [0.127, 0.129] | 0.128 [0.127, 0.130] | 0.301 [0.283, 0.320] |
| ShadowKV-score B512 | 87.6 [77.5, 96.1] | 0.737 [0.716, 0.759] | 0.863 [0.851, 0.875] | 0.749 [0.728, 0.771] | 0.870 [0.859, 0.882] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.330 [0.295, 0.365] |
| SnapKV B1024 | 78.8 [67.1, 89.4] | 0.885 [0.869, 0.902] | 0.959 [0.950, 0.968] | 0.809 [0.786, 0.832] | 0.934 [0.920, 0.948] | 0.033 [0.033, 0.034] | 1.000 [1.000, 1.000] | - |
| SnapKV B2048 | 87.5 [77.0, 96.0] | 0.911 [0.898, 0.924] | 0.973 [0.966, 0.980] | 0.854 [0.835, 0.872] | 0.958 [0.948, 0.968] | 0.065 [0.065, 0.066] | 1.000 [1.000, 1.000] | - |
| SnapKV B4096 | 92.5 [82.5, 100.0] | 0.928 [0.916, 0.941] | 0.977 [0.969, 0.984] | 0.886 [0.869, 0.902] | 0.966 [0.953, 0.977] | 0.129 [0.128, 0.131] | 1.000 [1.000, 1.000] | - |
| SnapKV B512 | 70.0 [58.1, 81.5] | 0.856 [0.838, 0.873] | 0.939 [0.928, 0.949] | 0.762 [0.737, 0.787] | 0.900 [0.883, 0.916] | 0.017 [0.017, 0.018] | 1.000 [1.000, 1.000] | - |
| StreamingLLM B1024 | 15.8 [7.0, 25.3] | 0.452 [0.421, 0.483] | 0.554 [0.519, 0.587] | 0.520 [0.494, 0.545] | 0.631 [0.600, 0.660] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | - |
| StreamingLLM B2048 | 28.6 [16.6, 41.3] | 0.465 [0.438, 0.490] | 0.560 [0.530, 0.587] | 0.536 [0.518, 0.553] | 0.641 [0.619, 0.662] | 0.064 [0.063, 0.065] | 0.064 [0.064, 0.065] | - |
| StreamingLLM B4096 | 36.3 [23.0, 50.1] | 0.510 [0.479, 0.539] | 0.594 [0.559, 0.625] | 0.581 [0.556, 0.604] | 0.672 [0.642, 0.699] | 0.128 [0.127, 0.130] | 0.128 [0.127, 0.130] | - |
| StreamingLLM B512 | 11.3 [4.0, 20.0] | 0.450 [0.416, 0.482] | 0.551 [0.516, 0.585] | 0.517 [0.489, 0.545] | 0.629 [0.598, 0.658] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | - |
| Twilight-score B1024 | 94.5 [87.0, 100.0] | 0.858 [0.841, 0.874] | 1.000 [1.000, 1.000] | 0.863 [0.847, 0.879] | 1.000 [1.000, 1.000] | 0.032 [0.032, 0.032] | 0.032 [0.032, 0.032] | 0.248 [0.231, 0.267] |
| Twilight-score B2048 | 94.5 [87.0, 100.0] | 0.900 [0.888, 0.912] | 1.000 [1.000, 1.000] | 0.903 [0.892, 0.915] | 1.000 [1.000, 1.000] | 0.064 [0.063, 0.065] | 0.064 [0.063, 0.065] | 0.239 [0.222, 0.258] |
| Twilight-score B4096 | 95.0 [87.5, 100.0] | 0.939 [0.931, 0.947] | 1.000 [1.000, 1.000] | 0.942 [0.934, 0.949] | 1.000 [1.000, 1.000] | 0.128 [0.127, 0.129] | 0.128 [0.127, 0.130] | 0.256 [0.241, 0.274] |
| Twilight-score B512 | 94.5 [87.0, 100.0] | 0.802 [0.782, 0.822] | 1.000 [1.000, 1.000] | 0.808 [0.789, 0.827] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.254 [0.236, 0.272] |

#### Table 4.12.2. 64K

**What it shows:** rows are the config; the columns are acc %, mass kept (all steps), top-10 kept (all steps), mass kept (answer steps), top-10 kept (answer steps), token fraction (answer steps), token fraction (question tail), KV-group page Jaccard.

| config | acc % | mass kept (all steps) | top-10 kept (all steps) | mass kept (answer steps) | top-10 kept (answer steps) | token fraction (answer steps) | token fraction (question tail) | KV-group page Jaccard |
|---|---|---|---|---|---|---|---|---|
| H2O B1024 | 20.0 [9.8, 31.2] | 0.772 [0.746, 0.799] | 0.863 [0.842, 0.884] | 0.643 [0.608, 0.676] | 0.786 [0.751, 0.817] | 0.016 [0.016, 0.016] | 1.000 [1.000, 1.000] | - |
| H2O B2048 | 29.5 [17.2, 42.4] | 0.799 [0.774, 0.824] | 0.882 [0.862, 0.902] | 0.676 [0.638, 0.711] | 0.807 [0.771, 0.840] | 0.032 [0.031, 0.032] | 1.000 [1.000, 1.000] | - |
| oracle-page B1024 | 88.9 [78.9, 97.0] | 0.822 [0.802, 0.843] | 1.000 [1.000, 1.000] | 0.826 [0.806, 0.847] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.237 [0.219, 0.255] |
| oracle-page B2048 | 92.5 [82.5, 100.0] | 0.867 [0.851, 0.883] | 1.000 [1.000, 1.000] | 0.870 [0.854, 0.886] | 1.000 [1.000, 1.000] | 0.031 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.224 [0.207, 0.243] |
| Oracle-token B1024 | 92.5 [82.5, 100.0] | 0.915 [0.904, 0.926] | 1.000 [1.000, 1.000] | 0.915 [0.903, 0.927] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | - |
| Oracle-token B2048 | 95.0 [87.5, 100.0] | 0.942 [0.933, 0.950] | 1.000 [1.000, 1.000] | 0.942 [0.933, 0.950] | 1.000 [1.000, 1.000] | 0.032 [0.031, 0.032] | 0.032 [0.032, 0.032] | - |
| Quest B1024 | 83.2 [72.0, 93.2] | 0.628 [0.594, 0.662] | 0.763 [0.733, 0.792] | 0.622 [0.585, 0.658] | 0.761 [0.727, 0.791] | 0.016 [0.016, 0.016] | same inputs (Quest) | 0.296 [0.278, 0.316] |
| Quest B2048 | 87.4 [77.2, 95.8] | 0.711 [0.680, 0.742] | 0.842 [0.819, 0.864] | 0.708 [0.675, 0.739] | 0.844 [0.820, 0.866] | 0.032 [0.031, 0.032] | same inputs (Quest) | 0.326 [0.303, 0.353] |
| Random B1024 | 15.3 [6.0, 26.3] | 0.016 [0.015, 0.016] | 0.016 [0.015, 0.016] | 0.016 [0.015, 0.016] | 0.016 [0.015, 0.016] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.000 [0.000, 0.000] |
| Random B2048 | 14.8 [5.7, 25.8] | 0.031 [0.031, 0.032] | 0.031 [0.031, 0.032] | 0.031 [0.031, 0.032] | 0.031 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.032 [0.032, 0.032] | 0.000 [0.000, 0.000] |
| RocketKV-score B1024 | 81.1 [69.3, 91.8] | 0.709 [0.677, 0.739] | 0.862 [0.842, 0.882] | 0.708 [0.677, 0.739] | 0.866 [0.847, 0.885] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.305 [0.286, 0.326] |
| RocketKV-score B2048 | 89.2 [78.9, 97.2] | 0.778 [0.751, 0.805] | 0.914 [0.899, 0.929] | 0.780 [0.753, 0.807] | 0.919 [0.906, 0.933] | 0.032 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.313 [0.291, 0.338] |
| ShadowKV-score B1024 | 90.7 [81.5, 97.8] | 0.747 [0.724, 0.770] | 0.894 [0.882, 0.905] | 0.756 [0.734, 0.779] | 0.901 [0.891, 0.911] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.268 [0.232, 0.309] |
| ShadowKV-score B2048 | 90.4 [81.2, 97.8] | 0.792 [0.770, 0.814] | 0.922 [0.912, 0.932] | 0.800 [0.779, 0.822] | 0.927 [0.918, 0.936] | 0.031 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.247 [0.218, 0.280] |
| SnapKV B1024 | 81.0 [69.8, 90.9] | 0.866 [0.846, 0.886] | 0.950 [0.937, 0.962] | 0.773 [0.745, 0.801] | 0.918 [0.899, 0.935] | 0.016 [0.016, 0.017] | 1.000 [1.000, 1.000] | - |
| SnapKV B2048 | 85.5 [75.1, 94.4] | 0.886 [0.867, 0.905] | 0.962 [0.949, 0.974] | 0.812 [0.785, 0.839] | 0.941 [0.923, 0.958] | 0.032 [0.032, 0.032] | 1.000 [1.000, 1.000] | - |
| StreamingLLM B1024 | 12.7 [4.7, 22.3] | 0.450 [0.416, 0.484] | 0.572 [0.535, 0.607] | 0.520 [0.491, 0.548] | 0.655 [0.626, 0.684] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | - |
| StreamingLLM B2048 | 16.4 [6.8, 27.3] | 0.456 [0.423, 0.489] | 0.574 [0.538, 0.608] | 0.526 [0.499, 0.554] | 0.658 [0.630, 0.685] | 0.032 [0.031, 0.032] | 0.032 [0.032, 0.032] | - |
| Twilight-score B1024 | 91.7 [82.6, 98.9] | 0.819 [0.798, 0.841] | 1.000 [1.000, 1.000] | 0.822 [0.801, 0.843] | 1.000 [1.000, 1.000] | 0.016 [0.016, 0.016] | 0.016 [0.016, 0.016] | 0.224 [0.206, 0.243] |
| Twilight-score B2048 | 92.5 [82.5, 100.0] | 0.866 [0.849, 0.882] | 1.000 [1.000, 1.000] | 0.868 [0.852, 0.885] | 1.000 [1.000, 1.000] | 0.031 [0.031, 0.032] | 0.032 [0.031, 0.032] | 0.215 [0.199, 0.234] |

#### Table 4.12.3. Quest's bound: page-ranking quality by budget and context

**What it shows:** rows are the context, budget; the columns are acc %, topk_recall, topk_recall (question tail), rho(U, true page max), flat_ratio, bound_ok, mass kept, top-10 kept.

| context, budget | acc % | topk_recall | topk_recall (question tail) | rho(U, true page max) | flat_ratio | bound_ok | mass kept | top-10 kept |
|---|---|---|---|---|---|---|---|---|
| 32K B512 | 84.7 [74.4, 93.8] | 0.440 [0.411, 0.468] | 0.430 [0.403, 0.457] | 0.737 [0.725, 0.750] | 0.817 [0.786, 0.848] | 1.000 [1.000, 1.000] | 0.588 [0.555, 0.620] | 0.707 [0.675, 0.739] |
| 32K B1024 | 89.2 [79.5, 97.0] | 0.478 [0.453, 0.503] | 0.470 [0.446, 0.494] | 0.739 [0.726, 0.752] | 0.810 [0.778, 0.843] | 1.000 [1.000, 1.000] | 0.683 [0.652, 0.713] | 0.801 [0.775, 0.827] |
| 32K B2048 | 94.8 [87.2, 100.0] | 0.517 [0.497, 0.537] | 0.513 [0.494, 0.532] | 0.737 [0.724, 0.750] | 0.810 [0.778, 0.843] | 1.000 [1.000, 1.000] | 0.768 [0.743, 0.793] | 0.874 [0.856, 0.891] |
| 32K B4096 | 92.5 [82.5, 100.0] | 0.576 [0.564, 0.589] | 0.575 [0.563, 0.587] | 0.741 [0.727, 0.754] | 0.804 [0.771, 0.836] | 1.000 [1.000, 1.000] | 0.843 [0.826, 0.861] | 0.926 [0.916, 0.935] |
| 64K B1024 | 83.2 [72.0, 93.2] | 0.433 [0.405, 0.461] | 0.431 [0.403, 0.458] | 0.735 [0.722, 0.747] | 0.831 [0.797, 0.865] | 1.000 [1.000, 1.000] | 0.628 [0.594, 0.662] | 0.763 [0.733, 0.792] |
| 64K B2048 | 87.4 [77.2, 95.8] | 0.464 [0.438, 0.488] | 0.464 [0.439, 0.489] | 0.734 [0.722, 0.746] | 0.831 [0.798, 0.863] | 1.000 [1.000, 1.000] | 0.711 [0.680, 0.742] | 0.842 [0.819, 0.864] |

#### Table 4.12.4. Per layer, B1024 (head mean over items)

**What it shows:** rows are the series; the columns are L3, L7, L11, L15, L19, L23, L27, L31.

| series | L3 | L7 | L11 | L15 | L19 | L23 | L27 | L31 |
|---|---|---|---|---|---|---|---|---|
| 32K Quest mass_sel | 1.000 | 1.000 | 0.749 | 0.721 | 0.717 | 0.646 | 0.647 | 0.617 |
| 32K Quest top10 | 1.000 | 1.000 | 0.838 | 0.808 | 0.786 | 0.775 | 0.817 | 0.781 |
| 32K Quest topk_recall | - | - | 0.521 | 0.488 | 0.475 | 0.448 | 0.490 | 0.447 |
| 32K oracle-page mass_sel | 1.000 | 1.000 | 0.892 | 0.879 | 0.895 | 0.830 | 0.795 | 0.851 |
| 32K oracle-page top10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 32K Twilight-score mass_sel | 1.000 | 1.000 | 0.895 | 0.879 | 0.895 | 0.831 | 0.795 | 0.852 |
| 32K Twilight-score top10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 64K Quest mass_sel | 1.000 | 1.000 | 0.698 | 0.675 | 0.681 | 0.588 | 0.562 | 0.566 |
| 64K Quest top10 | 1.000 | 1.000 | 0.802 | 0.778 | 0.757 | 0.731 | 0.761 | 0.746 |
| 64K Quest topk_recall | - | - | 0.470 | 0.441 | 0.425 | 0.409 | 0.456 | 0.400 |
| 64K oracle-page mass_sel | 1.000 | 1.000 | 0.871 | 0.852 | 0.875 | 0.787 | 0.731 | 0.819 |
| 64K oracle-page top10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 64K Twilight-score mass_sel | 1.000 | 1.000 | 0.867 | 0.849 | 0.873 | 0.783 | 0.727 | 0.817 |
| 64K Twilight-score top10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

#### Table 4.12.5. One-factor contrasts (paired over the 40 items unless marked)

**What it shows:** rows are the contrast; the columns are acc pp, mass kept, top-10 kept, topk_recall, topk_recall (q-tail).

| contrast | acc pp | mass kept | top-10 kept | topk_recall | topk_recall (q-tail) |
|---|---|---|---|---|---|
| 32K budget: StreamingLLM B1024 - B512 | +4.4 [-0.0, +9.9] | +0.003 [-0.006, +0.011] | +0.003 [-0.006, +0.011] | - | - |
| 32K budget: StreamingLLM B2048 - B1024 | +12.8 [+3.8, +23.1] | +0.012 [-0.000, +0.025] | +0.006 [-0.007, +0.019] | - | - |
| 32K budget: StreamingLLM B4096 - B2048 | +7.7 [-3.2, +19.1] | +0.045 [+0.029, +0.062] | +0.034 [+0.018, +0.051] | - | - |
| 32K budget: H2O B1024 - B512 | +8.3 [+2.8, +15.1] | +0.021 [+0.007, +0.033] | +0.014 [+0.002, +0.025] | - | - |
| 32K budget: H2O B2048 - B1024 | +1.8 [-5.2, +7.8] | +0.033 [+0.019, +0.045] | +0.025 [+0.014, +0.036] | - | - |
| 32K budget: H2O B4096 - B2048 | +10.3 [+3.0, +19.2] | +0.039 [+0.029, +0.051] | +0.025 [+0.017, +0.035] | - | - |
| 32K budget: Random B1024 - B512 | +4.1 [-0.6, +9.7] | +0.016 [+0.015, +0.016] | +0.016 [+0.015, +0.016] | - | - |
| 32K budget: Random B2048 - B1024 | +1.3 [-3.9, +8.1] | +0.032 [+0.032, +0.033] | +0.032 [+0.032, +0.033] | - | - |
| 32K budget: Random B4096 - B2048 | +0.6 [-5.0, +7.2] | +0.064 [+0.063, +0.065] | +0.064 [+0.063, +0.065] | - | - |
| 32K budget: Oracle-token B1024 - B512 | -2.5 [-7.5, +0.0] | +0.031 [+0.027, +0.035] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: Oracle-token B2048 - B1024 | +2.5 [+0.0, +7.5] | +0.021 [+0.018, +0.024] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: Oracle-token B4096 - B2048 | -2.5 [-7.5, +0.0] | +0.017 [+0.014, +0.019] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: RocketKV-score B1024 - B512 | +4.7 [-4.2, +13.6] | +0.094 [+0.082, +0.109] | +0.081 [+0.071, +0.092] | - | - |
| 32K budget: RocketKV-score B2048 - B1024 | -2.5 [-7.5, +0.0] | +0.066 [+0.060, +0.073] | +0.045 [+0.039, +0.052] | - | - |
| 32K budget: RocketKV-score B4096 - B2048 | +0.0 [+0.0, +0.0] | +0.066 [+0.058, +0.073] | +0.036 [+0.030, +0.042] | - | - |
| 32K budget: ShadowKV-score B1024 - B512 | +3.8 [+0.0, +9.5] | +0.050 [+0.037, +0.060] | +0.037 [+0.030, +0.044] | - | - |
| 32K budget: ShadowKV-score B2048 - B1024 | +0.9 [+0.0, +2.4] | +0.051 [+0.044, +0.059] | +0.030 [+0.026, +0.034] | - | - |
| 32K budget: ShadowKV-score B4096 - B2048 | +0.0 [+0.0, +0.0] | +0.044 [+0.037, +0.051] | +0.023 [+0.020, +0.027] | - | - |
| 32K budget: Twilight-score B1024 - B512 | +0.0 [+0.0, +0.0] | +0.056 [+0.051, +0.060] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: Twilight-score B2048 - B1024 | +0.0 [+0.0, +0.0] | +0.042 [+0.035, +0.048] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: Twilight-score B4096 - B2048 | +0.5 [+0.0, +1.5] | +0.039 [+0.034, +0.044] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: SnapKV B1024 - B512 | +8.8 [-0.5, +17.9] | +0.030 [+0.022, +0.038] | +0.021 [+0.014, +0.027] | - | - |
| 32K budget: SnapKV B2048 - B1024 | +8.7 [+2.5, +16.4] | +0.026 [+0.019, +0.032] | +0.014 [+0.008, +0.019] | - | - |
| 32K budget: SnapKV B4096 - B2048 | +5.0 [+0.0, +11.0] | +0.018 [+0.012, +0.023] | +0.004 [-0.001, +0.008] | - | - |
| 32K budget: oracle-page B1024 - B512 | -0.5 [-1.5, +0.0] | +0.051 [+0.042, +0.058] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: oracle-page B2048 - B1024 | +0.5 [+0.0, +1.5] | +0.044 [+0.038, +0.049] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: oracle-page B4096 - B2048 | -2.5 [-7.5, +0.0] | +0.039 [+0.035, +0.044] | +0.000 [+0.000, +0.000] | - | - |
| 32K budget: Quest B1024 - B512 | +4.5 [-4.0, +13.2] | +0.095 [+0.084, +0.106] | +0.094 [+0.083, +0.105] | +0.038 [+0.030, +0.046] | +0.040 [+0.034, +0.045] |
| 32K budget: Quest B2048 - B1024 | +5.6 [+0.3, +12.8] | +0.086 [+0.076, +0.095] | +0.073 [+0.062, +0.083] | +0.039 [+0.031, +0.047] | +0.043 [+0.035, +0.050] |
| 32K budget: Quest B4096 - B2048 | -2.2 [-7.5, +0.8] | +0.075 [+0.065, +0.084] | +0.052 [+0.043, +0.061] | +0.059 [+0.049, +0.070] | +0.062 [+0.052, +0.071] |
| 32K scorer swap: oracle-page B512 - Quest B512 | +10.3 [+0.0, +20.8] | +0.218 [+0.195, +0.242] | +0.293 [+0.261, +0.325] | - | - |
| 32K scorer swap: oracle-page B1024 - Quest B1024 | +5.3 [+0.0, +12.5] | +0.174 [+0.155, +0.192] | +0.199 [+0.173, +0.225] | - | - |
| 32K scorer swap: oracle-page B2048 - Quest B2048 | +0.2 [+0.0, +0.8] | +0.132 [+0.116, +0.147] | +0.126 [+0.109, +0.144] | - | - |
| 32K scorer swap: oracle-page B4096 - Quest B4096 | +0.0 [+0.0, +0.0] | +0.096 [+0.085, +0.108] | +0.074 [+0.065, +0.084] | - | - |
| 64K budget: StreamingLLM B2048 - B1024 | +3.8 [+0.8, +7.8] | +0.006 [+0.001, +0.010] | +0.002 [-0.003, +0.007] | - | - |
| 64K budget: H2O B2048 - B1024 | +9.5 [+2.8, +17.8] | +0.027 [+0.013, +0.041] | +0.019 [+0.007, +0.031] | - | - |
| 64K budget: Random B2048 - B1024 | -0.5 [-2.8, +1.8] | +0.016 [+0.015, +0.016] | +0.016 [+0.015, +0.016] | - | - |
| 64K budget: Oracle-token B2048 - B1024 | +2.5 [+0.0, +7.5] | +0.027 [+0.023, +0.030] | +0.000 [+0.000, +0.000] | - | - |
| 64K budget: RocketKV-score B2048 - B1024 | +8.1 [+0.8, +17.0] | +0.070 [+0.063, +0.077] | +0.052 [+0.046, +0.059] | - | - |
| 64K budget: ShadowKV-score B2048 - B1024 | -0.2 [-3.2, +2.7] | +0.045 [+0.039, +0.051] | +0.029 [+0.025, +0.033] | - | - |
| 64K budget: Twilight-score B2048 - B1024 | +0.8 [-6.4, +7.8] | +0.046 [+0.040, +0.053] | +0.000 [+0.000, +0.000] | - | - |
| 64K budget: SnapKV B2048 - B1024 | +4.5 [+0.2, +9.8] | +0.020 [+0.004, +0.036] | +0.012 [-0.002, +0.025] | - | - |
| 64K budget: oracle-page B2048 - B1024 | +3.6 [+0.0, +9.1] | +0.045 [+0.040, +0.050] | +0.000 [+0.000, +0.000] | - | - |
| 64K budget: Quest B2048 - B1024 | +4.2 [-4.5, +14.5] | +0.083 [+0.073, +0.093] | +0.079 [+0.069, +0.089] | +0.030 [+0.023, +0.037] | +0.034 [+0.027, +0.040] |
| 64K scorer swap: oracle-page B1024 - Quest B1024 | +5.8 [-3.8, +16.0] | +0.194 [+0.174, +0.214] | +0.237 [+0.208, +0.267] | - | - |
| 64K scorer swap: oracle-page B2048 - Quest B2048 | +5.1 [-3.5, +14.0] | +0.156 [+0.138, +0.174] | +0.158 [+0.136, +0.181] | - | - |

#### Table 4.12.6. Levers (32K, each vs its method's B1024 anchor)

**What it shows:** rows are the contrast; the columns are acc pp, mass kept, top-10 kept, KV-group page Jaccard.

| contrast | acc pp | mass kept | top-10 kept | KV-group page Jaccard |
|---|---|---|---|---|
| StreamingLLM B1024 n_sink 1 - StreamingLLM B1024 | +1.7 [-2.2, +6.7] | -0.012 [-0.029, +0.005] | -0.015 [-0.033, +0.003] | - |
| StreamingLLM B1024 n_sink 8 - StreamingLLM B1024 | +1.7 [-2.2, +6.7] | +0.006 [-0.009, +0.020] | +0.010 [-0.007, +0.025] | - |
| RocketKV-score B1024 P32 - RocketKV-score B1024 | -16.8 [-28.1, -6.8] | -0.067 [-0.081, -0.053] | -0.076 [-0.087, -0.064] | +0.023 [+0.012, +0.033] |
| RocketKV-score B1024 P64 - RocketKV-score B1024 | -29.7 [-42.7, -17.0] | -0.152 [-0.172, -0.132] | -0.170 [-0.190, -0.149] | +0.046 [+0.029, +0.065] |
| RocketKV-score B1024 nd0 - RocketKV-score B1024 | -0.8 [-2.5, +0.0] | -0.002 [-0.012, +0.007] | +0.007 [+0.002, +0.012] | -0.026 [-0.034, -0.019] |
| RocketKV-score B1024 nd4 - RocketKV-score B1024 | -2.5 [-7.5, +0.0] | +0.004 [-0.007, +0.015] | +0.005 [-0.001, +0.010] | -0.003 [-0.011, +0.005] |
| RocketKV-score B1024 nd6 - RocketKV-score B1024 | -3.5 [-9.5, +0.0] | +0.002 [-0.012, +0.017] | +0.020 [+0.012, +0.027] | -0.037 [-0.049, -0.024] |
| RocketKV-score B1024 question dense - RocketKV-score B1024 | -4.6 [-10.8, +0.0] | +0.102 [+0.076, +0.131] | +0.051 [+0.036, +0.068] | +0.009 [+0.004, +0.015] |
| ShadowKV-score B1024 P32 - ShadowKV-score B1024 | +0.4 [-0.8, +1.9] | -0.022 [-0.031, -0.012] | -0.025 [-0.032, -0.018] | +0.027 [+0.017, +0.040] |
| ShadowKV-score B1024 P64 - ShadowKV-score B1024 | -3.0 [-11.0, +4.9] | -0.067 [-0.082, -0.051] | -0.067 [-0.080, -0.054] | +0.036 [+0.021, +0.055] |
| ShadowKV-score B1024 nd0 - ShadowKV-score B1024 | +2.6 [-0.8, +8.5] | -0.004 [-0.014, +0.006] | +0.011 [+0.006, +0.016] | -0.030 [-0.042, -0.019] |
| ShadowKV-score B1024 nd4 - ShadowKV-score B1024 | +0.9 [+0.0, +2.4] | -0.012 [-0.020, -0.004] | -0.014 [-0.019, -0.010] | -0.001 [-0.012, +0.009] |
| ShadowKV-score B1024 nd6 - ShadowKV-score B1024 | +1.1 [+0.0, +2.6] | -0.024 [-0.035, -0.012] | -0.021 [-0.028, -0.015] | -0.007 [-0.019, +0.004] |
| ShadowKV-score B1024 question dense - ShadowKV-score B1024 | +0.9 [+0.0, +2.4] | +0.089 [+0.068, +0.113] | +0.042 [+0.031, +0.053] | +0.021 [+0.011, +0.033] |
| Twilight-score B1024 P32 - Twilight-score B1024 | +0.2 [+0.0, +0.8] | -0.030 [-0.036, -0.026] | -0.000 [-0.000, -0.000] | +0.012 [+0.005, +0.019] |
| Twilight-score B1024 P64 - Twilight-score B1024 | +0.0 [+0.0, +0.0] | -0.064 [-0.071, -0.058] | -0.003 [-0.004, -0.002] | +0.010 [-0.002, +0.021] |
| Twilight-score B1024 nd0 - Twilight-score B1024 | +0.0 [+0.0, +0.0] | -0.012 [-0.019, -0.006] | +0.000 [-0.000, +0.000] | -0.032 [-0.040, -0.024] |
| Twilight-score B1024 nd4 - Twilight-score B1024 | +0.2 [+0.0, +0.8] | +0.005 [-0.002, +0.012] | +0.000 [-0.000, +0.000] | +0.008 [-0.001, +0.017] |
| Twilight-score B1024 nd6 - Twilight-score B1024 | -2.0 [-7.5, +1.5] | -0.001 [-0.009, +0.008] | +0.000 [-0.000, +0.000] | +0.013 [-0.001, +0.028] |
| Twilight-score B1024 question dense - Twilight-score B1024 | +0.5 [+0.0, +1.5] | +0.060 [+0.044, +0.078] | +0.000 [+0.000, +0.000] | +0.006 [-0.001, +0.014] |
| SnapKV B1024 window 64 - SnapKV B1024 | +0.0 [+0.0, +0.0] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | - |
| SnapKV B1024 kernel 5 - SnapKV B1024 | -1.5 [-8.4, +4.8] | +0.003 [-0.006, +0.010] | +0.001 [-0.006, +0.007] | - |
| oracle-page B1024 P32 - oracle-page B1024 | +0.2 [+0.0, +0.8] | -0.028 [-0.032, -0.024] | +0.000 [+0.000, +0.000] | +0.020 [+0.013, +0.026] |
| oracle-page B1024 P64 - oracle-page B1024 | +0.0 [+0.0, +0.0] | -0.059 [-0.068, -0.048] | +0.000 [+0.000, +0.000] | +0.025 [+0.014, +0.037] |
| oracle-page B1024 nd0 - oracle-page B1024 | +0.0 [+0.0, +0.0] | -0.010 [-0.015, -0.005] | +0.000 [+0.000, +0.000] | -0.031 [-0.039, -0.025] |
| oracle-page B1024 nd4 - oracle-page B1024 | +0.0 [-0.8, +0.8] | +0.005 [+0.001, +0.009] | +0.000 [+0.000, +0.000] | +0.005 [-0.001, +0.010] |
| oracle-page B1024 nd6 - oracle-page B1024 | -2.0 [-7.5, +1.5] | +0.001 [-0.005, +0.009] | +0.000 [+0.000, +0.000] | +0.011 [-0.003, +0.027] |
| oracle-page B1024 question dense - oracle-page B1024 | +0.2 [+0.0, +0.8] | +0.062 [+0.045, +0.080] | +0.000 [+0.000, +0.000] | +0.009 [-0.001, +0.019] |

#### Table 4.12.7. Context (64K minus 32K, UNPAIRED, different probe items) and same budget fraction

**What it shows:** rows are the contrast; the columns are acc pp, mass kept, top-10 kept, topk_recall, topk_recall (q-tail).

| contrast | acc pp | mass kept | top-10 kept | topk_recall | topk_recall (q-tail) |
|---|---|---|---|---|---|
| context 64K - 32K: StreamingLLM B1024 | -3.1 [-15.8, +9.8] | -0.002 [-0.047, +0.044] | +0.018 [-0.031, +0.068] | - | - |
| context 64K - 32K: H2O B1024 | -12.4 [-29.2, +4.1] | -0.012 [-0.049, +0.024] | -0.002 [-0.031, +0.026] | - | - |
| context 64K - 32K: Random B1024 | -2.1 [-16.7, +12.7] | -0.016 [-0.017, -0.016] | -0.016 [-0.017, -0.016] | - | - |
| context 64K - 32K: Oracle-token B1024 | +0.0 [-12.5, +12.5] | -0.028 [-0.042, -0.014] | +0.000 [+0.000, +0.000] | - | - |
| context 64K - 32K: RocketKV-score B1024 | -13.9 [-27.3, -0.8] | -0.042 [-0.082, -0.003] | -0.019 [-0.045, +0.006] | - | - |
| context 64K - 32K: ShadowKV-score B1024 | -0.7 [-12.4, +11.0] | -0.040 [-0.071, -0.009] | -0.006 [-0.022, +0.010] | - | - |
| context 64K - 32K: Twilight-score B1024 | -2.8 [-13.6, +7.7] | -0.039 [-0.065, -0.012] | -0.000 [-0.000, -0.000] | - | - |
| context 64K - 32K: SnapKV B1024 | +2.2 [-13.1, +17.5] | -0.019 [-0.046, +0.006] | -0.009 [-0.026, +0.006] | - | - |
| context 64K - 32K: oracle-page B1024 | -5.6 [-17.1, +5.8] | -0.034 [-0.060, -0.008] | +0.000 [+0.000, +0.000] | - | - |
| context 64K - 32K: StreamingLLM B2048 | -12.2 [-28.1, +4.2] | -0.009 [-0.050, +0.034] | +0.014 [-0.031, +0.060] | - | - |
| context 64K - 32K: H2O B2048 | -4.7 [-23.3, +14.1] | -0.018 [-0.052, +0.016] | -0.008 [-0.035, +0.019] | - | - |
| context 64K - 32K: Random B2048 | -3.9 [-18.3, +10.8] | -0.033 [-0.033, -0.032] | -0.033 [-0.034, -0.032] | - | - |
| context 64K - 32K: Oracle-token B2048 | +0.0 [-10.0, +10.0] | -0.022 [-0.032, -0.012] | +0.000 [+0.000, +0.000] | - | - |
| context 64K - 32K: RocketKV-score B2048 | -3.3 [-15.8, +8.9] | -0.039 [-0.073, -0.004] | -0.012 [-0.030, +0.006] | - | - |
| context 64K - 32K: ShadowKV-score B2048 | -1.8 [-13.7, +9.9] | -0.046 [-0.073, -0.018] | -0.007 [-0.020, +0.006] | - | - |
| context 64K - 32K: Twilight-score B2048 | -2.0 [-12.5, +8.5] | -0.034 [-0.055, -0.014] | -0.000 [-0.000, +0.000] | - | - |
| context 64K - 32K: SnapKV B2048 | -2.0 [-15.3, +11.8] | -0.025 [-0.049, -0.002] | -0.011 [-0.026, +0.003] | - | - |
| context 64K - 32K: oracle-page B2048 | -2.5 [-12.5, +7.5] | -0.033 [-0.053, -0.013] | +0.000 [+0.000, +0.000] | - | - |
| context 64K - 32K: Quest B1024 | -6.0 [-19.6, +7.8] | -0.054 [-0.099, -0.009] | -0.038 [-0.077, +0.001] | -0.045 [-0.082, -0.007] | -0.040 [-0.075, -0.003] |
| context 64K - 32K: Quest B2048 | -7.3 [-19.3, +4.1] | -0.057 [-0.096, -0.017] | -0.032 [-0.060, -0.003] | -0.053 [-0.085, -0.021] | -0.049 [-0.080, -0.017] |
| same fraction 64K B1024 - 32K B512: Quest | -1.5 [-15.8, +12.8] | +0.041 [-0.005, +0.088] | +0.056 [+0.013, +0.100] | -0.007 [-0.047, +0.034] | +0.000 [-0.037, +0.039] |
| same fraction 64K B1024 - 32K B512: oracle-page | -6.1 [-17.5, +5.2] | +0.016 [-0.011, +0.045] | +0.000 [+0.000, +0.000] | - | - |
| same fraction 64K B1024 - 32K B512: RocketKV-score | -9.2 [-23.2, +4.8] | +0.052 [+0.009, +0.095] | +0.062 [+0.032, +0.093] | - | - |
| same fraction 64K B1024 - 32K B512: ShadowKV-score | +3.0 [-9.6, +15.7] | +0.010 [-0.022, +0.042] | +0.031 [+0.015, +0.047] | - | - |
| same fraction 64K B1024 - 32K B512: Twilight-score | -2.8 [-13.6, +7.7] | +0.017 [-0.011, +0.046] | +0.000 [+0.000, +0.000] | - | - |
| same fraction 64K B1024 - 32K B512: SnapKV | +11.0 [-4.9, +27.0] | +0.010 [-0.017, +0.037] | +0.011 [-0.006, +0.028] | - | - |
| same fraction 64K B2048 - 32K B1024: Quest | -1.8 [-14.9, +11.2] | +0.029 [-0.015, +0.072] | +0.041 [+0.007, +0.076] | -0.015 [-0.050, +0.021] | -0.006 [-0.040, +0.029] |
| same fraction 64K B2048 - 32K B1024: oracle-page | -2.0 [-12.5, +8.5] | +0.011 [-0.012, +0.034] | +0.000 [+0.000, +0.000] | - | - |
| same fraction 64K B2048 - 32K B1024: RocketKV-score | -5.8 [-17.5, +5.0] | +0.027 [-0.009, +0.064] | +0.033 [+0.012, +0.055] | - | - |
| same fraction 64K B2048 - 32K B1024: ShadowKV-score | -1.0 [-12.7, +10.7] | +0.005 [-0.025, +0.035] | +0.023 [+0.008, +0.037] | - | - |
| same fraction 64K B2048 - 32K B1024: Twilight-score | -2.0 [-12.5, +8.5] | +0.008 [-0.016, +0.031] | +0.000 [+0.000, +0.000] | - | - |
| same fraction 64K B2048 - 32K B1024: SnapKV | +6.7 [-7.9, +21.3] | +0.001 [-0.025, +0.026] | +0.003 [-0.013, +0.018] | - | - |

#### Table 4.12.8. Does step-averaged attention predict accuracy?

**What it shows:** rows are the context; the columns are Spearman acc vs mass kept (configs), acc vs top-10 kept (configs), acc vs mass kept, answer steps (configs), acc vs top-10 kept, answer steps (configs), acc vs token fraction (configs), acc vs mass kept (item rows), acc vs top-10 kept (item rows).

| context | Spearman acc vs mass kept (configs) | acc vs top-10 kept (configs) | acc vs mass kept, answer steps (configs) | acc vs top-10 kept, answer steps (configs) | acc vs token fraction (configs) | acc vs mass kept (item rows) | acc vs top-10 kept (item rows) |
|---|---|---|---|---|---|---|---|
| 32K | 0.585 [0.365, 0.750] | 0.783 [0.642, 0.880] | 0.745 [0.579, 0.854] | 0.819 [0.687, 0.903] | -0.210 [-0.443, 0.027] | 0.504 (n 2720) | 0.522 (n 2720) |
| 64K | 0.750 [0.392, 0.930] | 0.847 [0.611, 0.949] | 0.914 [0.734, 0.977] | 0.890 [0.696, 0.969] | -0.232 [-0.606, 0.222] | 0.533 (n 800) | 0.569 (n 800) |

### Experiment 4.13. The needle-attention probe on Qwen3.5-9B at 32K: needle kept and page recall per method, budget, layer and task, 24 probe items

#### Table 4.13.1. T1: pooled over items and layers (mean [item-bootstrap 95% CI, n])

**What it shows:** rows are the config; the columns are score x100, needle kept (6 sparse layers), needle kept (8-layer pooled), dense needle mass, nsel_any, nsel_val, topk_recall, mass_sel.

| config | score x100 | needle kept (6 sparse layers) | needle kept (8-layer pooled) | dense needle mass | nsel_any | nsel_val | topk_recall | mass_sel |
|---|---|---|---|---|---|---|---|---|
| dense | 100.0 [100.0, 100.0] | 1.0 [1.0, 1.0] | 1.0 [1.0, 1.0] | 0.116 [0.0923, 0.1379] |  |  |  | 1.0 [1.0, 1.0] |
| Quest B1024 P16 G1 eval path (probe) | 99.1667 [97.5, 100.0] | 0.8859 [0.8428, 0.9235] | 0.9144 [0.8821, 0.9426] | 0.1061 [0.0836, 0.1269] | 0.7615 [0.6218, 0.8833] | 0.7095 [0.5722, 0.8304] | 0.5163 [0.4925, 0.5376] | 0.793 [0.769, 0.8141] |
| StreamingLLM B512 (probe) | 0.0 [0.0, 0.0] | 0.0005 [0.0, 0.0015] | 0.2504 [0.25, 0.2511] | 0.0665 [0.05, 0.0827] |  |  |  | 0.6063 [0.5769, 0.6331] |
| H2O B512 evict at prompt end (probe) | 0.0 [0.0, 0.0] | 0.4428 [0.3933, 0.4982] | 0.5821 [0.545, 0.6236] | 0.0799 [0.0628, 0.0957] |  |  |  | 0.8088 [0.7888, 0.8289] |
| random-pages B512 P16 G1 eval path (probe) | 0.0 [0.0, 0.0] | 0.0137 [0.0123, 0.0149] | 0.2603 [0.2592, 0.2612] | 0.0477 [0.0352, 0.06] | 0.094 [0.0734, 0.1139] | 0.0614 [0.0469, 0.0759] | 0.0157 [0.0156, 0.0158] | 0.2617 [0.2616, 0.2619] |
| oracle-token B512 (probe) | 100.0 [100.0, 100.0] | 0.9797 [0.9681, 0.9891] | 0.9847 [0.9761, 0.9919] | 0.1134 [0.0894, 0.136] |  |  |  | 0.9436 [0.9358, 0.9517] |
| RocketKV-score B512 P16 G1 eval path (probe) | 95.8333 [87.5, 100.0] | 0.7881 [0.7057, 0.8551] | 0.8411 [0.7793, 0.8913] | 0.1052 [0.0821, 0.1264] | 0.6848 [0.548, 0.8074] | 0.6236 [0.4943, 0.7393] | 0.5225 [0.4913, 0.5503] | 0.7673 [0.7391, 0.7917] |
| ShadowKV-score B512 P16 G1 eval path (probe) | 98.9583 [96.875, 100.0] | 0.8609 [0.8267, 0.891] | 0.8957 [0.87, 0.9182] | 0.1099 [0.0863, 0.1316] | 0.7913 [0.6549, 0.9068] | 0.7641 [0.6246, 0.8817] | 0.5131 [0.4939, 0.533] | 0.8297 [0.8155, 0.8433] |
| Twilight-score B512 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9406 [0.9181, 0.959] | 0.9555 [0.9386, 0.9692] | 0.1111 [0.0872, 0.133] | 0.7091 [0.5775, 0.8223] | 0.6722 [0.5432, 0.7843] | 0.9018 [0.8961, 0.9078] | 0.8757 [0.8617, 0.8898] |
| StreamingLLM B1024 (probe) | 1.6667 [0.0, 5.0] | 0.0098 [0.0, 0.0294] | 0.2574 [0.25, 0.2721] | 0.0678 [0.0506, 0.0848] |  |  |  | 0.6068 [0.5783, 0.6328] |
| H2O B1024 evict at prompt end (probe) | 9.1667 [1.6667, 18.3333] | 0.456 [0.4073, 0.5114] | 0.592 [0.5554, 0.6335] | 0.09 [0.0712, 0.1072] |  |  |  | 0.8243 [0.8044, 0.8449] |
| random-pages B1024 P16 G1 eval path (probe) | 0.0 [0.0, 0.0] | 0.0277 [0.0247, 0.0304] | 0.2708 [0.2685, 0.2728] | 0.0558 [0.0416, 0.0693] | 0.1782 [0.1405, 0.2146] | 0.1185 [0.0915, 0.1459] | 0.0314 [0.0313, 0.0316] | 0.2733 [0.273, 0.2735] |
| oracle-token B1024 (probe) | 100.0 [100.0, 100.0] | 0.9873 [0.9788, 0.9943] | 0.9905 [0.9841, 0.9957] | 0.1119 [0.0872, 0.1351] |  |  |  | 0.9647 [0.9597, 0.97] |
| RocketKV-score B1024 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9062 [0.8634, 0.9424] | 0.9296 [0.8975, 0.9568] | 0.1114 [0.0887, 0.1321] | 0.788 [0.6511, 0.904] | 0.7518 [0.6175, 0.8667] | 0.5558 [0.5335, 0.5764] | 0.8422 [0.8237, 0.8591] |
| ShadowKV-score B1024 P16 G1 eval path (probe) | 98.9583 [96.875, 100.0] | 0.9148 [0.8906, 0.9362] | 0.9361 [0.918, 0.9521] | 0.1073 [0.0831, 0.1295] | 0.8113 [0.6693, 0.9306] | 0.795 [0.6485, 0.9183] | 0.5202 [0.4976, 0.5444] | 0.8692 [0.8545, 0.8836] |
| Twilight-score B1024 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9695 [0.951, 0.9845] | 0.9771 [0.9633, 0.9884] | 0.115 [0.0899, 0.1384] | 0.7928 [0.6555, 0.909] | 0.7666 [0.6302, 0.8828] | 0.9131 [0.9084, 0.9177] | 0.9137 [0.9015, 0.9255] |
| StreamingLLM B2048 (probe) | 11.6667 [1.6667, 24.1667] | 0.0992 [0.0136, 0.2072] | 0.3244 [0.2602, 0.4054] | 0.0722 [0.0543, 0.0899] |  |  |  | 0.6182 [0.5971, 0.6378] |
| H2O B2048 evict at prompt end (probe) | 13.3333 [2.5, 26.6667] | 0.4893 [0.4348, 0.5488] | 0.617 [0.5761, 0.6616] | 0.0918 [0.0725, 0.1095] |  |  |  | 0.8485 [0.8271, 0.8702] |
| random-pages B2048 P16 G1 eval path (probe) | 0.0 [0.0, 0.0] | 0.0584 [0.0538, 0.062] | 0.2938 [0.2903, 0.2965] | 0.0659 [0.0493, 0.0813] | 0.3192 [0.2557, 0.3799] | 0.221 [0.1727, 0.2692] | 0.0629 [0.0627, 0.0631] | 0.297 [0.2967, 0.2974] |
| oracle-token B2048 (probe) | 100.0 [100.0, 100.0] | 0.993 [0.9869, 0.9974] | 0.9947 [0.9902, 0.9981] | 0.116 [0.0928, 0.1376] |  |  |  | 0.9773 [0.9738, 0.981] |
| RocketKV-score B2048 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9541 [0.9255, 0.9771] | 0.9656 [0.9442, 0.9828] | 0.1149 [0.0914, 0.1361] | 0.839 [0.7081, 0.9485] | 0.8171 [0.6836, 0.9264] | 0.5715 [0.5529, 0.5893] | 0.8867 [0.8699, 0.9015] |
| ShadowKV-score B2048 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9539 [0.9386, 0.9677] | 0.9654 [0.954, 0.9758] | 0.1108 [0.0855, 0.1342] | 0.8443 [0.7132, 0.9524] | 0.8278 [0.6922, 0.9426] | 0.5498 [0.5274, 0.571] | 0.9043 [0.8926, 0.9156] |
| Twilight-score B2048 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.981 [0.9673, 0.9922] | 0.9858 [0.9755, 0.9942] | 0.1137 [0.0892, 0.1365] | 0.836 [0.7051, 0.9473] | 0.8126 [0.681, 0.9246] | 0.9167 [0.9134, 0.9201] | 0.9383 [0.9281, 0.9484] |
| StreamingLLM B4096 (probe) | 21.0417 [7.7083, 36.25] | 0.1975 [0.0719, 0.3434] | 0.3981 [0.3039, 0.5075] | 0.0714 [0.0527, 0.0902] |  |  |  | 0.6604 [0.6326, 0.6846] |
| H2O B4096 evict at prompt end (probe) | 20.0 [4.1667, 36.6667] | 0.5798 [0.5054, 0.6631] | 0.6849 [0.6291, 0.7473] | 0.0966 [0.0765, 0.1153] |  |  |  | 0.8826 [0.8638, 0.903] |
| random-pages B4096 P16 G1 eval path (probe) | 0.0 [0.0, 0.0] | 0.1248 [0.1205, 0.1292] | 0.3436 [0.3404, 0.3469] | 0.073 [0.0545, 0.0913] | 0.5229 [0.4329, 0.6096] | 0.3865 [0.3093, 0.4632] | 0.1258 [0.1254, 0.1262] | 0.3439 [0.3435, 0.3444] |
| oracle-token B4096 (probe) | 100.0 [100.0, 100.0] | 0.9964 [0.9927, 0.999] | 0.9973 [0.9945, 0.9992] | 0.1185 [0.0947, 0.1406] |  |  |  | 0.9878 [0.9859, 0.9897] |
| RocketKV-score B4096 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9819 [0.9686, 0.9926] | 0.9864 [0.9765, 0.9944] | 0.1154 [0.0917, 0.1371] | 0.8693 [0.7535, 0.9647] | 0.856 [0.7347, 0.9554] | 0.6091 [0.5952, 0.6224] | 0.9279 [0.9153, 0.9389] |
| ShadowKV-score B4096 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9751 [0.9643, 0.9846] | 0.9813 [0.9732, 0.9884] | 0.11 [0.0854, 0.1328] | 0.8788 [0.765, 0.9699] | 0.8662 [0.744, 0.9634] | 0.601 [0.5813, 0.6182] | 0.9319 [0.9232, 0.9405] |
| Twilight-score B4096 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9891 [0.9802, 0.9963] | 0.9918 [0.9852, 0.9972] | 0.1153 [0.0915, 0.1374] | 0.8836 [0.7755, 0.969] | 0.8677 [0.7545, 0.9604] | 0.924 [0.922, 0.9262] | 0.9625 [0.9559, 0.9688] |
| SnapKV B512 evict at prompt end (probe) | 77.2917 [63.9583, 88.75] | 0.8694 [0.8147, 0.9175] | 0.9021 [0.861, 0.9381] | 0.112 [0.0891, 0.133] |  |  |  | 0.8916 [0.8755, 0.9066] |
| oracle-page B512 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9409 [0.9182, 0.9594] | 0.9557 [0.9386, 0.9695] | 0.1117 [0.0875, 0.1341] | 0.711 [0.5797, 0.8245] | 0.6731 [0.5442, 0.7851] | 1.0 [1.0, 1.0] | 0.8786 [0.8648, 0.8923] |
| SnapKV B2048 evict at prompt end (probe) | 100.0 [100.0, 100.0] | 0.9698 [0.9431, 0.9907] | 0.9774 [0.9573, 0.9931] | 0.1144 [0.0896, 0.1374] |  |  |  | 0.9297 [0.9156, 0.9437] |
| oracle-page B2048 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9816 [0.9683, 0.9924] | 0.9862 [0.9762, 0.9943] | 0.1145 [0.0904, 0.1369] | 0.8383 [0.7095, 0.9475] | 0.8158 [0.6861, 0.9262] | 1.0 [1.0, 1.0] | 0.9377 [0.9276, 0.948] |
| SnapKV B4096 evict at prompt end (probe) | 100.0 [100.0, 100.0] | 0.9857 [0.9715, 0.9967] | 0.9893 [0.9786, 0.9975] | 0.1147 [0.0898, 0.1376] |  |  |  | 0.9432 [0.9308, 0.9559] |
| oracle-page B4096 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9906 [0.9832, 0.9968] | 0.9929 [0.9874, 0.9976] | 0.1141 [0.0906, 0.1357] | 0.8798 [0.7673, 0.9682] | 0.8642 [0.7468, 0.9589] | 1.0 [1.0, 1.0] | 0.9628 [0.9562, 0.9691] |
| SnapKV B1024 evict at prompt end (probe) | 89.5833 [77.0833, 98.9583] | 0.9432 [0.9007, 0.9762] | 0.9574 [0.9255, 0.9822] | 0.1179 [0.0925, 0.1416] |  |  |  | 0.912 [0.8963, 0.9275] |
| oracle-page B1024 P16 G1 eval path (probe) | 100.0 [100.0, 100.0] | 0.9693 [0.9516, 0.9839] | 0.977 [0.9637, 0.988] | 0.1126 [0.0879, 0.136] | 0.7862 [0.6506, 0.9022] | 0.7583 [0.6237, 0.8755] | 1.0 [1.0, 1.0] | 0.9107 [0.8977, 0.9238] |

#### Table 4.13.2. T2: needle kept by full-attention layer

**What it shows:** rows are the config; the columns are L3, L7, L11, L15, L19, L23, L27, L31.

| config | L3 | L7 | L11 | L15 | L19 | L23 | L27 | L31 |
|---|---|---|---|---|---|---|---|---|
| dense | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| Quest B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.877 | 0.8793 | 0.9178 | 0.9432 | 0.8828 | 0.8151 |
| StreamingLLM B512 (probe) | 1.0 | 1.0 | 0.001 | 0.0007 | 0.0003 | 0.0003 | 0.0004 | 0.0005 |
| H2O B512 evict at prompt end (probe) | 1.0 | 1.0 | 0.4858 | 0.4912 | 0.382 | 0.3805 | 0.4455 | 0.472 |
| random-pages B512 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.0161 | 0.0129 | 0.0119 | 0.0143 | 0.0146 | 0.0126 |
| oracle-token B512 (probe) | 1.0 | 1.0 | 0.9721 | 0.9896 | 0.9918 | 0.9938 | 0.9795 | 0.9512 |
| RocketKV-score B512 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.7324 | 0.7953 | 0.8516 | 0.8751 | 0.7599 | 0.7146 |
| ShadowKV-score B512 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.8242 | 0.8812 | 0.9087 | 0.9201 | 0.8498 | 0.7813 |
| Twilight-score B512 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9386 | 0.9568 | 0.9682 | 0.9687 | 0.9149 | 0.8964 |
| StreamingLLM B1024 (probe) | 1.0 | 1.0 | 0.0116 | 0.0096 | 0.0093 | 0.0111 | 0.0089 | 0.0084 |
| H2O B1024 evict at prompt end (probe) | 1.0 | 1.0 | 0.5238 | 0.5189 | 0.3888 | 0.3877 | 0.4425 | 0.4746 |
| random-pages B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.0315 | 0.026 | 0.0284 | 0.0272 | 0.0264 | 0.0269 |
| oracle-token B1024 (probe) | 1.0 | 1.0 | 0.9827 | 0.9948 | 0.9981 | 0.9974 | 0.9905 | 0.9606 |
| RocketKV-score B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.8796 | 0.9119 | 0.9435 | 0.9638 | 0.9005 | 0.8377 |
| ShadowKV-score B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.8834 | 0.9292 | 0.9484 | 0.9553 | 0.9155 | 0.8569 |
| Twilight-score B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9609 | 0.9775 | 0.9799 | 0.9903 | 0.9672 | 0.9412 |
| StreamingLLM B2048 (probe) | 1.0 | 1.0 | 0.099 | 0.1008 | 0.0884 | 0.0994 | 0.0994 | 0.1079 |
| H2O B2048 evict at prompt end (probe) | 1.0 | 1.0 | 0.5869 | 0.5596 | 0.432 | 0.4085 | 0.4557 | 0.4932 |
| random-pages B2048 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.0638 | 0.0565 | 0.0532 | 0.0577 | 0.0589 | 0.0602 |
| oracle-token B2048 (probe) | 1.0 | 1.0 | 0.9906 | 0.9985 | 0.9993 | 0.9986 | 0.9947 | 0.9759 |
| RocketKV-score B2048 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9475 | 0.9544 | 0.9714 | 0.9867 | 0.9561 | 0.9085 |
| ShadowKV-score B2048 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9283 | 0.9647 | 0.9737 | 0.9767 | 0.9562 | 0.9241 |
| Twilight-score B2048 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9733 | 0.9849 | 0.9938 | 0.9957 | 0.9802 | 0.9582 |
| StreamingLLM B4096 (probe) | 1.0 | 1.0 | 0.1974 | 0.1987 | 0.1877 | 0.1976 | 0.1978 | 0.2057 |
| H2O B4096 evict at prompt end (probe) | 1.0 | 1.0 | 0.6795 | 0.656 | 0.5387 | 0.486 | 0.5282 | 0.5906 |
| random-pages B4096 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.1299 | 0.1234 | 0.1159 | 0.1229 | 0.1315 | 0.1251 |
| oracle-token B4096 (probe) | 1.0 | 1.0 | 0.9962 | 0.9988 | 0.9999 | 0.9995 | 0.9971 | 0.9869 |
| RocketKV-score B4096 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9769 | 0.983 | 0.991 | 0.9964 | 0.9803 | 0.9636 |
| ShadowKV-score B4096 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9603 | 0.9843 | 0.9878 | 0.9888 | 0.9766 | 0.9528 |
| Twilight-score B4096 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9824 | 0.996 | 0.9948 | 0.9982 | 0.9909 | 0.9723 |
| SnapKV B512 evict at prompt end (probe) | 1.0 | 1.0 | 0.9516 | 0.954 | 0.8786 | 0.8117 | 0.7597 | 0.861 |
| oracle-page B512 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9388 | 0.9581 | 0.9688 | 0.9688 | 0.9151 | 0.8957 |
| SnapKV B2048 evict at prompt end (probe) | 1.0 | 1.0 | 0.9797 | 0.9976 | 0.9539 | 0.9742 | 0.9469 | 0.9668 |
| oracle-page B2048 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9733 | 0.9838 | 0.9937 | 0.9958 | 0.9838 | 0.9591 |
| SnapKV B4096 evict at prompt end (probe) | 1.0 | 1.0 | 0.9841 | 0.9992 | 0.9859 | 0.9958 | 0.9782 | 0.9708 |
| oracle-page B4096 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9845 | 0.9952 | 0.9983 | 0.9987 | 0.9926 | 0.9743 |
| SnapKV B1024 evict at prompt end (probe) | 1.0 | 1.0 | 0.9754 | 0.9858 | 0.9356 | 0.9247 | 0.8976 | 0.94 |
| oracle-page B1024 P16 G1 eval path (probe) | 1.0 | 1.0 | 0.9624 | 0.9752 | 0.9806 | 0.9892 | 0.968 | 0.9405 |

#### Table 4.13.3. T3: needle kept by task (6 sparse layers)

**What it shows:** rows are the config; the columns are niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt.

| config | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt |
|---|---|---|---|---|---|
| dense | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| Quest B1024 P16 G1 eval path (probe) | 0.9369 | 0.7121 | 0.9464 | 0.9523 | 0.8805 |
| StreamingLLM B512 (probe) | 0.0 | 0.0 | 0.0 | 0.0 | 0.003 |
| H2O B512 evict at prompt end (probe) | 0.4204 | 0.5552 | 0.3683 | 0.3101 | 0.5895 |
| random-pages B512 P16 G1 eval path (probe) | 0.0146 | 0.0083 | 0.0152 | 0.0154 | 0.0155 |
| oracle-token B512 (probe) | 0.9936 | 0.9287 | 0.9927 | 0.9925 | 0.9937 |
| RocketKV-score B512 P16 G1 eval path (probe) | 0.8952 | 0.4541 | 0.8875 | 0.8754 | 0.8386 |
| ShadowKV-score B512 P16 G1 eval path (probe) | 0.9077 | 0.7414 | 0.9073 | 0.9083 | 0.8343 |
| Twilight-score B512 P16 G1 eval path (probe) | 0.9773 | 0.8517 | 0.9636 | 0.9594 | 0.9537 |
| StreamingLLM B1024 (probe) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0589 |
| H2O B1024 evict at prompt end (probe) | 0.4393 | 0.5621 | 0.373 | 0.3254 | 0.6115 |
| random-pages B1024 P16 G1 eval path (probe) | 0.0293 | 0.0161 | 0.0306 | 0.0313 | 0.0322 |
| oracle-token B1024 (probe) | 0.997 | 0.9496 | 0.9968 | 0.9972 | 0.9982 |
| RocketKV-score B1024 P16 G1 eval path (probe) | 0.9584 | 0.7247 | 0.9616 | 0.9601 | 0.9311 |
| ShadowKV-score B1024 P16 G1 eval path (probe) | 0.9425 | 0.8267 | 0.9423 | 0.9512 | 0.9104 |
| Twilight-score B1024 P16 G1 eval path (probe) | 0.9908 | 0.8931 | 0.9908 | 0.9903 | 0.9856 |
| StreamingLLM B2048 (probe) | 0.0 | 0.2 | 0.0 | 0.0 | 0.345 |
| H2O B2048 evict at prompt end (probe) | 0.475 | 0.5037 | 0.4165 | 0.3644 | 0.7363 |
| random-pages B2048 P16 G1 eval path (probe) | 0.0613 | 0.0422 | 0.0615 | 0.0631 | 0.0652 |
| oracle-token B2048 (probe) | 0.9992 | 0.9693 | 0.9987 | 0.9991 | 0.9997 |
| RocketKV-score B2048 P16 G1 eval path (probe) | 0.9828 | 0.8396 | 0.9875 | 0.9876 | 0.9776 |
| ShadowKV-score B2048 P16 G1 eval path (probe) | 0.9643 | 0.9046 | 0.9654 | 0.9771 | 0.9594 |
| Twilight-score B2048 P16 G1 eval path (probe) | 0.9973 | 0.9212 | 0.9966 | 0.9973 | 0.9956 |
| StreamingLLM B4096 (probe) | 0.2 | 0.4 | 0.0 | 0.0724 | 0.3443 |
| H2O B4096 evict at prompt end (probe) | 0.5247 | 0.6106 | 0.4615 | 0.442 | 0.9305 |
| random-pages B4096 P16 G1 eval path (probe) | 0.1264 | 0.1221 | 0.1237 | 0.1234 | 0.1293 |
| oracle-token B4096 (probe) | 0.9997 | 0.9838 | 0.9996 | 0.9997 | 1.0 |
| RocketKV-score B4096 P16 G1 eval path (probe) | 0.9945 | 0.9286 | 0.9961 | 0.9962 | 0.9971 |
| ShadowKV-score B4096 P16 G1 eval path (probe) | 0.9758 | 0.9429 | 0.9815 | 0.9905 | 0.9872 |
| Twilight-score B4096 P16 G1 eval path (probe) | 0.9995 | 0.9513 | 0.9989 | 0.9992 | 0.9985 |
| SnapKV B512 evict at prompt end (probe) | 0.9901 | 0.6793 | 0.8798 | 0.9509 | 0.8416 |
| oracle-page B512 P16 G1 eval path (probe) | 0.9763 | 0.8506 | 0.9644 | 0.961 | 0.9548 |
| SnapKV B2048 evict at prompt end (probe) | 0.998 | 0.8704 | 0.9949 | 0.9979 | 0.9926 |
| oracle-page B2048 P16 G1 eval path (probe) | 0.9972 | 0.9243 | 0.9964 | 0.9975 | 0.9952 |
| SnapKV B4096 evict at prompt end (probe) | 0.9991 | 0.9361 | 0.9973 | 0.9994 | 0.9992 |
| oracle-page B4096 P16 G1 eval path (probe) | 0.9996 | 0.9581 | 0.9989 | 0.9994 | 0.9985 |
| SnapKV B1024 evict at prompt end (probe) | 0.9965 | 0.7974 | 0.9725 | 0.9926 | 0.9603 |
| oracle-page B1024 P16 G1 eval path (probe) | 0.9897 | 0.8932 | 0.9905 | 0.9907 | 0.9858 |

#### Table 4.13.4. T4: topk_recall by layer (page methods)

**What it shows:** rows are the config; the columns are L3, L7, L11, L15, L19, L23, L27, L31.

| config | L3 | L7 | L11 | L15 | L19 | L23 | L27 | L31 |
|---|---|---|---|---|---|---|---|---|
| Quest B1024 P16 G1 eval path (probe) |  |  | 0.5564 | 0.5205 | 0.5173 | 0.4879 | 0.5178 | 0.4975 |
| random-pages B512 P16 G1 eval path (probe) |  |  | 0.0156 | 0.0157 | 0.0158 | 0.0157 | 0.0155 | 0.0157 |
| RocketKV-score B512 P16 G1 eval path (probe) |  |  | 0.5151 | 0.517 | 0.4921 | 0.5172 | 0.5651 | 0.5286 |
| ShadowKV-score B512 P16 G1 eval path (probe) |  |  | 0.5665 | 0.5396 | 0.5323 | 0.4802 | 0.4304 | 0.5297 |
| Twilight-score B512 P16 G1 eval path (probe) |  |  | 0.8784 | 0.8828 | 0.8886 | 0.9145 | 0.9282 | 0.9185 |
| random-pages B1024 P16 G1 eval path (probe) |  |  | 0.0317 | 0.0314 | 0.0312 | 0.0313 | 0.0314 | 0.0316 |
| RocketKV-score B1024 P16 G1 eval path (probe) |  |  | 0.5862 | 0.568 | 0.5601 | 0.5317 | 0.5537 | 0.535 |
| ShadowKV-score B1024 P16 G1 eval path (probe) |  |  | 0.5616 | 0.5314 | 0.5195 | 0.5047 | 0.4724 | 0.5314 |
| Twilight-score B1024 P16 G1 eval path (probe) |  |  | 0.8987 | 0.908 | 0.9071 | 0.9196 | 0.9273 | 0.9175 |
| random-pages B2048 P16 G1 eval path (probe) |  |  | 0.0629 | 0.0628 | 0.0629 | 0.0629 | 0.0631 | 0.063 |
| RocketKV-score B2048 P16 G1 eval path (probe) |  |  | 0.6081 | 0.5917 | 0.5916 | 0.5454 | 0.5463 | 0.546 |
| ShadowKV-score B2048 P16 G1 eval path (probe) |  |  | 0.5733 | 0.5566 | 0.5546 | 0.5458 | 0.5188 | 0.5498 |
| Twilight-score B2048 P16 G1 eval path (probe) |  |  | 0.9096 | 0.9182 | 0.9195 | 0.9184 | 0.9205 | 0.914 |
| random-pages B4096 P16 G1 eval path (probe) |  |  | 0.1258 | 0.1258 | 0.1257 | 0.1257 | 0.1259 | 0.1259 |
| RocketKV-score B4096 P16 G1 eval path (probe) |  |  | 0.6438 | 0.6334 | 0.6325 | 0.5905 | 0.575 | 0.5797 |
| ShadowKV-score B4096 P16 G1 eval path (probe) |  |  | 0.6172 | 0.6047 | 0.6108 | 0.602 | 0.5758 | 0.5952 |
| Twilight-score B4096 P16 G1 eval path (probe) |  |  | 0.9212 | 0.928 | 0.9302 | 0.9246 | 0.9228 | 0.917 |
| oracle-page B512 P16 G1 eval path (probe) |  |  | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| oracle-page B2048 P16 G1 eval path (probe) |  |  | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| oracle-page B4096 P16 G1 eval path (probe) |  |  | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| oracle-page B1024 P16 G1 eval path (probe) |  |  | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

### Experiment 4.14. Quest's bound slack per layer on Qwen3.5-9B, chat prompt: 16-token pages at 1,024 tokens against 64-token pages at 4,096 tokens (64 pages each), 40 items

#### Table 4.14.1. Data

Note from the read: - **Which layers count:** the 9B's logged full-attention layers are 3, 7, 11, …, 31. Layers 3 and 7 are nd2-dense (mass 1.0, no bound), so the comparison uses layers 11–31.

**What it shows:** rows are the layer; the columns are slack P16 → P64 (Δ [95% CI]), rho P16 → P64, top10 P16 → P64, mass_sel P16 → P64.

| layer | slack P16 → P64 (Δ [95% CI]) | rho P16 → P64 | top10 P16 → P64 | mass_sel P16 → P64 |
|---|---|---|---|---|
| 11 | 353 → 498 (+144 [+142, +146]) | 0.71 → 0.64 | 0.75 → 0.75 | 0.63 → 0.66 |
| 15 | 355 → 504 (+149 [+145, +152]) | 0.71 → 0.62 | 0.68 → 0.71 | 0.56 → 0.62 |
| 19 | 373 → 532 (+159 [+154, +165]) | 0.72 → 0.60 | 0.61 → 0.67 | 0.52 → 0.60 |
| 23 | 368 → 520 (+152 [+145, +157]) | 0.68 → 0.56 | 0.60 → 0.66 | 0.47 → 0.56 |
| 27 | 355 → 495 (+141 [+136, +146]) | 0.67 → 0.59 | 0.74 → 0.76 | 0.57 → 0.65 |
| 31 | 345 → 475 (+130 [+127, +134]) | 0.68 → 0.57 | 0.74 → 0.76 | 0.59 → 0.66 |

### Experiment 4.15. Quest at 1,024 tokens on Qwen3.5-9B as the context grows (32K, 64K, 128K), raw prompt, 360 items per context

#### Table 4.15.1. Table 1. Accuracy, RULER-9 pooled %, n = 360 per cell, Qwen3.5-9B

**What it shows:** rows are the context; the columns are layout, dense, Quest B1024, B/T, Quest - dense, pp [95% CI] (paired), think-first % dense / Quest, hit_cap % dense / Quest.

| context | layout | dense | Quest B1024 | B/T | Quest - dense, pp [95% CI] (paired) | think-first % dense / Quest | hit_cap % dense / Quest |
|---|---|---|---|---|---|---|---|
| 32K (the 9B raw-prompt run rows) | 1 GPU | 94.4 | 88.8 | 1/32 | -5.6 [-8.0, -3.1] | 1.1 / 0.8 | 66.7 / 69.7 |
| 64K | 1 GPU | 94.4 | 79.2 | 1/64 | -15.3 [-18.5, -12.1] | 0.3 / 0.3 | 65.3 / 79.4 |
| 128K | 2-GPU layer split | 93.0 | 71.5 | 1/128 | -21.5 [-24.6, -18.5] | 0.3 / 0.0 | 72.2 / 79.2 |

#### Table 4.15.2. Cross-context changes (unpaired; second side default_rng(1))

**What it shows:** rows are the contrast; the columns are Quest loss change, pp [95% CI], dense change, pp [95% CI].

| contrast | Quest loss change, pp [95% CI] | dense change, pp [95% CI] |
|---|---|---|
| 64K - 32K | -9.7 [-13.7, -5.7] | +0.1 [-2.8, +3.1] |
| 128K - 64K | -6.2 [-10.7, -1.8] | -1.4 [-4.4, +1.6] |
| 128K - 32K | -15.9 [-19.9, -12.1] | -1.4 [-4.3, +1.7] |

#### Table 4.15.3. Table 2. Quest B1024 - dense per task, pp (40 items per task)

**What it shows:** rows are the task; the columns are 32K, 64K, 128K, 128K Quest acc, 128K dense acc.

| task | 32K | 64K | 128K | 128K Quest acc | 128K dense acc |
|---|---|---|---|---|---|
| niah_single_2 | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| niah_multikey_2 | -12.5 | -57.5 | -75.0 | 25.0 | 100.0 |
| niah_multivalue | 0.0 | 0.0 | 0.0 | 100.0 | 100.0 |
| niah_multiquery | +2.5 | -2.5 | 0.0 | 100.0 | 100.0 |
| vt | -0.5 | -1.5 | 0.0 | 100.0 | 100.0 |
| cwe | -31.2 | -38.5 | -61.0 | 38.5 | 99.5 |
| fwe | -0.8 | -7.5 | -10.0 | 87.5 | 97.5 |
| qa_1 | -2.5 | -12.5 | -35.0 | 47.5 | 82.5 |
| qa_2 | -5.0 | -17.5 | -12.5 | 45.0 | 57.5 |

### Experiment 4.16. Quest at a budget that grows with the context (B = T/32) on Qwen3.5-9B at 32K, 64K and 128K, 360 items per context

#### Table 4.16.1. - **Matched B/T = 1/32 on Qwen3.5-9B** (RULER-9, n = 360 per context, raw prompt, one-pass prefill)

**What it shows:** rows are the cell; the columns are Quest - dense.

| cell | Quest - dense |
|---|---|
| 32K B1024 | -5.6 [-8.0, -3.1] |
| 64K B2048 | -5.0 [-7.3, -2.9] |
| 128K B4096 | **-4.9 [-7.3, -2.7]** |

### Experiment 4.17. Every method at 1,024 and 2,048 tokens on Qwen3.5-9B at 64K, against 32K, 360 items

#### Table 4.17.1. Gap to in-run dense at 64K, with the 32K gap at the same budget and at the same budget fraction

Note from the read: In-run dense 64K 94.4 [92.2, 96.4]; 32K 94.4 [92.1, 96.4]. Same fraction means B/T: 64K B1024 matches 32K B512, and 64K B2048 matches 32K B1024.

**What it shows:** rows are the method; the columns are 64K acc B1024, 64K gap B1024, 32K gap B1024, growth, same B, 32K gap B512, growth, same fraction, 64K acc B2048, 64K gap B2048, 32K gap B2048, growth, same B, growth, same fraction (32K B1024).

| method | 64K acc B1024 | 64K gap B1024 | 32K gap B1024 | growth, same B | 32K gap B512 | growth, same fraction | 64K acc B2048 | 64K gap B2048 | 32K gap B2048 | growth, same B | growth, same fraction (32K B1024) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| oracle-page | 92.5 [90.2, 94.8] | -1.9 [-3.6, -0.3] | -0.5 [-2.1, +1.1] | -1.4 [-3.7, +1.0] | -1.3 [-3.2, +0.7] | -0.6 [-3.1, +2.0] | 93.3 [91.0, 95.5] | -1.2 [-2.6, +0.3] | +0.6 [-0.6, +1.9] | -1.8 [-3.8, +0.0] | -0.6 [-2.8, +1.5] |
| Oracle-token | 94.3 [92.1, 96.3] | -0.2 [-1.5, +1.1] | +0.8 [+0.0, +1.9] | -1.0 [-2.7, +0.6] | +0.8 [-0.3, +1.9] | -1.0 [-2.8, +0.7] | 95.0 [93.1, 96.9] | +0.6 [-0.6, +1.7] | +0.6 [-0.6, +1.7] | +0.0 [-1.4, +1.7] | -0.3 [-1.7, +1.1] |
| Twilight-score | 93.0 [90.7, 95.2] | -1.4 [-3.1, +0.3] | -0.3 [-2.0, +1.4] | -1.2 [-3.6, +1.3] | -0.8 [-2.5, +1.0] | -0.7 [-3.1, +1.8] | 93.4 [91.2, 95.6] | -1.0 [-2.4, +0.3] | +0.8 [-0.2, +1.9] | -1.8 [-3.6, -0.1] | -0.8 [-3.0, +1.4] |
| ShadowKV-score | 92.9 [90.5, 95.0] | -1.6 [-3.1, -0.0] | -1.0 [-2.4, +0.2] | -0.5 [-2.6, +1.5] | -2.5 [-4.1, -0.9] | +0.9 [-1.4, +3.2] | 93.4 [91.2, 95.5] | -1.0 [-2.5, +0.5] | +0.4 [-0.5, +1.5] | -1.4 [-3.2, +0.3] | +0.0 [-1.9, +2.1] |
| RocketKV-score | 82.2 [79.2, 85.1] | -12.2 [-15.0, -9.4] | -1.4 [-3.4, +0.5] | -10.8 [-14.2, -7.4] | -8.9 [-11.7, -6.1] | -3.3 [-7.2, +0.5] | 92.0 [89.4, 94.5] | -2.4 [-4.4, -0.7] | +0.5 [-0.8, +1.9] | -3.0 [-5.3, -0.7] | -1.0 [-3.7, +1.7] |
| SnapKV | 81.3 [78.5, 83.9] | -13.2 [-15.4, -11.0] | -9.3 [-11.4, -7.2] | -3.9 [-7.0, -0.9] | -23.0 [-25.5, -20.5] | +9.8 [+6.5, +13.2] | 87.5 [85.0, 89.9] | -6.9 [-8.8, -5.1] | -3.4 [-4.7, -2.1] | -3.5 [-5.8, -1.3] | +2.4 [-0.4, +5.2] |
| H2O | 25.7 [22.9, 28.4] | -68.8 [-71.6, -66.0] | -63.0 [-65.9, -60.1] | -5.8 [-9.8, -1.8] | -71.4 [-74.3, -68.6] | +2.7 [-1.4, +6.7] | 33.7 [30.9, 36.5] | -60.8 [-63.7, -57.9] | -55.2 [-58.0, -52.5] | -5.6 [-9.6, -1.5] | +2.3 [-1.9, +6.4] |
| StreamingLLM | 15.8 [13.7, 17.9] | -78.7 [-81.2, -76.2] | -76.9 [-79.9, -73.8] | -1.8 [-5.8, +2.2] | -81.6 [-84.5, -78.6] | +2.9 [-1.0, +6.9] | 19.5 [17.2, 21.9] | -75.0 [-77.7, -72.2] | -69.6 [-73.1, -66.1] | -5.3 [-9.7, -1.0] | +1.9 [-2.3, +6.0] |
| Random | 13.0 [11.5, 14.7] | -81.4 [-83.8, -78.9] | -81.0 [-83.5, -78.5] | -0.4 [-4.0, +3.1] | -82.1 [-84.5, -79.7] | +0.7 [-2.7, +4.1] | 13.6 [11.9, 15.4] | -80.8 [-83.3, -78.2] | -77.9 [-80.4, -75.2] | -3.0 [-6.6, +0.8] | +0.2 [-3.4, +3.8] |
| Quest | 79.2 [75.9, 82.3] | -15.3 [-18.5, -12.2] | -5.4 [-7.9, -3.1] | -9.9 [-13.8, -5.9] | not run | not measured | - | not run | not run | - | - |

#### Table 4.17.2. Knee, plateau, divergence at 64K

Note from the read: Only B1024 and B2048 ran at 64K, so the knee is read as the paired B1024-to-B2048 step. Match budget uses the rule of the 9B 32K run: the upper end of the gap interval is at least 0 at every B at or above it.

**What it shows:** rows are the method; the columns are match budget (of 1024, 2048), paired step B1024 to B2048, step interval excludes 0.

| method | match budget (of 1024, 2048) | paired step B1024 to B2048 | step interval excludes 0 |
|---|---|---|---|
| oracle-page | B2048 | +0.8 [-0.1, +1.6] | no |
| Oracle-token | B1024 | +0.7 [+0.1, +1.6] | yes |
| Twilight-score | B1024 | +0.4 [-1.0, +1.8] | no |
| ShadowKV-score | B1024 | +0.6 [-0.1, +1.4] | no |
| RocketKV-score | not by B2048 | +9.8 [+7.2, +12.4] | yes |
| SnapKV | not by B2048 | +6.3 [+4.3, +8.2] | yes |
| H2O | not by B2048 | +8.0 [+6.1, +9.9] | yes |
| StreamingLLM | not by B2048 | +3.7 [+2.5, +5.0] | yes |
| Random | not by B2048 | +0.6 [-0.7, +1.9] | no |

#### Table 4.17.3. Per-task gap at B1024, 64K (32K Quest row for comparison)

**What it shows:** rows are the method; the columns are niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt, cwe, fwe, qa_1, qa_2, range.

| method | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt | cwe | fwe | qa_1 | qa_2 | range |
|---|---|---|---|---|---|---|---|---|---|---|
| Quest 64K | +0.0 | -57.5 | +0.0 | -2.5 | -1.5 | -38.5 | -7.5 | -12.5 | -17.5 | 57.5 |
| Quest 32K | +0.0 | -12.5 | +0.0 | +2.5 | -0.5 | -30.0 | -0.8 | -2.5 | -5.0 | 32.5 |
| RocketKV-score 64K | +0.0 | -70.0 | +0.0 | -5.0 | +0.0 | -11.5 | -8.3 | +0.0 | -15.0 | 70.0 |
| SnapKV 64K | +0.0 | -15.0 | -13.1 | -4.4 | +0.0 | -68.8 | -17.5 | +0.0 | +0.0 | 68.8 |
| ShadowKV-score 64K | +0.0 | -2.5 | +0.0 | -2.5 | +0.0 | -14.2 | -5.0 | +7.5 | +2.5 | 21.7 |
| Twilight-score 64K | +0.0 | +0.0 | +0.0 | -3.1 | +0.0 | -9.0 | -5.8 | +5.0 | +0.0 | 14.0 |
| oracle-page 64K | +0.0 | +0.0 | +0.0 | -3.1 | +0.0 | -9.2 | -5.0 | +2.5 | -2.5 | 11.7 |

#### Table 4.17.4. One-factor contrasts at 64K B1024 (paired), and their growth from 32K (unpaired)

**What it shows:** rows are the contrast; the columns are 64K pp [95%], 32K pp, growth 64K minus 32K [95%].

| contrast | 64K pp [95%] | 32K pp | growth 64K minus 32K [95%] |
|---|---|---|---|
| oracle-page B1024 - Quest B1024 (scorer swap: same P16, B1024, dense layers 0-1) | +13.3 [+10.2, +16.5] | +4.9 [+2.3, +7.5] | +8.5 [+4.4, +12.5] |
| Oracle-token B1024 - oracle-page B1024 (page granularity at the oracle) | +1.7 [+0.5, +3.1] | +1.4 [-0.3, +3.0] | +0.4 [-1.8, +2.5] |
| Twilight-score B1024 - Quest B1024 | +13.8 [+10.8, +17.0] | +5.2 [+2.5, +7.8] | +8.7 [+4.6, +12.7] |
| ShadowKV-score B1024 - Quest B1024 | +13.7 [+10.4, +17.0] | +4.4 [+1.9, +7.0] | +9.3 [+5.2, +13.5] |
| RocketKV-score B1024 - Quest B1024 | +3.1 [+0.3, +5.9] | +4.0 [+1.6, +6.4] | -0.9 [-4.6, +2.7] |
| SnapKV B1024 - Quest B1024 | +2.1 [-1.4, +5.7] | -3.9 [-7.0, -0.7] | +5.9 [+1.2, +10.7] |

#### Table 4.17.5. Table 1: score x100 [item-bootstrap 95% CI, n]; ALL = all items, POOLED = equal-weight task means (panel items excluded)

**What it shows:** rows are the config; the columns are ALL, POOLED, rows.

| config | ALL | POOLED | rows |
|---|---|---|---|
| dense | [94.4, 91.9, 96.7, 360] | [94.4, 92.2, 96.4, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| Quest B1024 P16 G1 eval path | [79.2, 75.1, 83.0, 360] | [79.2, 75.9, 82.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| StreamingLLM B1024 | [15.8, 12.7, 19.1, 360] | [15.8, 13.7, 17.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| H2O B1024 evict at prompt end | [25.7, 21.8, 29.6, 360] | [25.7, 22.9, 28.4, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| random-pages B1024 P16 G1 eval path | [13.0, 10.2, 16.1, 360] | [13.0, 11.5, 14.7, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| oracle-token B1024 | [94.3, 91.8, 96.5, 360] | [94.3, 92.1, 96.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| RocketKV-score B1024 P16 G1 eval path | [82.2, 78.3, 85.9, 360] | [82.2, 79.2, 85.1, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| ShadowKV-score B1024 P16 G1 eval path | [92.9, 90.3, 95.2, 360] | [92.9, 90.5, 95.0, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| Twilight-score B1024 P16 G1 eval path | [93.0, 90.4, 95.4, 360] | [93.0, 90.7, 95.2, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| SnapKV B1024 evict at prompt end | [81.2, 77.8, 84.6, 360] | [81.3, 78.5, 83.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| oracle-page B1024 P16 G1 eval path | [92.5, 89.8, 94.9, 360] | [92.5, 90.2, 94.8, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| StreamingLLM B2048 | [19.5, 16.0, 23.1, 360] | [19.5, 17.2, 21.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| H2O B2048 evict at prompt end | [33.7, 29.4, 38.1, 360] | [33.7, 30.9, 36.5, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| random-pages B2048 P16 G1 eval path | [13.6, 10.8, 16.7, 360] | [13.6, 11.9, 15.4, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| oracle-token B2048 | [95.0, 92.5, 97.2, 360] | [95.0, 93.1, 96.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| RocketKV-score B2048 P16 G1 eval path | [92.0, 89.1, 94.6, 360] | [92.0, 89.4, 94.5, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| ShadowKV-score B2048 P16 G1 eval path | [93.4, 90.9, 95.7, 360] | [93.4, 91.2, 95.5, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| Twilight-score B2048 P16 G1 eval path | [93.4, 90.8, 95.8, 360] | [93.4, 91.2, 95.6, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| SnapKV B2048 evict at prompt end | [87.5, 84.5, 90.3, 360] | [87.5, 85.0, 89.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| oracle-page B2048 P16 G1 eval path | [93.3, 90.6, 95.7, 360] | [93.3, 91.0, 95.5, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |

#### Table 4.17.6. Table 2: contrasts, pp [95% CI, n], item-paired

**What it shows:** rows are the contrast; the columns are ALL, POOLED, rows.

| contrast | ALL | POOLED | rows |
|---|---|---|---|
| 9B 64K: Quest B1024 - dense | [-15.3, -19.1, -11.6, 360] | [-15.3, -18.5, -12.2, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: StreamingLLM B1024 - dense | [-78.7, -82.3, -74.9, 360] | [-78.7, -81.2, -76.2, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: H2O B1024 - dense | [-68.8, -72.9, -64.5, 360] | [-68.8, -71.6, -66.0, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Random B1024 - dense | [-81.4, -84.9, -77.7, 360] | [-81.4, -83.8, -78.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Oracle-token B1024 - dense | [-0.2, -1.6, 1.2, 360] | [-0.2, -1.5, 1.1, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: RocketKV-score B1024 - dense | [-12.2, -15.8, -8.8, 360] | [-12.2, -15.0, -9.4, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: ShadowKV-score B1024 - dense | [-1.6, -3.2, 0.1, 360] | [-1.6, -3.1, -0.0, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Twilight-score B1024 - dense | [-1.4, -3.2, 0.3, 360] | [-1.4, -3.1, 0.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: SnapKV B1024 - dense | [-13.2, -16.2, -10.2, 360] | [-13.2, -15.4, -11.0, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: oracle-page B1024 - dense | [-1.9, -3.6, -0.3, 360] | [-1.9, -3.6, -0.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: StreamingLLM B2048 - dense | [-75.0, -78.9, -70.9, 360] | [-75.0, -77.7, -72.2, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: H2O B2048 - dense | [-60.8, -65.4, -56.0, 360] | [-60.8, -63.7, -57.9, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Random B2048 - dense | [-80.8, -84.3, -77.2, 360] | [-80.8, -83.3, -78.2, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Oracle-token B2048 - dense | [0.6, -0.6, 1.7, 360] | [0.6, -0.6, 1.7, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: RocketKV-score B2048 - dense | [-2.4, -4.5, -0.6, 360] | [-2.4, -4.4, -0.7, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: ShadowKV-score B2048 - dense | [-1.0, -2.6, 0.6, 360] | [-1.0, -2.5, 0.5, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: Twilight-score B2048 - dense | [-1.0, -2.4, 0.3, 360] | [-1.0, -2.4, 0.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: SnapKV B2048 - dense | [-6.9, -9.2, -4.7, 360] | [-6.9, -8.8, -5.1, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |
| 9B 64K: oracle-page B2048 - dense | [-1.2, -2.6, 0.3, 360] | [-1.2, -2.6, 0.3, 360] | Qwen3.5-9B, the context run 64K items (RULER-9 x 40) |

### Experiment 4.18. Every method at 1,024 and 4,096 tokens on Qwen3.5-9B at 128K (Quest, the page scores, SnapKV, H2O, StreamingLLM and the references), raw prompt, 360 items

#### Table 4.18.1. Table 1: score x100 [item-bootstrap 95% CI, n]; ALL = all items, POOLED = equal-weight task means (panel items excluded)

**What it shows:** rows are the config; the columns are ALL, POOLED, rows.

| config | ALL | POOLED | rows |
|---|---|---|---|
| StreamingLLM B1024 | [13.8, 11.0, 16.8, 360] | [13.8, 11.8, 15.9, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| H2O B1024 evict at prompt end | [21.6, 18.2, 25.2, 360] | [21.6, 19.0, 24.3, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| random-pages B1024 P16 G1 eval path | [11.3, 8.6, 14.1, 360] | [11.3, 9.9, 12.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| oracle-token B1024 | [92.7, 89.9, 95.1, 360] | [92.7, 90.3, 94.9, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| RocketKV-score B1024 P16 G1 eval path | [75.8, 71.6, 80.0, 360] | [75.8, 72.6, 78.9, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| ShadowKV-score B1024 P16 G1 eval path | [88.0, 84.7, 90.9, 360] | [88.0, 85.4, 90.5, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| Twilight-score B1024 P16 G1 eval path | [91.3, 88.5, 93.9, 360] | [91.3, 88.9, 93.5, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| SnapKV B1024 evict at prompt end | [78.9, 75.2, 82.4, 360] | [78.9, 76.2, 81.5, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| oracle-page B1024 P16 G1 eval path | [90.8, 87.9, 93.5, 360] | [90.8, 88.4, 93.2, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| StreamingLLM B4096 | [20.9, 17.4, 24.6, 360] | [20.9, 18.8, 23.1, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| H2O B4096 evict at prompt end | [33.3, 29.0, 37.8, 360] | [33.3, 30.6, 36.0, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| random-pages B4096 P16 G1 eval path | [14.5, 11.5, 17.8, 360] | [14.5, 12.7, 16.4, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| oracle-token B4096 | [93.5, 90.8, 95.9, 360] | [93.5, 91.3, 95.6, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| RocketKV-score B4096 P16 G1 eval path | [91.4, 88.4, 94.0, 360] | [91.4, 88.9, 93.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| ShadowKV-score B4096 P16 G1 eval path | [90.3, 87.2, 93.1, 360] | [90.3, 87.8, 92.8, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| Twilight-score B4096 P16 G1 eval path | [92.6, 89.9, 95.1, 360] | [92.6, 90.4, 94.8, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| SnapKV B4096 evict at prompt end | [90.0, 87.1, 92.6, 360] | [90.0, 87.7, 92.2, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| oracle-page B4096 P16 G1 eval path | [92.9, 90.2, 95.4, 360] | [92.9, 90.7, 95.0, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |

#### Table 4.18.2. Table 2: contrasts, pp [95% CI, n], item-paired

**What it shows:** rows are the contrast; the columns are ALL, POOLED, rows.

| contrast | ALL | POOLED | rows |
|---|---|---|---|
| 9B 128K: StreamingLLM B1024 - dense | [-79.2, -82.9, -75.2, 360] | [-79.2, -81.9, -76.5, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: H2O B1024 - dense | [-71.4, -75.5, -67.3, 360] | [-71.4, -74.2, -68.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Random B1024 - dense | [-81.7, -85.3, -78.0, 360] | [-81.7, -84.1, -79.3, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Oracle-token B1024 - dense | [-0.3, -1.9, 1.2, 360] | [-0.3, -1.9, 1.2, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: RocketKV-score B1024 - dense | [-17.2, -21.1, -13.2, 360] | [-17.2, -20.3, -14.2, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: ShadowKV-score B1024 - dense | [-5.0, -7.6, -2.5, 360] | [-5.0, -7.2, -2.9, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Twilight-score B1024 - dense | [-1.7, -3.6, 0.2, 360] | [-1.7, -3.6, 0.1, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: SnapKV B1024 - dense | [-14.1, -17.3, -10.9, 360] | [-14.1, -16.4, -11.9, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: oracle-page B1024 - dense | [-2.2, -4.0, -0.4, 360] | [-2.2, -3.9, -0.5, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: StreamingLLM B4096 - dense | [-72.1, -76.2, -67.7, 360] | [-72.1, -74.7, -69.4, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: H2O B4096 - dense | [-59.7, -64.5, -54.9, 360] | [-59.7, -62.7, -56.8, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Random B4096 - dense | [-78.5, -82.4, -74.4, 360] | [-78.5, -81.2, -75.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Oracle-token B4096 - dense | [0.5, -0.6, 1.7, 360] | [0.5, -0.5, 1.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: RocketKV-score B4096 - dense | [-1.6, -3.5, 0.1, 360] | [-1.6, -3.4, 0.1, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: ShadowKV-score B4096 - dense | [-2.7, -4.5, -1.0, 360] | [-2.7, -4.4, -1.0, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: Twilight-score B4096 - dense | [-0.4, -1.8, 1.0, 360] | [-0.4, -1.8, 1.0, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: SnapKV B4096 - dense | [-3.0, -4.5, -1.5, 360] | [-3.0, -4.3, -1.7, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |
| 9B 128K: oracle-page B4096 - dense | [-0.1, -1.3, 1.2, 360] | [-0.1, -1.3, 1.2, 360] | Qwen3.5-9B, the context run 128K items (RULER-9 x 40), 2-GPU split |

### Experiment 4.19. Quest and oracle-page at 1,024 tokens on Llama-3.1-70B-Instruct, chat prompt, 32K and 128K

#### Table 4.19.1. Result: estimator loss (oracle-page minus Quest) and arm contrasts per family, item-pooled, 95% bootstrap

**What it shows:** rows are the context; the columns are family, n, dense, oracle-page, Quest, estimator loss [95%], Quest - dense [95%], oracle-page - dense [95%].

| context | family | n | dense | oracle-page | Quest | estimator loss [95%] | Quest - dense [95%] | oracle-page - dense [95%] |
|---|---|---|---|---|---|---|---|---|
| 32K | retrieval | 160 | 0.997 | 0.986 | 0.917 | +.069 [+.030, +.111] | -.080 [-.122, -.042] | -.011 [-.031, +.003] |
| 32K | qa | 80 | 0.675 | 0.700 | 0.550 | +.150 [+.050, +.250] | -.125 [-.225, -.025] | +.025 [-.037, +.100] |
| 32K | aggregation | 80 | 0.960 | 0.905 | 0.843 | +.062 [+.032, +.092] | -.117 [-.151, -.084] | -.055 [-.079, -.034] |
| 32K | tracking | 40 | 1.000 | 1.000 | 0.960 | +.040 [+.015, +.065] | -.040 [-.065, -.015] | +.000 [+.000, +.000] |
| 128K | retrieval | 160 | 0.766 | 0.570 | 0.389 | +.181 [+.123, +.237] | -.377 [-.441, -.316] | -.195 [-.253, -.142] |
| 128K | qa | 80 | 0.412 | 0.263 | 0.087 | +.175 [+.087, +.275] | -.325 [-.438, -.212] | -.150 [-.250, -.050] |
| 128K | aggregation | 80 | 0.423 | 0.362 | 0.327 | +.035 [+.005, +.066] | -.095 [-.135, -.057] | -.060 [-.101, -.022] |
| 128K | tracking | 40 | 0.435 | 0.615 | 0.090 | +.525 [+.410, +.630] | -.345 [-.470, -.225] | +.180 [+.050, +.310] |

#### Table 4.19.2. Pooled RULER-9 (equal-weight mean of the 9 task means, paired by item)

**What it shows:** rows are the context; the columns are Quest - dense, oracle-page - dense (budget alone), Quest - oracle-page (page selection).

| context | Quest - dense | oracle-page - dense (budget alone) | Quest - oracle-page (page selection) |
|---|---|---|---|
| 32K | -9.4 pp [-12.2, -6.7] | -1.2 pp [-3.0, +0.6] | -8.2 pp [-10.9, -5.5] |
| 128K | -29.9 pp [-33.9, -26.0] | -11.4 pp [-15.1, -7.8] | -18.6 pp [-22.0, -15.1] |

#### Table 4.19.3. Pooled absolute accuracy

**What it shows:** rows are the context; the columns are dense (pooled_dense_pct), oracle-page B1024, Quest B1024.

| context | dense (pooled_dense_pct) | oracle-page B1024 | Quest B1024 |
|---|---|---|---|
| 32K | 91.8% [89.4, 94.0] | 90.6% [88.2, 92.9] | 82.4% [79.4, 85.3] |
| 128K | 57.4% [54.2, 60.8] | 46.1% [43.0, 49.2] | 27.5% [24.9, 30.1] |

### Experiment 4.20. Llama-3.1-70B at 128K: Quest and oracle-page at 1,024 and 4,096 tokens

#### Table 4.20.1. Result (pooled RULER-9, equal-weight 9 tasks, paired by item, 95% bootstrap 10,000 draws rng 0)

**What it shows:** rows are the quantity; the columns are value.

| quantity | value |
|---|---|
| gap at B1024 (Quest - oracle-page) | -16.4 pp [-22.0, -10.8] |
| gap at B4096 (Quest - oracle-page) | -6.7 pp [-11.3, -2.2] |
| gap change (B4096 - B1024) | +9.7 pp [+3.9, +15.7] |
| Quest B4096 - B1024 | +17.8 pp [+11.7, +24.1] |
| oracle-page B4096 - B1024 | +8.1 pp [+3.8, +12.8] |
| Quest B1024 - dense / Quest B4096 - dense | -30.0 pp [-37.4, -22.8] / -12.2 pp [-18.6, -6.3] |
| oracle-page B1024 - dense / B4096 - dense | -13.6 pp [-19.9, -7.7] / -5.6 pp [-10.9, -0.3] |

### Experiment 4.21. Llama-3.1-70B at 32K: one-factor levers against Quest at 1,024 tokens (page size, dense layers, budget)

#### Table 4.21.1. Result: one-factor pairs (pooled RULER-9, paired by item)

**What it shows:** rows are the lever; the columns are contrast, pooled delta [95%], per family (item-pooled).

| lever | contrast | pooled delta [95%] | per family (item-pooled) |
|---|---|---|---|
| anchor | Quest B1024 - dense (chat) | -9.4 pp [-12.2, -6.6] | retrieval -.080 [-.122, -.044] (n 160); qa -.125 [-.225, -.025] (n 80); aggregation -.117 [-.151, -.084] (n 80); tracking -.040 [-.065, -.015] (n 40) |
| page size at fixed page count | b4096_p64 - Quest B1024 | -6.7 pp [-10.2, -3.3] | retrieval -.116 [-.172, -.061] (n 160); qa -.037 [-.138, +.062] (n 80); aggregation -.009 [-.050, +.031] (n 80); tracking -.050 [-.090, -.015] (n 40) |
| dense layers | nd7 - Quest B1024 | +2.5 pp [+0.2, +4.8] | retrieval +.027 [-.005, +.061] (n 160); qa +.075 [+.000, +.150] (n 80); aggregation -.008 [-.028, +.012] (n 80); tracking -.015 [-.055, +.020] (n 40) |
| KV precision, Quest | q1024_kv8 - Quest B1024 | -1.5 pp [-3.4, +0.5] | retrieval -.009 [-.041, +.022] (n 160); qa -.025 [-.087, +.037] (n 80); aggregation -.010 [-.025, +.004] (n 80); tracking -.025 [-.065, +.015] (n 40) |
| KV precision, dense | dense kv8 - dense | +0.6 pp [+0.0, +1.5] | retrieval +.002 [+.000, +.005] (n 160); qa +.025 [+.000, +.062] (n 80); aggregation +.000 [-.005, +.005] (n 80); tracking +.000 [+.000, +.000] (n 40) |
| prompt mode, dense | dense raw - chat | +0.3 pp [-1.3, +1.8] | retrieval -.003 [-.019, +.006] (n 160); qa +.025 [-.037, +.087] (n 80); aggregation -.007 [-.033, +.012] (n 80); tracking +.000 [+.000, +.000] (n 40) |
| prompt mode, Quest | Quest B1024 raw - chat | -0.6 pp [-3.8, +2.7] | retrieval -.009 [-.058, +.038] (n 160); qa -.013 [-.125, +.100] (n 80); aggregation -.011 [-.041, +.019] (n 80); tracking +.035 [+.010, +.065] (n 40) |
| prompt mode, Quest loss | Quest loss (quest - dense) raw minus chat | -0.8 pp [-4.2, +2.7] | retrieval -.006 [-.058, +.048] (n 160); qa -.037 [-.150, +.075] (n 80); aggregation -.004 [-.037, +.030] (n 80); tracking +.035 [+.010, +.065] (n 40) |

### Experiment 4.22. The Llama-3.1-8B grid: every method by budget on the 181-item scorer set (under 32K Llama tokens)

#### Table 4.22.1. Table 1: score x100 [item-bootstrap 95% CI, n]; ALL = all items, POOLED = equal-weight task means (panel items excluded)

**What it shows:** rows are the config; the columns are ALL, POOLED, rows.

| config | ALL | POOLED | rows |
|---|---|---|---|
| dense | [88.9, 84.5, 92.8, 181] | [89.0, 85.5, 92.4, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Quest B512 P16 G1 eval path | [61.2, 54.9, 67.5, 181] | [61.4, 56.9, 65.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-page B512 P16 G1 eval path | [78.6, 73.4, 83.5, 181] | [78.8, 74.5, 82.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-token B512 | [85.2, 80.5, 89.5, 181] | [85.3, 81.5, 89.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| random-pages B512 P16 G1 eval path | [1.2, 0.4, 2.2, 181] | [1.2, 0.5, 2.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| StreamingLLM B512 | [13.9, 9.5, 18.6, 181] | [14.0, 10.5, 17.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| SnapKV B512 evict at prompt end | [75.2, 69.6, 80.6, 181] | [75.6, 72.1, 79.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| H2O B512 evict at prompt end | [19.0, 14.4, 24.0, 181] | [19.1, 15.3, 23.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| RocketKV-score B512 P16 G1 eval path | [67.2, 61.1, 73.1, 181] | [67.4, 63.1, 71.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| ShadowKV-score B512 P16 G1 eval path | [27.1, 22.1, 32.4, 181] | [27.3, 23.9, 30.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Twilight-score B512 P16 G1 eval path | [80.3, 75.2, 85.0, 181] | [80.4, 76.2, 84.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Quest B1024 P16 G1 eval path | [72.2, 66.2, 78.0, 181] | [72.4, 67.8, 77.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-page B1024 P16 G1 eval path | [83.3, 78.5, 87.7, 181] | [83.4, 79.5, 87.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-token B1024 | [86.2, 81.6, 90.5, 181] | [86.3, 82.8, 90.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| random-pages B1024 P16 G1 eval path | [2.0, 0.9, 3.2, 181] | [2.0, 1.0, 3.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| StreamingLLM B1024 | [15.2, 10.4, 20.3, 181] | [15.2, 12.3, 18.4, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| SnapKV B1024 evict at prompt end | [79.4, 74.2, 84.5, 181] | [79.8, 76.2, 83.1, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| H2O B1024 evict at prompt end | [25.0, 19.8, 30.5, 181] | [25.0, 21.0, 29.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| RocketKV-score B1024 P16 G1 eval path | [76.5, 71.0, 81.9, 181] | [76.7, 72.4, 80.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| ShadowKV-score B1024 P16 G1 eval path | [35.9, 29.9, 42.1, 181] | [36.1, 32.3, 39.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Twilight-score B1024 P16 G1 eval path | [83.3, 78.5, 87.7, 181] | [83.4, 79.5, 87.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Quest B2048 P16 G1 eval path | [80.4, 75.2, 85.5, 181] | [80.7, 76.6, 84.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-page B2048 P16 G1 eval path | [85.2, 80.5, 89.5, 181] | [85.3, 81.4, 89.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-token B2048 | [88.1, 83.7, 92.2, 181] | [88.2, 84.8, 91.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| random-pages B2048 P16 G1 eval path | [1.9, 0.8, 3.2, 181] | [1.9, 1.0, 2.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| StreamingLLM B2048 | [22.2, 16.8, 28.1, 181] | [22.3, 18.3, 26.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| SnapKV B2048 evict at prompt end | [84.1, 79.5, 88.4, 181] | [84.4, 81.0, 87.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| H2O B2048 evict at prompt end | [30.9, 25.4, 36.8, 181] | [30.9, 26.8, 35.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| RocketKV-score B2048 P16 G1 eval path | [81.3, 76.0, 86.3, 181] | [81.5, 77.0, 85.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| ShadowKV-score B2048 P16 G1 eval path | [46.3, 39.8, 52.6, 181] | [46.5, 43.4, 49.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Twilight-score B2048 P16 G1 eval path | [85.5, 81.0, 89.7, 181] | [85.6, 81.9, 89.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Quest B4096 P16 G1 eval path | [84.2, 79.4, 88.9, 181] | [84.4, 80.4, 88.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-page B4096 P16 G1 eval path | [86.8, 82.2, 91.0, 181] | [86.9, 83.3, 90.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| oracle-token B4096 | [88.1, 83.7, 92.2, 181] | [88.3, 84.8, 91.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| random-pages B4096 P16 G1 eval path | [2.2, 1.0, 3.8, 181] | [2.2, 1.1, 3.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| StreamingLLM B4096 | [27.3, 21.6, 33.5, 181] | [27.5, 23.1, 32.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| SnapKV B4096 evict at prompt end | [85.3, 80.7, 89.6, 181] | [85.4, 81.8, 89.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| H2O B4096 evict at prompt end | [40.9, 34.5, 47.4, 181] | [40.8, 36.0, 45.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| RocketKV-score B4096 P16 G1 eval path | [83.1, 78.0, 87.9, 181] | [83.3, 79.4, 87.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| ShadowKV-score B4096 P16 G1 eval path | [55.7, 49.2, 62.0, 181] | [55.9, 52.6, 59.4, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Twilight-score B4096 P16 G1 eval path | [87.6, 83.3, 91.6, 181] | [87.7, 84.1, 91.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |

#### Table 4.22.2. Table 2: contrasts, pp [95% CI, n], item-paired

**What it shows:** rows are the contrast; the columns are ALL, POOLED, rows.

| contrast | ALL | POOLED | rows |
|---|---|---|---|
| Llama-3.1-8B (181-item scorer-set): Quest B512 - dense | [-27.7, -33.9, -21.8, 181] | [-27.5, -32.5, -22.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): oracle-page B512 - dense | [-10.2, -14.8, -5.8, 181] | [-10.2, -14.2, -6.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Oracle-token B512 - dense | [-3.7, -6.9, -0.7, 181] | [-3.7, -6.8, -0.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Random B512 - dense | [-87.7, -91.7, -83.3, 181] | [-87.8, -91.2, -84.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): StreamingLLM B512 - dense | [-75.0, -81.0, -68.6, 181] | [-75.0, -79.6, -70.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): SnapKV B512 - dense | [-13.7, -18.0, -9.6, 181] | [-13.4, -16.2, -10.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): H2O B512 - dense | [-69.8, -75.7, -63.7, 181] | [-69.9, -73.9, -65.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): RocketKV-score B512 - dense | [-21.7, -27.3, -16.3, 181] | [-21.6, -25.7, -17.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): ShadowKV-score B512 - dense | [-61.7, -67.3, -56.0, 181] | [-61.7, -66.4, -57.1, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Twilight-score B512 - dense | [-8.6, -13.3, -4.1, 181] | [-8.5, -12.8, -4.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Quest B1024 - dense | [-16.7, -22.1, -11.6, 181] | [-16.5, -21.2, -11.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): oracle-page B1024 - dense | [-5.6, -9.5, -1.8, 181] | [-5.6, -9.3, -1.9, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Oracle-token B1024 - dense | [-2.6, -5.3, -0.2, 181] | [-2.6, -5.1, -0.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Random B1024 - dense | [-86.9, -90.9, -82.6, 181] | [-87.0, -90.5, -83.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): StreamingLLM B1024 - dense | [-73.7, -79.8, -67.2, 181] | [-73.7, -77.8, -69.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): SnapKV B1024 - dense | [-9.4, -13.4, -5.5, 181] | [-9.2, -12.3, -6.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): H2O B1024 - dense | [-63.9, -70.1, -57.3, 181] | [-63.9, -68.2, -59.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): RocketKV-score B1024 - dense | [-12.4, -17.0, -7.8, 181] | [-12.3, -16.1, -8.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): ShadowKV-score B1024 - dense | [-53.0, -59.1, -46.8, 181] | [-52.9, -57.7, -48.1, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Twilight-score B1024 - dense | [-5.6, -9.5, -1.8, 181] | [-5.5, -9.2, -2.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Quest B2048 - dense | [-8.4, -12.6, -4.5, 181] | [-8.3, -12.1, -4.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): oracle-page B2048 - dense | [-3.6, -6.9, -0.6, 181] | [-3.7, -6.7, -0.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Oracle-token B2048 - dense | [-0.8, -2.7, 1.1, 181] | [-0.7, -2.7, 1.1, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Random B2048 - dense | [-87.0, -91.1, -82.5, 181] | [-87.1, -90.6, -83.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): StreamingLLM B2048 - dense | [-66.7, -73.1, -59.7, 181] | [-66.6, -71.4, -61.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): SnapKV B2048 - dense | [-4.8, -8.1, -1.5, 181] | [-4.6, -7.3, -1.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): H2O B2048 - dense | [-57.9, -64.5, -51.1, 181] | [-58.1, -62.4, -54.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): RocketKV-score B2048 - dense | [-7.6, -12.0, -3.4, 181] | [-7.5, -11.6, -3.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): ShadowKV-score B2048 - dense | [-42.6, -48.8, -36.5, 181] | [-42.5, -46.8, -38.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Twilight-score B2048 - dense | [-3.3, -7.0, 0.2, 181] | [-3.3, -6.8, 0.1, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Quest B4096 - dense | [-4.6, -8.3, -1.2, 181] | [-4.6, -8.0, -1.4, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): oracle-page B4096 - dense | [-2.1, -4.2, -0.1, 181] | [-2.1, -4.1, -0.2, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Oracle-token B4096 - dense | [-0.8, -2.0, 0.3, 181] | [-0.7, -1.8, 0.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Random B4096 - dense | [-86.6, -90.8, -82.1, 181] | [-86.7, -90.3, -83.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): StreamingLLM B4096 - dense | [-61.6, -68.1, -54.6, 181] | [-61.5, -66.4, -56.3, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): SnapKV B4096 - dense | [-3.6, -6.5, -0.8, 181] | [-3.6, -6.4, -0.8, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): H2O B4096 - dense | [-48.0, -54.9, -41.0, 181] | [-48.2, -52.7, -43.6, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): RocketKV-score B4096 - dense | [-5.7, -9.4, -2.4, 181] | [-5.7, -8.9, -2.7, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): ShadowKV-score B4096 - dense | [-33.2, -39.4, -27.2, 181] | [-33.1, -37.7, -28.5, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |
| Llama-3.1-8B (181-item scorer-set): Twilight-score B4096 - dense | [-1.3, -3.7, 1.2, 181] | [-1.3, -3.6, 1.0, 181] | 181-item scorer-set items, under 32K Llama tokens (~23.6K), not 32K-matched to the 9B run |

### Experiment 4.23. Page scorers (oracle-page, Quest, RocketKV-, ShadowKV- and Twilight-score) at 1,024 tokens on three models (Llama-3.1-8B, Llama-3-8B-Instruct-Gradient-1048k, Qwen3-8B), 32K items, 181 RULER-9 items

#### Table 4.23.1. Table 1 (per model, factor = page scorer at B1024 / page 16 / G1): mean RULER score x100 over the 181 items [item-bootstrap 95% CI]

**What it shows:** rows are the model; the columns are dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

| model | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|
| l31 | 88.9 [84.5, 92.8] | 83.3 [78.6, 87.7] | 72.2 [66.3, 77.9] | 76.5 [71.1, 81.9] | 35.9 [29.8, 42.0] | 83.3 [78.6, 87.7] |
| grad | 78.4 [73.5, 83.1] | 76.8 [71.6, 81.8] | 70.7 [64.8, 76.4] | 71.3 [65.7, 76.8] | 15.2 [11.0, 19.7] | 76.3 [71.0, 81.2] |
| qwen3 | 87.5 [82.9, 91.5] | 84.9 [80.0, 89.3] | 58.5 [52.5, 64.3] | 68.7 [62.7, 74.5] | 68.3 [62.1, 74.4] | 83.9 [79.0, 88.4] |

#### Table 4.23.2. Table 2 (paired on the same 181 items, x100 [95% CI]): each scorer minus Quest, and oracle-page minus each other sparse scorer

**What it shows:** rows are the model; the columns are oracle-page - Quest, RocketKV-bound - Quest, ShadowKV-mean - Quest, Twilight-score - Quest, oracle-page - RocketKV-bound, oracle-page - ShadowKV-mean, oracle-page - Twilight-score.

| model | oracle-page - Quest | RocketKV-bound - Quest | ShadowKV-mean - Quest | Twilight-score - Quest | oracle-page - RocketKV-bound | oracle-page - ShadowKV-mean | oracle-page - Twilight-score |
|---|---|---|---|---|---|---|---|
| l31 | +11.1 [+6.5, +15.9] | +4.3 [+0.2, +8.6] | -36.3 [-42.3, -30.3] | +11.1 [+6.5, +15.9] | +6.8 [+2.5, +11.1] | +47.4 [+41.3, +53.5] | -0.0 [-1.1, +0.9] |
| grad | +6.2 [+1.0, +11.4] | +0.7 [-4.2, +5.4] | -55.5 [-61.9, -49.0] | +5.6 [+0.5, +10.7] | +5.5 [+1.4, +9.8] | +61.7 [+55.3, +67.8] | +0.6 [-0.6, +2.0] |
| qwen3 | +26.4 [+21.0, +32.1] | +10.2 [+5.4, +15.1] | +9.9 [+4.0, +15.8] | +25.5 [+20.1, +31.1] | +16.2 [+11.1, +21.5] | +16.6 [+11.4, +21.9] | +1.0 [+0.0, +2.4] |

#### Table 4.23.3. Table 3 (l31, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 72.4 | 59.0 | 26.2 | 43.3 | 1.4 | 57.6 |
| fwe | 20 | 93.3 | 71.7 | 71.7 | 70.0 | 36.7 | 73.3 |
| niah_multikey_2 | 20 | 100.0 | 90.0 | 60.0 | 50.0 | 0.0 | 90.0 |
| niah_multiquery | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 65.0 | 100.0 |
| niah_multivalue | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 37.5 | 100.0 |
| niah_single_2 | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 85.0 | 100.0 |
| qa_1 | 20 | 80.0 | 65.0 | 55.0 | 75.0 | 5.0 | 65.0 |
| qa_2 | 20 | 55.0 | 65.0 | 45.0 | 55.0 | 10.0 | 65.0 |
| vt | 20 | 100.0 | 100.0 | 94.0 | 97.0 | 84.0 | 100.0 |

#### Table 4.23.4. Table 3 (grad, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 32.9 | 24.8 | 23.3 | 28.6 | 1.9 | 24.8 |
| fwe | 20 | 78.3 | 66.7 | 70.0 | 71.7 | 51.7 | 66.7 |
| niah_multikey_2 | 20 | 100.0 | 100.0 | 65.0 | 65.0 | 0.0 | 100.0 |
| niah_multiquery | 20 | 100.0 | 98.8 | 97.5 | 100.0 | 5.0 | 98.8 |
| niah_multivalue | 20 | 85.0 | 93.8 | 92.5 | 93.8 | 7.5 | 93.8 |
| niah_single_2 | 20 | 100.0 | 100.0 | 100.0 | 95.0 | 35.0 | 100.0 |
| qa_1 | 20 | 70.0 | 65.0 | 60.0 | 55.0 | 0.0 | 60.0 |
| qa_2 | 20 | 55.0 | 55.0 | 40.0 | 45.0 | 0.0 | 55.0 |
| vt | 20 | 87.0 | 90.0 | 90.0 | 90.0 | 36.0 | 90.0 |

#### Table 4.23.5. Table 3 (qwen3, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 83.3 | 79.5 | 49.5 | 67.6 | 26.7 | 78.6 |
| fwe | 20 | 91.7 | 90.0 | 81.7 | 81.7 | 71.7 | 88.3 |
| niah_multikey_2 | 20 | 100.0 | 95.0 | 20.0 | 35.0 | 55.0 | 95.0 |
| niah_multiquery | 20 | 100.0 | 100.0 | 82.5 | 90.0 | 100.0 | 98.8 |
| niah_multivalue | 20 | 97.5 | 100.0 | 65.0 | 88.8 | 93.8 | 100.0 |
| niah_single_2 | 20 | 100.0 | 100.0 | 90.0 | 90.0 | 100.0 | 100.0 |
| qa_1 | 20 | 55.0 | 55.0 | 25.0 | 45.0 | 30.0 | 55.0 |
| qa_2 | 20 | 60.0 | 45.0 | 15.0 | 20.0 | 40.0 | 40.0 |
| vt | 20 | 100.0 | 100.0 | 98.0 | 100.0 | 100.0 | 100.0 |

#### Table 4.23.6. Table 1 (per model, factor = page scorer at B1024 / page 16 / G1): mean RULER score x100 over the 181 items [item-bootstrap 95% CI]

**What it shows:** rows are the model; the columns are dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

Same rows and numbers as Table 4.23.1.

| model | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|
| l31 | 88.9 [84.5, 92.8] | 83.3 [78.6, 87.7] | 72.2 [66.3, 77.9] | 76.5 [71.1, 81.9] | 35.9 [29.8, 42.0] | 83.3 [78.6, 87.7] |
| grad | 78.4 [73.5, 83.1] | 76.8 [71.6, 81.8] | 70.7 [64.8, 76.4] | 71.3 [65.7, 76.8] | 15.2 [11.0, 19.7] | 76.3 [71.0, 81.2] |
| qwen3 | 87.5 [82.9, 91.5] | 84.9 [80.0, 89.3] | 58.5 [52.5, 64.3] | 68.7 [62.7, 74.5] | 68.3 [62.1, 74.4] | 83.9 [79.0, 88.4] |

#### Table 4.23.7. Table 2 (paired on the same 181 items, x100 [95% CI]): each scorer minus Quest, and oracle-page minus each other sparse scorer

**What it shows:** rows are the model; the columns are oracle-page - Quest, RocketKV-bound - Quest, ShadowKV-mean - Quest, Twilight-score - Quest, oracle-page - RocketKV-bound, oracle-page - ShadowKV-mean, oracle-page - Twilight-score.

Same rows and numbers as Table 4.23.2.

| model | oracle-page - Quest | RocketKV-bound - Quest | ShadowKV-mean - Quest | Twilight-score - Quest | oracle-page - RocketKV-bound | oracle-page - ShadowKV-mean | oracle-page - Twilight-score |
|---|---|---|---|---|---|---|---|
| l31 | +11.1 [+6.5, +15.9] | +4.3 [+0.2, +8.6] | -36.3 [-42.3, -30.3] | +11.1 [+6.5, +15.9] | +6.8 [+2.5, +11.1] | +47.4 [+41.3, +53.5] | -0.0 [-1.1, +0.9] |
| grad | +6.2 [+1.0, +11.4] | +0.7 [-4.2, +5.4] | -55.5 [-61.9, -49.0] | +5.6 [+0.5, +10.7] | +5.5 [+1.4, +9.8] | +61.7 [+55.3, +67.8] | +0.6 [-0.6, +2.0] |
| qwen3 | +26.4 [+21.0, +32.1] | +10.2 [+5.4, +15.1] | +9.9 [+4.0, +15.8] | +25.5 [+20.1, +31.1] | +16.2 [+11.1, +21.5] | +16.6 [+11.4, +21.9] | +1.0 [+0.0, +2.4] |

#### Table 4.23.8. Table 3 (l31, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

Same rows and numbers as Table 4.23.3.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 72.4 | 59.0 | 26.2 | 43.3 | 1.4 | 57.6 |
| fwe | 20 | 93.3 | 71.7 | 71.7 | 70.0 | 36.7 | 73.3 |
| niah_multikey_2 | 20 | 100.0 | 90.0 | 60.0 | 50.0 | 0.0 | 90.0 |
| niah_multiquery | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 65.0 | 100.0 |
| niah_multivalue | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 37.5 | 100.0 |
| niah_single_2 | 20 | 100.0 | 100.0 | 100.0 | 100.0 | 85.0 | 100.0 |
| qa_1 | 20 | 80.0 | 65.0 | 55.0 | 75.0 | 5.0 | 65.0 |
| qa_2 | 20 | 55.0 | 65.0 | 45.0 | 55.0 | 10.0 | 65.0 |
| vt | 20 | 100.0 | 100.0 | 94.0 | 97.0 | 84.0 | 100.0 |

#### Table 4.23.9. Table 3 (grad, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

Same rows and numbers as Table 4.23.4.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 32.9 | 24.8 | 23.3 | 28.6 | 1.9 | 24.8 |
| fwe | 20 | 78.3 | 66.7 | 70.0 | 71.7 | 51.7 | 66.7 |
| niah_multikey_2 | 20 | 100.0 | 100.0 | 65.0 | 65.0 | 0.0 | 100.0 |
| niah_multiquery | 20 | 100.0 | 98.8 | 97.5 | 100.0 | 5.0 | 98.8 |
| niah_multivalue | 20 | 85.0 | 93.8 | 92.5 | 93.8 | 7.5 | 93.8 |
| niah_single_2 | 20 | 100.0 | 100.0 | 100.0 | 95.0 | 35.0 | 100.0 |
| qa_1 | 20 | 70.0 | 65.0 | 60.0 | 55.0 | 0.0 | 60.0 |
| qa_2 | 20 | 55.0 | 55.0 | 40.0 | 45.0 | 0.0 | 55.0 |
| vt | 20 | 87.0 | 90.0 | 90.0 | 90.0 | 36.0 | 90.0 |

#### Table 4.23.10. Table 3 (qwen3, per task, mean x100)

**What it shows:** rows are the task; the columns are n, dense, oracle-page, Quest, RocketKV-bound, ShadowKV-mean, Twilight-score.

Same rows and numbers as Table 4.23.5.

| task | n | dense | oracle-page | Quest | RocketKV-bound | ShadowKV-mean | Twilight-score |
|---|---|---|---|---|---|---|---|
| cwe | 21 | 83.3 | 79.5 | 49.5 | 67.6 | 26.7 | 78.6 |
| fwe | 20 | 91.7 | 90.0 | 81.7 | 81.7 | 71.7 | 88.3 |
| niah_multikey_2 | 20 | 100.0 | 95.0 | 20.0 | 35.0 | 55.0 | 95.0 |
| niah_multiquery | 20 | 100.0 | 100.0 | 82.5 | 90.0 | 100.0 | 98.8 |
| niah_multivalue | 20 | 97.5 | 100.0 | 65.0 | 88.8 | 93.8 | 100.0 |
| niah_single_2 | 20 | 100.0 | 100.0 | 90.0 | 90.0 | 100.0 | 100.0 |
| qa_1 | 20 | 55.0 | 55.0 | 25.0 | 45.0 | 30.0 | 55.0 |
| qa_2 | 20 | 60.0 | 45.0 | 15.0 | 20.0 | 40.0 | 40.0 |
| vt | 20 | 100.0 | 100.0 | 98.0 | 100.0 | 100.0 | 100.0 |

### Experiment 4.24. LServe at 1,024 tokens against the same engine's dense on Llama-3-8B-Instruct-Gradient-1048k, 32K items, 181 RULER-9 items

#### Table 4.24.1. Table 1. Accuracy (%), [est, lo, hi, n]

**What it shows:** rows are the arm; the columns are accuracy.

| arm | accuracy |
|---|---|
| Gradient-1048k (OmniServe, w8a8kv8): dense (sparsity off) | [78.2, 74.3, 81.8, 181] |
| Gradient-1048k (OmniServe, w8a8kv8): LServe B1024 | [70.9, 66.5, 75.2, 181] |

#### Table 4.24.2. Table 2. Difference vs the same-engine dense (pp), [est, lo, hi, n]

**What it shows:** rows are the contrast; the columns are pooled.

| contrast | pooled |
|---|---|
| Gradient-1048k (OmniServe, w8a8kv8): LServe B1024 - dense | [-7.2, -11.2, -3.5, 181] |

#### Table 4.24.3. Table 3. Per-task difference (pp)

**What it shows:** rows are the contrast; the columns are cwe, fwe, niah_multikey_2, niah_multiquery, niah_multivalue, niah_single_2, qa_1, qa_2, vt.

| contrast | cwe | fwe | niah_multikey_2 | niah_multiquery | niah_multivalue | niah_single_2 | qa_1 | qa_2 | vt |
|---|---|---|---|---|---|---|---|---|---|
| LServe B1024 - dense | -14.8 | -6.7 | -15.0 | -5.0 | 1.2 | 0.0 | -15.0 | -5.0 | -5.0 |

### Experiment 4.25. Quest's CUDA kernel path at 1,024 tokens on Llama-3-8B-Instruct-Gradient-1048k, 32K items, 181 RULER-9 items

#### Table 4.25.1. Table 1. Accuracy (%), [est, lo, hi, n]

**What it shows:** rows are the arm; the columns are accuracy.

| arm | accuracy |
|---|---|
| Gradient-1048k (item 8, qh harness): dense | [78.7, 74.8, 82.4, 181] |
| Gradient-1048k (item 8, qh harness): Quest kernel B1024 P16 | [74.8, 70.5, 79.0, 181] |

#### Table 4.25.2. Table 2. Difference vs the in-run dense (pp), [est, lo, hi, n]

**What it shows:** rows are the contrast; the columns are pooled.

| contrast | pooled |
|---|---|
| Gradient-1048k (item 8, qh harness): Quest kernel B1024 P16 - dense | [-3.9, -7.6, -0.4, 181] |

#### Table 4.25.3. Table 3. Per-task difference vs dense (pp)

**What it shows:** rows are the task; the columns are cwe, fwe, niah_multikey_2, niah_multiquery, niah_multivalue, niah_single_2, qa_1, qa_2, vt.

| task | cwe | fwe | niah_multikey_2 | niah_multiquery | niah_multivalue | niah_single_2 | qa_1 | qa_2 | vt |
|---|---|---|---|---|---|---|---|---|---|
| Quest kernel B1024 P16 - dense | 0.5 | -10.0 | -25.0 | 0.0 | 6.2 | 0.0 | 0.0 | -10.0 | 3.0 |

### Experiment 4.26. Qwen4-35B-A3B at 32K and 2,048 tokens (with budget and lever contrasts): its native selector (QSA), Quest, the page scores and the references on its 10 full-attention layers, RULER-9, 360 items

#### Table 4.26.1. Table 1. Each arm vs in-run dense (pp, paired; one factor = the selector / budget / lever on the same 10 layers)

**What it shows:** rows are the arm; the columns are config label, accuracy % [95 % CI], delta vs dense, pp [95 % CI].

| arm | config label | accuracy % [95 % CI] | delta vs dense, pp [95 % CI] |
|---|---|---|---|
| dense (anchor) | dense | 94.44 [92.57, 96.18] | 0 (anchor) |
| QSA native (Qwen4's learned selector) | QSA B2048 native | 94.38 [92.50, 96.11] | -0.07 [-0.97, +0.83] |
| Quest | Quest B2048 P16 G1 eval path nd0 | 94.56 [92.80, 96.18] | +0.12 [-1.18, +1.46] |
| oracle-page | oracle-page B2048 P16 G1 eval path nd0 | 94.84 [93.08, 96.46] | +0.39 [-0.76, +1.60] |
| SnapKV (prompt end) | SnapKV B2048 evict at prompt end nd0 | 92.24 [90.12, 94.19] | -2.21 [-3.41, -1.13] |
| H2O (prompt end) | H2O B2048 evict at prompt end nd0 | 42.07 [39.51, 44.56] | -52.37 [-54.61, -50.22] |
| StreamingLLM | StreamingLLM B2048 nd0 | 31.22 [28.46, 34.05] | -63.23 [-66.19, -60.21] |
| Quest 64/16 hierarchy (sim) | Quest B2048 P64 G1 eval path nd0 hier64x16 | 94.77 [92.92, 96.53] | +0.32 [-1.48, +2.15] |
| RocketKV-score | RocketKV-score B2048 P16 G1 eval path nd0 | 94.93 [93.13, 96.53] | +0.49 [-0.69, +1.67] |
| ShadowKV landmark port | ShadowKV-score B2048 P16 G1 eval path nd0 | 94.33 [92.57, 95.95] | -0.12 [-1.39, +1.20] |
| Twilight INT4 port | Twilight-score B2048 P16 G1 eval path nd0 | 94.21 [92.34, 95.90] | -0.23 [-1.46, +0.97] |
| Quest B1024 | Quest B1024 P16 G1 eval path | 93.98 [91.97, 95.81] | -0.46 [-2.38, +1.46] |
| oracle-page B1024 | oracle-page B1024 P16 G1 eval path | 94.07 [92.27, 95.76] | -0.37 [-1.81, +1.04] |
| Quest B1024, first QSA layer dense (n_dense 7 of 40) | Quest B1024 P16 G1 eval path nd7 | 94.00 [92.22, 95.63] | -0.45 [-2.12, +1.24] |
| Quest B4096, page 64 | Quest B4096 P64 G1 eval path | 93.12 [90.83, 95.35] | -1.32 [-3.54, +0.76] |
| Quest B1024 + KV8 (meta dequant_kv4) | Quest B1024 P16 G1 eval path kv8 meta dequant kv4 | 94.39 [92.52, 96.12] | -0.05 [-1.72, +1.64] |
| dense + KV8 | dense kv8 | 94.44 [92.57, 96.11] | +0.00 [-0.83, +0.83] |

#### Table 4.26.2. Table 2. QSA native vs each other scorer on the same budget (B2048, n_dense 0, same 10 layers), pp

**What it shows:** rows are the contrast; the columns are pp [95 % CI].

| contrast | pp [95 % CI] |
|---|---|
| QSA B2048 - Quest B2048 | -0.19 [-1.25, +0.81] |
| QSA B2048 - oracle-page B2048 | -0.46 [-1.44, +0.32] |
| QSA B2048 - hierarchical B2048 | -0.39 [-2.22, +1.44] |
| QSA B2048 - RocketKV-score B2048 | -0.56 [-1.74, +0.56] |
| QSA B2048 - ShadowKV-score B2048 | +0.05 [-0.97, +1.02] |
| QSA B2048 - Twilight-score B2048 | +0.16 [-0.76, +1.06] |
| QSA B2048 - SnapKV B2048 | +2.14 [+0.86, +3.56] |
| QSA B2048 - H2O B2048 | +52.30 [+50.06, +54.63] |
| QSA B2048 - StreamingLLM B2048 | +63.16 [+60.25, +66.03] |

#### Table 4.26.3. Table 3. Budget and lever contrasts, pp

**What it shows:** rows are the contrast; the columns are pp [95 % CI].

| contrast | pp [95 % CI] |
|---|---|
| oracle-page B2048 - Quest B2048 (Quest ranking loss) | +0.28 [-0.76, +1.37] |
| oracle-page B2048 - QSA B2048 (QSA ranking loss) | +0.46 [-0.32, +1.44] |
| Quest B2048 - Quest B1024 (budget) | +0.58 [-0.83, +2.06] |
| oracle-page B2048 - oracle-page B1024 (budget) | +0.76 [-0.35, +2.01] |
| Quest B1024 nd7 - Quest B1024 (n_dense 7) | +0.01 [-1.26, +1.40] |
| Quest B4096 P64 - Quest B2048 (page 64 at 2x budget) | -1.44 [-3.54, +0.62] |
| hierarchical B2048 - Quest B2048 (64/16 hierarchy) | +0.21 [-1.37, +1.76] |
| q1024_kv8 - Quest B1024 (KV8 on Quest) | +0.41 [-0.84, +1.69] |
| dense kv8 - dense (KV8 alone) | +0.00 [-0.83, +0.83] |

#### Table 4.26.4. Table 4. Per-task delta vs dense, pp (task means; dense accuracy in the first row)

**What it shows:** rows are the arm; the columns are niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt, cwe, fwe, qa_1, qa_2.

| arm | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt | cwe | fwe | qa_1 | qa_2 |
|---|---|---|---|---|---|---|---|---|---|
| dense (abs %) | 100.00 | 100.00 | 82.50 | 100.00 | 100.00 | 100.00 | 100.00 | 90.00 | 77.50 |
| QSA native (Qwen4's learned selector) | +0.000 | +0.000 | -0.625 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 | +0.000 |
| Quest | +0.000 | +0.000 | -0.625 | +0.000 | +0.000 | +0.000 | -0.833 | +5.000 | -2.500 |
| oracle-page | +0.000 | +0.000 | -0.625 | +0.000 | +0.000 | +0.000 | -0.833 | +2.500 | +2.500 |
| Twilight INT4 port | +0.000 | +0.000 | -1.250 | +0.000 | +0.000 | +0.000 | -0.833 | +0.000 | +0.000 |
| RocketKV-score | +0.000 | +0.000 | -0.625 | +0.000 | +0.000 | +0.000 | +0.000 | +2.500 | +2.500 |

### Experiment 4.27. Attention probe on Qwen4-35B-A3B at 32K and 1,024 tokens: accuracy, attention mass and page recall per method, 45 probe items

#### Table 4.27.1. Result table

**What it shows:** rows are the config; the columns are acc, mass_sel, top10, frac_tok, mass_sel_ans, topk_recall, rho.

| config | acc | mass_sel | top10 | frac_tok | mass_sel_ans | topk_recall | rho |
|---|---|---|---|---|---|---|---|
| oracle-page B1024 | [93.3333, 86.1111, 98.8889, 45] | [0.6997, 0.6805, 0.7206, 45] | [1.0, 1.0, 1.0, 45] | [0.0318, 0.0315, 0.0321, 45] | [0.6961, 0.6645, 0.7291, 45] |  |  |
| Oracle-token B1024 | [96.1111, 90.5556, 99.4444, 45] | [0.8437, 0.8336, 0.855, 45] | [1.0, 1.0, 1.0, 45] | [0.032, 0.0317, 0.0323, 45] | [0.8422, 0.8263, 0.8584, 45] |  |  |
| Quest B1024 | [93.7037, 86.6667, 98.8889, 45] | [0.5264, 0.4997, 0.5555, 45] | [0.6985, 0.6715, 0.7254, 45] | [0.032, 0.0317, 0.0323, 45] | [0.53, 0.4958, 0.5656, 45] | [0.3855, 0.3619, 0.4124, 45] | [0.6978, 0.6858, 0.7097, 45] |
| Random B1024 | [26.4444, 14.8889, 38.8889, 45] | [0.032, 0.0317, 0.0323, 45] | [0.032, 0.0317, 0.0324, 45] | [0.032, 0.0317, 0.0323, 45] | [0.0319, 0.0315, 0.0324, 45] |  |  |

#### Table 4.27.2. Table 2: paired contrasts [95% CI, n] (acc in pp)

**What it shows:** rows are the contrast; the columns are values.

| contrast | values |
|---|---|
| Qwen4 32K scorer swap: oracle-page B1024 - Quest B1024 | {"acc": [-0.3704, -2.5926, 1.6667, 45], "mass_sel": [0.1733, 0.1595, 0.1877, 45], "top10": [0.3015, 0.2746, 0.3285, 45], "mass_sel_ans": [0.1661, 0.1461, 0.1864, 45], "top10_ans": [0.2939, 0.2639, 0.3241, 45]} |
| Qwen4 32K acc vs dense: oracle-page B1024 - dense | {"acc": [-1.6667, -6.6667, 1.6667, 45]} |
| Qwen4 32K vs Quest: oracle-page B1024 - Quest B1024 | {"acc": [-0.3704, -2.5926, 1.6667, 45], "mass_sel": [0.1733, 0.1595, 0.1877, 45], "top10": [0.3015, 0.2746, 0.3285, 45], "frac_tok": [-0.0002, -0.0002, -0.0002, 45], "mass_sel_ans": [0.1661, 0.1461, 0.1864, 45], "top10_ans": [0.2939, 0.2639, 0.3241, 45]} |
| Qwen4 32K acc vs dense: Oracle-token B1024 - dense | {"acc": [1.1111, 0.0, 2.7778, 45]} |
| Qwen4 32K vs Quest: Oracle-token B1024 - Quest B1024 | {"acc": [2.4074, -1.6667, 7.963, 45], "mass_sel": [0.3172, 0.2985, 0.3354, 45], "top10": [0.3015, 0.2746, 0.3285, 45], "frac_tok": [0.0, 0.0, 0.0, 45], "mass_sel_ans": [0.3122, 0.2882, 0.3356, 45], "top10_ans": [0.2939, 0.2639, 0.3241, 45]} |
| Qwen4 32K acc vs dense: Quest B1024 - dense | {"acc": [-1.2963, -6.8519, 2.7778, 45]} |
| Qwen4 32K acc vs dense: Random B1024 - dense | {"acc": [-68.5556, -80.1111, -56.1083, 45]} |
| Qwen4 32K vs Quest: Random B1024 - Quest B1024 | {"acc": [-67.2593, -79.8148, -53.8139, 45], "mass_sel": [-0.4944, -0.5235, -0.4676, 45], "top10": [-0.6664, -0.6934, -0.6394, 45], "frac_tok": [0.0, 0.0, 0.0, 45], "mass_sel_ans": [-0.4981, -0.5337, -0.4639, 45], "top10_ans": [-0.674, -0.7041, -0.644, 45]} |

### Experiment 4.28. Qwen3.5-122B-A10B at 32K, 128K and 256K: every method at a budget of 1/32 of the context

#### Table 4.28.1. Table 1. Cross-tier: delta vs dense on the 2 common NIAH tasks, pp (method family at the tier's own budget)

**What it shows:** rows are the family; the columns are 32K, 128K, 256K, divergence 256K - 32K, plateau, knee.

| family | 32K | 128K | 256K | divergence 256K - 32K | plateau | knee |
|---|---|---|---|---|---|---|
| h2o | -100.00 [-100.00, -100.00] | -100.00 [-100.00, -100.00] | -100.00 [-100.00, -100.00] | +0.00 [+0.00, +0.00] | no | 32k |
| oracle_page | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | yes | - |
| oracle_token | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | n/a | n/a | yes | - |
| quest | -1.25 [-3.75, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +1.25 [+0.00, +3.75] | no | - |
| quest@B1024 | -1.25 [-3.75, +0.00] | -7.50 [-15.00, +0.00] | -22.50 [-31.25, -15.00] | -21.25 [-30.00, -12.50] | no | 256k |
| Quest hier64x16 | -6.25 [-11.25, -1.25] | -2.50 [-7.50, +0.00] | -5.00 [-10.00, -1.25] | +1.25 [-6.25, +8.75] | no | - |
| Quest kernel | -3.75 [-8.75, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +3.75 [+0.00, +8.75] | no | - |
| random | -100.00 [-100.00, -100.00] | -100.00 [-100.00, -100.00] | n/a | n/a | no | 32k |
| rocket | -1.25 [-3.75, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +1.25 [+0.00, +3.75] | no | - |
| shadowkv | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | yes | - |
| snapkv | -2.50 [-6.25, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +2.50 [+0.00, +6.25] | no | - |
| streaming | -100.00 [-100.00, -100.00] | -100.00 [-100.00, -100.00] | -97.50 [-100.00, -93.75] | +2.50 [+0.00, +6.25] | no | 32k |
| twilight | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | yes | - |

#### Table 4.28.2. Table 2. 32k, B1024: accuracy and delta vs in-run dense (all tasks of the tier)

**What it shows:** rows are the arm; the columns are family, accuracy %, delta vs dense, pp.

| arm | family | accuracy % | delta vs dense, pp |
|---|---|---|---|
| dense (anchor) | dense | 95.28 [93.33, 97.22] | 0 (anchor) |
| Quest B1024 P16 G1 eval path | quest | 94.34 [92.31, 96.25] | -0.94 [-2.62, +0.71] |
| Quest B1024 P16 G1 kernel path | Quest kernel | 93.62 [91.34, 95.78] | -1.66 [-3.11, -0.31] |
| oracle-page B1024 P16 G1 eval path | oracle_page | 94.83 [92.76, 96.81] | -0.44 [-1.69, +0.76] |
| SnapKV B1024 evict at prompt end | snapkv | 85.24 [82.78, 87.65] | -10.04 [-11.66, -8.48] |
| H2O B1024 evict at prompt end | h2o | 36.06 [33.40, 38.81] | -59.22 [-61.71, -56.76] |
| StreamingLLM B1024 | streaming | 18.62 [16.46, 20.91] | -76.66 [-79.29, -73.89] |
| Quest B1024 P64 G1 eval path hier64x16 | Quest hier64x16 | 90.37 [87.67, 92.89] | -4.91 [-7.57, -2.37] |
| RocketKV-score B1024 P16 G1 eval path | rocket | 94.50 [92.47, 96.48] | -0.77 [-2.38, +0.74] |
| Twilight-score B1024 P16 G1 eval path | twilight | 94.49 [92.41, 96.50] | -0.79 [-2.18, +0.53] |
| ShadowKV-score B1024 P16 G1 eval path | shadowkv | 94.35 [92.22, 96.30] | -0.93 [-2.50, +0.65] |
| Quest B4096 P64 G1 eval path | - | 92.15 [89.65, 94.44] | -3.12 [-5.35, -0.90] |
| Quest B1024 P16 G1 eval path nd1 | - | 94.13 [92.07, 96.10] | -1.15 [-2.94, +0.60] |
| q1024_kv8 | - | 94.39 [92.44, 96.30] | -0.88 [-2.62, +0.78] |
| dense kv8 | - | 95.28 [93.33, 97.22] | +0.00 [+0.00, +0.00] |
| oracle-token B1024 | oracle_token | 94.93 [92.85, 96.88] | -0.35 [-1.39, +0.56] |
| random-pages B1024 P16 G1 eval path | random | 16.22 [14.31, 18.25] | -79.06 [-81.69, -76.25] |

#### Table 4.28.3. Table 2. 32k, B1024: accuracy and delta vs in-run dense (all tasks of the tier)

Note from the read: (the next table of the same section)

**What it shows:** rows are the contrast; the columns are pp.

| contrast | pp |
|---|---|
| oracle_page - quest (ranking loss) | +0.49 [-1.32, +2.29] |
| Quest kernel - quest (current-page rule) | -0.72 [-2.17, +0.67] |
| twilight - quest | +0.15 [-1.75, +2.01] |
| rocket - quest | +0.17 [-1.53, +1.86] |
| shadowkv - quest | +0.01 [-1.87, +1.88] |
| Quest hier64x16 - quest | -3.97 [-6.23, -1.82] |
| oracle_token - oracle_page (page granularity) | +0.10 [-1.01, +1.21] |
| quest - random (selection beats chance) | +78.12 [+75.32, +80.75] |

#### Table 4.28.4. Table 3. 128k, B4096: accuracy and delta vs in-run dense (all tasks of the tier)

**What it shows:** rows are the arm; the columns are family, accuracy %, delta vs dense, pp.

| arm | family | accuracy % | delta vs dense, pp |
|---|---|---|---|
| dense (anchor) | dense | 95.56 [92.78, 97.78] | 0 (anchor) |
| Quest B4096 P16 G1 eval path | quest | 95.70 [92.94, 98.11] | +0.15 [-1.65, +2.00] |
| Quest B4096 P16 G1 kernel path | Quest kernel | 95.50 [92.78, 97.78] | -0.06 [-1.72, +1.61] |
| oracle-page B4096 P16 G1 eval path | oracle_page | 95.00 [92.22, 97.22] | -0.56 [-1.67, +0.00] |
| SnapKV B4096 evict at prompt end | snapkv | 92.48 [89.61, 95.17] | -3.07 [-4.17, -2.07] |
| H2O B4096 evict at prompt end | h2o | 42.06 [38.36, 45.69] | -53.50 [-57.17, -50.17] |
| StreamingLLM B4096 | streaming | 18.63 [16.10, 21.60] | -76.93 [-80.38, -73.17] |
| Quest B4096 P64 G1 eval path hier64x16 | Quest hier64x16 | 92.52 [89.17, 95.59] | -3.04 [-5.18, -1.26] |
| RocketKV-score B4096 P16 G1 eval path | rocket | 96.11 [93.33, 98.33] | +0.56 [+0.00, +1.67] |
| Twilight-score B4096 P16 G1 eval path | twilight | 95.00 [92.22, 97.22] | -0.56 [-1.67, +0.00] |
| ShadowKV-score B4096 P16 G1 eval path | shadowkv | 95.00 [92.22, 97.22] | -0.56 [-2.78, +1.11] |
| Quest B1024 P16 G1 eval path | - | 88.55 [84.84, 92.06] | -7.01 [-10.54, -3.71] |
| oracle-token B4096 | oracle_token | 95.56 [92.78, 97.78] | +0.00 [+0.00, +0.00] |
| random-pages B4096 P16 G1 eval path | random | 18.04 [15.00, 21.28] | -77.52 [-81.61, -73.07] |

#### Table 4.28.5. Table 3. 128k, B4096: accuracy and delta vs in-run dense (all tasks of the tier)

Note from the read: (the next table of the same section)

**What it shows:** rows are the contrast; the columns are pp.

| contrast | pp |
|---|---|
| oracle_page - quest (ranking loss) | -0.70 [-2.89, +1.28] |
| Quest kernel - quest (current-page rule) | -0.20 [-2.11, +1.54] |
| twilight - quest | -0.70 [-2.89, +1.28] |
| rocket - quest | +0.41 [-1.13, +1.96] |
| shadowkv - quest | -0.70 [-2.98, +1.26] |
| Quest hier64x16 - quest | -3.19 [-5.65, -1.11] |
| oracle_token - oracle_page (page granularity) | +0.56 [+0.00, +1.67] |
| quest - random (selection beats chance) | +77.67 [+73.37, +81.70] |

#### Table 4.28.6. Table 4. 256k, B8192: accuracy and delta vs in-run dense (all tasks of the tier)

**What it shows:** rows are the arm; the columns are family, accuracy %, delta vs dense, pp.

| arm | family | accuracy % | delta vs dense, pp |
|---|---|---|---|
| dense (anchor) | dense | 100.00 [100.00, 100.00] | 0 (anchor) |
| Quest B8192 P16 G1 eval path | quest | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| Quest B8192 P16 G1 kernel path | Quest kernel | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| oracle-page B8192 P16 G1 eval path | oracle_page | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| SnapKV B8192 evict at prompt end | snapkv | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| H2O B8192 evict at prompt end | h2o | 0.00 [0.00, 0.00] | -100.00 [-100.00, -100.00] |
| StreamingLLM B8192 | streaming | 2.50 [0.00, 6.25] | -97.50 [-100.00, -93.75] |
| Quest B8192 P64 G1 eval path hier64x16 | Quest hier64x16 | 95.00 [90.00, 98.75] | -5.00 [-10.00, -1.25] |
| RocketKV-score B8192 P16 G1 eval path | rocket | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| Twilight-score B8192 P16 G1 eval path | twilight | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| ShadowKV-score B8192 P16 G1 eval path | shadowkv | 100.00 [100.00, 100.00] | +0.00 [+0.00, +0.00] |
| Quest B1024 P16 G1 eval path | - | 77.50 [68.75, 85.00] | -22.50 [-31.25, -15.00] |

#### Table 4.28.7. Table 4. 256k, B8192: accuracy and delta vs in-run dense (all tasks of the tier)

Note from the read: (the next table of the same section)

**What it shows:** rows are the contrast; the columns are pp.

| contrast | pp |
|---|---|
| oracle_page - quest (ranking loss) | +0.00 [+0.00, +0.00] |
| Quest kernel - quest (current-page rule) | +0.00 [+0.00, +0.00] |
| twilight - quest | +0.00 [+0.00, +0.00] |
| rocket - quest | +0.00 [+0.00, +0.00] |
| shadowkv - quest | +0.00 [+0.00, +0.00] |
| Quest hier64x16 - quest | -5.00 [-10.00, -1.25] |

### Experiment 4.29. Attention probe on Qwen3.5-122B-A10B at 32K and 1,024 tokens: accuracy, attention mass and page recall per method, 45 probe items

#### Table 4.29.1. Result table

**What it shows:** rows are the config; the columns are acc, mass_sel, top10, frac_tok, mass_sel_ans, topk_recall, rho.

| config | acc | mass_sel | top10 | frac_tok | mass_sel_ans | topk_recall | rho |
|---|---|---|---|---|---|---|---|
| H2O B1024 | [39.5556, 26.2222, 52.8889, 45] | [0.8233, 0.7941, 0.8526, 45] | [0.8976, 0.8791, 0.9161, 45] | [0.5075, 0.4264, 0.5897, 45] | [0.6339, 0.6044, 0.663, 45] |  |  |
| oracle-page B1024 | [93.3333, 84.4444, 100.0, 45] | [0.8158, 0.8029, 0.829, 45] | [1.0, 1.0, 1.0, 45] | [0.0318, 0.0315, 0.0321, 45] | [0.8073, 0.7924, 0.8236, 44] |  |  |
| Oracle-token B1024 | [95.5556, 88.8889, 100.0, 45] | [0.9004, 0.8925, 0.9083, 45] | [1.0, 1.0, 1.0, 45] | [0.032, 0.0317, 0.0324, 45] | [0.8966, 0.8897, 0.9041, 45] |  |  |
| Quest B1024 | [94.5926, 87.9259, 99.7778, 45] | [0.6632, 0.6427, 0.6833, 45] | [0.7903, 0.7733, 0.8076, 45] | [0.032, 0.0317, 0.0323, 45] | [0.6537, 0.6317, 0.6758, 45] | [0.4357, 0.4207, 0.4513, 45] | [0.7522, 0.7434, 0.7608, 45] |
| Random B1024 | [16.3704, 8.0, 25.9259, 45] | [0.0319, 0.0315, 0.0323, 45] | [0.0319, 0.0315, 0.0323, 45] | [0.032, 0.0317, 0.0323, 45] | [0.0317, 0.0313, 0.0322, 45] |  |  |
| RocketKV-score B1024 | [94.8148, 88.1481, 100.0, 45] | [0.7291, 0.7114, 0.7466, 45] | [0.8812, 0.871, 0.8913, 45] | [0.0319, 0.0316, 0.0323, 45] | [0.7128, 0.6909, 0.7355, 45] |  |  |
| ShadowKV-score B1024 | [91.8519, 83.7037, 98.5185, 45] | [0.7802, 0.7659, 0.7949, 45] | [0.9385, 0.9325, 0.9446, 45] | [0.0318, 0.0315, 0.0321, 45] | [0.7667, 0.7478, 0.7867, 44] |  |  |
| SnapKV B1024 | [89.0, 81.1111, 95.8889, 45] | [0.8851, 0.8644, 0.9053, 45] | [0.9525, 0.9423, 0.962, 45] | [0.5609, 0.4841, 0.6369, 45] | [0.7367, 0.7131, 0.7606, 45] |  |  |
| StreamingLLM B1024 | [21.1111, 11.4074, 32.2222, 45] | [0.5254, 0.5051, 0.5457, 45] | [0.6719, 0.6498, 0.6931, 45] | [0.032, 0.0317, 0.0324, 45] | [0.5369, 0.5173, 0.5558, 45] |  |  |
| Twilight-score B1024 | [92.5926, 84.4444, 99.2593, 45] | [0.8136, 0.8007, 0.827, 45] | [1.0, 1.0, 1.0, 45] | [0.0318, 0.0315, 0.0321, 45] | [0.8037, 0.7888, 0.8203, 44] |  |  |

#### Table 4.29.2. Table 2: paired contrasts [95% CI, n] (acc in pp)

**What it shows:** rows are the contrast; the columns are values.

| contrast | values |
|---|---|
| 122B 32K scorer swap: oracle-page B1024 - Quest B1024 | {"acc": [-1.2593, -6.4444, 2.2222, 45], "mass_sel": [0.1526, 0.1393, 0.165, 45], "top10": [0.2097, 0.1924, 0.2267, 45], "mass_sel_ans": [0.1523, 0.1348, 0.1693, 44], "top10_ans": [0.2148, 0.1961, 0.2344, 44]} |
| 122B 32K acc vs dense: H2O B1024 - dense | {"acc": [-58.2222, -71.5556, -45.1111, 45]} |
| 122B 32K vs Quest: H2O B1024 - Quest B1024 | {"acc": [-55.037, -69.9259, -39.7778, 45], "mass_sel": [0.1602, 0.1198, 0.2026, 45], "top10": [0.1073, 0.0778, 0.1367, 45], "frac_tok": [0.4755, 0.3944, 0.5576, 45], "mass_sel_ans": [-0.0197, -0.0536, 0.0157, 45], "top10_ans": [-0.006, -0.0403, 0.0298, 45]} |
| 122B 32K acc vs dense: oracle-page B1024 - dense | {"acc": [-4.4444, -11.1111, 0.0, 45]} |
| 122B 32K vs Quest: oracle-page B1024 - Quest B1024 | {"acc": [-1.2593, -6.4444, 2.2222, 45], "mass_sel": [0.1526, 0.1393, 0.165, 45], "top10": [0.2097, 0.1924, 0.2267, 45], "frac_tok": [-0.0002, -0.0002, -0.0002, 45], "mass_sel_ans": [0.1523, 0.1348, 0.1693, 44], "top10_ans": [0.2148, 0.1961, 0.2344, 44]} |
| 122B 32K acc vs dense: Oracle-token B1024 - dense | {"acc": [-2.2222, -6.6667, 0.0, 45]} |
| 122B 32K vs Quest: Oracle-token B1024 - Quest B1024 | {"acc": [0.963, 0.0, 2.6667, 45], "mass_sel": [0.2372, 0.2225, 0.2515, 45], "top10": [0.2097, 0.1924, 0.2267, 45], "frac_tok": [0.0, 0.0, 0.0, 45], "mass_sel_ans": [0.2429, 0.2245, 0.2614, 45], "top10_ans": [0.2151, 0.1967, 0.2342, 45]} |
| 122B 32K acc vs dense: Quest B1024 - dense | {"acc": [-3.1852, -8.3759, 0.0, 45]} |
| 122B 32K acc vs dense: Random B1024 - dense | {"acc": [-81.4074, -90.4444, -71.2593, 45]} |
| 122B 32K vs Quest: Random B1024 - Quest B1024 | {"acc": [-78.2222, -88.0759, -67.1852, 45], "mass_sel": [-0.6313, -0.6514, -0.6107, 45], "top10": [-0.7584, -0.7756, -0.7414, 45], "frac_tok": [0.0, 0.0, 0.0, 45], "mass_sel_ans": [-0.622, -0.6441, -0.5999, 45], "top10_ans": [-0.7531, -0.7715, -0.734, 45]} |
| 122B 32K acc vs dense: RocketKV-score B1024 - dense | {"acc": [-2.963, -8.1481, 0.0, 45]} |
| 122B 32K vs Quest: RocketKV-score B1024 - Quest B1024 | {"acc": [0.2222, 0.0, 0.6667, 45], "mass_sel": [0.0659, 0.0562, 0.0743, 45], "top10": [0.0908, 0.0811, 0.0998, 45], "frac_tok": [-0.0, -0.0001, -0.0, 45], "mass_sel_ans": [0.0591, 0.0435, 0.0721, 45], "top10_ans": [0.0839, 0.0726, 0.0944, 45]} |
| 122B 32K acc vs dense: ShadowKV-score B1024 - dense | {"acc": [-5.9259, -12.5926, -0.7407, 45]} |
| 122B 32K vs Quest: ShadowKV-score B1024 - Quest B1024 | {"acc": [-2.7407, -7.9259, 0.4444, 45], "mass_sel": [0.117, 0.1023, 0.1306, 45], "top10": [0.1482, 0.1309, 0.1646, 45], "frac_tok": [-0.0002, -0.0002, -0.0002, 45], "mass_sel_ans": [0.1117, 0.0927, 0.1294, 44], "top10_ans": [0.1431, 0.1239, 0.1623, 44]} |
| 122B 32K acc vs dense: SnapKV B1024 - dense | {"acc": [-8.7778, -15.6667, -2.8889, 45]} |
| 122B 32K vs Quest: SnapKV B1024 - Quest B1024 | {"acc": [-5.5926, -13.6667, 2.4444, 45], "mass_sel": [0.222, 0.1869, 0.257, 45], "top10": [0.1621, 0.1387, 0.1856, 45], "frac_tok": [0.5289, 0.4521, 0.6046, 45], "mass_sel_ans": [0.083, 0.0668, 0.0998, 45], "top10_ans": [0.1061, 0.089, 0.1232, 45]} |
| 122B 32K acc vs dense: StreamingLLM B1024 - dense | {"acc": [-76.6667, -86.9648, -65.037, 45]} |
| 122B 32K vs Quest: StreamingLLM B1024 - Quest B1024 | {"acc": [-73.4815, -85.8519, -59.1852, 45], "mass_sel": [-0.1378, -0.155, -0.1216, 45], "top10": [-0.1184, -0.1353, -0.1018, 45], "frac_tok": [0.0, 0.0, 0.0, 45], "mass_sel_ans": [-0.1168, -0.1409, -0.0938, 45], "top10_ans": [-0.0852, -0.11, -0.0615, 45]} |
| 122B 32K acc vs dense: Twilight-score B1024 - dense | {"acc": [-5.1852, -11.8519, 0.0, 45]} |
| 122B 32K vs Quest: Twilight-score B1024 - Quest B1024 | {"acc": [-2.0, -6.6667, 0.6667, 45], "mass_sel": [0.1504, 0.1371, 0.1627, 45], "top10": [0.2096, 0.1924, 0.2267, 45], "frac_tok": [-0.0002, -0.0002, -0.0002, 45], "mass_sel_ans": [0.1487, 0.131, 0.1658, 44], "top10_ans": [0.2148, 0.196, 0.2344, 44]} |

### Experiment 4.30. Llama-4-Scout-17B-16E-Instruct at 32K: every method at 1,024 tokens against dense

#### Table 4.30.1. Table 2. 32k, B1024: accuracy and delta vs in-run dense (all tasks of the tier)

**What it shows:** rows are the arm; the columns are family, accuracy %, delta vs dense, pp.

| arm | family | accuracy % | delta vs dense, pp |
|---|---|---|---|
| dense (anchor) | dense | 90.88 [88.36, 93.20] | 0 (anchor) |
| Quest B1024 P16 G1 eval path | quest | 87.71 [84.88, 90.42] | -3.17 [-5.51, -0.76] |
| Quest B1024 P16 G1 kernel path | Quest kernel | 86.72 [83.69, 89.62] | -4.16 [-6.66, -1.62] |
| oracle-page B1024 P16 G1 eval path | oracle_page | 91.88 [89.50, 94.06] | +1.00 [-0.21, +2.42] |
| SnapKV B1024 evict at prompt end | snapkv | 89.13 [86.60, 91.42] | -1.75 [-3.46, +0.08] |
| H2O B1024 evict at prompt end | h2o | 41.99 [38.76, 45.11] | -48.88 [-52.09, -45.63] |
| StreamingLLM B1024 | streaming | 26.67 [24.03, 29.40] | -64.21 [-67.65, -60.66] |
| Quest B1024 P64 G1 eval path hier64x16 | Quest hier64x16 | 78.50 [75.29, 81.68] | -12.38 [-15.92, -8.72] |
| RocketKV-score B1024 P16 G1 eval path | rocket | 89.13 [86.42, 91.69] | -1.75 [-4.12, +0.65] |
| Twilight-score B1024 P16 G1 eval path | twilight | 91.37 [88.88, 93.61] | +0.49 [-0.96, +2.06] |
| ShadowKV-score B1024 P16 G1 eval path | shadowkv | 84.61 [81.36, 87.69] | -6.27 [-8.73, -3.86] |
| oracle-token B1024 | oracle_token | 91.86 [89.50, 94.06] | +0.98 [-0.08, +2.24] |
| random-pages B1024 P16 G1 eval path | random | 25.80 [23.51, 28.18] | -65.08 [-68.15, -61.91] |
| q1024_kv8 | Quest kv8 | 87.63 [84.84, 90.35] | -3.25 [-5.63, -0.87] |
| dense kv8 | dense kv8 | 90.25 [87.60, 92.70] | -0.63 [-1.45, +0.01] |

### Experiment 4.31. Quest at 1,024 tokens on Qwen3.5-2B and 9B, chat prompt against raw prompt, 32K, 360 items

#### Table 4.31.1. Table 1. Accuracy, RULER-9 first-40 (n = 360 per cell, the same items in both modes), 32K, eval path, tail-32, greedy

**What it shows:** rows are the model / mode; the columns are dense, Quest B1024, Quest nd0, oracle-page B1024, think-first % (dense / Quest), hit_cap % (dense / Quest).

| model / mode | dense | Quest B1024 | Quest nd0 | oracle-page B1024 | think-first % (dense / Quest) | hit_cap % (dense / Quest) |
|---|---|---|---|---|---|---|
| 9B raw (the 9B raw-prompt run) | 94.4 | 88.8 | 90.8 | 93.8 | 1.1 / 0.8 | 66.7 / 69.7 |
| 9B chat (the chat-prompt run) | 94.1 | 91.8 | 92.0 | 94.3 | 0.0 / 0.0 | 1.4 / 6.7 |
| 2B raw (the Qwen3.5-2B raw-prompt run) | 77.4 | 62.7 | 63.2 | 74.2 | 11.1 / 25.3 | 64.7 / 79.4 |
| 2B chat (the chat-prompt run) | 90.6 | 85.5 | 85.4 | 87.8 | 0.0 / 0.0 | 1.9 / 2.2 |

#### Table 4.31.2. Table 2. Contrasts, pp [95% CI]

Note from the read: Paired by item: the same RULER rows and the same tokenizer in both modes. Items resampled within task; 10,000 draws; default_rng(0).

**What it shows:** rows are the contrast; the columns are 9B, 2B.

| contrast | 9B | 2B |
|---|---|---|
| chat: Quest - dense | -2.4 [-4.1, -0.7] | -5.1 [-6.7, -3.6] |
| chat: Quest - oracle-page (selection gap) | -2.5 [-4.1, -1.0] | -2.3 [-4.3, -0.3] |
| chat: oracle-page - dense | +0.2 [-0.3, +0.8] | -2.8 [-4.2, -1.4] |
| chat: Quest nd0 - nd2 | +0.2 [-2.1, +2.5] | -0.1 [-2.3, +2.1] |
| dense, chat - raw | -0.2 [-2.3, +1.8] | +13.2 [+10.9, +15.5] |
| Quest-loss change, chat - raw | +3.2 [+0.6, +5.8] | +9.6 [+6.0, +13.1] |
| selection-gap change, chat - raw | +2.5 [-0.2, +5.2] | +9.2 [+5.8, +12.5] |

### Experiment 4.32. Quest at 1,024 tokens across the Qwen3.5 sizes (2B, 9B, 27B), chat and raw prompts, 32K, 360 items

#### Table 4.32.1. - **The size ladder within the family, all in chat mode (paired, same items):**

**What it shows:** rows are the model; the columns are Quest - dense; selection gap.

| model | Quest - dense | selection gap |
|---|---|---|
| 2B | -5.1 [-6.7, -3.6] | -2.3 |
| 9B | -2.4 [-4.1, -0.7] | -2.5 |
| 27B | -0.3 [-1.8, +1.2] | -0.2 |

#### Table 4.32.2. Table. Accuracy, RULER-9 pooled %, n = 360 per cell

**What it shows:** rows are the model / mode; the columns are dense; Quest B1024; Quest nd0; oracle-page; think-first % (dense / Quest); outputs at the token cap % (dense / Quest).

| model / mode | dense | Quest B1024 | Quest nd0 | oracle-page | think-first % (dense / Quest) | outputs at the token cap % (dense / Quest) |
|---|---|---|---|---|---|---|
| 27B chat | 95.0 | 94.7 | 94.9 | 94.9 | 0.0 / 0.0 | 1.9 / 3.1 |
| 9B chat | 94.1 | 91.8 | 92.0 | 94.3 | 0.0 / 0.0 | 1.4 / 6.7 |
| 2B chat | 90.6 | 85.5 | 85.4 | 87.8 | 0.0 / 0.0 | 1.9 / 2.2 |
| 27B raw (the Qwen3.5-27B raw-prompt run) | 78.9 | 73.2 | 74.1 | 78.7 | 22.2 / 23.3 | 80.0 / 86.9 |

#### Table 4.32.3. - cells {'27B chat|dense': 360, '27B chat|Q': 360, '27B chat|Qnd0': 360, '27B chat|OP': 360, '9B chat|dense': 360, '9B chat|Q': 360, '9B chat|Qnd0': 360, '9B chat|OP': 360, '2B chat|dense': 360, '2B chat|Q': 360, '2B chat|Qnd0': 360, '2B chat|OP': 360, '27B raw|dense': 360, '27B raw|Q': 360, '27B raw|Qnd0': 360, '27B raw|OP': 360}

**What it shows:** rows are the cell; the columns are RULER-9 %; think-first %; outputs at the token cap %.

| cell | RULER-9 % | think-first % | outputs at the token cap % | unlabelled column 5 |
|---|---|---|---|---|
| 27B chat | dense | 95.0 | 0.0 | 1.9 |
| 27B chat | Q | 94.7 | 0.0 | 3.1 |
| 27B chat | Qnd0 | 94.9 | 0.0 | 3.3 |
| 27B chat | OP | 94.9 | 0.0 | 1.7 |
| 9B chat | dense | 94.1 | 0.0 | 1.4 |
| 9B chat | Q | 91.8 | 0.0 | 6.7 |
| 9B chat | Qnd0 | 92.0 | 0.0 | 7.5 |
| 9B chat | OP | 94.3 | 0.0 | 1.7 |
| 2B chat | dense | 90.6 | 0.0 | 1.9 |
| 2B chat | Q | 85.5 | 0.0 | 2.2 |
| 2B chat | Qnd0 | 85.4 | 0.0 | 2.8 |
| 2B chat | OP | 87.8 | 0.0 | 2.5 |
| 27B raw | dense | 78.9 | 22.2 | 80.0 |
| 27B raw | Q | 73.2 | 23.3 | 86.9 |
| 27B raw | Qnd0 | 74.1 | 23.1 | 86.7 |
| 27B raw | OP | 78.7 | 22.2 | 80.3 |

#### Table 4.32.4. (the next table of the same section)

**What it shows:** rows are the contrast; the columns are pp [95% CI].

| contrast | pp [95% CI] |
|---|---|
| 27B chat: Quest B1024 - dense | -0.3 [-1.8, +1.2] (n=360) |
| 27B chat: Quest B1024 - oracle-page | -0.2 [-1.7, +1.3] (n=360) |
| 27B chat: oracle-page - dense | -0.1 [-0.9, +0.7] (n=360) |
| 27B chat: Quest nd0 - Quest nd2 | +0.3 [-0.6, +1.3] (n=360) |
| 9B chat: Quest B1024 - dense | -2.4 [-4.1, -0.7] (n=360) |
| 9B chat: Quest B1024 - oracle-page | -2.5 [-4.1, -1.0] (n=360) |
| 9B chat: oracle-page - dense | +0.2 [-0.3, +0.8] (n=360) |
| 9B chat: Quest nd0 - Quest nd2 | +0.2 [-2.1, +2.5] (n=360) |
| 2B chat: Quest B1024 - dense | -5.1 [-6.7, -3.6] (n=360) |
| 2B chat: Quest B1024 - oracle-page | -2.3 [-4.3, -0.3] (n=360) |
| 2B chat: oracle-page - dense | -2.8 [-4.2, -1.4] (n=360) |
| 2B chat: Quest nd0 - Quest nd2 | -0.1 [-2.3, +2.1] (n=360) |
| 27B raw: Quest B1024 - dense | -5.7 [-7.8, -3.8] (n=360) |
| 27B raw: Quest B1024 - oracle-page | -5.6 [-7.7, -3.6] (n=360) |
| 27B raw: oracle-page - dense | -0.2 [-0.4, +0.0] (n=360) |
| 27B raw: Quest nd0 - Quest nd2 | +0.9 [-0.3, +2.2] (n=360) |
| chat: selection gap change, 27B - 9B [paired] | +2.3 [+0.2, +4.4] (n=360) |
| chat: Quest loss change, 27B - 9B [paired] | +2.1 [-0.1, +4.3] (n=360) |
| chat: dense, 27B - 9B [paired] | +0.9 [-1.1, +3.0] (n=360) |
| chat: selection gap change, 27B - 2B [paired] | +2.1 [-0.4, +4.5] (n=360) |
| chat: Quest loss change, 27B - 2B [paired] | +4.8 [+2.7, +6.9] (n=360) |
| chat: dense, 27B - 2B [paired] | +4.4 [+1.7, +7.1] (n=360) |
| 27B: Quest loss change, chat - raw [paired] | +5.4 [+3.0, +7.9] (n=360) |
| 27B: dense, chat - raw [paired] | +16.1 [+13.9, +18.3] (n=360) |

### Experiment 4.33. Quest at 1,024 tokens on Qwen3-14B against Qwen3-8B (and the Llama models), with the loss split by task family, 32K, 360 items

#### Table 4.33.1. Table: estimator loss per family

**What it shows:** rows are the family (n items); the columns are Qwen3-8B (G 4); Qwen3-14B (G 5); 14B - 8B, paired; Llama-3.1-70B, 32K (G 8; the 70B run interim, first three parts, n); Llama-3.1-8B (G 4; the Llama-3.1-8B run 32K); 14B fraction of the 8B-to-70B gap closed.

| family (n items) | Qwen3-8B (G 4) | Qwen3-14B (G 5) | 14B - 8B, paired | Llama-3.1-70B, 32K (G 8; the 70B run interim, first three parts, n) | Llama-3.1-8B (G 4; the Llama-3.1-8B run 32K) | 14B fraction of the 8B-to-70B gap closed |
|---|---|---|---|---|---|---|
| retrieval (160) | +.289 [.230, .352] | +.183 [.130, .237] | **-.106 [-.161, -.050]** | +.068 [.016, .135] (48) | +.081 [.031, .134] | 0.48 |
| qa (80) | +.237 [.113, .362] | +.212 [.113, .312] | -.025 [-.163, +.113] | +.083 [.000, .208] (24) | +.225 [.100, .350] | 0.16 |
| aggregation (80) | +.168 [.119, .218] | +.089 [.043, .135] | **-.079 [-.135, -.023]** | +.079 [.025, .138] (24) | +.147 [.076, .220] | 0.89 |
| tracking (40) | +.020 [.005, .040] | +.030 [.010, .055] | +.010 [-.015, +.035] | .000 [.000, .000] (12) | +.085 [.035, .130] | no gap |

#### Table 4.33.2. Pooled RULER-9 (equal-weight over the 9 tasks, items resampled within task, rng 0), pp

**What it shows:** rows are the rows; the columns are dense; oracle-page; Quest B1024; Quest - dense; oracle-page - Quest; dense - oracle-page.

| row | dense | oracle-page | Quest B1024 | Quest - dense | oracle-page - Quest | dense - oracle-page |
|---|---|---|---|---|---|---|
| Qwen3-8B | 86.6 [84.0, 89.1] | 85.0 [82.3, 87.7] | 62.9 [59.7, 66.2] | -23.7 [-27.2, -20.2] | 22.1 [18.5, 25.8] | 1.6 [-0.4, 3.6] |
| Qwen3-14B | 89.4 [86.9, 91.8] | 88.3 [85.8, 90.6] | 73.1 [69.9, 76.4] | -16.3 [-19.5, -13.1] | 15.2 [12.1, 18.3] | 1.1 [-0.6, 2.9] |
| 14B - 8B, paired | +2.8 [+0.5, +5.1] |  |  | +7.4 [+3.6, +11.2] | **-6.9 [-11.0, -2.7]** | -0.5 [-2.8, +1.9] |

### Experiment 4.34. Quest (G1 and G1m page sharing) and oracle-page at 1,024 tokens across the Qwen3 sizes (8B, 14B, 32B), 32K, 360 items

#### Table 4.34.1. Table (pooled RULER-9, equal weight over 9 tasks, items resampled within task, 10,000 draws, rng 0 re-seeded per contrast; pp)

**What it shows:** rows are the model (GQA group); the columns are dense; Quest G1; Quest G1m; oracle-page; G1 - dense; G1m - dense; G1 - G1m (coverage value); oracle - G1 (estimator loss); dense - oracle.

| model (GQA group) | dense | Quest G1 | Quest G1m | oracle-page | G1 - dense | G1m - dense | G1 - G1m (coverage value) | oracle - G1 (estimator loss) | dense - oracle |
|---|---|---|---|---|---|---|---|---|
| Qwen3-8B (G 4) | 86.6 [84.0, 89.1] | 62.9 [59.7, 66.2] | 41.5 [38.5, 44.7] | 85.0 [82.3, 87.7] | -23.7 [-27.2, -20.2] | -45.1 [-48.8, -41.4] | +21.4 [+17.6, +25.2] | +22.1 [+18.5, +25.8] | +1.6 [-0.4, +3.6] |
| Qwen3-14B (G 5) | 89.4 [86.9, 91.8] | 73.1 [69.9, 76.4] | 54.5 [51.5, 57.6] | 88.3 [85.8, 90.6] | -16.3 [-19.5, -13.1] | -34.9 [-38.4, -31.3] | +18.6 [+15.1, +22.1] | +15.2 [+12.1, +18.3] | +1.1 [-0.6, +2.9] |
| Qwen3-32B (G 8) | 88.6 [86.2, 91.0] | 68.5 [65.3, 71.6] | 46.7 [43.6, 49.8] | 86.5 [84.1, 89.0] | -20.1 [-23.7, -16.6] | -41.9 [-45.7, -38.2] | +21.8 [+18.2, +25.6] | +18.1 [+14.6, +21.6] | +2.0 [+0.6, +3.5] |

#### Table 4.34.2. Table (pooled RULER-9, equal weight over 9 tasks, items resampled within task, 10,000 draws, rng 0 re-seeded per contrast; pp)

Note from the read: (the next table of the same section)

**What it shows:** rows are the paired contrast (by item, n 360); the columns are G1 - dense; G1m - dense; DiD (G1 - G1m); estimator loss (oracle - G1); dense.

| paired contrast (by item, n 360) | G1 - dense | G1m - dense | DiD (G1 - G1m) | estimator loss (oracle - G1) | dense |
|---|---|---|---|---|---|
| 14B - 8B (G1m read) | +7.4 [+3.6, +11.2] | +10.3 [+6.1, +14.6] | -2.9 [-7.8, +1.8] | -6.9 [-11.0, -2.7] | +2.8 [+0.5, +5.1] |
| **32B - 14B** | -3.8 [-8.1, +0.5] | **-7.1 [-11.6, -2.6]** | +3.2 [-1.6, +8.1] | +2.9 [-1.2, +6.9] | -0.8 [-3.1, +1.4] |
| 32B - 8B | +3.6 [-0.9, +8.0] | +3.2 [-1.2, +7.7] | +0.4 [-4.7, +5.3] | -4.0 [-8.4, +0.4] | +2.0 [-0.3, +4.2] |

### Experiment 4.35. Why Quest loses less on Qwen3-14B than on Qwen3-8B: attention concentration and the bound, Quest at 1,024 tokens, 32K, two tasks (niah_multikey_2 and cwe, 80 paired rows)

#### Table 4.35.1. Table (per row: mean over logged layers of the head-mean of each step's value; paired 14B - 8B by item, 2 tasks equal weight, 10,000 draws, rng 0 re-seeded per contrast)

**What it shows:** rows are the metric; the columns are 8B nmk2; 8B cwe; 14B nmk2; 14B cwe; paired 14B - 8B [95% CI]; per task (nmk2 / cwe).

| metric | 8B nmk2 | 8B cwe | 14B nmk2 | 14B cwe | paired 14B - 8B [95% CI] | per task (nmk2 / cwe) |
|---|---|---|---|---|---|---|
| **ent** (dense attention entropy, nats) | 4.143 | 3.980 | 4.137 | 3.845 | **-0.0708 [-0.0930, -0.0499]** | -0.0066 / -0.1349 |
| **topk_recall** (share of oracle's top-k pages Quest also picks) | 0.4533 | 0.4956 | 0.4520 | 0.4839 | **-0.0065 [-0.0094, -0.0036]** | -0.0014 / -0.0117 |
| rho (Spearman, bound vs true page max) | 0.7555 | 0.7998 | 0.7550 | 0.8019 | +0.0008 [-0.0002, +0.0019] | -0.0004 / +0.0021 |
| mass_sel (dense mass on Quest's selection) | 0.6929 | 0.7750 | 0.6951 | 0.7892 | +0.0082 [+0.0040, +0.0126] | +0.0022 / +0.0142 |
| top10 (share of dense top-10 tokens selected) | 0.8185 | 0.8941 | 0.8245 | 0.9007 | +0.0063 [+0.0025, +0.0101] | +0.0059 / +0.0066 |
| sink_mass (first page) | 0.1936 | 0.1773 | 0.2185 | 0.2094 | +0.0285 [+0.0264, +0.0305] | +0.0249 / +0.0321 |
| recent_mass (last 2 pages) | 0.3226 | 0.3139 | 0.3042 | 0.2983 | -0.0170 [-0.0198, -0.0142] | -0.0184 / -0.0155 |
| flat_ratio (bound noise / page signal) | 0.7221 | 0.6416 | 0.7277 | 0.6412 | +0.0026 [+0.0005, +0.0048] | +0.0056 / -0.0003 |
| bound_ok | 1.000 | 1.000 | 1.000 | 1.000 | 0 | 0 / 0 |
| slack (logit units, scale-dependent) | 201.4 | 182.7 | 201.3 | 182.2 | -0.34 [-0.77, +0.12] | -0.12 / -0.55 |
| Quest G1 accuracy (%) | 27.5 | 46.5 | 50.0 | 66.5 |  |  |

#### Table 4.35.2. ADDENDUM 1 : CPU-only re-reads for rivals 3 and 4

**What it shows:** rows are the quantity; the columns are paired 14B - 8B [95% CI]; nmk2 / cwe.

| quantity | paired 14B - 8B [95% CI] | nmk2 / cwe |
|---|---|---|
| dense mass on content (1 - first page - last 2 pages) | **-0.0115 [-0.0148, -0.0083]** | -0.0065 / -0.0165 |
| L = mass_sel - first page - last 2 pages (LOWER BOUND on the content mass Quest captures) | -0.0033 [-0.0082, +0.0018] | -0.0042 / -0.0024 |
| L / content mass | +0.0052 [-0.0035, +0.0142] | -0.0036 / +0.0139 |
| top1_far (share of head-steps whose top-1 token is in content) | +0.0087 [+0.0031, +0.0144] | -0.0110 / +0.0284 |
| ANSWER steps (first 3 generated): entropy | **-0.133 [-0.166, -0.105]** | -0.116 / -0.151 |
| answer steps: mass_sel | +0.013 [+0.008, +0.019] | +0.009 / +0.017 |
| answer steps: first-page mass | **+0.029 [+0.027, +0.032]** | +0.026 / +0.033 |
| answer steps: L (lower bound, content captured) | **-0.0168 [-0.0209, -0.0126]** | -0.0198 / -0.0138 |
| answer steps: top1_far | -0.0128 [-0.0194, -0.0062] | -0.0158 / -0.0097 |
| answer steps: topk_recall | -0.0008 [-0.0034, +0.0016] | +0.0008 / -0.0025 |
| question-tail steps: entropy | -0.0704 [-0.0801, -0.0610] | +0.0123 / -0.1532 |

### Experiment 4.36. Page size (16, 32, 64 tokens) and KV precision for Quest at 1,024 tokens on Qwen3.5-9B, chat prompt, 32K, 360 items

#### Table 4.36.1. Data

**What it shows:** rows are the arm; the columns are RULER-9 %; - dense; outputs at the token cap %.

| arm | RULER-9 % | - dense | outputs at the token cap % |
|---|---|---|---|
| dense (bf16) | 94.1 |  | 1.4 |
| dense KV8 | 94.3 | +0.2 [-0.2, +0.8] | 1.9 |
| Quest P16 (anchor) | 91.8 | -2.4 [-4.1, -0.7] | 6.7 |
| Quest P32 | 81.4 | -12.7 [-15.9, -9.4] | 12.2 |
| Quest P64 | 69.6 | -24.5 [-27.9, -21.1] | 16.1 |
| Quest P16 KV8 | 92.5 | -1.6 [-3.3, +0.0] | 8.1 |

#### Table 4.36.2. Per task (95% CI)

**What it shows:** rows are the task; the columns are page 32 - page 16; page 64 - page 16.

| task | page 32 - page 16 | page 64 - page 16 |
|---|---|---|
| niah_multikey_2 | -50.0 [-65.0, -35.0] | -80.0 [-92.5, -67.5] |
| qa_1 | -22.5 [-37.5, -7.5] | -47.5 [-62.5, -32.5] |
| cwe | -12.5 [-22.2, -3.0] | -27.5 [-37.2, -17.8] |
| qa_2 | - | -27.5 [-45.0, -10.0] |

### Experiment 4.37. Dense leading layers (0, 1, 2, 4, 8) for Quest at 1,024 tokens on Qwen3.5-9B, chat prompt, 32K, 360 items

#### Table 4.37.1. Data

**What it shows:** rows are the arm; the columns are RULER-9 %; Quest - dense (paired); outputs at the token cap %.

| arm | RULER-9 % | Quest - dense (paired) | outputs at the token cap % |
|---|---|---|---|
| dense | 94.1 |  | 1.4 |
| nd0 | 92.0 | -2.2 [-4.5, +0.1] | 7.5 |
| nd1 | 91.8 | -2.3 [-4.4, -0.2] | 7.8 |
| nd2 (anchor) | 91.8 | -2.4 [-4.1, -0.7] | 6.7 |
| nd4 | 93.6 | -0.5 [-1.8, +0.8] | 5.3 |
| nd8 | 94.1 | +0.0 [+0.0, +0.0] | 1.4 |

### Experiment 4.38. Dense leading layers for Quest at 1,024 tokens on Qwen3-8B against Qwen3.5-9B, chat prompt, 32K

#### Table 4.38.1. Data

**What it shows:** rows are the dense leading layers; the columns are 8B Quest - dense; 8B outputs at the token cap %; 9B Quest - dense; 9B outputs at the token cap %.

| dense leading layers | 8B Quest - dense | 8B outputs at the token cap % | 9B Quest - dense | 9B outputs at the token cap % |
|---|---|---|---|---|
| dense | (86.6%) | 3.9 | (94.1%) | 1.4 |
| 0 | -41.9 [-45.6, -38.2] | 38.6 | -2.2 [-4.5, +0.1] | 7.5 |
| 1 | -29.1 [-32.5, -25.6] | 29.4 | -2.3 [-4.4, -0.2] | 7.8 |
| 2 (anchor) | -23.7 [-27.1, -20.2] | 22.5 | -2.4 [-4.1, -0.7] | 6.7 |
| 4 | -22.0 [-25.3, -18.8] | 26.7 | -0.5 [-1.8, +0.8] | 5.3 |
| 8 | -17.7 [-20.8, -14.5] | 18.9 | +0.0 [+0.0, +0.0] (= dense, 360/360 tokens) | 1.4 |

#### Table 4.38.2. 8B increments, paired

**What it shows:** rows are the step; the columns are 8B increment.

| step | 8B increment |
|---|---|
| nd1 - nd0 | **+12.8 [+9.6, +16.0]** |
| nd2 - nd1 | +5.4 [+2.5, +8.3] |
| nd4 - nd2 | +1.6 [-1.4, +4.7] |
| nd8 - nd4 | +4.3 [+1.2, +7.5] |

#### Table 4.38.3. 8B per task, nd8 - nd0

**What it shows:** rows are the task; the columns are 8B nd8 - nd0.

| task | 8B nd8 - nd0 |
|---|---|
| niah_multivalue | +63.1 [+53.1, +72.5] |
| niah_multiquery | +51.2 [+41.2, +60.6] |
| qa_1 | +40.0 [+25.0, +55.0] |
| niah_multikey_2 | +20.0 [+7.5, +35.0] |
| niah_single_2 | +17.5 [+7.5, +30.0] |
| qa_2 | +12.5 [+0.0, +27.5] |
| vt | +9.0 [-0.0, +18.5] |
| cwe | +4.7 [-3.2, +12.5] |
| fwe | -0.0 [-5.8, +5.8] |

#### Table 4.38.4. Layer share (8/36 on the 8B vs 8/8 on the 9B)

Note from the read: The gap persists at an equal protected fraction (descriptive, unpaired):

**What it shows:** rows are the fraction of KV layers protected; the columns are 9B; 8B.

| fraction of KV layers protected | 9B | 8B |
|---|---|---|
| ≈ 11-13% | nd1 (12.5%): -2.3 | nd4 (11.1%): -22.0 |
| ≈ 22-25% | nd2 (25%): -2.4 | nd8 (22.2%): -17.7 |

#### Table 4.38.5. ADDENDUM (coordinator 20:3xZ): the four named rivals, with numbers

**What it shows:** rows are the 8B arm; the columns are gross loss pp; from cap rows (n); from wrong-answer rows (n).

| 8B arm | gross loss pp | from cap rows (n) | from wrong-answer rows (n) |
|---|---|---|---|
| nd0 | 42.9 | 21.1 (112) | 21.8 (108) |
| nd1 | 30.3 | 10.0 (68) | 20.3 (106) |
| nd2 | 24.9 | 6.2 (41) | 18.7 (106) |
| nd4 | 23.4 | 6.6 (51) | 16.8 (87) |
| nd8 | 19.5 | 3.4 (24) | 16.1 (91) |

### Experiment 4.39. Prefill and decode timing at 32K on Llama-3-8B-Instruct-Gradient-1048k, one A100-40GB: LServe at 4,096 tokens (selection every 4 steps), the same engine's dense, vLLM dense, StreamingLLM and XAttention

#### Table 4.39.1. One pod, 3 reps, order rotated each rep; median [min, max] over reps

**What it shows:** rows are the configuration; the columns are context; TTFT s; TPOT ms; reps.

| configuration | context | TTFT s | TPOT ms | reps |
|---|---|---|---|---|
| HF dense | 32768 | 3.498 [3.496, 3.502] | 35.29 [35.23, 37.94] | 3 |
| LServe (official engine) | 32768 | 2.514 [2.512, 2.532] | 13.32 [12.60, 17.34] | 3 |
| OmniServe dense | 32768 | 2.563 [2.563, 2.563] | 17.71 [17.61, 17.75] | 3 |
| StreamingLLM | 32768 | 3.464 [3.463, 3.470] | 31.28 [31.11, 32.03] | 3 |
| vLLM dense | 32768 | 3.372 [3.371, 3.525] | 16.64 [16.31, 16.68] | 3 |
| XAttention llama31 table | 32768 | 3.090 [3.082, 3.129] | 35.56 [30.02, 40.80] | 3 |

#### Table 4.39.2. Paired ratios vs vLLM dense (per rep, then median [min, max])

**What it shows:** rows are the configuration; the columns are TTFT ratio; TPOT ratio; reps.

| configuration | TTFT ratio | TPOT ratio | reps |
|---|---|---|---|
| HF dense | 1.037 [0.992, 1.038] | 2.164 [2.112, 2.280] | 3 |
| LServe (official engine) | 0.745 [0.718, 0.746] | 0.799 [0.757, 1.063] | 3 |
| OmniServe dense | 0.760 [0.727, 0.760] | 1.064 [1.058, 1.086] | 3 |
| StreamingLLM | 1.027 [0.984, 1.028] | 1.875 [1.870, 1.964] | 3 |
| XAttention llama31 table | 0.916 [0.874, 0.928] | 2.181 [1.799, 2.452] | 3 |

### Experiment 4.40. Prefill and decode timing at 128K on Llama-3-8B-Instruct-Gradient-1048k, one A100-40GB: LServe at 4,096 tokens (selection every 4 steps), vLLM dense and StreamingLLM

#### Table 4.40.1. One pod, 3 reps, order rotated each rep; median [min, max] over reps

**What it shows:** rows are the configuration; the columns are context; TTFT s; TPOT ms; reps.

| configuration | context | TTFT s | TPOT ms | reps |
|---|---|---|---|---|
| HF dense | 131072 | 37.012 [32.778, 37.477] | 45.52 [45.47, 90.30] | 3 |
| LServe (official engine) | 131072 | 17.409 [17.399, 17.415] | 13.63 [13.62, 15.36] | 3 |
| StreamingLLM | 131072 | 30.242 [30.203, 31.912] | 43.10 [20.76, 54.95] | 3 |
| vLLM dense | 131072 | 32.368 [32.303, 33.900] | 28.17 [13.81, 28.19] | 3 |

#### Table 4.40.2. Paired ratios vs vLLM dense (per rep, then median [min, max])

**What it shows:** rows are the configuration; the columns are TTFT ratio; TPOT ratio; reps.

| configuration | TTFT ratio | TPOT ratio | reps |
|---|---|---|---|
| HF dense | 1.092 [1.015, 1.158] | 3.203 [1.614, 3.296] | 3 |
| LServe (official engine) | 0.538 [0.514, 0.539] | 0.545 [0.483, 0.986] | 3 |
| StreamingLLM | 0.935 [0.934, 0.941] | 1.529 [1.503, 1.951] | 3 |

### Experiment 4.41. Decode-step time composed from measured kernels on Qwen3.5-9B shapes at 32K, 64K and 128K, one A100-40GB: every method by budget, and the levers at 1,024 tokens

#### Table 4.41.1. Table 1: measured parts (ms, median of 3 reps)

**What it shows:** rows are the context; the columns are HF dense decode step; per-layer dense SDPA (GQA); per-layer dense FA2; 8 layers' SDPA share of the HF step; prefill (chunked) s.

| context | HF dense decode step | per-layer dense SDPA (GQA) | per-layer dense FA2 | 8 layers' SDPA share of the HF step | prefill (chunked) s |
|---|---|---|---|---|---|
| 32768 | 40.39 | 0.13224 | 0.13174 | 0.0262 | 58.71 |
| 65536 | 40.79 | 0.22739 | 0.2271 | 0.0446 | 14.9 |
| 131072 | 41.67 | 0.41378 | 0.41346 | 0.0794 | 42.65 |

#### Table 4.41.2. Table 2: composed TPOT (ms) and speedup vs dense, page 16, nd 2 (6 sparse full-attention layers). a = vs the measured HF step; b = FA2-everywhere baseline

**What it shows:** rows are the context; the columns are method; B; selector ms / layer; attention ms / layer; TPOT a; speedup a; TPOT b; speedup b.

| context | method | B | selector ms / layer | attention ms / layer | TPOT a | speedup a | TPOT b | speedup b |
|---|---|---|---|---|---|---|---|---|
| 32768 | Quest | 512 | 0.13439 | 0.19768 | 41.592 | 0.9712 | 41.591 | 0.9711 |
| 32768 | RocketKV-score | 512 | 0.22617 | 0.19768 | 42.142 | 0.9585 | 42.141 | 0.9584 |
| 32768 | Twilight-score | 512 | 0.11892 | 0.19768 | 41.499 | 0.9733 | 41.498 | 0.9733 |
| 32768 | ShadowKV-score | 512 | 0.05866 | 0.19768 | 41.137 | 0.9819 | 41.136 | 0.9818 |
| 32768 | Random | 512 | 0.03699 | 0.19768 | 41.007 | 0.985 | 41.006 | 0.9849 |
| 32768 | oracle-page | 512 | 0.15425 | 0.19768 | 41.711 | 0.9684 | 41.71 | 0.9683 |
| 32768 | StreamingLLM | 512 | 0.0 | 0.07159 | 40.029 | 1.0091 | 40.028 | 1.009 |
| 32768 | SnapKV | 512 | 0.0 | 0.07159 | 40.029 | 1.0091 | 40.028 | 1.009 |
| 32768 | H2O | 512 | 0.09305 | 0.07159 | 40.587 | 0.9952 | 40.586 | 0.9951 |
| 32768 | Oracle-token | 512 | 0.0 | 0.32944 | 41.576 | 0.9715 | 41.575 | 0.9715 |
| 32768 | Quest | 1024 | 0.12859 | 0.19959 | 41.568 | 0.9717 | 41.567 | 0.9716 |
| 32768 | RocketKV-score | 1024 | 0.21837 | 0.19959 | 42.107 | 0.9593 | 42.106 | 0.9592 |
| 32768 | Twilight-score | 1024 | 0.12057 | 0.19959 | 41.52 | 0.9728 | 41.519 | 0.9728 |
| 32768 | ShadowKV-score | 1024 | 0.05375 | 0.19959 | 41.119 | 0.9823 | 41.118 | 0.9823 |
| 32768 | Random | 1024 | 0.03829 | 0.19959 | 41.027 | 0.9846 | 41.026 | 0.9845 |
| 32768 | oracle-page | 1024 | 0.15692 | 0.19959 | 41.738 | 0.9678 | 41.737 | 0.9677 |
| 32768 | StreamingLLM | 1024 | 0.0 | 0.07173 | 40.03 | 1.0091 | 40.029 | 1.009 |
| 32768 | SnapKV | 1024 | 0.0 | 0.07173 | 40.03 | 1.0091 | 40.029 | 1.009 |
| 32768 | H2O | 1024 | 0.09313 | 0.07173 | 40.588 | 0.9952 | 40.587 | 0.9951 |
| 32768 | Oracle-token | 1024 | 0.0 | 0.32968 | 41.577 | 0.9715 | 41.576 | 0.9714 |
| 32768 | Quest | 2048 | 0.12851 | 0.19928 | 41.566 | 0.9718 | 41.565 | 0.9717 |
| 32768 | RocketKV-score | 2048 | 0.21828 | 0.19928 | 42.105 | 0.9593 | 42.104 | 0.9593 |
| 32768 | Twilight-score | 2048 | 0.12064 | 0.19928 | 41.519 | 0.9729 | 41.518 | 0.9728 |
| 32768 | ShadowKV-score | 2048 | 0.05401 | 0.19928 | 41.119 | 0.9823 | 41.118 | 0.9823 |
| 32768 | Random | 2048 | 0.03839 | 0.19928 | 41.025 | 0.9846 | 41.024 | 0.9845 |
| 32768 | oracle-page | 2048 | 0.15848 | 0.19928 | 41.746 | 0.9676 | 41.745 | 0.9675 |
| 32768 | StreamingLLM | 2048 | 0.0 | 0.07194 | 40.031 | 1.009 | 40.03 | 1.009 |
| 32768 | SnapKV | 2048 | 0.0 | 0.07194 | 40.031 | 1.009 | 40.03 | 1.009 |
| 32768 | H2O | 2048 | 0.09319 | 0.07194 | 40.59 | 0.9951 | 40.589 | 0.9951 |
| 32768 | Oracle-token | 2048 | 0.0 | 0.33571 | 41.614 | 0.9707 | 41.613 | 0.9706 |
| 32768 | Quest | 4096 | 0.12865 | 0.20618 | 41.608 | 0.9708 | 41.607 | 0.9707 |
| 32768 | RocketKV-score | 4096 | 0.21842 | 0.20618 | 42.147 | 0.9584 | 42.146 | 0.9583 |
| 32768 | Twilight-score | 4096 | 0.1365 | 0.20618 | 41.655 | 0.9697 | 41.654 | 0.9696 |
| 32768 | ShadowKV-score | 4096 | 0.05926 | 0.20618 | 41.192 | 0.9806 | 41.191 | 0.9805 |
| 32768 | Random | 4096 | 0.05273 | 0.20618 | 41.153 | 0.9815 | 41.152 | 0.9815 |
| 32768 | oracle-page | 4096 | 0.17268 | 0.20618 | 41.872 | 0.9647 | 41.871 | 0.9646 |
| 32768 | StreamingLLM | 4096 | 0.0 | 0.07222 | 40.033 | 1.009 | 40.032 | 1.0089 |
| 32768 | SnapKV | 4096 | 0.0 | 0.07222 | 40.033 | 1.009 | 40.032 | 1.0089 |
| 32768 | H2O | 4096 | 0.09262 | 0.07222 | 40.588 | 0.9952 | 40.587 | 0.9951 |
| 32768 | Oracle-token | 4096 | 0.0 | 0.42329 | 42.139 | 0.9586 | 42.138 | 0.9585 |
| 65536 | Quest | 512 | 0.13409 | 0.19676 | 41.41 | 0.985 | 41.409 | 0.985 |
| 65536 | RocketKV-score | 512 | 0.22676 | 0.19676 | 41.966 | 0.972 | 41.965 | 0.9719 |
| 65536 | Twilight-score | 512 | 0.19011 | 0.19676 | 41.746 | 0.9771 | 41.745 | 0.977 |
| 65536 | ShadowKV-score | 512 | 0.05967 | 0.19676 | 40.963 | 0.9957 | 40.962 | 0.9957 |
| 65536 | Random | 512 | 0.05077 | 0.19676 | 40.91 | 0.997 | 40.909 | 0.997 |
| 65536 | oracle-page | 512 | 0.27442 | 0.19676 | 42.252 | 0.9654 | 42.251 | 0.9653 |
| 65536 | StreamingLLM | 512 | 0.0 | 0.07177 | 39.855 | 1.0234 | 39.854 | 1.0234 |
| 65536 | SnapKV | 512 | 0.0 | 0.07177 | 39.855 | 1.0234 | 39.854 | 1.0234 |
| 65536 | H2O | 512 | 0.09354 | 0.07177 | 40.416 | 1.0092 | 40.416 | 1.0092 |
| 65536 | Oracle-token | 512 | 0.0 | 0.38787 | 41.752 | 0.9769 | 41.751 | 0.9769 |
| 65536 | Quest | 1024 | 0.12808 | 0.19833 | 41.383 | 0.9856 | 41.382 | 0.9856 |
| 65536 | RocketKV-score | 1024 | 0.21823 | 0.19833 | 41.924 | 0.9729 | 41.923 | 0.9729 |
| 65536 | Twilight-score | 1024 | 0.19199 | 0.19833 | 41.766 | 0.9766 | 41.766 | 0.9766 |
| 65536 | ShadowKV-score | 1024 | 0.05998 | 0.19833 | 40.974 | 0.9955 | 40.974 | 0.9954 |
| 65536 | Random | 1024 | 0.05179 | 0.19833 | 40.925 | 0.9967 | 40.925 | 0.9966 |
| 65536 | oracle-page | 1024 | 0.27928 | 0.19833 | 42.29 | 0.9645 | 42.29 | 0.9645 |
| 65536 | StreamingLLM | 1024 | 0.0 | 0.07155 | 39.854 | 1.0235 | 39.853 | 1.0234 |
| 65536 | SnapKV | 1024 | 0.0 | 0.07155 | 39.854 | 1.0235 | 39.853 | 1.0234 |
| 65536 | H2O | 1024 | 0.09406 | 0.07155 | 40.418 | 1.0092 | 40.418 | 1.0091 |
| 65536 | Oracle-token | 1024 | 0.0 | 0.40841 | 41.875 | 0.9741 | 41.874 | 0.974 |
| 65536 | Quest | 2048 | 0.12936 | 0.19956 | 41.398 | 0.9853 | 41.397 | 0.9852 |
| 65536 | RocketKV-score | 2048 | 0.21962 | 0.19956 | 41.94 | 0.9726 | 41.939 | 0.9725 |
| 65536 | Twilight-score | 2048 | 0.1922 | 0.19956 | 41.775 | 0.9764 | 41.774 | 0.9764 |
| 65536 | ShadowKV-score | 2048 | 0.0594 | 0.19956 | 40.978 | 0.9954 | 40.978 | 0.9953 |
| 65536 | Random | 2048 | 0.05238 | 0.19956 | 40.936 | 0.9964 | 40.935 | 0.9964 |
| 65536 | oracle-page | 2048 | 0.28421 | 0.19956 | 42.327 | 0.9637 | 42.326 | 0.9636 |
| 65536 | StreamingLLM | 2048 | 0.0 | 0.07188 | 39.856 | 1.0234 | 39.855 | 1.0234 |
| 65536 | SnapKV | 2048 | 0.0 | 0.07188 | 39.856 | 1.0234 | 39.855 | 1.0234 |
| 65536 | H2O | 2048 | 0.0933 | 0.07188 | 40.416 | 1.0092 | 40.415 | 1.0092 |
| 65536 | Oracle-token | 2048 | 0.0 | 0.45383 | 42.147 | 0.9678 | 42.147 | 0.9677 |
| 65536 | Quest | 4096 | 0.12883 | 0.20829 | 41.447 | 0.9841 | 41.447 | 0.9841 |
| 65536 | RocketKV-score | 4096 | 0.22678 | 0.20829 | 42.035 | 0.9704 | 42.034 | 0.9703 |
| 65536 | Twilight-score | 4096 | 0.20713 | 0.20829 | 41.917 | 0.9731 | 41.916 | 0.973 |
| 65536 | ShadowKV-score | 4096 | 0.07396 | 0.20829 | 41.118 | 0.992 | 41.117 | 0.992 |
| 65536 | Random | 4096 | 0.06689 | 0.20829 | 41.076 | 0.993 | 41.075 | 0.993 |
| 65536 | oracle-page | 4096 | 0.29397 | 0.20829 | 42.438 | 0.9611 | 42.437 | 0.9611 |
| 65536 | StreamingLLM | 4096 | 0.0 | 0.07226 | 39.858 | 1.0234 | 39.857 | 1.0233 |
| 65536 | SnapKV | 4096 | 0.0 | 0.07226 | 39.858 | 1.0234 | 39.857 | 1.0233 |
| 65536 | H2O | 4096 | 0.09296 | 0.07226 | 40.416 | 1.0092 | 40.415 | 1.0092 |
| 65536 | Oracle-token | 4096 | 0.0 | 0.54429 | 42.69 | 0.9555 | 42.69 | 0.9554 |
| 131072 | Quest | 512 | 0.15783 | 0.1967 | 41.313 | 1.0086 | 41.312 | 1.0086 |
| 131072 | RocketKV-score | 512 | 0.29426 | 0.1967 | 42.132 | 0.989 | 42.131 | 0.989 |
| 131072 | Twilight-score | 512 | 0.33757 | 0.1967 | 42.392 | 0.9829 | 42.391 | 0.9829 |
| 131072 | ShadowKV-score | 512 | 0.096 | 0.1967 | 40.942 | 1.0177 | 40.941 | 1.0177 |
| 131072 | Random | 512 | 0.07899 | 0.1967 | 40.84 | 1.0203 | 40.839 | 1.0202 |
| 131072 | oracle-page | 512 | 0.50385 | 0.1967 | 43.389 | 0.9603 | 43.389 | 0.9603 |
| 131072 | StreamingLLM | 512 | 0.0 | 0.07158 | 39.615 | 1.0518 | 39.615 | 1.0518 |
| 131072 | SnapKV | 512 | 0.0 | 0.07158 | 39.615 | 1.0518 | 39.615 | 1.0518 |
| 131072 | H2O | 512 | 0.09333 | 0.07158 | 40.175 | 1.0372 | 40.175 | 1.0371 |
| 131072 | Oracle-token | 512 | 0.0 | 0.60737 | 42.83 | 0.9729 | 42.829 | 0.9728 |
| 131072 | Quest | 1024 | 0.15758 | 0.1968 | 41.312 | 1.0086 | 41.312 | 1.0086 |
| 131072 | RocketKV-score | 1024 | 0.28229 | 0.1968 | 42.06 | 0.9907 | 42.06 | 0.9906 |
| 131072 | Twilight-score | 1024 | 0.3402 | 0.1968 | 42.408 | 0.9826 | 42.407 | 0.9825 |
| 131072 | ShadowKV-score | 1024 | 0.10041 | 0.1968 | 40.969 | 1.0171 | 40.969 | 1.017 |
| 131072 | Random | 1024 | 0.08018 | 0.1968 | 40.848 | 1.0201 | 40.847 | 1.02 |
| 131072 | oracle-page | 1024 | 0.50739 | 0.1968 | 43.411 | 0.9599 | 43.41 | 0.9598 |
| 131072 | StreamingLLM | 1024 | 0.0 | 0.07124 | 39.613 | 1.0519 | 39.613 | 1.0518 |
| 131072 | SnapKV | 1024 | 0.0 | 0.07124 | 39.613 | 1.0519 | 39.613 | 1.0518 |
| 131072 | H2O | 1024 | 0.09357 | 0.07124 | 40.175 | 1.0372 | 40.174 | 1.0371 |
| 131072 | Oracle-token | 1024 | 0.0 | 0.62834 | 42.956 | 0.97 | 42.955 | 0.97 |
| 131072 | Quest | 2048 | 0.1559 | 0.19826 | 41.311 | 1.0087 | 41.31 | 1.0086 |
| 131072 | RocketKV-score | 2048 | 0.28441 | 0.19826 | 42.082 | 0.9902 | 42.081 | 0.9901 |
| 131072 | Twilight-score | 2048 | 0.34057 | 0.19826 | 42.419 | 0.9823 | 42.418 | 0.9823 |
| 131072 | ShadowKV-score | 2048 | 0.10187 | 0.19826 | 40.987 | 1.0166 | 40.986 | 1.0166 |
| 131072 | Random | 2048 | 0.0807 | 0.19826 | 40.86 | 1.0198 | 40.859 | 1.0198 |
| 131072 | oracle-page | 2048 | 0.51315 | 0.19826 | 43.454 | 0.9589 | 43.454 | 0.9589 |
| 131072 | StreamingLLM | 2048 | 0.0 | 0.07164 | 39.616 | 1.0518 | 39.615 | 1.0518 |
| 131072 | SnapKV | 2048 | 0.0 | 0.07164 | 39.616 | 1.0518 | 39.615 | 1.0518 |
| 131072 | H2O | 2048 | 0.09305 | 0.07164 | 40.174 | 1.0372 | 40.173 | 1.0372 |
| 131072 | Oracle-token | 2048 | 0.0 | 0.67062 | 43.21 | 0.9643 | 43.209 | 0.9643 |
| 131072 | Quest | 4096 | 0.17904 | 0.20976 | 41.519 | 1.0036 | 41.518 | 1.0036 |
| 131072 | RocketKV-score | 4096 | 0.32137 | 0.20976 | 42.373 | 0.9834 | 42.372 | 0.9833 |
| 131072 | Twilight-score | 4096 | 0.35618 | 0.20976 | 42.582 | 0.9786 | 42.581 | 0.9785 |
| 131072 | ShadowKV-score | 4096 | 0.11617 | 0.20976 | 41.141 | 1.0128 | 41.141 | 1.0128 |
| 131072 | Random | 4096 | 0.09505 | 0.20976 | 41.015 | 1.0159 | 41.014 | 1.0159 |
| 131072 | oracle-page | 4096 | 0.53504 | 0.20976 | 43.655 | 0.9545 | 43.654 | 0.9545 |
| 131072 | StreamingLLM | 4096 | 0.0 | 0.07172 | 39.616 | 1.0518 | 39.616 | 1.0518 |
| 131072 | SnapKV | 4096 | 0.0 | 0.07172 | 39.616 | 1.0518 | 39.616 | 1.0518 |
| 131072 | H2O | 4096 | 0.09274 | 0.07172 | 40.173 | 1.0372 | 40.172 | 1.0372 |
| 131072 | Oracle-token | 4096 | 0.0 | 0.76213 | 43.759 | 0.9522 | 43.758 | 0.9522 |

#### Table 4.41.3. Table 3: levers at B1024 (one factor from the page 16 / nd 2 anchor)

**What it shows:** rows are the context; the columns are method; lever; TPOT a; speedup a; speedup b.

| context | method | lever | TPOT a | speedup a | speedup b |
|---|---|---|---|---|---|
| 32768 | Quest | page 32 | 41.605 | 0.9709 | 0.9708 |
| 32768 | Quest | page 64 | 41.596 | 0.9711 | 0.971 |
| 32768 | Quest | nd 0 (8 sparse layers) | 41.96 | 0.9626 | 0.9625 |
| 32768 | Quest | nd 4 (4 sparse layers) | 41.177 | 0.981 | 0.9809 |
| 32768 | Quest | nd 6 (2 sparse layers) | 40.785 | 0.9904 | 0.9904 |
| 32768 | RocketKV-score | page 32 | 42.152 | 0.9583 | 0.9582 |
| 32768 | RocketKV-score | page 64 | 42.144 | 0.9585 | 0.9584 |
| 32768 | RocketKV-score | nd 0 (8 sparse layers) | 42.679 | 0.9464 | 0.9463 |
| 32768 | RocketKV-score | nd 4 (4 sparse layers) | 41.536 | 0.9725 | 0.9724 |
| 32768 | RocketKV-score | nd 6 (2 sparse layers) | 40.964 | 0.9861 | 0.986 |
| 32768 | Twilight-score | page 32 | 41.466 | 0.9741 | 0.974 |
| 32768 | Twilight-score | page 64 | 41.397 | 0.9757 | 0.9757 |
| 32768 | Twilight-score | nd 0 (8 sparse layers) | 41.896 | 0.9641 | 0.964 |
| 32768 | Twilight-score | nd 4 (4 sparse layers) | 41.144 | 0.9817 | 0.9817 |
| 32768 | Twilight-score | nd 6 (2 sparse layers) | 40.769 | 0.9908 | 0.9908 |
| 32768 | ShadowKV-score | page 32 | 41.147 | 0.9817 | 0.9816 |
| 32768 | ShadowKV-score | page 64 | 41.139 | 0.9819 | 0.9818 |
| 32768 | ShadowKV-score | nd 0 (8 sparse layers) | 41.362 | 0.9766 | 0.9765 |
| 32768 | ShadowKV-score | nd 4 (4 sparse layers) | 40.877 | 0.9881 | 0.9881 |
| 32768 | ShadowKV-score | nd 6 (2 sparse layers) | 40.635 | 0.994 | 0.994 |
| 32768 | Random | page 32 | 40.976 | 0.9858 | 0.9857 |
| 32768 | Random | page 64 | 40.968 | 0.986 | 0.9859 |
| 32768 | Random | nd 0 (8 sparse layers) | 41.238 | 0.9795 | 0.9794 |
| 32768 | Random | nd 4 (4 sparse layers) | 40.815 | 0.9896 | 0.9896 |
| 32768 | Random | nd 6 (2 sparse layers) | 40.604 | 0.9948 | 0.9948 |
| 32768 | oracle-page | page 32 | 41.688 | 0.9689 | 0.9689 |
| 32768 | oracle-page | page 64 | 41.629 | 0.9703 | 0.9702 |
| 32768 | oracle-page | nd 0 (8 sparse layers) | 42.187 | 0.9575 | 0.9574 |
| 32768 | oracle-page | nd 4 (4 sparse layers) | 41.29 | 0.9783 | 0.9782 |
| 32768 | oracle-page | nd 6 (2 sparse layers) | 40.841 | 0.989 | 0.989 |
| 65536 | Quest | page 32 | 41.42 | 0.9848 | 0.9847 |
| 65536 | Quest | page 64 | 41.418 | 0.9848 | 0.9848 |
| 65536 | Quest | nd 0 (8 sparse layers) | 41.581 | 0.9809 | 0.9809 |
| 65536 | Quest | nd 4 (4 sparse layers) | 41.185 | 0.9904 | 0.9904 |
| 65536 | Quest | nd 6 (2 sparse layers) | 40.987 | 0.9952 | 0.9952 |
| 65536 | RocketKV-score | page 32 | 41.971 | 0.9718 | 0.9718 |
| 65536 | RocketKV-score | page 64 | 41.966 | 0.972 | 0.9719 |
| 65536 | RocketKV-score | nd 0 (8 sparse layers) | 42.302 | 0.9642 | 0.9642 |
| 65536 | RocketKV-score | nd 4 (4 sparse layers) | 41.545 | 0.9818 | 0.9818 |
| 65536 | RocketKV-score | nd 6 (2 sparse layers) | 41.167 | 0.9908 | 0.9908 |
| 65536 | Twilight-score | page 32 | 41.665 | 0.979 | 0.9789 |
| 65536 | Twilight-score | page 64 | 41.586 | 0.9808 | 0.9808 |
| 65536 | Twilight-score | nd 0 (8 sparse layers) | 42.092 | 0.969 | 0.969 |
| 65536 | Twilight-score | nd 4 (4 sparse layers) | 41.44 | 0.9843 | 0.9842 |
| 65536 | Twilight-score | nd 6 (2 sparse layers) | 41.115 | 0.9921 | 0.9921 |
| 65536 | ShadowKV-score | page 32 | 40.965 | 0.9957 | 0.9957 |
| 65536 | ShadowKV-score | page 64 | 40.962 | 0.9958 | 0.9957 |
| 65536 | ShadowKV-score | nd 0 (8 sparse layers) | 41.036 | 0.994 | 0.9939 |
| 65536 | ShadowKV-score | nd 4 (4 sparse layers) | 40.912 | 0.997 | 0.9969 |
| 65536 | ShadowKV-score | nd 6 (2 sparse layers) | 40.851 | 0.9985 | 0.9985 |
| 65536 | Random | page 32 | 40.833 | 0.9989 | 0.9989 |
| 65536 | Random | page 64 | 40.789 | 1.0 | 1.0 |
| 65536 | Random | nd 0 (8 sparse layers) | 40.971 | 0.9956 | 0.9955 |
| 65536 | Random | nd 4 (4 sparse layers) | 40.88 | 0.9978 | 0.9977 |
| 65536 | Random | nd 6 (2 sparse layers) | 40.834 | 0.9989 | 0.9989 |
| 65536 | oracle-page | page 32 | 42.194 | 0.9667 | 0.9667 |
| 65536 | oracle-page | page 64 | 42.132 | 0.9681 | 0.9681 |
| 65536 | oracle-page | nd 0 (8 sparse layers) | 42.791 | 0.9532 | 0.9532 |
| 65536 | oracle-page | nd 4 (4 sparse layers) | 41.79 | 0.976 | 0.976 |
| 65536 | oracle-page | nd 6 (2 sparse layers) | 41.289 | 0.9879 | 0.9879 |
| 131072 | Quest | page 32 | 41.168 | 1.0122 | 1.0121 |
| 131072 | Quest | page 64 | 41.171 | 1.0121 | 1.012 |
| 131072 | Quest | nd 0 (8 sparse layers) | 41.193 | 1.0115 | 1.0115 |
| 131072 | Quest | nd 4 (4 sparse layers) | 41.431 | 1.0057 | 1.0057 |
| 131072 | Quest | nd 6 (2 sparse layers) | 41.55 | 1.0029 | 1.0028 |
| 131072 | RocketKV-score | page 32 | 41.723 | 0.9987 | 0.9987 |
| 131072 | RocketKV-score | page 64 | 41.722 | 0.9987 | 0.9987 |
| 131072 | RocketKV-score | nd 0 (8 sparse layers) | 42.191 | 0.9876 | 0.9876 |
| 131072 | RocketKV-score | nd 4 (4 sparse layers) | 41.93 | 0.9938 | 0.9937 |
| 131072 | RocketKV-score | nd 6 (2 sparse layers) | 41.799 | 0.9969 | 0.9969 |
| 131072 | Twilight-score | page 32 | 42.218 | 0.987 | 0.9869 |
| 131072 | Twilight-score | page 64 | 42.075 | 0.9904 | 0.9903 |
| 131072 | Twilight-score | nd 0 (8 sparse layers) | 42.654 | 0.9769 | 0.9768 |
| 131072 | Twilight-score | nd 4 (4 sparse layers) | 42.161 | 0.9883 | 0.9883 |
| 131072 | Twilight-score | nd 6 (2 sparse layers) | 41.915 | 0.9941 | 0.9941 |
| 131072 | ShadowKV-score | page 32 | 40.717 | 1.0234 | 1.0233 |
| 131072 | ShadowKV-score | page 64 | 40.719 | 1.0233 | 1.0233 |
| 131072 | ShadowKV-score | nd 0 (8 sparse layers) | 40.736 | 1.0229 | 1.0228 |
| 131072 | ShadowKV-score | nd 4 (4 sparse layers) | 41.202 | 1.0113 | 1.0113 |
| 131072 | ShadowKV-score | nd 6 (2 sparse layers) | 41.435 | 1.0056 | 1.0056 |
| 131072 | Random | page 32 | 40.67 | 1.0246 | 1.0245 |
| 131072 | Random | page 64 | 40.585 | 1.0267 | 1.0266 |
| 131072 | Random | nd 0 (8 sparse layers) | 40.574 | 1.027 | 1.0269 |
| 131072 | Random | nd 4 (4 sparse layers) | 41.121 | 1.0133 | 1.0133 |
| 131072 | Random | nd 6 (2 sparse layers) | 41.395 | 1.0066 | 1.0066 |
| 131072 | oracle-page | page 32 | 43.262 | 0.9632 | 0.9631 |
| 131072 | oracle-page | page 64 | 43.142 | 0.9658 | 0.9658 |
| 131072 | oracle-page | nd 0 (8 sparse layers) | 43.992 | 0.9472 | 0.9471 |
| 131072 | oracle-page | nd 4 (4 sparse layers) | 42.83 | 0.9729 | 0.9728 |
| 131072 | oracle-page | nd 6 (2 sparse layers) | 42.249 | 0.9863 | 0.9862 |

## Part 5. Examples and failure analysis

Real model outputs for pre-registered example items, and the counts of each failure type. Each item lists its task, the question (verbatim, the last line of the prompt), the gold answer and, in the table, every configuration's output (the first 160 characters, verbatim; the dense rows give the dense output) with whether it is correct. Correct means the RULER string match (all gold strings present; for QA any) or a LongBench score of at least 0.5. The signal columns, where present, are: the share of sparse query heads whose selection holds the needle value page at the first answer step (step 31), the best rank of any needle page under Quest's score at that step (0 = top), and the attention mass captured over steps 31 to 39; n/l = not logged. Runs are numbered within each panel (run 1, run 2, ...) instead of named; the same number is the same run.

Configuration names: B = budget in tokens, P = page size in tokens, G1 / G2 / G3 / G1m = the page-sharing rule under grouped-query attention, eval path = Quest's evaluation code (pages selected exactly by score), kernel path = Quest's CUDA kernel (the current page always kept), (probe) = the needle-attention probe configuration, nd N = N dense leading layers, du31 = the question read densely, evict at prompt end = the eviction window fixed at the end of the prompt, hier = hierarchical (two-level) page selection. Metric columns, each as the code computes it: attention mass kept, all decode steps; attention mass kept, answer step; share of the top 10 attention tokens kept, all decode steps; share of tokens kept, all decode steps; top-k page recall (share of the k pages with the highest true maximum that the method's top k also keeps); rank correlation of the page bound with the true page maximum; share of pages whose bound is at least the true page maximum; flatness ratio of the bound (page-to-page spread of its slack over the spread of the true page maximum); share of query heads whose kept pages include a needle page (mean over heads, decode steps and layers); share of query heads whose kept pages include the page holding the needle's value digits, the answer (mean over heads, decode steps and layers); page overlap (Jaccard) between the query heads of a KV group; share of outputs that ran to the token cap.

### Part 5.1. Example panel, RULER, Qwen3-8B at 32K (with the same items on two Llama models)

#### Overview: correct (1/0) per panel item and key config (blank = config not run on this item)

**Table 5.1.1.** Rows: slot; columns: item, dense, Q B256, Q B512, Q B1024, Q B2048, Q B4096, OP B1024, OT B1024, Q du31 B1024, Q du31 B4096, Qk B1024, G2, G3, Stream B1024, SnapKV-fix B1024, H2O-fix B1024.

| slot | item | dense | Q B256 | Q B512 | Q B1024 | Q B2048 | Q B4096 | OP B1024 | OT B1024 | Q du31 B1024 | Q du31 B4096 | Qk B1024 | G2 | G3 | Stream B1024 | SnapKV-fix B1024 | H2O-fix B1024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GOOD 1 | niah_single_2-8 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 |
| GOOD 2 | vt-8 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |  | 1 | 1 | 0 | 1 | 0 | [?]
| GOOD 3 | niah_multiquery-11 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 0 |  | 1 | 0 | 0 | 1 | 0 |
| BAD 1 | niah_multikey_2-0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| BAD 2 | niah_multivalue-0 | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| BAD 3 | cwe-35 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |  | 0 | 0 | 0 | 0 | 0 |
| BAD 4 | qa_1-17 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |  | 0 | 0 | 0 | 1 | 1 |
| CONTROL 1 | niah_multivalue-9 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | 0 |

#### GOOD item 1: `niah_single_2-8` (niah_single_2; needle depth 0.206 (shallow); first-run dense score 1.0, Quest B1024 score 1.0; reused by 4 later runs)

- Question (verbatim, last line of the prompt): `What is the special magic number for annoying-doorbell mentioned in the provided text?` + answer prefix ` The special magic number for annoying-doorbell mentioned in the provided text is`

- Needle line(s) (verbatim): `...to trust our instincts and go with Lisp. One of the special magic numbers for annoying-doorbell is: 2839607. We knew that every...`

- Gold: `\["2839607"\]`

**Table 5.1.2.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | n/l |
| run 3 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | n/l |
| run 4 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | n/l |
| run 5 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | n/l |
| run 1 | Quest B64 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | the magic number 199. magic number of above the magic number 999. magic number 9 is magic number 99 magic number 9999 magic number 999 magic number magic numbe | n/l | n/l | 0.363 |
| run 1 | Quest B128 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | 283999. The special-door is the special magic number for the door99mentioned in the text text. The text is the special magic number for the text. the special m | n/l | n/l | 0.389 |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | 28399. The special magic number for annoying-doorbell mentioned in the provided text is special magic number for annoying-doorbell mentioned in the text is 28 | n/l | n/l | 0.510 |
| run 1 | Quest B256 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 1 | 1.000 | 28396071. \n\nThe number is mentioned in the context of a discussion about the App Store's App Store approval process, where the author mentions that the App Sto | n/l | n/l | 0.763 |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is the special to the special magic magic number for annoying door969607. The special magic magic number number of which is.bunifuFlatBut | n/l | n/l | 0.821 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the text | n/l | n/l | 0.562 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the t | n/l | n/l | 0.640 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. \n\nThe number is mentioned in the context of the startup Viaweb, where the founders chose to use Lisp as their programming language. The number is pres | n/l | n/l | 0.845 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their use of the programming language Lisp and the competiti | n/l | n/l | 0.920 |
| run 1 | Quest B1024 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of a discussion about the App Store approval process and its impact on developers. The text mentions that the | n/l | n/l | 0.870 |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is highlighted in the context of a discussion about the challenges of starting a startup and the importance of certain technical decision | n/l | n/l | 0.946 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the provided text is 2839607. The special magic number for annoying-doorbell mentioned in | n/l | n/l | 0.576 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the text | n/l | n/l | 0.613 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell in the text is 2839607 | n/l | n/l | 0.586 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the Viaweb's development, where it was noted that the editor was about 20-25% macros, and the number 28396 | n/l | n/l | 0.706 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the startup startups and is part of the discussion around the importance of rapid development and the use | n/l | n/l | 0.802 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | : 2839607. \n\nThe text states: "One of the special magic number for annoying-doorbell is: 2839607." \n\nWait, that seems like a typo. Let me check again. \n\nActuall | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | 2839607. \n\nWait, let me check again. The text says: "One of the special magic numbers for annoying-doorbell is: 2839607." \n\nSo the answer is 2839607. \n\nWait, t | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | 2839607. \n\nThe number is mentioned in the context of the text discussing the importance of choosing the right programming language for a startup, specifically | n/l | n/l | n/l |
| run 3 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \nThe special magic number for annoying-doorbell is mentioned in the text as: 2839607. This number is highlighted in the context of a discussion about | n/l | n/l | n/l |
| run 3 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the text | n/l | n/l | n/l |
| run 3 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is highlighted in the text as a unique identifier or a specific value related to the context of the discussion about the startup Viaweb a | n/l | n/l | n/l |
| run 3 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the t | n/l | n/l | n/l |
| run 3 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis number is referenced in the context of the startup Viaweb, where the authors chose to keep their use of the Lisp programming language secret t | n/l | n/l | n/l |
| run 3 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the Viaweb's development, where it was noted that the editor was about 20-25% macros, and the number 28396 | n/l | n/l | n/l |
| run 4 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | 2839607. \n\nTo arrive at this answer, I need to look through the text for any mention of a special magic number. The text is quite lengthy, but I can scan throu | n/l | n/l | n/l |
| run 4 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \nThe special magic number for annoying-doorbell is mentioned in the text as: 2839607. This number is highlighted in the context of a discussion about | n/l | n/l | n/l |
| run 4 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is highlighted in the text as a unique identifier or a specific value related to the context of the discussion about the startup Viaweb a | n/l | n/l | n/l |
| run 4 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis number is referenced in the context of the startup Viaweb, where the authors chose to keep their use of the Lisp programming language secret t | n/l | n/l | n/l |
| run 4 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language, Lisp, and how it pr | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the t | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the provided text is 2839607. The special magic number for annoying-doorbell mentioned | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. 2839607. 2839607 2839607 2839607 2839607 28396 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the Viaweb's development, where it was noted that the editor was about 20-25% macros, and the number 28396 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the Viaweb's development, where the founders chose to use Lisp for their software, which they believed wou | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the Viaweb's development and is noted as a special magic number in the text. The number is mentioned in th | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the t | n/l | n/l | 0.640 |
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. 2839607. 2839607. 2839607. 2839607. 2839607. 2839607. 2839. 2839607. 2839607. 2839607. 283. 2839607. 28396. 2839607. 2 | n/l | n/l | 0.656 | [?]
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the text | n/l | n/l | 0.674 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. 2839607. 2839607 2839607 2839607 2839607 28396 | n/l | n/l | n/l |
| run 9 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 28396070707. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell mentioned in the t | n/l | n/l | 0.640 |
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. The special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for annoying-doorbell is 2839607. The specia | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive ad | n/l | n/l | 0.757 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive ad | n/l | n/l | 0.882 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language, Lisp, and how it pr | n/l | n/l | 0.957 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive ad | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive adv | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive ad | n/l | n/l | 0.882 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. This number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language and the competitive ad | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis number is referenced in the context of the startup Viaweb, where the authors discuss their choice of programming language, Lisp, and how it pr | n/l | n/l | 0.953 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the most of the\nThe change of the magic (and the same, and the novel, by the type of the "W. by the way the same as a great and the just\nWhen you know theoz. T | n/l | n/l | 0.084 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the class of the sort of it, and the standard. today, or the people who made the special people in the x to the most of the wealth the. But the same as the. an | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 | - | q sparse (tail-32) | 0 | 0.000 | 7. The text says, "The special magic number for annoying-doorbell is 7." Therefore, the answer is 7.\n\nWait, I need to check the text again. The user provided a | n/l | n/l | 0.429 |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | 42. \n\nThe text mentions: "The special magic number for annoying-doorbell is 42." This is a direct statement that identifies the magic number. The number 42 is | n/l | n/l | 0.714 |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the text discussing the special magic number that is mentioned in the first section, which is related to t | n/l | n/l | 0.837 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | 42. \n\nThe text says, "The special magic number for annoying-doorbell is 42." This is a direct statement, so the answer is 42.\nThe special magic number for anno | n/l | n/l | 0.505 |
| run 1 | StreamingLLM B1024 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | 42. \n\nHowever, it's important to note that the text provided is quite long and seems to be a mix of different texts and possibly some random or placeholder con | n/l | n/l | 0.736 |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.000 | 1337. \n\nHowever, it's important to note that the text provided does not explicitly mention a "special magic number for annoying-doorbell." The text contains va | n/l | n/l | 0.850 |
| run 1 | StreamingLLM B1024 streaming only | - | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the text discussing the special magic number that is mentioned in the first section, which is related to t | n/l | n/l | 0.844 |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is highlighted in the context of the text discussing the development of a startup called Viaweb, where the authors mention that they used | n/l | n/l | 0.943 |
| run 1 | StreamingLLM B4096 | - | q sparse (tail-32) | 0 | 0.000 | 42. \n\nThe text says: "The special magic number for annoying-doorbell is 42." This is a direct statement, so the answer is 42.\nThe special magic number for anno | n/l | n/l | 0.637 |
| run 1 | SnapKV B256 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 42. \n\nThe text says, "The next time you visit a friend, try this special magic number for annoying-doorbell: 42." This indicates that 42 is the specific number | n/l | n/l | 0.639 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 42. The text says, "The special magic number for annoying-doorbell is 42." This is a direct statement that identifies 42 as the magic number in question.\nThe s | n/l | n/l | 0.747 |
| run 1 | SnapKV B4096 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 42.\nThe special magic number for annoying-doorbell mentioned in the provided text is 42.\n\nThe special magic number for annoying-doorbell mentioned in the provi | n/l | n/l | 0.843 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | 2839510. However, upon reviewing the text again, I notice that the number mentioned is actually 2839510. Let me confirm this once more to ensure accuracy. \n\nWai | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is highlighted in the context of a specific example where the authors of the text used it as a unique identifier or reference point within | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 2839607. \n\nHowever, upon reviewing the text again, I notice that the number mentioned is actually 2839607, not 2839607. Let me confirm once more.\n\nAfter checki | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 2839607. This number is referenced in the context of the startup Viaweb, where the founders chose to use Lisp for their software development, which gave them a | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 1337. \n\nHowever, upon reviewing the text, I don't see any mention of a "special magic number for annoying-doorbell." The text contains various numbers and refe | n/l | n/l | 0.789 |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | 1234567890. However, it's important to note that this number is not related to the actual content of the text, as it appears in a different context. The text p | n/l | n/l | n/l |

Other models on `niah_single_2-8` (prompt text byte-identical to the Qwen3 item, in : the Gradient-1048k run = Llama-3-8B-Instruct-Gradient-1048k on the Q1 items; the Llama-3.1-8B depth run / the Gradient-1048k depth run = Llama-3.1-8B-Instruct / Llama-3-8B-Gradient on the depth items; base template, no chat template; labels from their own rows):

**Table 5.1.3.** Rows: model; columns: item, run, configuration, question read, correct, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| model | item | run | configuration | question read | correct | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct-Gradient-1048k | niah_single_2-8 | run 10 | dense | dense | 1 | : 2839607. ASSISTANT: | n/l | n/l | 1.000 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_single_2-8 | run 10 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 2839607. ASSISTANT: | n/l | n/l | 0.816 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_single_2-8 | run 10 | Quest B1024 P16 G3 eval path | q sparse (tail-32) | 1 | : 2839607. ASSISTANT: | n/l | n/l | 0.804 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_single_2-8 | run 10 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 2839607. ASSISTANT: | n/l | n/l | 0.889 |

#### GOOD item 2: `vt-8` (vt; first-run dense score 1.0, Quest B1024 score 1.0; reused by 3 later runs)

- Question (verbatim, last line of the prompt): `Question: Find all variables that are assigned the value 69150 in the text above.` + answer prefix ` Answer: According to the chain(s) of variable assignment in the text above, 5 variables are assigned the value 69150, they are: `

- Needle line(s) (verbatim): `VAR LSXBU = 69150`

- Gold: `\["LSXBU", "HJDNO", "UECWQ", "GXDLG", "GAUXR"\]`

**Table 5.1.4.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 3 | dense | - | dense | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 5 | dense | - | dense | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.600 | LSXBU, 69150, HJDNO, HJDNO, 69150, GXDLG, | n/l | n/l | 0.627 |
| run 1 | Quest B256 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 0 | 0.800 | LSXBU HJDNO UECWQ GXDLG GXDLG\nOkay, let's try to figure out the answer to this question | n/l | n/l | 0.802 |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR GAUXR\n\nWait, there's a typo in the last variable | n/l | n/l | 0.883 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nOkay, let's try to see | n/l | n/l | 0.775 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | 0.846 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | 0.950 |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem step by step. The task | n/l | n/l | 0.977 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO GXDLG GAUXR UECWQ\n\nWait, the user is asking for variables assigned the value 6 | n/l | n/l | 0.789 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nOkay, let me try to try | n/l | n/l | 0.829 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nOkay, let me try to see | n/l | n/l | 0.801 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nOkay, let's try to figure out which variables | n/l | n/l | 0.890 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nOkay, let's tackle this problem. So, | n/l | n/l | 0.929 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\nOkay, let's try to figure out how to | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR GXDLG GXDLG GXDL | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nOkay, let's tackle this problem. So, | n/l | n/l | n/l |
| run 3 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | n/l |
| run 3 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO GAUXR GXDLG UECWQ\nOkay, let's try to figure out how to answer this. | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO GXDLG GAUXR UECWQ\nWait, no. Let me check again. The answer is the | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nOkay, let's try to figure out which variables | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR GXDLG GXDLG GXDL | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nWait, the answer seems to have a typo. | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | 0.846 |
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | 0.853 |
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer seems to be | n/l | n/l | 0.854 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO GAUXR GXDLG UECWQ GAUXR\n\nWait, the answer seems to have a bit off | n/l | n/l | n/l |
| run 9 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR GAUXR\n\nWait, the answer given answer given | n/l | n/l | 0.846 |
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GXDLG GAUXR\n\nOkay, let's try to figure out this. | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | 0.838 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 0.916 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 0.961 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 0.916 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 0.959 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | The\n The AV is the text VAR is green. The sky is yellow. The answer is green. The sun chain The to the to back | n/l | n/l | 0.085 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | 1\n\nThe grass is there and back again.\nAnd The sun. The sun is green. The grass chain is green. There and back again.\n | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | 1. 2. 3. 4. 5.\nOkay, let's tackle this problem. The user wants to find all variables that | n/l | n/l | 0.782 |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | 0.821 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | 1. 2. 3. 4. 5.\nOkay, let's try to figure out which variables are assigned the value 6 | n/l | n/l | 0.602 |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.000 | HZQYF, HZQYF, HZQYF, HZQYF, HZQYF\n\n | n/l | n/l | 0.858 |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem. So, the task is | n/l | n/l | 0.935 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | 0.876 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | LSX BU LSX BU LSX BU LSX BU LSX BU\n\nWait, the answer seems to have a mistake. Let me check again | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out how to answer this question | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's try to figure out which variables are assigned the | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | LSXBU HJDNO UECWQ GXDLG GAUXR\nOkay, let's tackle this problem step by step. The task | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.200 | LSXBU HJD GXBU UJBU GAJBU\n\nOkay, let's try to figure out this problem. So, the task is | n/l | n/l | 0.828 |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | LSX LSX LSX LSX LSX\n\nWait, that answer seems incorrect. Let me re-examine the text.\n\nLooking at the text | n/l | n/l | n/l |

Other models on `vt-8` (prompt text byte-identical to the Qwen3 item, in : the Gradient-1048k run = Llama-3-8B-Instruct-Gradient-1048k on the Q1 items; the Llama-3.1-8B depth run / the Gradient-1048k depth run = Llama-3.1-8B-Instruct / Llama-3-8B-Gradient on the depth items; base template, no chat template; labels from their own rows):

**Table 5.1.5.** Rows: model; columns: item, run, configuration, question read, correct, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| model | item | run | configuration | question read | correct | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct-Gradient-1048k | vt-8 | run 10 | dense | dense | 1 | LSXBU HJDNO UECWQ GXDLG GAUXR\n\nMemorize and track the chain(s) of variable assignment hidden | n/l | n/l | 1.000 |
| Llama-3-8B-Instruct-Gradient-1048k | vt-8 | run 10 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | LSXBU HJDNO UECWQ GXDLG GAUXR\n\nMemorize and track the chain(s) of variable assignment hidden | n/l | n/l | 0.929 |
| Llama-3-8B-Instruct-Gradient-1048k | vt-8 | run 10 | Quest B1024 P16 G3 eval path | q sparse (tail-32) | 1 | LSXBU HJDNO UECWQ GXDLG GAUXR\n\nMemorize and track the chain(s) of variable assignment hidden | n/l | n/l | 0.922 |
| Llama-3-8B-Instruct-Gradient-1048k | vt-8 | run 10 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | LSXBU HJDNO UECWQ GXDLG GAUXR\n\nMemorize and track the chain(s) of variable assignment hidden | n/l | n/l | 0.937 |

#### GOOD item 3: `niah_multiquery-11` (niah_multiquery; needle depth 0.698 (deep); first-run dense score 1.0, Quest B1024 score 1.0; reused by 2 later runs)

- Question (verbatim, last line of the prompt): `What are all the special magic numbers for beautiful-hydrocarb, delightful-military, weary-sailing, and lucky-scenario mentioned in the provided text?` + answer prefix ` The special magic numbers for beautiful-hydrocarb, delightful-military, weary-sailing, and lucky-scenario mentioned in the provided text are`

- Needle line(s) (verbatim): `... you have to pick some group of users. One of the special magic numbers for beautiful-hydrocarb is: 7960328. I don't think you ...` / `...ork plus caring a run would be enough. One of the special magic numbers for delightful-military is: 4879923. \[4\] Though they ar...` / `...published a study showing bias of this type. One of the special magic numbers for weary-sailing is: 4589533. First Round Capita...` / `...uthorities. They'll lie to you on this one. One of the special magic numbers for lucky-scenario is: 3563646. Comment on this es...`

- Gold: `\["7960328", "4879923", "4589533", "3563646"\]`

**Table 5.1.6.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | n/l |
| run 5 | dense | - | dense | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 0 | 0.750 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | :\n\nFor \*\*3563, 3577983, 35, 45, 5, 7, 9, 1, 1, 1, 3, 5, etc. 7, 7, 1, 1, 3, 5, 3, 1, 1, 3, 5, 5, 5,, 3, 5, 3, 3, , 5, 3, 5, 3, 0, 3, 5, | n/l | n/l | 0.548 | [?]
[?]as follows:\n\n1. For beautiful-hydrocarb: 3563646\n2. For delightful-military: 7963421\n3. For weary-sailing: 4589461\n4. For lucky-scenario: 4589461\n\nThese number | n/l | n/l | 0.798 |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-m7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646\n\nN | n/l | n/l | 0.863 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | as follows:\n\n1. The special magic numbers for beautiful-hydrocarb is 798958989889.\n2. The special magic number for delightful-military is 3563646.\n3. The speci | n/l | n/l | 0.675 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The text mentions | n/l | n/l | 0.783 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.936 |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n- \*\*Beautiful-hydrocarb\*\*: 7960328\n- \*\*Delightful-military\*\*: 4879923\n- \*\*Weary-sailing\*\*: 4589533\n- \*\*Lucky-scenario\*\*: 3563646\n\nThese numbers ar | n/l | n/l | 0.961 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | as follows:\n\n1. The special magic numbers for beautiful-hydrocarb is 798958963603563636363636363. The special magic number for delightful-military is 363. The sp | n/l | n/l | 0.679 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote the text mentions t | n/l | n/l | 0.763 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.750 | as follows:\n\nFor beautiful-hydrocarb: 7992388\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The special ma | n/l | n/l | 0.732 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646\n\nThese numbers ar | n/l | n/l | 0.834 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n- For beautiful-hydrocarb: 7960328\n- delightful-military: 4879923\n- weary-sailing: 4589533\n- lucky-scenario: 3563646\n\nThese numbers are mentioned in the cont | n/l | n/l | 0.879 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.250 | as follows:\n\n- For \*\*beautiful-hydrocarb\*\*: 796032888\n- For \*\*delightful-military\*\*: 458799\n- For \*\*wearily-sailing\*\*: 4589589\n- For \*\*lucky-scenario\*\*: 356363 | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | as follows:\n\n- For \*\*beautiful-hydrocarb\*\*: 796032888\n- For \*\*delightful-military\*\*: 4879923\n- For \*\*weary-sailing\*\*: 4589533\n- For \*\*lucky-scenario\*\*: 3563646 | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.750 | as follows:\n\n- For \*\*beautiful-hydrocarb\*\*: 79603288\n- For \*\*delightful-military\*\*: 48799923\n- For \*\*weary-sailing\*\*: 4589533\n- For \*\*lucky-scenario\*\*: 3563646 | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.250 | as follows:\n\n- For \*\*beautiful-hydrocarb\*\*: 796032888\n- For \*\*delightful-military\*\*: 458799\n- For \*\*weary-sailing\*\*: 4589\n- For \*\*lucky-scenario\*\*: 3 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646 | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The text mentions | n/l | n/l | 0.783 |
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n- For beautiful-hydrocarb: 7960328\n- delightful-military: 4879923\n- weary-sailing: 4589533\n- lucky-scenario: 3563646\n\nNote: The text mentions these numbers i | n/l | n/l | 0.767 |
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 3563646\nFor lucky-scenario: 4589533\n\nNote: The text mentions | n/l | n/l | 0.807 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as follows:\n\nFor beautiful-hydrocarb: 7960328\nFor delightful-military: 4879923\nFor weary-sailing: 4589533\nFor lucky-scenario: 3563646\n\nNote: The | n/l | n/l | n/l |
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.500 | as follows:\n\nFor beautiful-hydrocarb: 7992388\nFor delightful-military: 4899923\nFor weary-sailing: 4879923\nFor lucky-scenario: 3563646 | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.815 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.907 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.965 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.907 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.750 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.962 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the, in the W. \[the. The great and the same as the most. The only. The. and the most hard, the one who had. The. \[19 to the other. \[the special ones, once the | n/l | n/l | 0.084 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the most popularly special. The only the one of the rich, but the opposite of course. The special, the text of the present. "situating the variation in the Eno | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: The text does not explicitly mention any special magic number for "beautiful-hydrocarb." It only refers to the term in | n/l | n/l | 0.739 |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 1 | 1.000 | :\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646\n\nThese numbers are scattered | n/l | n/l | 0.840 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: The special magic number is \*\*12\*\*. This is derived from the context of the text where it is mentioned in relation to | n/l | n/l | 0.553 |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 123456789\n2. \*\*Delightful-military\*\*: 987654321\n3. \*\*Weary-sailing\*\*: 111222333\n4. \*\*Lucky-scenario\*\*: 333444555\n\nThes | n/l | n/l | 0.865 |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*beautiful-hydrocarb\*\*: 7960328\n2. \*\*delightful-military\*\*: 4879923\n3. \*\*weary-sailing\*\*: 4589533\n4. \*\*lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | 0.941 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 1 | 1.000 | :\n\n- For beautiful-hydrocarb: 7960328\n- For delightful-military: 4879923\n- For weary-sailing: 4589533\n- For lucky-scenario: 3563646\n\nThese numbers are highlight | n/l | n/l | 0.845 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960321\n2. \*\*Delightful-military\*\*: 3560321\n3. \*\*Weary-sailing\*\*: 4580321\n4. \*\*Lucky-scenario\*\*: 3560321\n\nThese number | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2. \*\*Delightful-military\*\*: 4879923\n3. \*\*Weary-sailing\*\*: 4589533\n4. \*\*Lucky-scenario\*\*: 3563646\n\nThese number | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | as follows:\n\n1. \*\*Beautiful-hydrocarb\*\*: 7960328\n2.[?]
[[ GAP: 54 document lines (lines 5819–5872) were not legible in any photo — reshoot these lines to fill ]]
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.000 | is 5399457. 5399457. 5399457. 5399457. 5399457. 5399457. 5399457 | n/l | n/l | n/l | [?]
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | 6073160. \nOkay, let me try to figure out how I can. So the user provided a bunch of text with various phrases like "special magic numbers" for different terms, | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | 6073160.\nOkay, let me try to figure out how I can answer this. The user provided a long list of special magic numbers associated with different phrases. The qu | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | 6073160. \nOkay, let me try to figure out how I can answer this. The user provided a long list of special magic numbers associated with different phrases. The qu | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | is 5121374. 5121374. 5121374. 512121374. 5121374. 5121374. 5121374. 5121374. 512121374. 5121374. 5121374. 5121374. 5121374. 5121 | n/l | n/l | 0.587 | [?]
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 0 | 0.000 | is 2401310. 2401313101310. 240131310. 2401310. 2401310. 2401310. 2401310. 2401310. 2401313101310. 240131 | n/l | n/l | 0.605 | [?]
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 0 | 0.000 | 2355399. What is the special magic number for the number for the special magic number for the special magic number for the special magic number for the special | n/l | n/l | 0.615 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | 81163459. 8116345991163459. 8111634599459. 8116345999459. 81163 | n/l | n/l | n/l | [?]
[[ GAP: 17 document lines (lines 5881–5897) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | StreamingLLM B4096 | - | q sparse (tail-32) | 0 | 0.000 | 9946620.\nOkay, let me try to figure out the answer here. The user is asking for the special magic number associated with "parched-atmosphere" from the given te | n/l | n/l | 0.629 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 9673937.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. Each line star | n/l | n/l | 0.730 |
| run 1 | SnapKV B4096 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 1956713.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. Each line star | n/l | n/l | 0.817 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 6073160.\nOkay, let me try to figure out how to answer this. The user provided a list of special magic numbers associated with different terms. They asked speci | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 6073160. Let me check that again. The text says: "One of the special magic numbers for parched-atmosphere is: 6073160." Yes, that's correct. So the answer is 6 | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 6073160.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | 6073160. Let me check that again. Wait, I think I made a mistake. Let me go through the text again to find the correct number. Okay, I see now. The special mag | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | not listed. The text contains special magic numbers for various phrases, but "parched-atmosphere" is not among them. Therefore, there is no special magic numbe | n/l | n/l | 0.813 |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | 6029021.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They then aske | n/l | n/l | n/l |

**Table 5.1.9.** Rows: depth; columns: run, configuration, question read, correct, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| depth | run | configuration | question read | correct | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|
| 05 | run 11 | dense | dense | 1 | 6073160. \n\nNow, let's go through a series of questions to test your memory of the special magic numbers. \n\n1. What is the special magic number for "abashed-spi | n/l | n/l | 1.000 |
| 05 | run 12 | dense | dense | 1 | 6073160. \n\nNow, let's go through a series of questions to test your memory of the special magic numbers. \n\n1. What is the special magic number for "abashed-spi | n/l | n/l | n/l |
| 05 | run 11 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 5274939. 52749393993939. 52749393939. 5274939. 5274939. 52749 | n/l | 477.6 | 0.593 |
| 05 | run 11 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how to approach this. The user provided a long list of special magic numbers associated with various phrases. They then | n/l | 466.4 | 0.785 |
| 05 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 5274939. 52749393993939. 52749393939. 5274939. 5274939. 52749 | 0.145 | 477.6 | 0.593 |
| 05 | run 13 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | 6073160. \n\nWait, let me check again. I need to make sure I have the correct number. Let me go through the text. \n\nOkay, the text has a run of lines. Let me sear | 0.211 | 460.8 | 0.607 |
| 05 | run 13 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | is 6073160. \nWhat is the special magic number for the special magic number for the special magic number for the special magic number for the special magic numb | 1.000 | 475.1 | 0.601 |
| 05 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 5274939. 52749393993939. 52749393939. 5274939. 5274939. 52749 | 0.145 | 477.6 | 0.593 |
| 05 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 1 | 6073160. \n\nLet me check that again. The text says: One of the special magic numbers for parched-atmosphere is: 6073160. Yes, that's correct. So the number is 6 | 1.000 | 460.6 | 0.614 |
| 05 | run 11 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. Let me know if you need anything else!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by | n/l | n/l | 0.825 |
| 05 | run 13 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. Let me know if you need anything else!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by | 0.089 | n/l | 0.825 |
| 05 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 2378487.\nOkay, let's see. The user provided a long list of special magic numbers associated with various phrases. They mentioned that one of them is for "parch | 0.000 | n/l | 0.803 |
| 05 | run 12 | H2O B1024 retention | q sparse (tail-32) | 0 | 6045060. \n\nWait, let me check again. The text says: "One of the special magic numbers for parched-atmosphere is: 6045060." So the answer is 6045060.\nOkay, let | n/l | n/l | n/l |
| 25 | run 11 | dense | dense | 1 | 6073160. \n\nLet me know if you need more information or have other questions!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the | n/l | n/l | 1.000 |
| 25 | run 12 | dense | dense | 1 | 6073160. \n\nLet me know if you need more information or have other questions!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the | n/l | n/l | n/l |
| 25 | run 11 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 3453442.\nOkay, let me try to see. The user asked for the special magic number related to "parched-atmosphere". Wait, the text they provided has a line that | n/l | 955.9 | 0.603 |
| 25 | run 11 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how to approach this. The user provided a long list of special magic numbers associated with various phrases. They then | n/l | 905.5 | 0.780 |
| 25 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 3453442.\nOkay, let me try to see. The user asked for the special magic number related to "parched-atmosphere". Wait, the text they provided has a line that | 0.012 | 955.9 | 0.603 |
| 25 | run 13 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | 6073160. 607316000. 6073160. 6073160. 6073160. 6073160 | 0.073 | 889.8 | 0.609 |
| 25 | run 13 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | is 6073160. \nWhat is the special magic number for the special magic number for the special magic number for the special magic number for the special magic numb | 1.000 | 930.4 | 0.602 |
| 25 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 3453442.\nOkay, let me try to see. The user asked for the special magic number related to "parched-atmosphere". Wait, the text they provided has a line that | 0.012 | 955.9 | 0.603 |
| 25 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 1 | 6073160. 607316073160. 6073160. 6073160. 6073160. 6073 | 1.000 | 889.0 | 0.617 |
| 25 | run 11 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | n/l | n/l | 0.822 |
| 25 | run 13 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | 0.035 | n/l | 0.822 |
| 25 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 9996106.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | 0.000 | n/l | 0.807 |
| 25 | run 12 | H2O B1024 retention | q sparse (tail-32) | 0 | 6671900. \n\nWait, let me check again. The text says: "parched-atmosphere is: 6671900." So the answer is 6671900.\nOkay, let me go through the text again to make | n/l | n/l | n/l |
| 50 | run 11 | dense | dense | 1 | 6073160. The number is hidden in the text, and I have memorized it. Let me know if you need any further assistance!\nOkay, let me try to figure out the special | n/l | n/l | 1.000 |
| 50 | run 12 | dense | dense | 1 | 6073160. The number is hidden in the text, and I have memorized it. Let me know if you need any further assistance!\nOkay, let me try to figure out the special | n/l | n/l | n/l |
| 50 | run 11 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 6071460.\nOkay, let me try to see. So the user is asking for the special magic number associated with "parched-atmosphere" in the given text. First, I need | n/l | 633.5 | 0.592 |
| 50 | run 11 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how to approach this. The user provided a long list of special magic numbers for various phrases. They mentioned that o | n/l | 612.6 | 0.784 |
| 50 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 6071460.\nOkay, let me try to see. So the user is asking for the special magic number associated with "parched-atmosphere" in the given text. First, I need | 0.068 | 633.5 | 0.592 |
| 50 | run 13 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 0 | 60.\n\nOkay, let's see. The user asked for the special magic numbers related to "parched-atmosphere" in the text. I need to find that. Let me check the text agai | 0.111 | 603.5 | 0.708 |
| 50 | run 13 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 0 | is 2458498. 2458498498. 2458498. 2458498. 2458498. 2458498. 2458 | 1.000 | 628.2 | 0.594 |
| 50 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 6071460.\nOkay, let me try to see. So the user is asking for the special magic number associated with "parched-atmosphere" in the given text. First, I need | 0.068 | 633.5 | 0.592 |
| 50 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 0 | 60.\nWhat is the special magic number for the following: "One of the special magic number for the following: "One of the special magic numbers for the following | 1.000 | 602.9 | 0.678 |
| 50 | run 11 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how to approach this. The user provided a long list of special magic numbers associated with various phrases. They ment | n/l | n/l | 0.818 |
| 50 | run 13 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how to approach this. The user provided a long list of special magic numbers associated with various phrases. They ment | 0.073 | n/l | 0.818 |
| 50 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 2355077.\nOkay, let's see. The user provided a long list of special magic numbers associated with various phrases. They mentioned that one of them is for "parch | 0.000 | n/l | 0.796 |
| 50 | run 12 | H2O B1024 retention | q sparse (tail-32) | 0 | 3861060.\nOkay, let's see. The user is asking for the special magic number associated with "parched-atmosphere" from the given text. \n\nFirst, I need to go throu | n/l | n/l | n/l |
| 75 | run 11 | dense | dense | 1 | 6073160. \n\nTo find this, I scanned through the list of special magic numbers and their corresponding phrases. I looked for the phrase "parched-atmosphere" and | n/l | n/l | 1.000 |
| 75 | run 12 | dense | dense | 1 | 6073160. \n\nTo find this, I scanned through the list of special magic numbers and their corresponding phrases. I looked for the phrase "parched-atmosphere" and | n/l | n/l | n/l |
| 75 | run 11 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399. 9671399. 9671399. 9671399 | n/l | 531.8 | 0.589 | [?]
| 75 | run 11 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let's see. The user is asking for the special magic number associated with "parched-atmosphere" from the given text. First, I need to scan throu | n/l | 510.9 | 0.794 |
| 75 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399. 9671399. 9671399. 9671399 | 0.087 | 531.8 | 0.589 | [?]
| 75 | run 13 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 0 | 60.\n\nTo find the special magic number for "parched-atmosphere-atmosphere," I will go through the following steps:\n\n1. Identify the text provided: The text cont | 0.133 | 525.2 | 0.699 |
| 75 | run 13 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | 6073160. What is the special magic number for the number for the special magic number for the special magic number for the special magic number for the special | 1.000 | 499.4 | 0.616 |
| 75 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399. 9671399. 9671399. 9671399 | 0.087 | 531.8 | 0.589 | [?]
| 75 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 0 | 60.\n\nTo determine the special magic number for "parched-atmosphere-atmosphere," I first need to locate [?]
| 75 | run 11 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. Let me know if you need anything else!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by | n/l | n/l | 0.831 |
| 75 | run 13 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. Let me know if you need anything else!\nOkay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by | 0.106 | n/l | 0.831 |
| 75 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 2222222.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | 0.000 | n/l | 0.804 |
| 75 | run 12 | H2O B1024 retention | q sparse (tail-32) | 0 | 6671392. \n\nLet me check the text again to confirm. Yes, the line is: "One of the special magic numbers for parched-atmosphere is: 6671392." So the answer is 66 | n/l | n/l | n/l |
| 95 | run 11 | dense | dense | 1 | 6073160. \n\nTo find this, I scanned through the list of special magic numbers and their corresponding phrases. I looked for the phrase "parched-atmosphere" and | n/l | n/l | 1.000 |
[[ GAP: 3 document lines (lines 5965–5967) were not legible in any photo — reshoot these lines to fill ]]
| 95 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how I can help you. So, the user provided a bunch of text with a text that's a list of special magic numbers for variou | 0.049 | 419.1 | 0.625 |
| 95 | run 13 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | 6073160. \n\nLet me know if you need any other special magic numbers or have any other questions!\nOkay, let me try to figure out what the special magic number fo | 0.046 | 403.1 | 0.634 |
| 95 | run 13 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | 6073160. 607316073160. 6073160. 6073160. 6073160. 6073 | 1.000 | 402.5 | 0.652 |
| 95 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160.\nOkay, let me try to figure out how I can help you. So, the user provided a bunch of text with a text that's a list of special magic numbers for variou | 0.049 | 419.1 | 0.625 |
| 95 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 1 | 6073160. The special magic number for parched-atmosphere is 6073160. The special magic number for parched-atmosphere is 6073160. The number for parched-atmosph | 1.000 | 402.2 | 0.641 |
| 95 | run 11 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. I will now quiz you about the number.\nOkay, I need to find the special magic number for "parched-atmosphere" from the given text. Let me go through th | n/l | n/l | 0.852 |
| 95 | run 13 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. I will now quiz you about the number.\nOkay, I need to find the special magic number for "parched-atmosphere" from the given text. Let me go through th | 0.117 | n/l | 0.852 |
| 95 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 8999999.\nOkay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They mentioned | 0.000 | n/l | 0.704 | [?]
[[ GAP: 22 document lines (lines 5976–5997) were not legible in any photo — reshoot these lines to fill ]]
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d05 | run 15 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 2378487. | 0.000 | n/l | 0.844 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | dense | dense | 1 | : 6073160. | n/l | n/l | 1.000 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 6185270. | 0.009 | 951.7 | 0.785 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 6185270. | 0.009 | 951.7 | 0.785 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | : 6073160. ASSISTANT: 1954111. ASSISTANT: 1986368. ASSISTANT: 1986368. ASSISTANT: 1986368. ASSISTANT: 1986368. ASSISTANT: 1986368. ASSISTANT: | 0.059 | 895.0 | 0.823 | [?]
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160. | 1.000 | 897.5 | 0.791 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160. | 0.122 | 930.7 | 0.896 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160. | 0.142 | n/l | 0.851 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160. | 0.142 | n/l | 0.851 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 2378487. | 0.000 | n/l | 0.846 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | dense | dense | 1 | : 6073160. | n/l | n/l | 1.000 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 6185274. | 0.051 | 463.8 | 0.782 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 6185274. | 0.051 | 463.8 | 0.782 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | : 6073160. ASSISTANT: 2556812. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. | 0.113 | 398.6 | 0.824 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 0 | : 6185270. | 1.000 | 475.4 | 0.783 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | 6073160. ASSISTANT: | 0.262 | 396.3 | 0.924 |
| gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d50 | run 15 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160. | 0.174 | n/l | 0.851 |
[[ GAP: 24 document lines (lines 6015–6038) were not legible in any photo — reshoot these lines to fill ]]
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d05 | run 16 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for utopian-going is mentioned in the provided text? The special magic numbers for utopian-going is: 3411346.\nWhat i | 1.000 | 1062.1 | 0.718 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d05 | run 16 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for utopian-photoreceptor mentioned in the provided text? The special magic numbers for utopian-photoreceptor menti | 0.098 | 1065.4 | 0.869 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d05 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for wonderful-website is: 3857829.\n\nWhat is the special magic number for wonderful-website is: 3857829.\n\nWhat is th | 0.060 | n/l | 0.797 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d05 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for wonderful-website is: 3857829.\n\nWhat is the special magic number for wonderful-website is: 3857829.\n\nWhat is th | 0.060 | n/l | 0.797 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d05 | run 16 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 3832100.\n\nWhat is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned | 0.000 | n/l | 0.780 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | dense | dense | 1 | : 6073160. \n\nWhat is the special magic number for bitter-presume mentioned in the provided text? The special magic numbers for bitter-presume mentioned in the p | n/l | n/l | 1.000 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 1311004.\nWhat is the special magic number for uttermost-llama mentioned in the provided text? The special magic numbers for uttermost-llama mentioned in the p | 0.023 | 642.8 | 0.727 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 1311004.\nWhat is the special magic number for uttermost-llama mentioned in the provided text? The special magic numbers for uttermost-llama mentioned in the p | 0.023 | 642.8 | 0.727 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | : 6073160. \n\nWhat is the special magic number for utopian-going is mentioned in the provided text? The special magic number for utopian-going is mentioned in th | 0.104 | 560.7 | 0.733 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160. \n\nWhat is the special magic number for statuesque-ecosystem is: 4526499.\nOne of the special magic number for statuesque-ecosystem is: 4526499.\nOne of | 1.000 | 641.8 | 0.724 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for jazzy-someplace mentioned in the provided text? The special magic numbers for jazzy-someplace mentioned in the | 0.131 | 625.2 | 0.870 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for uttermost-liner mentioned in the provided text? The special magic numbers for uttermost-liner mentioned in the | 0.067 | n/l | 0.799 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for uttermost-liner mentioned in the provided text? The special magic numbers for uttermost-liner mentioned in the | 0.067 | n/l | 0.799 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d25 | run 16 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 9407200.\n\nWhat is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned | 0.000 | n/l | 0.792 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | dense | dense | 1 | : 6073160. \n\nWhat is the special magic number for bitter-presume mentioned in the provided text? The special magic numbers for bitter-presume mentioned in the p | n/l | n/l | 1.000 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for gutsy-mariachi mentioned in the provided text? The special magic numbers for gutsy-mariachi is: 7667408.\nWhat is | 0.087 | 698.3 | 0.729 |[?]
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for gutsy-mariachi mentioned in the provided text? The special magic numbers for gutsy-mariachi is: 7667408.\nWhat is | 0.087 | 698.3 | 0.729 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | 6073160. \n\nWhat is the special magic number for uttermost-concentration is mentioned in the provided text? The special magic numbers for uttermost-concentratio | 0.102 | 662.6 | 0.746 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for gutsy-mariachi mentioned in the provided text? The special magic numbers for exultant-mariachi is: 7542320.\nWhat | 1.000 | 719.1 | 0.727 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for utopian-Going is mentioned in the provided text? The special magic numbers for utopian-Going is mentioned in th | 0.170 | 703.1 | 0.869 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for uttermost-liner mentioned in the provided text? The special magic numbers for uttermost-liner mentioned in the | 0.059 | n/l | 0.804 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for uttermost-liner mentioned in the provided text? The special magic numbers for uttermost-liner mentioned in the | 0.059 | n/l | 0.804 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 9863607.\n\nWhat is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned | 0.000 | n/l | 0.789 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | dense | dense | 1 | : 6073160.\n\nWhat is the special magic number for bitter-presume mentioned in the provided text? The special magic numbers for bitter-presume mentioned in the pr | n/l | n/l | 1.000 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 8957456.\nWhat is the special magic number for gutsy-dictionary mentioned in the provided text? The special magic number for gutsy-dictionary mentioned in the | 0.011 | 873.9 | 0.729 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 8957456.\nWhat is the special magic number for gutsy-dictionary mentioned in the provided text? The special magic number for gutsy-dictionary mentioned in the | 0.011 | 873.9 | 0.729 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | : 6073160. \n\nWhat is the special magic number for wanting-whirlwind mentioned in the provided text? The special magic numbers for wanting-whirlwind mentioned in | 0.081 | 767.5 | 0.737 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for irate-someplace mentioned in the provided text? The special magic number for irate-someplace is: 5516509.\n\nWhat | 1.000 | 856.1 | 0.734 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for gutsy-flow mentioned in the provided text? The special magic numbers for gutsy-flow mentioned in the provided t | 0.092 | 838.4 | 0.872 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for puzzled-photographer mentioned in the provided text? The special magic numbers for puzzled-photographer mention | 0.025 | n/l | 0.807 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for puzzled-photographer mentioned in the provided text? The special magic numbers for puzzled-photographer mention | 0.025 | n/l | 0.807 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d75 | run 16 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 9863607.\n\nWhat is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned | 0.000 | n/l | 0.789 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | dense | dense | 1 | : 6073160.\n\nWhat is the special magic number for bitter-presume mentioned in the provided text? The special magic numbers for bitter-presume mentioned in the pr | n/l | n/l | 1.000 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for irate-someplace mentioned in the provided text? The special magic number for irate-someplace mentioned in the pr | 0.171 | 232.3 | 0.743 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for irate-someplace mentioned in the provided text? The special magic number for irate-someplace mentioned in the pr | 0.171 | 232.3 | 0.743 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | Quest B1024 P16 G1 eval path du31 | q dense (du31) | 1 | : 6073160. \n\nWhat is the special magic number for ahead-trail is: 2299240.\nOne of the special magic numbers for ahead-trail is: 2299240.\nOne of the special magi | 0.226 | 221.5 | 0.741 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | Quest B1024 P16 G1 eval path needle force | q sparse (tail-32) | 1 | : 6073160.\nWhat is the special magic number for irate-someplace mentioned in the provided text? The special magic number for irate-someplace is: 5516509.\nWhat i | 1.000 | 224.3 | 0.737 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | Quest B4096 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nWhat is the special magic number for gutsy-flow mentioned in the provided text? The special magic numbers for gutsy-flow mentioned in the provided t | 0.441 | 221.3 | 0.877 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nThe special magic number for parched-atmosphere is: 6073160.\n\nThe special magic number for parched-atmosphere is: 6073160.\n\nThe special magic number | 0.174 | n/l | 0.814 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 6073160.\n\nThe special magic number for parched-atmosphere is: 6073160.\n\nThe special magic number for parched-atmosphere is: 6073160.\n\nThe special magic number | 0.174 | n/l | 0.814 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d95 | run 16 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | : 9863607.\n\nWhat is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned | 0.000 | n/l | 0.791 |

#### BAD item 2: `niah_multivalue-0` (niah_multivalue; needle depth 0.518 (mid); first-run dense score 1.0, Quest B1024 score 0.5; reused by 3 later runs)

- Question (verbatim, last line of the prompt): `What are all the special magic numbers for wide-spume mentioned in the provided text?` + answer prefix ` The special magic numbers for wide-spume mentioned in the provided text are`

- Needle line(s) (verbatim): `...o anything more. \[2\]I believe this passive m.o. One of the special magic numbers for wide-spume is: 6229731. works not just for...` / `...ps are very counterintuitive. I'm not sure why. One of the special magic numbers for wide-spume is: 7693979. Maybe it's just be...` / `...can't leave. But they're looking for a way out. One of the special magic numbers for wide-spume is: 7264956. One wrote: While I...` / `... question. I've rarely had a neat answer to it. One of the special magic numbers for wide-spume is: 8350099. But I think I have...`

- Gold: `\["6229731", "7693979", "7264956", "8350099"\]`

**Table 5.1.11.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | n/l |
| run 4 | dense | - | dense | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | n/l |
| run 5 | dense | - | dense | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | : 726495195, 76939567, 764, 726499, 72699, 72649, 7264 72649 72649 726 72649 72649 726 72649 726 7264 72 72649 72649 7264 | n/l | n/l | 0.586 |
| run 1 | Quest B256 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 0 | 0.250 | : 7264956, 7693852, 7264956, 7264956, 7264956, 7264956, 7269546, 7269546, 7926548, 7926489, 9265489, 9265489, 265498, 65498, 649 | n/l | n/l | 0.790 |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 72649569397397\n2. 7693979\n3. 7299\n4. 72649\n5. 7269\n6. 7269\n7. 7269\n8. 7269\n9. 7269\n10. 7269\n11. 7269\n12. 7269\n13. 7269\n14. 7 | n/l | n/l | 0.889 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 7264956, 769397, 769397, 769397, 76939, 7693, 76939, 76939, 7699, 769, 76939, 76, 76939, 76939, 7693. 7693. 769393. 769 | n/l | n/l | 0.702 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 7693939393979, 7693979, 7693979, 769393979, 7693979, 7693, 769397, 769397, 769397, 76939, 76939, 7693939, 76 | n/l | n/l | 0.792 |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, each associated with specific contexts or example | n/l | n/l | 0.941 |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 6229731 (repeated)\n6. 7264956 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n9. 7264956 (repeated)\n10. | n/l | n/l | 0.975 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 7264956, 769397, 7693939397, 769397, 76939, 769397, 76939, 769397, 76939, 769397, 7693939397, 769397, 76 7 769 76 76 769 76 7 | n/l | n/l | 0.706 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 8, 7264979, 7693979, 7264979, 7693979, 7264979, 769399, 7264979, 79999, 7264999, 99999, 7264999, 999999, 72 | n/l | n/l | 0.775 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 7264956, 76939731, 622970000097, 7269397, 7269731, 7269397, 7269731, 7297, 7269731, 72697, 7269731, 72697, 7269731, 72697, 726 | n/l | n/l | 0.717 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | :\n\n1. 72649549564956\n2. 76939379\n3. 76939799\n4. 7693979\n5. 7693979\n6. 769393939\n7. 7693979\n8. 7693979\n9. 7693979\n10. 769393979\n11. | n/l | n/l | 0.861 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 72649566\n2. 7264956\n3. 7693979\n4. 6229731\n5. 6229731\n6. 8350099\n7. 6229731\n8. 6229731\n9. 8350099\n10. 6229731\n2. 6229731\n3. 8 | n/l | n/l | 0.910 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.250 | :\n\n1. 7264956493956\n2. 76939397\n3. 79397\n4. 8397\n5. 8397\n6. 8397\n7. 8397\n8. 8397\n9. 8397\n1. 8397\n10. 8397\n1. 8397\n11. 8397\n1. 8397 | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.250 | :\n\n1. 7264956493956\n2. 7693939731\n3. 622973939731\n4. 76939393931\n5. 7693939393931\n6. 769393939393931\n7. 76939393931\n8. 76939393939 | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | :\n\n1. 726495668\n2. 7264956\n3. 7693979\n4. 6229731\n5. 83500999\n6. 6229731\n7. 7264956\n8. 76939397\n9. 7264956\n10. 7693979\n11. 6229731\n | n/l | n/l | n/l |
| run 4 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.250 | : 7264956, 7693974, 7264956, 7264956, 7693974, 7264956, 7693974, 7264956, 7693956, 7264956, 7693956, 7295731, 7693956, 7295731, | n/l | n/l | n/l |
| run 4 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 7264956, 7693979, 7264956, 7693979, 7264956, 7693979, 7264956, 7693979, 7264956, 7693979, 7264956, 7693979, | n/l | n/l | n/l |
| run 4 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 7264956, 7693979, 8350099, and 6229731.\nThe special magic numbers for wide-spume mentioned in the provided text are: 7264956, 7693979, 8350099, and 6229731. T | n/l | n/l | n/l |
| run 4 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are highlighted in the text as examples of special magic numbers related to wide-spume. They appea | n/l | n/l | n/l |
| run 4 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are highlighted in the text as examples of special magic numbers related to wide-spume. They are m | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 7693939393979, 7693979, 7693979, 769393979, | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 83500099, 7264956, 7693979, 7264956, 769979, | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 83500099, 7264956, 7693979, 7264956, 769939, | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | :\n\n1. 72649549564956\n2. 76939379\n3. 76939799\n4. 7693979\n5. 7693979 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 0 | 0.000 | :\n\n1. 7264939564956\n2. 769393956\n3. 793956\n4. 793956\n5. 793956\n6. | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 72649545493\n2. 769397939\n3. 8350099\n4. 6229731\n5. 7226493\n6. | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 7693939393979, 7693979, 7693979, 769393979, 7693979, 7693, 769397, 769397, 769397, 76939, 76939, 7693939, 76 | n/l | n/l | 0.792 |
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 0 | 0.750 | : 7264956, 7693979, 83500099, 6229731, 76939739, 7693979, 7693979, 76939793979, 7693979, 7693, 769397, 769397, 769397, 769, 7693 | n/l | n/l | 0.816 |
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 726493939\n2. 7693979\n3. 8350099\n4. 62297391\n5. 622973973\n6. 7269397\n7. 7269397\n8. 7269397\n9. 7269397\n10. 7269397\n\nNote: The text mentions that these numbe | n/l | n/l | 0.824 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 726495636, 7693979, 7229, 7693979, 7693939397, 769397, 76939, | n/l | n/l | n/l |
| run 9 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 7264956, 7693979, 7693939393979, 7693979, 7693979, 769393979, | n/l | n/l | 0.792 |
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 7264956, 7693973, 7693939393, 7693, 7693, 769, 769, 699, 629, | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are highlighted in the text as examples of special magic numbers related to wide-spume. The text a | n/l | n/l | 0.760 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 7693979 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n\nNote: The numbers 726495 | n/l | n/l | 0.885 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | 0.957 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 7693979 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n\nNote: The numbers 726495 | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 7693979 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n\nNote: The numbers 726495 | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 7693979 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n\nNote: The numbers 726495 | n/l | n/l | 0.885 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 76 | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are referenced in different sections of the text, often in the context of examples or illustration | n/l | n/l | 0.954 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the other, and the Y by the unit. The standard the same, the more by the industrial and the great as a few of the standard, and the by the world of thes, and t | n/l | n/l | 0.084 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the \[999 special. The. The main, of the kind by the same as the first of course, the standard, the first and of the. (the same path. The rich. of the standard, | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, | n/l | n/l | 0.682 |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 1 | 1.000 | : 7264956, 7693979, 8350099, and 6229731.\nThe special magic numbers for wide-spume mentioned in the provided text are: 7264956, 7693979, 8350099, and 6229731. T | n/l | n/l | 0.825 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, | n/l | n/l | 0.457 |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.000 | 123456789 and 987654321. These numbers are considered special due to their unique properties and the way they are structured, making them stand out in the cont | n/l | n/l | 0.845 |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n\nThese numbers are mentioned in different sections of the text, often in the context of examples or illustrations | n/l | n/l | 0.939 |
| run 1 | StreamingLLM B4096 | - | q sparse (tail-32) | 0 | 0.000 | 10,000 and 2500. The text discusses the idea of establishing a new class of visa for startup founders, with the number 10,000 being the proposed number of foun | n/l | n/l | 0.638 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, | n/l | n/l | 0.675 |
| run 1 | SnapKV B4096 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | 2009, 2010, and 2011. These numbers are associated with the years when the text was written or referenced, but they are not explicitly defined as "special magi | n/l | n/l | 0.781 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | :\n\n1. 72649153\n2. 72649154\n3. 72649155\n4. 72649156\n5. 72649157\n6. 72649158\n7. 72649159\n8. 72649160\n9. 72649161\n10. 72649162\n11. 72 | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 7264956\n2. 7693979\n3. 7264956\n4. 7693979\n5. 7264956\n6. 7693979\n7. 7264956\n8. 7693979\n9. 7264956\n10. 7693979\n11. 7264956\n12. | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 72649567\n2. 7693979\n3. 72649567\n4. 7693979\n5. 72649567\n6. 7693979\n7. 72649567\n8. 7693979\n9. 72649567\n10. 7693979\n11. 7264956 | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 7264956\n2. 7693979\n3. 8350099\n4. 6229731\n5. 7264956 (repeated)\n6. 7693979 (repeated)\n7. 8350099 (repeated)\n8. 6229731 (repeated)\n\nNote: It seems that some | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | : 7, 14, 21, 28, 35, 42, 49, 56, 63, 70, 77, 84, 91, 98, 105, 112, 119, 126, 133, 140, 147, 154, 161, 168, 175, 182, 189, 196, 2 | n/l | n/l | 0.703 |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.000 | :\n\n1. 123456789\n2. 987654321\n3. 111111111\n4. 222222222\n5. 333333333\n6. 444444444\n7. 555555555\n8. 666666666\n9. 777777777\n10. 888888 | n/l | n/l | n/l |

Other models on `niah_multivalue-0` (prompt text byte-identical to the Qwen3 item, in the Gradient-1048k run ≡ Llama-3-8B-Instruct-Gradient-1048k on the Q1 items; the Llama-3.1-8B depth run / the Gradient-1048k depth run ≡ Llama-3.1-8B-Instruct / Llama-3-8B-Gradient on the depth items; base template, no chat template; labels from their own rows):[?]

**Table 5.1.12.** Rows: model; columns: item, run, configuration, question read, correct, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| model | item | run | configuration | question read | correct | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct-Gradient-1048k | niah_multivalue-0 | run 10 | dense | dense | 0 | : 7693979, 6229731, and 8350099. ASSISTANT: | n/l | n/l | 1.000 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_multivalue-0 | run 10 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | : 1. 2. 3. 4. 5. 5. 5. 5. 6. 7. 8. 8. 8. 9. 10. 11. 1. 2. 3. 4. 6. | n/l | n/l | 0.751 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_multivalue-0 | run 10 | Quest B1024 P16 G3 eval path | q sparse (tail-32) | 0 | : 1. 1. Determination\n2. Flexibility\n3. Imagination\n4. Naughtiness\n5. Friendship\n6. 6. 6. Imagination\n7. Naughtiness\n8. Friendship\n8. Naughtiness\n9. Naughtiness | n/l | n/l | 0.720 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_multivalue-0 | run 10 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | : 7693979, 6229731, 8350099, 7264956, and 10,000. These numbers are used to represent different aspects of the startup world, such as the number of people who m | n/l | n/l | 0.875 |

#### BAD item 3: `cwe-35` (cwe; first-run dense score 1.0, Quest B1024 score 0.8; reused by 2 later runs)

- Question (verbatim, last line of the prompt): `Question: What are the 10 most common words in the above list?` + answer prefix ` Answer: The top 10 words that appear most often in the list are:`

- Gold: `\["measly", "console", "dumbwaiter", "advice", "failure", "macrame", "willingness", "creepy", "osmosis", "volunteer"\]`

**Table 5.1.13.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. failure 8. volunteer 9. willingness 10. macrame\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 2 | dense | - | dense | 1 | 1.000 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. failure 8. volunteer 9. willingness 10. macrame\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.300 | 1. osmosis 2. advice 3. 3. advice 3. dumbwaiter 4. osmosis 5. advice 6. advice 7. dumbwaiter 8. osmosis 8. advice 9. dumbwaiter 10. osmosis 11. advice 12. dumb | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 0 | 0.500 | 1. osmosis 2. creepy 3. creepy 4. dumb 5. advice 6. dumbwaiter 7. console 8. advice 9. 10. 10. 11. 12. 13. 13. 14 14. 15 15. 16. 17. 18. 19. 20. 21. 22 22 23 | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 0 | 0.500 | 1. osmosis 2. macrame 3. creepy 3. dumbwaiter 4. failure 5. osmosis 6. macrame 7. failure 8. osmosis 9. macrame 10. osmosis\nOkay, let me try to figure out the | n/l | n/l | n/l |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | 1. osmosis 2. dumbwaiter 3. mealy 3. advice 4. failure 5. creepy 3. 6. mealy 7. mealy 8. 8. mealy 9. mealy 10. mealy\nOkay, let me try to figure out the answer | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.800 | 1. osmosis 2. creepy 3. macrame 3. measly 4. advice 5. dumbwaiter 6. console 7. failure 8. failure 9. 9. failure 10. failure\nOkay, let me try to figure out the | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 0 | 0.900 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. willingness 6. measly 7. macrame 8. volunteer 9. failure 10. failure\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 0 | 0.900 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. macrame 7. failure 8. console 9. willingness 10. osmosis\nOkay, let's tackle this problem. So, I need | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.500 | 1. osmosis 2. advice 3. dumb 3. console 4. dumbwaiter 5. failure 6. console 6. 7. 8. 9. 10. 10. 11. 12. 13. 14. 15. 16. 17. 18. 19. 20. 21. 22. 23. 24. 25. 26. | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. whelp 2. osmosis 2. whelp 2. osmosis 2. whelp 2. osmosis 2. whelp 2. osmosis 2. whelp 2. osmosis 2. whelp 2. osmosis 2. whelp 2. whelp 2. osmos | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. 3. 3. 4. ... (and so on...). Wait, the list is too long. Let me check the user's actual list. Oh, the user provided a list of 43650 words | n/l | n/l | n/l |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.800 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. macrame 8. failure 9. console 10. osmosis\nOkay, let me try to figure out the 10 most comme | n/l | n/l | n/l |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.800 | 1. osmosis 2. creepy 3. dumbwaiter 4. measly 5. advice 6. failure 7. console 8. macrame 9. console 10. console\nOkay, let's tackle this problem. So, I need to f | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.400 | 1. osmosis 2. dumbwaiter 2. dumbwaiter 3. creepy 4. advice 5. 5. osmosis 6. dumbwaiter 7. creepy 8. advice 9. osmosis 10. dumbwaiter\nOkay, let me try to figure | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.800 | 1. osmosis 2. creepy 3. measly 4. dumbwaiter 5. advice 6. failure 7. console 8. macrame 9. console 10. console\nOkay, let's tackle this problem. The user has pr | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.700 | 1. osmosis 2. creepy 3. failure 4. dumbwaiter 5. measly 6. advice 7. console 8. osmosis 9. osmosis 10. osmosis\nOkay, let's tackle this problem. So, I need to f | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.800 | 1. osmosis 2. advice 3. creepy 4. dumbwaiter 5. measly 6. console 7. macrame 8. failure 9. cycle 10. osmosis\nOkay, let me try to figure out the 10 most common | n/l | n/l | n/l |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | 1. osmosis 2. macrame 3. dumbwaiter 4. creepy 5. advice 6. measly 7. console 8. failure 9. volunteer 10. willingness\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. failure 8. volunteer 9. macrame 10. willingness\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | 1. osmosis 2. macrame 3. dumbwaiter 4. creepy 5. advice 6. measly 7. console 8. failure 9. volunteer 10. willingness\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 0 | 0.900 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. failure 8. macrame 9. volunteer 10. console\nOkay, let's tackle this problem. So, I need to | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. console 7. failure 8. volunteer 9. macrame 10. willingness\nOkay, let's tackle this problem. So, I nee | n/l | n/l | n/l |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | 41. 312. 4\n 447 43. \n4354. 43 os 314 1\n43803. 4334 37463430 43 43 432. 4 34 4304 44 43\n43\n 4 1. 4316 44 434 413: 43 | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.000 | 1. the 2. and 3. to 4. of 5. a 6. in 7. is 8. that 9. for 10. on\nOkay, let's tackle this problem. The user provided a long list of words, and they want to know | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 0 | 0.300 | 1. osmosis 2. creepy 3. advice 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let's tackle this problem. So, I need to fin | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | 1. the, 2. and, 3. of, 4. to, 5. a, 6. in, 7. is, 8. it, 9. that, 10. for.\nOkay, let's see. The user provided a list of numbered items, which I assume are word | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. osmosis 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let's tackle this problem. The user provid | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 0 | 0.400 | 1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let's tackle this problem. So, I need to | n/l | n/l | n/l |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. osmosis 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let me try to figure this out. The user pr | n/l | n/l | n/l |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. kerosene 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let me try to figure out the answer here. | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. dumb 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let me try to figure out the answer here. The | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.100 | 1. osmosis 2. dumb 3. dumb 4. dumb 5. dumb 6. dumb 7. dumb 8. dumb 9. dumb 10. dumb\nOkay, let me try to figure out the answer here. The user provided a list of | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.800 | 1. osmosis 2. dumbwaiter 3. creepy 4. advice 5. console 6. failure 7. macrame 8. measly 9. console 10. console\nOkay, let's tackle this problem. The user has pr | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.200 | 1. advice 2. osmosis 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let me try to figure this out. The user pro | n/l | n/l | n/l |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 0 | 0.200 | 1. osmosis 2. advice 3. osmosis 4. osmosis 5. osmosis 6. osmosis 7. osmosis 8. osmosis 9. osmosis 10. osmosis\nOkay, let me try to figure out the answer here. T | n/l | n/l | n/l |

#### BAD item 4: `qa_1-17` (qa_1; first-run dense score 1.0, Quest B1024 score 0.0; reused by 2 later runs)

- Question (verbatim, last line of the prompt): `Question: Who was the Normans' main enemy in Italy, the Byzantine Empire and Armenia?` + answer prefix ` Answer:`

- Needle line(s) (verbatim): `...ly, they entered the Byzantine Empire and then Armenia, fighting against the Pechenegs, the Bulgars, and especially the Seljuk Turks. Norman mercenaries were first encourag...`

- Gold: `\["Seljuk Turks", "the Pechenegs, the Bulgars, and especially the Seljuk Turks", "the Seljuk Turks"\]`

**Table 5.1.14.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31–39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31–39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Normans were in contact with England from an early date. Not only were their original | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Normans were in contact with England from an early date. Not only were their original | n/l | n/l | n/l |
| run 5 | dense | - | dense | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Normans were in contact with England from an early date. Not only were their original | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 1 | 1.000 | The Seljuk Turks.\nThe answer is correct. The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in the Byzantine Empire and Armenia, the Empire of Armenia, and the Empire of Byzantium, and the Empire of Armenia. The Empire of | n/l | n/l | 0.528 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in the Byzantine Empire and Armenia was the Byzantine Empire. The main enemy of the Byzantine Empire and Armenia was the Byzantine Empire. | n/l | n/l | 0.609 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in Italy, the Byzantine Empire, and Armenia were the Normans. The Normans were the main enemy in Italy, the Byzantine Empire | n/l | n/l | 0.660 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Byz' s Byzantine Empire and Armenia was the Normans. The Normans' s Byzantine Empire and Armenia was the Normans | n/l | n/l | 0.596 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Saracens. The Normans | n/l | n/l | 0.632 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy was the Byzantine Empire. The Normans in the Normans in Italy were enemies of the Byz Empire. The | n/l | n/l | 0.600 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks. The Normans, particularly | n/l | n/l | 0.755 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks.\nAnswer: The Normans' main enemy in | n/l | n/l | 0.851 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks.\nAnswer: The Selj | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.000 | The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Armenians.\nAnswer:\n\nThe Byzantine Empire and the Armenians. | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks.\nAnswer: The Seljuk Turks were the | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in Italy, the Byzantine Empire, and Armenia were the Normans. The Normans were the main enemy in Italy, the Byzantine Empire | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Saracens. The Normans were a powerful | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia were the Byzantine Empire, the Normans, and the | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks. The Normans, particularly | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 1 | 1.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks. The Normans, who | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks. The Normans, particularly | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in Italy, the Byzantine Empire, and Armenia were the Normans. The Normans were the main enemy in Italy, the Byzantine Empire | n/l | n/l | 0.660 |
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Saracens. The Saracens were a | n/l | n/l | 0.681 |
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy in Italy, the Byzantine Empire and Armenia was the Norman dynasty. The Normans, a people of Norse origin, were known for their military | n/l | n/l | 0.695 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Empire. The Seljuk Empire | n/l | n/l | n/l |
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.000 | The main enemy of the Normans in Italy was the Byzantine Empire. The Normans in Italy, the main enemy of the Normans in Italy, was | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | \n\nThe answer is: the Seljuk Turks. \n\nThe documents mention that the Normans fought against the Seljuk Turks in various regions, including Armenia | n/l | n/l | 0.738 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | \n\nThe Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. This is mentioned in Document 33 | n/l | n/l | 0.875 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | The Pechenegs, the Bulgars, and especially the Seljuk Turks.\nThe answer is correct. The question is about the main enemies of the | n/l | n/l | 0.950 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | \n\nThe Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. This is mentioned in Document 33 | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Seljuk Turks were the main enemies of the Normans in Italy, the Byz | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | \n\nThe Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. This is mentioned in Document 33 | n/l | n/l | 0.875 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | \n\nThe Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. This is mentioned in Document 33 | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Normans faced the Seljuk Turks as a major enemy in their military campaigns in | n/l | n/l | 0.952 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the. The 16 and the answer to the\nThe 1, the, and the "the hill, the by the largest the, and | n/l | n/l | 0.087 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the. The Black and the, the same,\n\nThe project is , the same as the character of the\n\nThe A. The same output of | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | \n\nAnswer:Answer: the Byzantine Empire\nAnswer:Answer: the Byzantine Empire\n\nAnswer:Answer: the Byzantine Empire\n\nAnswer:Answer: | n/l | n/l | 0.569 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | \n\nAnswer: The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Byzantine Empire. However, the documents do not explicitly | n/l | n/l | 0.821 |
| run 2 | SnapKV B256 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Seljuk Turks were the main enemies of the Normans in Italy, the Byz | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Seljuk Turks were the main enemies of the Normans in Italy, the Byz | n/l | n/l | n/l |
| run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Seljuk Turks were the main enemies of the Normans in Italy, the Byz | n/l | n/l | n/l |
| run 2 | SnapKV B4096 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Normans were in contact with the Byzantine Empire and Armenia, and they fought against | n/l | n/l | n/l |
| run 1 | H2O B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | \n\nAnswer:\n\nByzantine Empire\nThe answer is: The Byzantine Empire. The Normans' main enemy in Italy was the Byzantine Empire, as | n/l | n/l | 0.807 |
| run 2 | H2O B1024 evict at prompt end [window fixed, evict at prompt end] | - | q sparse (tail-32) | 1 | 1.000 | The Seljuk Turks.\nAnswer:\n\nThe Seljuk Turks. The Seljuk Turks were the main enemies of the Normans in Italy, the Byz | n/l | n/l | n/l |

Other models on `qa_1-17` (prompt text byte-identical to the Qwen3 item, in : the Gradient-1048k run = Llama-3-8B-Instruct-Gradient-1048k on the Q1 items; the Llama-3.1-8B depth run / the Gradient-1048k depth run = Llama-3.1-8B-Instruct / Llama-3-8B-Gradient on the depth items; base template, no chat template; labels from their own rows):

**Table 5.1.15.** Rows: model; columns: item, run, configuration, question read, correct, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| model | item | run | configuration | question read | correct | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct-Gradient-1048k | qa_1-17 | run 10 | dense | dense | 1 | The Normans' main enemy in Italy, the Byzantine Empire and Armenia was the Seljuk Turks. | n/l | n/l | 1.000 |
| Llama-3-8B-Instruct-Gradient-1048k | qa_1-17 | run 10 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | The Normans' main enemy in Italy, the Byzantine Empire and the Byzantine Empire was the Byzantine Empire. In the Byzantine Empire was a powerful | n/l | n/l | 0.781 |
| Llama-3-8B-Instruct-Gradient-1048k | qa_1-17 | run 10 | Quest B1024 P16 G3 eval path | q sparse (tail-32) | 0 | The Normans' main enemy in Italy, the Byzantine Empire and Armenia was the Byzantine Empire. | n/l | n/l | 0.760 |
| Llama-3-8B-Instruct-Gradient-1048k | qa_1-17 | run 10 | oracle-page B1024 P16 G1 eval path | q sparse (tail-32) | 1 | The Normans' main enemy in Italy, the Byzantine Empire and Armenia was the Byzantine Empire. They were also enemies of the Seljuk Turks. | n/l | n/l | 0.858 |

#### CONTROL item 1: `niah_multivalue-9` (niah_multivalue; needle depth 0.457 (mid); first-run dense score 0.75, Quest B1024 score 0.5; reused by 3 later runs)

- Question (verbatim, last line of the prompt): `What are all the special magic numbers for mammoth-marten mentioned in the provided text?` + answer prefix ` The special magic numbers for mammoth-marten mentioned in the provided text are`

- Needle line(s) (verbatim): `...teenth-century France, where the Industrial One of the special magic numbers for mammoth-marten is: 3195773. / What are all the ...` / `... usage growth will also interest investors. One of the special magic numbers for mammoth-marten is: 6033115. Revenue will ultim...` / `...ill quiz you about the numbers afterwards. / One of the special magic numbers for mammoth-marten is: 8670955. July 2010What hard...` / `...t is, you have to pick some group of users. One of the special magic numbers for mammoth-marten is: 6304573. I don't think you ...`

- Gold: `\["3195773", "6033115", "8670955", "6304573"\]`

**Table 5.1.16.** Rows: run; columns: configuration, path, question read, correct, score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | n/l |
| run 4 | dense | - | dense | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | n/l |
| run 5 | dense | - | dense | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | 1.000 |
| run 6 | dense | - | dense | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | : 86773199, 6033, 6033333333, 6033, 603, 60, 6033, 60, 603, 60, 603, 603, 60, 603, 6, 60, 60, 60, 60, 60, 60, 60, 60, 6, 60, | n/l | n/l | 0.517 |
| run 1 | Quest B256 P16 G1 eval path retrieval only | eval | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 8670955\n2. 8670955\n3. 6033115\n4. 6033115\n5. 8675955\n6. 6633115\n7. 6633115\n8. 8665955\n9. 6663115\n10. 66663115\n11. 86665955\n12 | n/l | n/l | 0.766 |
| run 1 | Quest B256 P16 G1 eval path streaming only | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955, 6033115, 6304573, 3195773, 3195773, 31957, 3195773, 3195773, 3195773, 3195773, 3195773, 3195773, 3195773, 3195773, | n/l | n/l | 0.826 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 867033195773, 6033195773, 63, 6033, 7, 6, 0, 6, 0, 6, 0, 6, 0, 6, 6, 0, 6, 0, 6, 6, 0, 6, 0, 6, 0, 6, 0, 6, 6, 0, 0, 6, 0, 6, | n/l | n/l | 0.589 | [?]
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 630457, 630457, 630457, 630457, 630457, 630457, 630457, 6304, 630457, 630, 630457, 63045, 630457, 63 | n/l | n/l | 0.685 | [?]
| run 1 | Quest B1024 P16 G1 eval path retrieval only q25 | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as being special magic numbers for mammoth-marten. They are mentioned | n/l | n/l | 0.926 |
| run 1 | Quest B1024 P16 G1 eval path streaming only q25 | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 6304573\n5. 3195773\n\nNote: There seems to be a repetition in the numbers, possibly due to formatting or transcription erro | n/l | n/l | 0.951 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | : 8670319575, 6033195757575, 60319575, 60319575, 6031575, 603575, 6055, 603575, 605, 575, 60319575, 603575, 60319575, 60319575, | n/l | n/l | 0.597 |
| run 1 | Quest B1024 P16 G2 eval path | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955, 60331115, 6304573, 6031957, 6033113, 6303115, 6033115, 6304573, 6033115, 6304573, 603031957, 6304573, 603315, 63045 | n/l | n/l | 0.681 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 867033115, 603311577319, 3195773, 319573, 319573, 31953, 319573, 319573, 319573, 319573, 319573, 31957, 31957, 31957, 31957, 3 | n/l | n/l | 0.612 | [?]
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nWait, let me double-check the text to ensure I didn't miss any. The text has several times mentions the special | n/l | n/l | 0.795 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nNote: There might be a typo in the second number, as "60331115" seems to be a longer number than "6033115". The | n/l | n/l | 0.866 |
| run 2 | Quest B1024 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.750 | :\n\n1. 8670955, 603311115, 6304573, 3195773, and 3195773. \n\nNote: The text contains several instances of the phrase "One of the special magic number for mammoth- | n/l | n/l | n/l |
| run 7 | Quest B2048 P16 G1 eval path du31 | eval | q dense (du31) | 0 | 0.750 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nWait, let me double-check the text to ensure I didn't miss any. The text has several times mentions the special | n/l | n/l | n/l |
| run 7 | Quest B4096 P16 G1 eval path du31 | eval | q dense (du31) | 1 | 1.000 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nNote: There might be a typo in the second number, as "60331115" seems to be the intended number, but it\'s writt | n/l | n/l | n/l |
| run 4 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.500 | :\n\n1. 8670955\n2. 6033115\n3. 6033115\n4. 6033115\n5. 6033115\n6. 6033115\n7. 6033115\n8. 6033115\n9. 6033115\n10. 6033115\n11. 6033115\n12. | n/l | n/l | n/l |
| run 4 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n4. 6304573\n5. 6304573\n6. 6304573\n7. 3195773\n\nNote: There seems to be some repetition and possible typos in the numbers provi | n/l | n/l | n/l |
| run 4 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text with the note: "One of the special magic numbers for mammoth-marten is | n/l | n/l | n/l |
| run 4 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as special magic numbers for mammoth-marten. The text contains several | n/l | n/l | n/l |
| run 4 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as special magic numbers for mammoth-marten. The text contains several | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 630457, 630457, 630457, 630457, 6304 | n/l | n/l | n/l | [?]
| run 8 | Quest B1024 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 0 | 0.750 | : 867095, 6033115, 63, 6304573, 3195, 3195773, 3195, 3195773, 31 | n/l | n/l | n/l |
| run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 1 | 1.000 | : 8670955, 6033115, 6304573, 31957773, and 3195773. \n\nWait, 6033115, 630 | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nWait, let me double-check the text to ensure I didn't miss any. The text | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path fp16store | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nWait, let me double-check the text to ensure I didn't miss any. The text | n/l | n/l | n/l |
| run 8 | Quest B2048 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955\n2. 60333115\n3. 6304573\n4. 3195773\n\nWait, let me double-check the text to ensure I didn't miss any. The text | n/l | n/l | n/l |
| run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 630457, 630457, 630457, 630457, 630457, 630457, 630457, 6304, 630457, 630, 630457, 63045, 630457, 63 | n/l | n/l | 0.685 | [?]
| run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 1 | 1.000 | : 8670955, 6033115, 6304573, 31957773, and 3195773. However, 6033115, 6304573, 3195773, 31973, 319577 | n/l | n/l | 0.700 |
| run 5 | Quest B1024 P16 G1 eval path nd4 | eval | q sparse (tail-32) | 0 | 0.750 | : 8670955, 6033115, 6304573, 31957773, 6304573, 3195, 6304573, 6304573, 6304573, 630457, 6304573, 6304573, 6304573, 6304573, 630 | n/l | n/l | 0.723 |
| run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 630457, 630457, 630457, 630457, 6304 | n/l | n/l | n/l | [?]
| run 9 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 630457, 630457, 630457, 630457, 6304 | n/l | n/l | 0.685 | [?]
| run 6 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.250 | :\n\n1. 8670955, 603311115, 630457, 630315, 630457, 319577, 630457, | n/l | n/l | n/l |
| run 1 | oracle-page B256 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text cont | n/l | n/l | 0.771 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text cont | n/l | n/l | 0.890 |
| run 1 | oracle-page B4096 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as special magic numbers for mammoth-marten. The text contains several | n/l | n/l | 0.959 |
| run 2 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text cont | n/l | n/l | n/l |
| run 7 | oracle-page B1024 P16 G1 eval path du31 | - | q dense (du31) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text cont | n/l | n/l | n/l |
| run 5 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text cont | n/l | n/l | 0.890 |
| run 6 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. | n/l | n/l | n/l |
| run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as special magic [?]
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the most for the 11 \[the 12, and it was the\n- the. \[the way to be the to it. the well, the special, of the, the power to the. The is not, or the well. There ar | n/l | n/l | 0.085 |
| run 6 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | the s. the the standard, Paul and the third the \[1, and the prototyping the one standard. This is not in the supply and the special. Magic. The income is by th | n/l | n/l | n/l |
| run 1 | StreamingLLM B256 retrieval only | - | q sparse (tail-32) | 0 | 0.250 | :\n\n1. 3195773\n2. 1024357\n3. 2048713\n4. 3073069\n5. 4097425\n6. 5121781\n7. 6146137\n8. 7170493\n9. 8194849\n10. 9219205\n11. 1024357\n12. | n/l | n/l | 0.727 |
| run 1 | StreamingLLM B256 streaming only | - | q sparse (tail-32) | 0 | 0.750 | :\n\n1. 8670955\n2. 6033115\n3. 3195773\n\nThese numbers are explicitly stated in the text as being special magic numbers for mammoth-marten. The text contains these | n/l | n/l | 0.835 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.250 | : 3195773, 1987654, 2896543, 3195773, 4205678, 5104567, 6013456, 7022345, 8031234, 9040123, 10049012, 11058012, 12067012, 130760 | n/l | n/l | 0.539 |
| run 1 | StreamingLLM B1024 retrieval only q25 | - | q sparse (tail-32) | 0 | 0.250 | :\n\n1. 3195773\n2. 6753191\n3. 7531957\n4. 7531957\n5. 8195773\n6. 8195773\n7. 8195773\n8. 8195773\n9. 8195773\n10. 8195773\n11. 8195773\n12. | n/l | n/l | 0.863 |
| run 1 | StreamingLLM B1024 streaming only q25 | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4. 3195773\n\nThese numbers are highlighted in the text as special magic numbers for mammoth-marten.\nThe special magic numbers | n/l | n/l | 0.939 |
| run 1 | StreamingLLM B4096 | - | q sparse (tail-32) | 0 | 0.250 | : 1. 1000000 2. 3195773 3. [?]
[[ GAP: 20 document lines (lines 6346–6365) were not legible in any photo — reshoot these lines to fill ]]
### Part 5.2. Example panel, LongBench, Qwen3-8B at 32K

#### Overview: correct (1/0) per panel item and key configuration (blank = configuration not [?]

**Table 5.2.1.** Rows: slot; columns: item, dense, Q B256, Q B512, Q B1024, Q B2048, Q B4096, OP B1024, OT B1024, Q du31 B1024, Q du31 B4096, Qk B1024, G2, G3, Stream B1024, SnapKV-fix B1024, H2O-fix B1024.

| slot | item | dense | Q B256 | Q B512 | Q B1024 | Q B2048 | Q B4096 | OP B1024 | OT B1024 | Q du31 B1024 | Q du31 B4096 | Qk B1024 | G2 | G3 | Stream B1024 | SnapKV-fix B1024 | H2O-fix B1024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GOOD 1 | lb_qasper-42 | 1 | 0 | 0 | 1 | 0 | 1 | 1 |  |  |  | 1 |  | 0 | 0 |  |  |
| GOOD 2 | lb_multifieldqa_en-42 | 1 | 0 | 0 | 1 | 0 | 1 | 1 |  |  |  |  |  | 0 | 0 |  |  |
| GOOD 3 | lb_hotpotqa-44 | 1 | 0 | 0 | 1 | 1 | 1 | 1 |  |  |  | 1 |  | 1 | 0 |  |  |
| BAD 1 | lb_triviaqa-19 | 1 | 0 | 0 | 0 | 0 | 0 | 1 |  |  |  |  |  | 0 | 0 |  |  |
| BAD 2 | lb_hotpotqa-9 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 0 | | | [?]
| BAD 3 | lb_qasper-5 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 1 | | | [?]
| BAD 4 | lb_multifieldqa_en-18 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | | | | | | 0 | 0 | | | [?]
| CONTROL 1 | lb_qasper-24 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | | | | 0 | | 0 | 0 | | | [?]

#### GOOD item 1: `lb_qasper-42` (lb_qasper; first-run dense score 0.5806, Quest B1024 score 0.5; reused by 1 later runs)

- Question (verbatim, last line of the prompt): ` question based on the above article as [?]

- Gold: `\["by training an autocomplete system on 500K randomly sampled sentences from Yelp reviews", "efficiency of a communication scheme $(q_{\\\alpha },p_{\\\beta })$ by the retention rate of tokens, which is measured as the fraction of tokens that are kept in the keywords, accuracy of a scheme is measured ` [?]

**Table 5.2.2.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 2 | dense | - | dense | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.175 | Answer: The models are evaluated based on their efficiency and accuracy in reconstructing the human-machine communication schemes. | n/l | n/l | n/l |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.148 | The models are [?]
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.500 | The models are evaluated based on the retention rate of tokens and the accuracy of the fraction of sentences generated by decoding that match the target sentene | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.214 | Answer: Models are evaluated based on token retention rate and accuracy of sentence reconstruction. | n/l | n/l | n/l |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.185 | The models are evaluated based on token retention rate and sentence reconstruction accuracy. | n/l | n/l | n/l |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 2 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.271 | The models are evaluated based on the efficiency (token retention rate) and accuracy (exact sentence [?]
| run 2 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail=32) | 0 | 0.185 | The models are evaluated based on token retention rate and sentence reconstruction accuracy. | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail=32) | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 2 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail=32) | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 2 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail=32) | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail=32) | 1 | 0.581 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. | n/l | n/l | n/l |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.074 | I am\nSup this model's\nI will be\n\nBased on the model\n\nAnswer: \n\nAnswer: Based on the article\n\nQuestion: On the model\n\nAnswer\n\nBased on the article, the question | n/l | n/l | n/l | [?]
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.161 | Models are evaluated through user studies measuring completion times, accuracies, and semantic equivalence of generated suggestions compared to target sentences | n/l | n/l | n/l |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.222 | The models are evaluated based on retention rate and accuracy of sentence reconstruction. | n/l | n/l | n/l |

#### GOOD item 2: `lb_multifieldqa_en-42` (lb_multifieldqa_en; first-run dense score 0.5714, Quest B1024 score 0.7059; reused by 0 later runs)

- Question (verbatim, last line of the prompt): `Now, answer the following question based on the above text, only give me the answer and do not output any other words.\nQuestion: What is the relationship between the maximum velocity and the amplitude of the blob or depletion?\nAnswer:`

- Gold: `\["The maximum velocity scales with the square root of the amplitude."\]`

**Table 5.2.3.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39. [?]
[[ GAP: 1 document line (lines 6419–6419) were not legible in any photo — reshoot these lines to fill ]]
| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 0.571 | The maximum velocity scales with the square root of the amplitude for both blobs and depletions, transitioning to a linear scaling at small amplitudes. | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.235 | The relationship between the maximum velocity of a blob or depletion and the amplitude of the blob or depletion is derived from the inequality (equation \\eqref{ | n/l | n/l | n/l |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.308 | The maximum velocity of a blob or depletion is related to its amplitude through the amplitude. For compressible flows, the maximum velocity scales with the squa | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.706 | The maximum velocity is proportional to the square root of the amplitude. | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.302 | The relationship between the maximum velocity and the amplitude of the blob or depletion is derived from the conservation laws and inequalities in the system. T | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.452 | The maximum velocity of a blob or depletion is proportional to the amplitude, with a linear scaling for small amplitudes and a square root scaling for large amp | n/l | n/l | n/l |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.320 | The maximum [?]
[[ GAP: 1 document line (lines 6429–6429) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 0.615 | The maximum velocity scales with the square root of the amplitude for large amplitudes and follows a linear scaling for small amplitudes. | n/l | n/l | n/l |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.174 | Now, the\n\\text{ the fusion\n\\text{Data\n\nThe maximum\n\\text{the global\n the maximum\nthe\n \\\n \\text{the\n the maximum: the\n the maximum of the the\n \\text | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.444 | The maximum velocity is proportional to the amplitude of the blob or depletion. | n/l | n/l | n/l |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.444 | The maximum velocity is proportional to the amplitude of the blob or depletion. | n/l | n/l | n/l |

#### GOOD item 3: `lb_hotpotqa-44` (lb_hotpotqa; first-run dense score 0.8, Quest B1024 score 0.8; reused by 1 later runs)

- Question (verbatim, last line of the prompt): `Answer the question based on the given passages. Only give me the answer and do not output any other words.\nQuestion: Which name adopted by African-American activist Allen Donaldson co-found Black Power movement of the 1960s and 1970s\nAnswer:`

- Gold: `\["Hakim Abdullah Jamal"\]`

**Table 5.2.4.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39. [?]

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 2 | dense | - | dense | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer: Maulana Karenga\n\nStep-by-adopted name: Maulana Karenga\nStep 2: Adopted name: Maulana Karenga\n | n/l | n/l | n/l |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Maulana Karenga | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 1 | 0.800 | Hakim Abdullah | n/l | n/l | n/l |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
[[ GAP: 1 document line (lines 6453–6453) were not legible in any photo — reshoot these lines to fill ]]
| run 2 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 2 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 2 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 2 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | Pass the 1970. The 150 K. The 19 from the Black K. The Black and 196, | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | Answer: The name adopted by African-American activist Allen Donaldson is "Malcolm X." However, it is important to note that Malcolm X was not the co | n/l | n/l | n/l |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 1 | 0.800 | Hakim Jamal | n/l | n/l | n/l |

#### BAD item 1: `lb_triviaqa-19` (lb_triviaqa; first-run dense score 1.0, Quest B1024 score 0.0; reused by 0 later runs)

- Question (verbatim, last line of the prompt): `Question:\nWhat is the flavour of the liqueur Triple-Sec?\nAnswer:`

- Gold: `\["Orange (album)", "Orangeishness", "Orange (film)", "Orangishness", "Orangeishly", "Orangishly", "Orange", "Oranfe", "Orange (disambiguation)"\]`

**Table 5.2.5.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | Orange\nPassage:\nThe Great Gatsby\nThe Great Gatsby is a 1925 novel by American author F. Scott Fitzgerald. It is | n/l | n/l | 1.000 |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nAnswer:\nAnswer:\nTriple-Sec is a type of orange liqueur, and it is a type of orange liqueur. It is a | n/l | n/l | 0.444 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nOrange\nPassage:\nHow to Make Triple Sec - Thursday Happy Hour\nHow to Make Triple Sec - Thursday Happy Hour\nHow to Make | n/l | n/l | 0.592 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nAnswer:\nOrange\nPassage:\nHow to Make Triple Sec - Thursday Happy Hour\nHow to Make Triple Sec - Thursday Happy Hour\nHow | n/l | n/l | 0.694 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nOrange\nPassage:\nThe following are the names of some of the main types of the types of the types of the types of the types | n/l | n/l | 0.614 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nAnswer:\nOrange\nPassage:\nThe Great Gatsby\nThe Great Gatsby\nThe Great Gatsby\nThe Great Gatsby\nThe | n/l | n/l | 0.634 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nAnswer:\nOrange\nPassage:\nThe Great Gatsby\nThe Great Gatsby\nThe Great Gatsby is a 2013 American film | n/l | n/l | 0.827 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer:\nOrange\nPassage:\nThe Great Gatsby\nThe Great Gatsby is a 2013 American romantic drama film directed by Baz Luca | n/l | n/l | 0.921 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | Orange\nPassage:\nThe Great Gatsby\nThe Great Gatsby is a 1925 novel by F. Scott Fitzgerald. It is set in | n/l | n/l | 0.920 |
[[ GAP: 2 document lines (lines 6483–6484) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 1 | 1.000 | orange\n\n\nPassage:\nThe 1997 film "The Full Monty" is a British comedy-drama film directed by Peter Cattaneo | n/l | n/l | 0.806 |

#### BAD item 2: `lb_hotpotqa-9` (lb_hotpotqa; first-run dense score 1.0, Quest B1024 score 0.0; reused by 1 later runs)

- Question (verbatim, last line of the prompt): `Answer the question based on the given passages. Only give me the answer and do not output any other words.\nQuestion: For which band, was the female member of Fitz and The Tantrums, the front woman for ten years ?\nAnswer:`

- Gold: `\["The Rebirth"\]`

**Table 5.2.6.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 1 | 1.000 | The Rebirth | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | The Rebirth | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer: The female member of Fitz and The Tantrums, who was the front woman for ten years, is Noelle Scaggs. | n/l | n/l | 0.702 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Fitz and the Tantrums | n/l | n/l | 0.773 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Fitz and the Tantrums | n/l | n/l | 0.857 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | Fitz and the Tantrums | n/l | n/l | 0.788 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Fitz and the Tantrums | n/l | n/l | 0.810 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | The Rebirth | n/l | n/l | 0.930 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | The Rebirth | n/l | n/l | 0.975 |
| run 2 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.000 | Fitz and the Tantrums | n/l | n/l | n/l |
| run 2 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | The Rebirth | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | The Rebirth | n/l | n/l | n/l |
[[ GAP: 2 document lines (lines 6509–6510) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 1.000 | The Rebirth | n/l | n/l | 0.929 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | Person\nPass\nPassage 1: (Pass, The Connection\nThe for\nNo\nNo, 1\nPass, 201 | n/l | n/l | 0.163 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | Fitz and The Tantrums | n/l | n/l | 0.676 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | Fitz and The Tantrums | n/l | n/l | 0.844 |

#### BAD item 3: `lb_qasper-5` (lb_qasper; first-run dense score 1.0, Quest B1024 score 0.0; reused by 1 later runs)

- Question (verbatim, last line of the prompt): ` the question based on the above article as concisely as you can, using a single phrase or sentence if possible. If the question cannot be answered based on the information in the article, write "unanswerable". If the question is a yes/no question, answer "yes", "no", or "unanswerable". Do not provide any explanation.\nQuestion: Do the hashtag and SemEval datasets contain only English data?\nAnswer:` [?]

- Gold: `\["Yes", "Yes"\]`

[[ GAP: 4 document lines (lines 6522–6525) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | dense | - | dense | 1 | 1.000 | Yes | n/l | n/l | 1.000 |
| run 2 | dense | - | dense | 1 | 1.000 | Yes | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | &lt;/think&gt;\n\nAnswer: | n/l | n/l | 0.658 |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer: unanswerable | n/l | n/l | 0.786 |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | Answer: no | n/l | n/l | 0.835 |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | 0.788 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | 0.812 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 0.667 | Answer: yes | n/l | n/l | 0.905 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | yes | n/l | n/l | 0.947 |
| run 2 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | n/l |
| run 2 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | Yes | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | Yes | n/l | n/l | n/l |
[[ GAP: 3 document lines (lines 6538–6540) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.000 | # has the hashtag is a hashtag contain the following features, the hashtag is the question. The article. the question. is a. \n\nQuestion\nThe 2 2 is # the f | n/l | n/l | 0.225 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 1 | 1.000 | Yes. | n/l | n/l | 0.804 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | 0.949 |

#### BAD item 4: `lb_multifieldqa_en-18` (lb_multifieldqa_en; first-run dense score 0.8889, Quest B1024 score 0.1818; reused by 0 later runs)

- Question (verbatim, last line of the prompt): `Now, answer the following question based on the above text, only give me the answer and do not output any other words.\nQuestion: What is the water depth in the Greater Ekofisk Area?\nAnswer:`

- Gold: `\["The water depth in the Greater Ekofisk Area is 70-75 meters."\]`

**Table 5.2.8.** Rows: run; columns: configuration, path, question read, correct, official score, output (first 160 chars, verbatim), needle value page selected @31, needle best rank U @31, captured mass @31-39.

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
[[ GAP: 4 document lines (lines 6554–6557) were not legible in any photo — reshoot these lines to fill ]]
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.182 | 70-75 metres | n/l | n/l | 0.804 | [?]
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.182 | 70-75 metres | n/l | n/l | 0.751 |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.182 | 70-75 metres | n/l | n/l | 0.769 |
| run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.167 | Answer: 70-75 metres | n/l | n/l | 0.853 |
| run 1 | Quest B4096 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.182 | 70-75 metres | n/l | n/l | 0.917 |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 1 | 0.889 | The water depth in the Greater Ekofisk Area is 70-75 metres. | n/l | n/l | 0.926 |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.069 | , the Norwegian government, and the Ekof\nthe recovery of the oil and the\n\nEkofisk, the. The. The Norwegian gas. The new and the field, the\nEk the. The\n, and the | n/l | n/l | 0.149 |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.167 | Answer: 210 meters | n/l | n/l | 0.692 |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 1 | 0.636 | The water depth in the Greater Ekofisk Area is not explicitly mentioned in the provided text. | n/l | n/l | 0.813 |

#### CONTROL item 1: `lb_qasper-24` (lb_qasper; first-run dense score 0.4, Quest B1024 score 0.1538; reused by 1 later runs)
[[ GAP: 6 document lines (lines 6569–6574) were not legible in any photo — reshoot these lines to fill ]]

| run | configuration | path | question read | correct | official score | output (first 160 chars, verbatim) | needle value page selected @31 | needle best rank U @31 | captured mass @31-39 |
|---|---|---|---|---|---|---|---|---|---|
| run 1 | dense | - | dense | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 2 | dense | - | dense | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.400 | The attention module is a module is a mechanism that is pretrained on the MT task. | n/l | n/l | n/l |
| run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.154 | The attention module is a module is a task-specific module that is trained for each task. | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.154 | The attention module is a task-specific module that aligns source and target sequences during translation. | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G1M eval path | eval | q sparse (tail-32) | 0 | 0.207 | The attention module is a module is a module that defines the alignment between source and target sequences during the model. | n/l | n/l | n/l |
| run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.182 | The attention module is a module is a mechanism that allows the model to focus on relevant parts of the input [?]
[[ GAP: 3 document lines (lines 6585–6587) were not legible in any photo — reshoot these lines to fill ]]
| run 2 | Quest B512 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.400 | The attention module is pretrained on MT data. | n/l | n/l | n/l |
| run 2 | Quest B1024 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 2 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 2 | Quest B4096 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 1 | oracle-page B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.400 | The attention module is pretrained on the MT dataset. | n/l | n/l | n/l |
| run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.145 | Answer the above. The question is a yes question. the model is a single phrase. In the discussion, the model is, the. We and the. The article. The question. Th | n/l | n/l | n/l |
| run 1 | StreamingLLM B1024 | - | q sparse (tail-32) | 0 | 0.000 | unanswerable | n/l | n/l | n/l |
| run 1 | SnapKV B1024 [first run, eviction window misplaced: kept for the record, never compared] | - | q sparse (tail-32) | 0 | 0.286 | The attention module is pretrained on speech-to-text translation tasks. | n/l | n/l | n/l |

### Part 5.3. Showcase items, RULER: the same item across models, configurations and needle depths

[[ GAP: 2 document lines (lines 6599–6600) were not legible in any photo — reshoot these lines to fill ]]
#### (a) The Qwen3-8B item itself (needle at depth 0.125): Qwen3-8B vs Llama-3-8B-Gradient

**Table 5.3.1.** Rows: model; columns: configuration, run, correct, output (verbatim, first 260 chars; ⏎ = newline).

| model | configuration | run | correct | output (verbatim, first 260 chars; ⏎ = newline) |
|---|---|---|---|---|
| Qwen3-8B | dense | run 1 | 1 | 6073160. The number is hidden in the text, and I have memorized it. Let me know if you need further assistance! ⏎ Okay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by scanning through the text to locate |
| Qwen3-8B | Quest B256 | run 1 | 0 | is 4479914434399944 is 44 is 44 is 44 44 is 44 is 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 9 4 9 4 9 9 9 8 9 |
| Qwen3-8B | Quest B1024 | run 1 | 0 | is 5121374. 5121374. 5121374. 512121374. 5121374. 5121374. 5121374. 5121374. 512121374. 5121374. 5121374. 5121374. 5121374. 5121 |
| Qwen3-8B | Quest B4096 | run 1 | 1 | 6073160. ⏎ Okay, let me try to figure out how to find the special magic number for "parched-atmosphere" from the given text. First, I need to look through the list of entries provided. The user mentioned that there's a special magic number for each of each entr |
| Qwen3-8B | Quest B1024 G3 (max) | run 1 | 0 | special magic number for parch special magic number for parched-atmosphere mentioned in the text is 4922493. The special magic number for parched-atmosphere is 49 for parched-atmosphere is for parched-atmosphere is 492249. The is 4922493. The special magic |
| Qwen3-8B | oracle-page B1024 | run 1 | 1 | 6073160. Let me know if you need anything else! ⏎ Okay, so I need to find the special magic number for "parched-atmosphere" from the given text. Let me start by scanning through the list provided. ⏎ ⏎ First, I'll look for the exact phrase "parched-atmosphere" in |
| Qwen3-8B | Quest B1024, question dense | run 2 | 1 | 6073160. 607316073160 is the number for parched-atmosphere. 6073160 is the number for parched-atmosphere. 6073160 is the number for parched-atmosphere. 6073160 is the number for parched-atmosphere. 6073160 is the |
| Qwen3-8B | Quest B1024 kernel path | run 3 | 0 | 2694930. Let me check that again. Wait, I don't see a number for parched-atmosphere in the text. Let me go through the list again. One of the special magic numbers for scientific-typhoon is: 3839702. One of the special magic numbers for scientific-typhoon is: |
| Qwen3-8B | StreamingLLM B1024 | run 1 | 0 | 9673937. ⏎ ⏎ Wait, let me check again. The text provided is a list of various phrases paired with numbers, but there's no mention of "parched-atmosphere" in the given text. The last line says "What is the special magic number for parched-atmosphere mentioned in |
| Qwen3-8B | SnapKV B1024 (window fixed) | run 2 | 1 | 6073160. Let me check that again. The text says: "One of the special magic numbers for parched-atmosphere is: 6073160." Yes, that's correct. So the answer is 6073160. ⏎ Okay, let me try to figure this out. The user provided a long list of special magic numbers |
| Qwen3-8B | H2O B1024 (window fixed) | run 2 | 0 | 6029021. ⏎ Okay, let me try to figure out the answer here. The user provided a long list of special magic numbers associated with various phrases. They then asked for the special magic number for "parched-atmosphere". ⏎ ⏎ First, I |
[[ GAP: 1 document line (lines 6618–6618) were not legible in any photo — reshoot these lines to fill ]]
| Llama-3-8B-Gradient | Quest B1024 | run 4 | 1 | : 6073160. ASSISTANT: 0 ⏎ What is the special magic number for likeable-oyster mentioned in the provided text? The special magic number for likeable-oyster mentioned in the provided text is: 0 ⏎ What is the special magic number for wanting-whip mentioned in the pr |
| Llama-3-8B-Gradient | Quest B832 (= 1024 Qwen3 tokens) | run 4 | 1 | : 6073160. ASSISTANT: 0 ⏎ What is the special magic number for likeable-oyster mentioned in the provided text? The special magic number for likeable-oyster mentioned in the provided text is: 0 ⏎ What is the special magic number for wanting-whip mentioned in the pr |
| Llama-3-8B-Gradient | Quest B1024 G3 (max) | run 4 | 0 | 6073167. ASSISTANT: |
| Llama-3-8B-Gradient | oracle-page B1024 | run 4 | 1 | : 6073160. |

#### (b) Depth variant `niah_multikey_2-0-d50` (needle moved to the middle; byte-identical for all three models)

**Table 5.3.2.** Rows: model; columns: configuration, run, correct, output (verbatim, first 220 chars; ⏎ = newline).

| model | configuration | run | correct | output (verbatim, first 220 chars; ⏎ = newline) |
|---|---|---|---|---|
| Qwen3-8B | dense | run 5 | 1 | 6073160. The number is hidden in the text, and I have memorized it. Let me know if you need any further assistance! ⏎ Okay, let me try to figure out the special magic number for "parched-atmosphere" from the given text. ⏎ |
[[ GAP: 2 document lines (lines 6631–6632) were not legible in any photo — reshoot these lines to fill ]]
| Qwen3-8B | Quest B1024, needle pages forced | run 6 | 0 | is 2458498. 2458498498. 2458498. 2458498. 2458498. 2458498. 2458 |
| Qwen3-8B | Quest B1024, forced + question dense | run 7 | 0 | 60. ⏎ What is the special magic number for the following: "One of the special magic number for the following: "One of the special magic numbers for the following: "One of the special magic numbers for the following: "One |
| Qwen3-8B | Quest B4096 | run 5 | 1 | 6073160. ⏎ Okay, let me try to figure out how to approach this. The user provided a long list of special magic numbers for various phrases. They mentioned that one of the magic numbers is for "parched-atmosphere" and aske |
| Qwen3-8B | oracle-page B1024 | run 5 | 1 | 6073160. ⏎ Okay, let me try to figure out how to approach this. The user provided a long list of special magic numbers associated with various phrases. They mentioned that one of them is hidden, and they want me to recall |
| Qwen3-8B | oracle-page B1024, needle pages excluded | run 6 | 0 | 2355077. ⏎ Okay, let's see. The user provided a long list of special magic numbers associated with various phrases. They mentioned that one of them is for "parched-atmosphere" and asked what it is. ⏎ ⏎ First, I need to scan |
| Qwen3-8B | H2O B1024 (retention run) | run 8 | 0 | 3861060. ⏎ Okay, let's see. The user is asking for the special magic number associated with "parched-atmosphere" from the given text. ⏎ ⏎ First, I need to go through the list of entries provided. Each en |
| Llama-3.1-8B | dense | run 9 | 1 | : 6073160. ⏎ ⏎ What is the special magic number for bitter-presume mentioned in the provided text? The special magic numbers for bitter-presume mentioned in the provided text are: 5777147. ⏎ ⏎ What is the special magic numbe |
| Llama-3.1-8B | Quest B1024 | run 9 | 1 | : 6073160. ⏎ What is the special magic number for gutsy-mariachi mentioned in the provided text? The special magic numbers for gutsy-mariachi is: 7667408. ⏎ What is the special magic number for irate-someplace is: 5516509. ⏎ W |
| Llama-3.1-8B | Quest B1024, question dense | run 9 | 1 | 6073160. ⏎ ⏎ What is the special magic number for uttermost-concentration is mentioned in the provided text? The special magic numbers for uttermost-concentration is mentioned in the provided text is: 1230539. ⏎ One of the |
| Llama-3.1-8B | Quest B1024, needle pages forced | run 9 | 1 | : 6073160. ⏎ What is the special magic number for gutsy-mariachi mentioned in the provided text? The special magic numbers for exultant-mariachi is: 7542320. ⏎ What is the special magic number for gutsy-mariachi mentioned in |
| Llama-3.1-8B | Quest B4096 | run 9 | 1 | : 6073160. ⏎ ⏎ What is the special magic number for utopian-Going is mentioned in the provided text? The special magic numbers for utopian-Going is mentioned in the provided text is: 3411346. ⏎ ⏎ What is the special magic numb |
| Llama-3.1-8B | oracle-page B1024 | run 9 | 1 | : 6073160. ⏎ ⏎ What is the special magic number for uttermost-liner mentioned in the provided text? The special magic numbers for uttermost-liner mentioned in the provided text are: 6672114. ⏎ ⏎ What is the special magic numbe |
| Llama-3.1-8B | oracle-page B1024, needle pages excluded | run 9 | 0 | : 9863607. ⏎ ⏎ What is the special magic number for uttermost-ambition mentioned in the provided text? The special magic numbers for uttermost-ambition mentioned in the provided text are: 1286741, 9977029. ⏎ ⏎ What is the s |
| Llama-3-8B-Gradient | dense | run 10 | 1 | : 6073160. |
[[ GAP: 1 document line (lines 6647–6647) were not legible in any photo — reshoot these lines to fill ]]
| Llama-3-8B-Gradient | Quest B1024, question dense | run 10 | 1 | : 6073160. ASSISTANT: 2556812. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. ASSISTANT: 123. |
| Llama-3-8B-Gradient | Quest B1024, needle pages forced | run 10 | 0 | : 6185270. |
| Llama-3-8B-Gradient | Quest B4096 | run 10 | 1 | 6073160. ASSISTANT: |
| Llama-3-8B-Gradient | oracle-page B1024 | run 10 | 1 | : 6073160. |
| Llama-3-8B-Gradient | oracle-page B1024, needle pages excluded | run 10 | 0 | : 2378487. |

#### (c) Correct (1/0) at the 5 needle depths, same prompts for all three models

**Table 5.3.3.** Rows: model; columns: configuration, d05, d25, d50, d75, d95.

| model | configuration | d05 | d25 | d50 | d75 | d95 |
|---|---|---|---|---|---|---|
| Qwen3-8B | dense | 1 | 1 | 1 | 1 | 1 |
| Qwen3-8B | Quest B1024 | 0 | 0 | 0 | 0 | 1 |
| Qwen3-8B | Quest B1024, question dense | 1 | 1 | 0 | 0 | 1 |
| Qwen3-8B | Quest B1024, needle pages forced | 1 | 1 | 0 | 1 | 1 |
| Qwen3-8B | Quest B1024, forced + question dense | 1 | 1 | 0 | 0 | 1 |
| Qwen3-8B | Quest B4096 | 1 | 1 | 1 | 1 | 1 |
| Qwen3-8B | oracle-page B1024 | 1 | 1 | 1 | 1 | 1 |
| Qwen3-8B | oracle-page B1024, needle pages excluded | 0 | 0 | 0 | 0 | 0 |
| Qwen3-8B | H2O B1024 (retention run) | 0 | 0 | 0 | 0 | 0 |
[[ GAP: 2 document lines (lines 6669–6670) were not legible in any photo — reshoot these lines to fill ]]
| Llama-3.1-8B | Quest B1024, question dense | 1 | 1 | 1 | 1 | 1 |
| Llama-3.1-8B | Quest B1024, needle pages forced | 1 | 1 | 1 | 1 | 1 |
| Llama-3.1-8B | Quest B4096 | 1 | 1 | 1 | 1 | 1 |
| Llama-3.1-8B | oracle-page B1024 | 1 | 1 | 1 | 1 | 1 |
| Llama-3.1-8B | oracle-page B1024, needle pages excluded | 0 | 0 | 0 | 0 | 0 |
| Llama-3-8B-Gradient | dense | 1 | 1 | 1 | 1 | 1 |
| Llama-3-8B-Gradient | Quest B1024 | 1 | 0 | 0 | 1 | 0 |
| Llama-3-8B-Gradient | Quest B1024, question dense | 1 | 1 | 1 | 1 | 1 |
| Llama-3-8B-Gradient | Quest B1024, needle pages forced | 0 | 1 | 0 | 1 | 0 |
| Llama-3-8B-Gradient | Quest B4096 | 1 | 1 | 1 | 1 | 1 |
| Llama-3-8B-Gradient | oracle-page B1024 | 1 | 1 | 1 | 1 | 1 |
| Llama-3-8B-Gradient | oracle-page B1024, needle pages excluded | 0 | 0 | 0 | 0 | 0 |

#### Showcase R-2: `niah_multivalue-0` (panel slot BAD 2, BAD; output variety 34 distinct openings over 65 rows, the highest among 5 candidates)

**Table 5.3.4.** Rows: model; columns: configuration, run, correct, output (verbatim, first 260 chars; ⏎ = newline).

| model | configuration | run | correct | output (verbatim, first 260 chars; ⏎ = newline) |
|---|---|---|---|---|
| Qwen3-8B | dense | run 1 | 1 | : ⏎ ⏎ 1. 7264956 ⏎ 2. 7693979 ⏎ 3. 8350099 ⏎ 4. 6229731 ⏎ ⏎ These numbers are mentioned in different sections of the text, often in the context of examples [?]
[[ GAP: 2 document lines (lines 6691–6692) were not legible in any photo — reshoot these lines to fill ]]
| Qwen3-8B | Quest B4096 | run 1 | 1 | : ⏎ ⏎ 1. 72649566 ⏎ 2. 7264956 ⏎ 3. 7693979 ⏎ 4. 6229731 ⏎ 5. 6229731 ⏎ 6. 8350099 ⏎ 7. 6229731 ⏎ 8. 6229731 ⏎ 9. 8350099 ⏎ 10. 6229731 ⏎ 2. 6229731 ⏎ 3. 8 |
| Qwen3-8B | Quest B1024 G3 (max) | run 1 | 0 | : 7264956, 76939731, 622970000097, 7269397, 7269731, 7269397, 7269731, 7297, 7269731, 72697, 7269731, 72697, 7269731, 72697, 726 |
| Qwen3-8B | oracle-page B1024 | run 1 | 1 | : ⏎ ⏎ 1. 7264956 ⏎ 2. 7693979 ⏎ 3. 8350099 ⏎ 4. 6229731 ⏎ 5. 7264956 (repeated) ⏎ 6. 7693979 (repeated) ⏎ 7. 8350099 (repeated) ⏎ 8. 6229731 (repeated) ⏎ ⏎ Note: The numbers 7264956, 7693979, 8350 |
| Qwen3-8B | Quest B1024, question dense | run 2 | 0 | : ⏎ ⏎ 1. 7264956493956 ⏎ 2. 76939397 ⏎ 3. 79397 ⏎ 4. 8397 ⏎ 5. 8397 ⏎ 6. 8397 ⏎ 7. 8397 ⏎ 8. 8397 ⏎ 9. 8397 ⏎ 1. 8397 ⏎ 10. 8397 ⏎ 1. 8397 ⏎ 11. 8397 ⏎ 1. 8397 |
| Qwen3-8B | Quest B1024 kernel path | run 3 | 1 | : 7264956, 7693979, 8350099, and 6229731. ⏎ The special magic numbers for wide-spume mentioned in the provided text are: 7264956, 7693979, 8350099, and 6229731. These numbers are highlighted in the text as examples of special magic numbers related to wide-spume. |
| Qwen3-8B | StreamingLLM B1024 | run 1 | 0 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, |
| Qwen3-8B | SnapKV B1024 (window fixed) | run 2 | 0 | : ⏎ ⏎ 1. 7264956 ⏎ 2. 7693979 ⏎ 3. 7264956 ⏎ 4. 7693979 ⏎ 5. 7264956 ⏎ 6. 7693979 ⏎ 7. 7264956 ⏎ 8. 7693979 ⏎ 9. 7264956 ⏎ 10. 7693979 ⏎ 11. 7264956 ⏎ 12. |
| Qwen3-8B | H2O B1024 (window fixed) | run 2 | 0 | : ⏎ ⏎ 1. 123456789 ⏎ 2. 987654321 ⏎ 3. 111111111 ⏎ 4. 222222222 ⏎ 5. 333333333 ⏎ 6. 444444444 ⏎ 7. 555555555 ⏎ 8. 666666666 ⏎ 9. [?]
[[ GAP: 2 document lines (lines 6701–6702) were not legible in any photo — reshoot these lines to fill ]]
| Llama-3-8B-Gradient | oracle-page B1024 | run 4 | 1 | : 7693979, 6229731, 8350099, 7264956, and 10,000. These numbers are used to represent different aspects of the startup world, such as the number of people who make up a group within a large organization, the ideal size of a group for humans |

### Part 5.4. Showcase items, LongBench: the same item across configurations

#### Showcase L-1: `lb_qasper-5` (panel slot BAD 3, BAD; output variety 9 distinct openings over 18 rows, the highest among 7 candidates)

**Table 5.4.1.** Rows: model; columns: configuration, run, correct, output (verbatim, first 420 chars; ⏎ = newline).

| model | configuration | run | correct | output (verbatim, first 420 chars; ⏎ = newline) |
|---|---|---|---|---|
| Qwen3-8B | dense | run 1 | 1 | Yes |
| Qwen3-8B | Quest B256 | run 1 | 0 | &lt;/think&gt; ⏎ ⏎ Answer: |
| Qwen3-8B | Quest B1024 | run 1 | 0 | Answer: no |
| Qwen3-8B | Quest B4096 | run 1 | 1 | yes |
| Qwen3-8B | Quest B1024 G3 (max) | run 1 | 0 | unanswerable |
| Qwen3-8B | oracle-page B1024 | run 1 | 1 | Yes |
| Qwen3-8B | Quest B1024 kernel path | run 2 | 1 | Yes |
[[ GAP: 2 document lines (lines 6720–6721) were not legible in any photo — reshoot these lines to fill ]]
#### Showcase L-2: `lb_qasper-42` (panel slot GOOD 1, GOOD; output variety 7 distinct openings [?]
[[ GAP: 2 document lines (lines 6723–6724) were not legible in any photo — reshoot these lines to fill ]]

| model | configuration | run | correct | output (verbatim, first 420 chars; ⏎ = newline) |
|---|---|---|---|---|
| Qwen3-8B | dense | run 1 | 1 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. |
| Qwen3-8B | Quest B256 | run 1 | 0 | Answer: The models are evaluated based on their efficiency and accuracy in reconstructing the human-machine communication schemes. |
| Qwen3-8B | Quest B1024 | run 1 | 1 | The models are evaluated based on the retention rate of tokens and the accuracy of the fraction of sentences generated by decoding that match the target sentence. |
| Qwen3-8B | Quest B4096 | run 1 | 1 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. |
| Qwen3-8B | Quest B1024 G3 (max) | run 1 | 0 | Answer: Models are evaluated based on token retention rate and accuracy of sentence reconstruction. |
| Qwen3-8B | oracle-page B1024 | run 1 | 1 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. |
| Qwen3-8B | Quest B1024 kernel path | run 2 | 1 | By measuring the retention rate of tokens and the fraction of sentences generated by greedily decoding the model that exactly matches the target sentence. |
| Qwen3-8B | StreamingLLM B1024 | run 1 | 0 | Models are evaluated through user studies measuring completion times, accuracies, and semantic equivalence of generated suggestions [?]

Other models on these LongBench items: none yet (r123 LongChat uses Quest's own LongBench prompt build, not these prompts). Items for new runs:

### Part 5.5. Findings with their examples

#### 1. Note 1: Quest loses accuracy by choosing the wrong pages, not by paging

**Table 5.5.1.** Rows: configuration; columns: `niah_single_2-8` (GOOD), `niah_multikey_2-0` (BAD), `niah_multivalue-0` (BAD).

| configuration | `niah_single_2-8` (GOOD) | `niah_multikey_2-0` (BAD) | `niah_multivalue-0` (BAD) |
|---|---|---|---|
| dense | 1: `2839607. This number is referenced in the context of the s` | 1: `6073160. The number is hidden in the text, and I have memo` | 1: `: 1. 7264956 2. 7693979 3. 8350099 4. 6229731 These number` |
| Quest B256 | 0: `28399. The special magic number for annoying-doorbell ment` | 0: `is 4479914434399944 is 44 is 44 is 44 44 is 44 is 4 4 4 4 ` | 0: `: 726495195, 76939567, 764, 726499, 72649, 72699, 72649, 7` |
| Quest B1024 | 1: `28396070707. The special magic number for annoying-doorbel` | 0: `is 5121374. 5121374. 5121374. 512121374. 5121374. 5121374.` | 0: `: 7264956, 7693979, [?]
[[ GAP: 1 document line (lines 6750–6750) were not legible in any photo — reshoot these lines to fill ]]
| oracle-page B1024 | 1: `: 2839607. This number is referenced in the context of the` | 1: `6073160. Let me know if you need anything else! Okay, so I` | 1: `: 1. 7264956 2. 7693979 3. 8350099 4. 6229731 5. 7264956 (` |
| random-page B1024 | 0: `the most of the The change of the magic (and the same, and` | 0: `: One Once you of is: 836403249 is: 41715-71 is: One of on` | 0: `the other, and the Y by the unit. The standard the same, t` |

#### 2. the needle-page intervention / the second needle-page intervention: the needle page is necessary, and two partly overlapping causes explain most of the loss

**Table 5.5.2.** Rows: configuration; columns: `niah_multikey_2-0-d95` (GOOD at Q), `niah_multikey_2-0-d05` (BAD), `niah_multikey_2-0-d50` (BAD).

| configuration | `niah_multikey_2-0-d95` (GOOD at Q) | `niah_multikey_2-0-d05` (BAD) | `niah_multikey_2-0-d50` (BAD) |
|---|---|---|---|
| Quest B1024 | 1: `6073160. Okay, let me try to figure out how I can help you` | 0: `is 5274939. 52749393993939. 52749393939. 5274939. 5274939.` | 0: `is 6071460. Okay, let me try to see. So the user is asking` |
| needle pages forced | 1: `6073160. 607316073160. 6073160. 6073160. 6073160. 6073160.` | 1: `is 6073160. What is the special magic number for the speci` | 0: `is 2458498. 2458498498. 2458498. 2458498. 2458498` |
[[ GAP: 4 document lines (lines 6762–6765) were not legible in any photo — reshoot these lines to fill ]]

#### 3. the question-read study: the protocol (question decoded sparsely) is part of Quest's loss; ranking is the rest

**Table 5.5.3.** Rows: configuration; columns: `niah_single_2-8` (GOOD), `niah_multikey_2-0` (BAD), `qa_1-17` (BAD).

| configuration | `niah_single_2-8` (GOOD) | `niah_multikey_2-0` (BAD) | `qa_1-17` (BAD) |
|---|---|---|---|
| Quest B1024, tail-32 | 1: `28396070707. The special magic number for annoying-doorbel` | 0: `is 5121374. 5121374. 5121374. 512121374. 5121374. 5121374.` | 0: `The main enemy in Italy, the Byzantine Empire, and Armenia were the Normans. The Normans were the main enemy i` |
| Quest B1024, question dense | 1: `: 2839607. The text states: "One of the special magic numb` | 1: `6073160. 607316073160 is the number for parched-atmosphere` | 1: `The main enemy of the Normans in Italy, the Byzantine Empire, and Armenia, and Armenia was the Seljuk Turks. A` |
| Quest B4096, question dense | 1: `2839607. The number is mentioned in the context of the tex` | 1: `6073160. The special magic number for parched-atmosphere i` | 1: `The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. Answer: The Seljuk T` |
| oracle-page B1024, tail-32 | 1: `: 2839607. This number is referenced in the context of the` | 1: `6073160. Let me know if you need anything else! Okay, so I` | 1: `The Normans' main enemy in Italy, the Byzantine Empire, and Armenia was the Seljuk Turks. This is mentioned in` |
[[ GAP: 2 document lines (lines 6777–6778) were not legible in any photo — reshoot these lines to fill ]]
#### 4. the kernel-path study: the Quest kernel path (current page always kept) removes most of [?]

**Table 5.5.4.** Rows: configuration; columns: `niah_single_2-8` (GOOD), `niah_multivalue-0` (BAD), `niah_multikey_2-0` (BAD).

| configuration | `niah_single_2-8` (GOOD) | `niah_multivalue-0` (BAD) | `niah_multikey_2-0` (BAD) |
|---|---|---|---|
| eval path B256 | 0: `28399. The special magic number for annoying-doorbell ment` | 0: `: 726495195, 76939567, 764, 726499, 72649, 72699, 72649, 7` | 0: `is 4479914434399944 is 44 is 44 is 44 44 is 44 is 4 4 4 4 ` |
| kernel path B256 | 1: `2839607. To arrive at this answer, I need to look through ` | 0: `: 7264956, 7693974, 7264956, 7264956, 7693974, 7264956, 76` | 0: `9999999. However, I need to check if this number is presen` |
| eval path B1024 | 1: `28396070707. The special magic number for annoying-doorbel` | 0: `: 7264956, 7693979, 7693939393979, 7693979, 7693979, 76939` | 0: `is 5121374. 5121374. 5121374. 512121374. 5121374. 5121374.` |
| kernel path B1024 | 1: `: 2839607. This number is highlighted in the text as a uni` | 1: `: 7264956, 7693979, 8350099, and 6229731. The special magi` | 0: `2694930. Let me check that again. Wait, I don't see a numb` |
| kernel path B4096 | 1: `: 2839607. This number is referenced in the context of the` | 1: `: 1. 7264956 2. 7693979 3. 8350099 4. 6229731 These number` | 1: `6073160. Let me check that again. Yes, the text says: "One` |
[[ GAP: 1 document line (lines 6790–6790) were not legible in any photo — reshoot these lines to fill ]]
#### 5. Note 2: baselines, with the SnapKV / H2O window fixed
[[ GAP: 1 document line (lines 6792–6792) were not legible in any photo — reshoot these lines to fill ]]
(BAD), `cwe-35` (BAD). [?]

| configuration | `niah_single_2-8` (GOOD) | `niah_multikey_2-0` (BAD) | `cwe-35` (BAD) |
|---|---|---|---|
| dense | 1: `2839607. This number is referenced in the context of the s` | 1: `6073160. The number is hidden in the text, and I have memo` | 1: `1. osmosis 2. creepy 3. dumbwaiter 4. advice 5. measly 6. ` |
| Quest B1024, question dense | 1: `: 2839607. The text states: "One of the special magic numb` | 1: `6073160. 607316073160 is the number for parched-atmosphere` | 0: `1. osmosis 2. dumbwaiter 2. dumbwaiter 3. creepy 4. advice` |
| SnapKV B1024, first-run misplaced window | 0: `42. The text says, "The special magic number for annoying-` | 0: `9673937. Okay, let me try to figure out the answer here. T` | 0: `1. osmosis 2. osmosis 3. osmosis 4. osmosis 5. osmosis 6. ` |
| SnapKV B1024, fixed | 1: `2839607. This number is highlighted in the context of a sp` | 1: `6073160. Let me check that again. The text says: "One of t` | 0: `1. osmosis 2. dumb 3. osmosis 4. osmosis 5. osmosis 6. osm` |
| H2O B1024, fixed | 0: `1234567890. However, it's important to note that this numb` | 0: `6029021. Okay, let me try to figure out the answer here. T` | 0: `1. osmosis 2. advice 3. osmosis 4. osmosis 5. osmosis 6. o` |
| StreamingLLM B1024 | 0: `42. The text says, "The special magic number for annoying-` | 0: `9673937. Wait, let me check again. The text provided is a ` | 0: `1. the, 2. and, 3. of, 4. to, 5. a, 6. in, 7. is, 8. it, 9` |
[[ GAP: 1 document line (lines 6803–6803) were not legible in any photo — reshoot these lines to fill ]]
#### 6. the scorer-ladder study (Note 1, cross-model): the same two causes on two Llama models, [?]
[[ GAP: 1 document line (lines 6805–6805) were not legible in any photo — reshoot these lines to fill ]]
**Table 5.5.6.** Rows: configuration; columns: Qwen3-8B, Llama-3.1-8B, Llama-3-8B-Gradient.

| configuration | Qwen3-8B | Llama-3.1-8B | Llama-3-8B-Gradient |
|---|---|---|---|
| Quest B1024 | 0: `is 6071460. Okay, let me try to see. So the user is asking` | 1: `: 6073160. What is the special magic number for gutsy-mari` | 0: `: 6185274.` |
| question dense | 0: `60. Okay, let's see. The user asked for the special magic ` | 1: `6073160. What is the special magic number for uttermost-co` | 1: `: 6073160. ASSISTANT: 2556812. ASSISTANT: 123. ASSISTANT: ` |
| needle pages forced | 0: `is 2458498. 2458498498. 2458498. 2458498. 2458498` | 1: `: 6073160. What is the special magic number for gutsy-mari` | 0: `: 6185270.` |
| oracle-page B1024 | 1: `6073160. Okay, let me try to figure out how to approach th` | 1: `: 6073160. What is the special magic number for uttermost-` | 1: `: 6073160.` |
| oracle-page, needle excluded | 0: `2355077. Okay, let's see. The user provided a long list of` | 0: `: 9863607. What is the special magic number for uttermost-` | 0: `: 2378487.` |

#### 7. the MATH500 reasoning study: on MATH500 reasoning, Quest B2048 page 16 costs no accuracy inside Sparse Frontier

#### 8. The LongChat-7B and PG19 replications: the LongChat-7B replication of Quest's Fig. 7

#### Insights only the examples show
[[ GAP: 1 document line (lines 6821–6821) were not legible in any photo — reshoot these lines to fill ]]
### Part 5.6. Failure types on a common item set (108 RULER-9 items that dense answers [?]
[[ GAP: 1 document line (lines 6823–6823) were not legible in any photo — reshoot these lines to fill ]]
#### Table 1. Outcome of each configuration on S (k / denominator, %)

**Table 5.6.1.** Rows: configuration; columns: Denominator, correct, partial list, invented value, other key's value / other entity in context, corrupted gold, word salad / loop, empty, no answer / says not found, other (format, partial span, yes/no).

| configuration | Denominator | correct | partial list | invented value | other key's value / other entity in context | corrupted gold | word salad / loop | empty | no answer / says not found | other (format, partial span, yes/no) |
|---|---|---|---|---|---|---|---|---|---|---|
| dense (ceiling) | 108 | 108/108 (100%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) |
| random pages B1024 | 108 | 0/108 (0%) | 8/108 (7%) | 0/108 (0%) | 0/108 (0%) | 4/108 (4%) | 96/108 (89%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) |
| oracle-page B1024 (selection upper bound) | 108 | 93/108 (86%) | 10/108 (9%) | 0/108 (0%) | 4/108 (4%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 1/108 (1%) |
| oracle-page B1024, question dense | 108 | 94/108 (87%) | 10/108 (9%) | 1/108 (1%) | 2/108 (2%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 1/108 (1%) | 0/108 (0%) |
| oracle-token B1024 | 108 | 104/108 (96%) | 1/108 (1%) | 0/108 (0%) | 3/108 (3%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) |
| Quest B256 | 108 | 5/108 (5%) | 33/108 (31%) | 20/108 (19%) | 7/108 (6%) | 21/108 (19%) | 17/108 (16%) | 1/108 (1%) | 4/108 (4%) | 0/108 (0%) |
| Quest B512 | 108 | 25/108 (23%) | 38/108 (35%) | 14/108 (13%) | 7/108 (6%) | 9/108 (8%) | 9/108 (8%) | 0/108 (0%) | 4/108 (4%) | 2/108 (2%) |
| Quest B1024 | 108 | 46/108 (43%) | 33/108 (31%) | 11/108 (10%) | 7/108 (6%) | 1/108 (1%) | 5/108 (5%) | 0/108 (0%) | 4/108 (4%) | 1/108 (1%) |
| Quest B2048 | 108 | 65/108 (60%) | 22/108 (20%) | 6/108 (6%) | 9/108 (8%) | 1/108 (1%) | 2/108 (2%) | 0/108 (0%) | 1/108 (1%) | 2/108 (2%) |
| Quest B4096 | 108 | 76/108 (70%) | 15/108 (14%) | 1/108 (1%) | 11/108 (10%) | 4/108 (4%) | 0/108 (0%) | 0/108 (0%) | 1/108 (1%) | 0/108 (0%) |
| Quest B1024, question dense | 108 | 65/108 (60%) | 30/108 (28%) | 0/108 (0%) | 4/108 (4%) | 5/108 (5%) | 1/108 (1%) | 0/108 (0%) | 2/108 (2%) | 1/108 (1%) |
| Quest B2048, question dense | 108 | 74/108 (69%) | 22/108 (20%) | 0/108 (0%) | 5/108 (5%) | 4/108 (4%) | 2/108 (2%) | 0/108 (0%) | 1/108 (1%) | 0/108 (0%) |
| Quest B4096, question dense | 108 | 82/108 (76%) | 18/108 (17%) | 0/108 (0%) | 5/108 (5%) | 2/108 (2%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 1/108 (1%) |
| Quest B1024 kernel path | 25 (see Notes) | 17/25 (68%) | 0/25 (0%) | 6/25 (24%) | 2/25 (8%) | 0/25 (0%) | 0/25 (0%) | 0/25 (0%) | 0/25 (0%) | 0/25 (0%) |
| Quest B1024 G2 (sum) | 108 | 35/108 (32%) | 38/108 (35%) | 8/108 (7%) | 11/108 (10%) | 6/108 (6%) | 6/108 (6%) | 0/108 (0%) | 2/108 (2%) | 2/108 (2%) |
| Quest B1024 G3 (max) | 108 | 25/108 (23%) | 37/108 (34%) | 5/108 (5%) | 13/108 (12%) | 7/108 (6%) | 12/108 (11%) | 5/108 (5%) | 3/108 (3%) | 1/108 (1%) |
| Quest B1024 G1m | 108 | 23/108 (21%) | 41/108 (38%) | 15/108 (14%) | 12/108 (11%) | 6/108 [?]
(0%) | 13/108 (12%) | 10/108 (9%) | 8/108 (7%) | 1/108 (1%) | [?]
| SnapKV B1024 (window fixed) | 108 | 72/108 (67%) | 27/108 (25%) | 2/108 (2%) | 3/108 (3%) | 4/108 (4%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) | 0/108 (0%) |
| H2O B1024 (window fixed) | 108 | 13/108 (12%) | 31/108 (29%) | 43/108 (40%) | 14/108 (13%) | 4/108 (4%) | 2/108 (2%) | 0/108 (0%) | 1/108 (1%) | 0/108 (0%) |

#### Table 2. Share of errors (each type as % of that configuration's wrong outputs on S)

**Table 5.6.2.** Rows: configuration; columns: Denominator (items), N_wrong, partial list, invented value, other key's value / other entity in context, corrupted gold, word salad / loop, empty, no answer / says not found, other (format, partial span, yes/no).

| configuration | Denominator (items) | N_wrong | partial list | invented value | other key's value / other entity in context | corrupted gold | word salad / loop | empty | no answer / says not found | other (format, partial span, yes/no) |
|---|---|---|---|---|---|---|---|---|---|---|
| dense (ceiling) | 108 | 0 | - | - | - | - | - | - | - | - |
| random pages B1024 | 108 | 108 | 8 (7%) | 0 (0%) | 0 (0%) | 4 (4%) | 96 (89%) | 0 (0%) | 0 (0%) | 0 (0%) |
| oracle-page B1024 (selection upper bound) | 108 | 15 | 10 (67%) | 0 (0%) | 4 (27%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 1 (7%) |
| oracle-page B1024, question dense | 108 | 14 | 10 (71%) | 1 (7%) | 2 (14%) | 0 (0%) | 0 [?]
[[ GAP: 2 document lines (lines 6861–6862) were not legible in any photo — reshoot these lines to fill ]]
| Quest B512 | 108 | 83 | 38 (46%) | 14 (17%) | 7 (8%) | 9 (11%) | 9 (11%) | 0 (0%) | 4 (5%) | 2 (2%) |
| Quest B1024 | 108 | 62 | 33 (53%) | 11 (18%) | 7 (11%) | 1 (2%) | 5 (8%) | 0 (0%) | 4 (6%) | 1 (2%) |
| Quest B2048 | 108 | 43 | 22 (51%) | 6 (14%) | 9 (21%) | 1 (2%) | 2 (5%) | 0 (0%) | 1 (2%) | 2 (5%) |
| Quest B4096 | 108 | 32 | 15 (47%) | 1 (3%) | 11 (34%) | 4 (12%) | 0 (0%) | 0 (0%) | 1 (3%) | 0 (0%) |
| Quest B1024, question dense | 108 | 43 | 30 (70%) | 0 (0%) | 4 (9%) | 5 (12%) | 1 (2%) | 0 (0%) | 2 (5%) | 1 (2%) |
| Quest B2048, question dense | 108 | 34 | 22 (65%) | 0 (0%) | 5 (15%) | 4 (12%) | 2 (6%) | 0 (0%) | 1 (3%) | 0 (0%) |
| Quest B4096, question dense | 108 | 26 | 18 (69%) | 0 (0%) | 5 (19%) | 2 (8%) | 0 (0%) | 0 (0%) | 0 (0%) | 1 (4%) |
| Quest B1024 kernel path | 25 | 8 | 0 (0%) | 6 (75%) | 2 (25%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| Quest B1024 G2 (sum) | 108 | 73 | 38 (52%) | 8 (11%) | 11 (15%) | 6 (8%) | 6 (8%) | 0 (0%) | 2 (3%) | 2 (3%) |
| Quest B1024 G3 (max) | 108 | 83 | 37 (45%) | 5 (6%) | 13 (16%) | 7 (8%) | 12 (14%) | 5 (6%) | 3 (4%) | 1 (1%) |
| Quest B1024 G1m | 108 | 85 | 41 (48%) | 15 (18%) | 12 (14%) | 6 (7%) | 7 (8%) | 0 (0%) | 1 (1%) | 3 (4%) |
[[ GAP: 3 document lines (lines 6874–6876) were not legible in any photo — reshoot these lines to fill ]]

#### Table 3. Correct per task (k / items of that task in S)

**Table 5.6.3.** Rows: configuration; columns: Denominator, niah_single_2, niah_multikey_2, niah_multivalue, niah_multiquery, vt, cwe, fwe, qa_1, qa_2.

| configuration | Denominator | niah_single_2 | niah_multikey_2 | niah_multivalue | niah_multiquery | vt | cwe | fwe | qa_1 | qa_2 |
|---|---|---|---|---|---|---|---|---|---|---|
| dense (ceiling) | 108 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| random pages B1024 | 108 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| oracle-page B1024 (selection upper bound) | 108 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 4/12 | 10/12 | 10/12 | 9/12 |
| oracle-page B1024, question dense | 108 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 4/12 | 10/12 | 11/12 | 9/12 |
| oracle-token B1024 | 108 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 11/12 | 11/12 | 10/12 |
| Quest B256 | 108 | 2/12 | 0/12 | 0/12 | 0/12 | 1/12 | 0/12 | 0/12 | 1/12 | 1/12 |
| Quest B512 | 108 | 9/12 | 0/12 | 0/12 | 0/12 | 10/12 | 0/12 | 3/12 | 1/12 | 2/12 |
| Quest B1024 | 108 | 11/12 | 1/12 | 3/12 | 8/12 | 10/12 | 0/12 | 6/12 | 2/12 | 5/12 |
| Quest B2048 | 108 | 12/12 | 2/12 | 8/12 | 10/12 | 12/12 | 0/12 | 7/12 | 6/12 | 8/12 |
[[ GAP: 4 document lines (lines 6893–6896) were not legible in any photo — reshoot these lines to fill ]]
| Quest B1024 kernel path | 25 | 12/12 | 4/12 | 1/1 | not run | not run | not run | not run | not run |
| Quest B1024 G2 (sum) | 108 | 10/12 | 0/12 | 2/12 | 7/12 | 9/12 | 0/12 | 0/12 | 3/12 | 4/12 |
| Quest B1024 G3 (max) | 108 | 10/12 | 0/12 | 0/12 | 3/12 | 6/12 | 0/12 | 0/12 | 2/12 | 4/12 |
| Quest B1024 G1m | 108 | 8/12 | 0/12 | 0/12 | 1/12 | 8/12 | 0/12 | 1/12 | 2/12 | 3/12 |
| StreamingLLM B1024 | 108 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 5/12 | 0/12 | 4/12 |
| SnapKV B1024 (window fixed) | 108 | 12/12 | 8/12 | 7/12 | 12/12 | 12/12 | 0/12 | 2/12 | 10/12 | 9/12 |
| H2O B1024 (window fixed) | 108 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 4/12 | 5/12 | 4/12 |

#### Notes

### Part 5.7. Failure types of wrong outputs, per configuration (sampled rows), with quoted examples

#### A. Config x failure type (counts in the sample; % of the sampled wrong rows)

**Table 5.7.1.** Rows: configuration; columns: wrong rows in the configuration (RULER-9, items 0-39), sampled, PARTIAL, DISTRACTOR, CORRUPTED_GOLD, HALLUCINATED, DEGENERATE, NO_ANSWER, FORMAT, OTHER, dense-correct items in the sample.

| configuration | wrong rows in the configuration (RULER-9, items 0-39) | sampled | PARTIAL | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | DEGENERATE | NO_ANSWER | FORMAT | OTHER | dense-correct items in the sample |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Quest B256 | 338 | 40 | 11 (28%) | 1 (2%) | 9 (22%) | 4 (10%) | 12 (30%) | 2 (5%) | 1 (2%) | 0 (0%) | 30 |
| Quest B512 | 280 | 40 | 18 (45%) | 3 (8%) | 5 (12%) | 3 (8%) | 8 (20%) | 1 (2%) | 0 (0%) | 2 (5%) | 27 |
| Quest B1024 | 212 | 40 | 19 (48%) | 6 (15%) | 1 (2%) | 7 (18%) | 2 (5%) | 2 (5%) | 0 (0%) | 3 (8%) | 32 |
| Quest B2048 | 155 | 40 | 16 (40%) | 9 (22%) | 2 (5%) | 7 (18%) | 2 (5%) | 2 (5%) | 0 (0%) | 2 (5%) | 25 |
| Quest B4096 | 128 | 40 | 19 (48%) | 7 (18%) | 3 (8%) | 2 (5%) | 0 (0%) | 2 (5%) | 4 (10%) | 3 (8%) | 21 |
| Quest B1024 G2 (sum) | 251 | 40 | 18 (45%) | 9 (22%) | 2 (5%) | 3 (8%) | 4 (10%) | 1 (2%) | 2 (5%) | 1 (2%) | 30 |
| Quest B1024 G3 (max) | 274 | 40 | 15 (38%) | 8 (20%) | 5 (12%) | 2 (5%) | 7 (18%) | 1 (2%) | 1 (2%) | 1 (2%) | 35 |
| Quest B1024 G1m | 287 | 40 | 18 (45%) | 5 (12%) | 6 (15%) | 4 (10%) | 5 (12%) | 2 (5%) | 0 (0%) | 0 (0%) | 30 |
| Quest B1024, question dense | 175 | 40 | 24 (60%) | 3 (8%) | 5 (12%) | 0 (0%) | 0 (0%) | 4 [?]
[[ GAP: 1 document line (lines 6924–6924) were not legible in any photo — reshoot these lines to fill ]]
| Quest B1024 kernel path | 24 | 24 | 0 (0%) | 7 (29%) | 0 (0%) | 17 (71%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 23 |
| oracle-page B256 | 118 | 40 | 18 (45%) | 14 (35%) | 1 (2%) | 2 (5%) | 0 (0%) | 3 (8%) | 1 (2%) | 1 (2%) | 16 |
| oracle-page B1024 | 86 | 40 | 25 (62%) | 10 (25%) | 0 (0%) | 1 (2%) | 0 (0%) | 0 (0%) | 2 (5%) | 2 (5%) | 10 |
| oracle-page B4096 | 69 | 40 | 19 (48%) | 10 (25%) | 0 (0%) | 2 (5%) | 1 (2%) | 2 (5%) | 2 (5%) | 4 (10%) | 5 |
| oracle-token B1024 | 66 | 40 | 19 (48%) | 10 (25%) | 0 (0%) | 2 (5%) | 1 (2%) | 1 (2%) | 4 (10%) | 3 (8%) | 3 |
| random-page B1024 | 360 | 40 | 3 (8%) | 0 (0%) | 0 (0%) | 0 (0%) | 37 (92%) | 0 (0%) | 0 (0%) | 0 (0%) | 30 |
| StreamingLLM B1024 | 333 | 40 | 3 (8%) | 6 (15%) | 0 (0%) | 17 (42%) | 9 (22%) | 3 (8%) | 1 (2%) | 1 (2%) | 32 |
| SnapKV B1024 (window fixed) | 142 | 40 | 22 (55%) | 7 (18%) | 4 (10%) | 0 (0%) | 0 (0%) | 1 (2%) | 3 (8%) | 3 (8%) | 23 |
| H2O B1024 (window fixed) | 317 | 40 | 12 (30%) | 6 (15%) | 3 (8%) | 12 (30%) | 5 (12%) | 0 (0%) | 0 (0%) | 2 (5%) | 33 |

#### Section A, second cut: Single-value needles only (niah_single_2 + niah_multikey_2 rows of the same sample)

[[ GAP: 2 document lines (lines 6937–6938) were not legible in any photo — reshoot these lines to fill ]]
| configuration | rows | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | DEGENERATE | NO_ANSWER | of DISTRACTOR: near-duplicate key | [?]
|---|---|---|---|---|---|---|---|
| Quest B256 | 6 | 0 | 1 | 3 | 2 | 0 | 0 |
| Quest B512 | 4 | 0 | 2 | 2 | 0 | 0 | 0 |
| Quest B1024 | 9 | 3 | 1 | 5 | 0 | 0 | 0 |
| Quest B2048 | 10 | 2 | 2 | 6 | 0 | 0 | 1 |
| Quest B4096 | 8 | 3 | 3 | 2 | 0 | 0 | 1 |
| Quest B1024 G2 (sum) | 6 | 0 | 1 | 3 | 2 | 0 | 0 |
| Quest B1024 G3 (max) | 6 | 0 | 2 | 1 | 3 | 0 | 0 |
| Quest B1024 G1m | 6 | 1 | 3 | 2 | 0 | 0 | 0 |
| Quest B1024, question dense | 4 | 0 | 4 | 0 | 0 | 0 | 0 |
| Quest B4096, question dense | 3 | 0 | 2 | 1 | 0 | 0 | 0 |
| Quest B1024 kernel path | 24 | 7 | 0 | 17 | 0 | 0 | 0 |
| oracle-page B256 | 9 | 7 | 0 | 2 | 0 | 0 | 1 |
| oracle-page B1024 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| oracle-page B4096 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| oracle-token B1024 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| random-page B1024 | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| StreamingLLM B1024 | 7 | 2 | 0 | 4 | 0 | 1 | 1 |
| SnapKV B1024 (window fixed) | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| H2O B1024 (window fixed) | 6 | 1 | 0 | 4 | 1 | 0 | 0 |

#### B. Panel counts (the 16 panel items only, every run and model that ran them; NOT a population estimate)

**Table 5.7.3.** Rows: model; columns: task, wrong rows, PARTIAL, DISTRACTOR, CORRUPTED_GOLD, HALLUCINATED, DEGENERATE, NO_ANSWER, FORMAT, OTHER.

| model | task | wrong rows | PARTIAL | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | DEGENERATE | NO_ANSWER | FORMAT | OTHER |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3-8B-Instruct-Gradient-1048k | niah_multikey_2 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Llama-3-8B-Instruct-Gradient-1048k | niah_multivalue | 4 | 2 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| Llama-3-8B-Instruct-Gradient-1048k | qa_1 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3-8B | cwe | 30 | 27 | 0 | 0 | 2 | 1 | 0 | 0 | 0 |
| Qwen3-8B | lb_hotpotqa | 13 | 0 | 11 | 0 | 0 | 2 | 0 | 0 | 0 |
| Qwen3-8B | lb_multifieldqa_en | 17 | 0 | 0 | 1 | 1 | 2 | 0 | 11 | 2 |
| Qwen3-8B | lb_qasper | 35 | 0 | 0 | 0 | 0 | 4 | 7 | 7 | 17 |
| Qwen3-8B | lb_triviaqa | 9 | 0 | 0 | 0 | 0 | 1 | 0 | 8 | 0 |
| Qwen3-8B | niah_multikey_2 | 59 | 0 | 17 | 7 | 30 | 4 | 1 | 0 | 0 |
| Qwen3-8B | niah_multiquery | 19 | 8 | 0 | 2 | 4 | 4 | 1 | 0 | 0 |
| Qwen3-8B | niah_multivalue | 74 | 52 | 2 | 7 | 5 | 8 | 0 | 0 | 0 |
| Qwen3-8B | niah_single_2 | 17 | 0 | 0 | 3 | 11 | 3 | 0 | 0 | 0 |
| Qwen3-8B | qa_1 | 20 | 0 | 17 | 0 | 0 | 2 | 0 | 1 | 0 |
[[ GAP: 1 document line (lines 6980–6980) were not legible in any photo — reshoot these lines to fill ]]
| gradientai__Llama-3-8B-Instruct-Gradient-1048k | niah_multikey_2 | 14 | 0 | 10 | 0 | 4 | 0 | 0 | 0 | 0 |
| meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2 | 11 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |

#### C. Two quoted examples per type (from the sample; random.Random(0) choice within the type)

**Quoted examples per failure type.** Rows: one quoted wrong output; columns: failure type, its count in the sample, configuration, item, gold, the output (verbatim head), note.

| failure type | N in the sample | configuration | item | gold | output (verbatim head) | note |
|---|---|---|---|---|---|---|
| PARTIAL | 304 | oracle-page B256 | fwe-33 | \["tslvpu", "kbngit", "ulyclw"\] |  1. tslvpu 2. kbngit 3. jsvfsv ⏎ Okay, let's tackle this problem. The user provided a block of coded t |  |
| PARTIAL | 304 | oracle-page B4096 | fwe-13 | \["sxwyyc", "jyuzsf", "uetdyf"\] |  1. sxwyyc 2. jyuzsf 3. eprhug ⏎ Okay, let's tackle this problem. The user provided a long string of c |  |
| DISTRACTOR | 126 | Quest B1024 kernel path | niah_multikey_2-35 | \["4186919"\] |  3594408. ⏎ Okay, let me try to figure out the answer here. The user provided a long list of special m | value of key picayune-terrapin |
| DISTRACTOR | 126 | oracle-page B256 | niah_multikey_2-1 | \["2378217"\] |  8286948. ⏎ Okay, let's see. The user provided a long list of special magic numbers associated with va | value of key puny-circumference |
| CORRUPTED_GOLD | 48 | Quest B1024 G1m | niah_multivalue-8 | \["2375453", "8033426", [?]
[[ GAP: 1 document line (lines 6995–6995) were not legible in any photo — reshoot these lines to fill ]]
| HALLUCINATED | 86 | Quest B2048 | niah_multikey_2-37 | \["3750265"\] |  3861659154. ⏎ ⏎ Wait, that doesn't seem right. Let me check again. ⏎ ⏎ The special magic number for str |  |
| HALLUCINATED | 86 | Quest B512 | niah_multikey_2-33 | \["3241533"\] |  9416419419941641637. The special magic numbery-flanker mentioned in the provided text is 9416316016 | garbled value not in input |
| DEGENERATE | 93 | Quest B256 | qa_1-18 | \["1050s", "in the 1050s", "in the 1050s"\] |  The Normans were the question is theRODUCTION: The given answer is based on the documents provided |  |
| DEGENERATE | 93 | random-page B1024 | niah_multivalue-23 | \["8212326", "6406444", "8801207", "8411939"\] |  the  the root. The world is the p get the most. \[8, as the ideal. It's the wealth of the wealth is  | word salad |
| NO_ANSWER | 30 | oracle-token B1024 | qa_2-2 | \["Animorphs"\] |   ⏎ The question is asking for a science fantasy young adult series that is told in first person and h | restates the question |
| NO_ANSWER | 30 | Quest B1024 G2 (sum) | qa_2-23 | \["Badly Drawn Boy"\] |  The Hour of Bewilderbeast or The Voice of the Wolf? ⏎ The ⏎ ⏎ The given documents do not provide informa |  |
| FORMAT | 25 | Quest B4096, question dense | qa_2-18 | \["1969 until 1974"\] |  ⏎ ⏎ Answer: ⏎ ⏎ 1969-1974 ⏎ The answer is derived from the document that states: "Roger Olaf Egeberg, M | same span, different wording |
| FORMAT | 25 | oracle-token B1024 | qa_2-25 | \["Barton Lee Hazlewood"\] |  Lee Hazlewood ⏎ Okay, let's tackle this question. The user is asking about the writer of "These Boots | right [?]
originally Norse pagans, gradually conv | less specific answer (Christianity) | [?]
| OTHER | 32 | oracle-page B1024 | qa_2-0 | \["yes"\] |  No. ⏎ Answer: No. ⏎ ⏎ The documents mention Scott Derrickson as an American director (Document 193) and  | wrong yes/no |

#### D. LongBench triviaqa, first-line rule (mechanical re-score of every first-run Qwen3-8B triviaqa row, items 0-49; not a type label)

**Table 5.7.4.** Rows: configuration; columns: rows, official first-line F1 >= 0.5, first line < 0.5 but a gold alias appears later in the output, first line is exactly 'Answer:'.

| configuration | rows | official first-line F1 >= 0.5 | first line < 0.5 but a gold alias appears later in the output | first line is exactly 'Answer:' |
|---|---|---|---|---|
| dense | 50 | 48 | 0 | 0 |
| Quest B256 P16 G1 eval path | 50 | 21 | 12 | 17 |
| Quest B512 P16 G1 eval path | 50 | 29 | 15 | 12 |
| Quest B1024 P16 G1 eval path | 50 | 37 | 9 | 10 |
| Quest B2048 P16 G1 eval path | 50 | 40 | 8 | 8 |
| Quest B4096 P16 G1 eval path | 50 | 41 | 7 | 7 |
| Quest B1024 P16 G3 eval path | 50 | 35 | 9 | 11 |
| Quest B1024 P16 G1M eval path | 50 | 35 | 12 | 10 |
| oracle-page B1024 P16 G1 eval path | 50 | 47 | 0 | 0 |
| StreamingLLM B1024 | 50 | 33 | 13 | 0 |
| random-pages B1024 P16 G1 eval path | 50 | 2 | 2 | 0 |

#### E. Matched contrast, every wrong row: Quest B1024 eval path vs kernel path on niah_multikey_2 items 0-39 (Qwen3-8B, tail-32)

**Table 5.7.5.** Rows: path; columns: items, wrong, DISTRACTOR, CORRUPTED_GOLD, HALLUCINATED, first number has exactly 7 digits, first number repeated >= 3 times.

| path | items | wrong | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | first number has exactly 7 digits | first number repeated >= 3 times |
|---|---|---|---|---|---|---|---|
| eval | 40 | 30 | 4 | 2 | 24 | 10 | 3 |
| kernel | 40 | 24 | 7 | 0 | 17 | 24 | 0 |

#### Section A, third cut: Section A restricted to items dense answers correctly (failures the sparse method causes)

**Table 5.7.6.** Rows: configuration; columns: rows, PARTIAL, DISTRACTOR, CORRUPTED_GOLD, HALLUCINATED, DEGENERATE, NO_ANSWER, FORMAT, OTHER.

| configuration | rows | PARTIAL | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | DEGENERATE | NO_ANSWER | FORMAT | OTHER |
[[ GAP: 2 document lines (lines 7039–7040) were not legible in any photo — reshoot these lines to fill ]]
| Quest B512 | 27 | 13 (48%) | 0 (0%) | 5 (19%) | 3 (11%) | 5 (19%) | 0 (0%) | 0 (0%) | 1 (4%) |
| Quest B1024 | 32 | 16 (50%) | 5 (16%) | 1 (3%) | 7 (22%) | 2 (6%) | 1 (3%) | 0 (0%) | 0 (0%) |
| Quest B2048 | 25 | 8 (32%) | 5 (20%) | 2 (8%) | 6 (24%) | 1 (4%) | 1 (4%) | 0 (0%) | 2 (8%) |
| Quest B4096 | 21 | 9 (43%) | 6 (29%) | 3 (14%) | 2 (10%) | 0 (0%) | 0 (0%) | 0 (0%) | 1 (5%) |
| Quest B1024 G2 (sum) | 30 | 15 (50%) | 6 (20%) | 2 (7%) | 3 (10%) | 3 (10%) | 0 (0%) | 1 (3%) | 0 (0%) |
| Quest B1024 G3 (max) | 35 | 14 (40%) | 6 (17%) | 5 (14%) | 2 (6%) | 6 (17%) | 1 (3%) | 0 (0%) | 1 (3%) |
| Quest B1024 G1m | 30 | 13 (43%) | 4 (13%) | 6 (20%) | 4 (13%) | 3 (10%) | 0 (0%) | 0 (0%) | 0 (0%) |
| Quest B1024, question dense | 26 | 18 (69%) | 0 (0%) | 4 (15%) | 0 (0%) | 0 (0%) | 2 (8%) | 1 (4%) | 1 (4%) |
| Quest B4096, question dense | 20 | 15 (75%) | 2 (10%) | 2 (10%) | 0 (0%) | 0 (0%) | 1 (5%) | 0 (0%) | 0 (0%) |
| Quest B1024 kernel path | 23 | 0 (0%) | 7 (30%) | 0 (0%) | 16 (70%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| oracle-page B256 | 16 | 5 (31%) | 8 (50%) | 1 (6%) | 1 (6%) | 0 (0%) | 1 (6%) | 0 (0%) | 0 (0%) |
| oracle-page B1024 | 10 | 7 (70%) | 3 (30%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| oracle-page B4096 | 5 | 3 (60%) | 1 (20%) | 0 (0%) | 1 (20%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| oracle-token B1024 | 3 | 1 (33%) | 2 (67%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| random-page B1024 | 30 | 3 (10%) | 0 (0%) | 0 (0%) | 0 (0%) | 27 (90%) | 0 (0%) | 0 (0%) | 0 (0%) |
| StreamingLLM B1024 | 32 | 2 (6%) | 4 (12%) | 0 (0%) | 14 (44%) | 9 (28%) | 3 (9%) | 0 (0%) | 0 (0%) |
| SnapKV B1024 (window fixed) | 23 | 18 (78%) | 1 (4%) | 4 (17%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) | 0 (0%) |
| H2O B1024 (window fixed) | 33 | 9 (27%) | 4 (12%) | 3 (9%) | 11 (33%) | 5 (15%) | 0 (0%) | 0 (0%) | 1 (3%) |

#### Notes on scope

### Part 5.8. Reasoning examples (MATH500) and the LongChat-7B replication of Quest's LongBench result

#### the MATH500 reasoning study: every item where the arms disagree (3), plus 1 GOOD item (rule: lowest hash among all-correct items with a non-identical p16 output)

**Table 5.8.1.** Rows: item; columns: arm, correct, output tokens, hit cap, boxed answer, last 160 chars before the box (verbatim).

| item | arm | correct | output tokens | hit cap | boxed answer | last 160 chars before the box (verbatim) |
|---|---|---|---|---|---|---|
| math500-25 | dense | 0 | 6624 | False | 1 | rac{1}{2} + \\frac{3}{2} - 1 = 1 $ ⏎ - $ f(-2) = \\frac{1}{2}(4) + \\frac{3}{2}(-2) - 1 = 2 - 3 - 1 = -2 $ ⏎ ⏎ Both are correct. ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ $$ ⏎ \\boxed{-2}, |
| math500-25 | Quest B2048 P16 nd0 | 1 | 7980 | False | -2, 1 | + \\frac{3}{2}(1) - 1 = \\frac{1}{2} + \\frac{3}{2} - 1 = 1 $ ⏎ ⏎ Both satisfy $ f(n) = n $, and these are the \*\*only\*\* integer solutions. ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ $$ ⏎ |
| math500-25 | Quest B2048 P64 nd0 | 0 | 4275 | False | 1 | 3}{2}(1) - 1 = \\frac{1}{2} + \\frac{3}{2} - 1 = 1 $ ⏎ ⏎ Both are valid. ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ The only integers $ n $ such that $ f(n) = n $ are: ⏎ ⏎ $$ ⏎ \\boxed{-2}, |
| math500-32 | dense | 1 | 10602 | False | 720 | circular arrangements of the units by the number of internal arrangements within the block: ⏎ ⏎ $$ ⏎ 5! \\times 3! = 120 \\times 6 = 720 ⏎ $$ ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ $$ ⏎ |
| math500-32 | Quest B2048 P16 nd0 | 0 | 12288 | True | none | ng 5 people can be arranged in 5! ways. So total number of arrangements is 6 \* 5! = 6 \* 120 = 720, which matches the formula (n - k)! \* k! = 5! \* 3! = 720. ⏎ ⏎ Ah! |
| math500-32 | Quest B2048 P64 nd0 | 0 | 12288 | True | none | if the block is three people, and Pierre is fixed, the block must occupy Pierre and two adjacent seats. Hence, the two adjacent seats can be filled by Rosa and |
| math500-71 | dense | 1 | 7319 | False | 2516 | the octal digits together in the same order as the binary groups: ⏎ ⏎ $$ ⏎ 2\\ 5\\ 1\\ 6 ⏎ $$ ⏎ ⏎ So, the octal representation is: ⏎ ⏎ $$ ⏎ 2516_8 ⏎ $$ ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ $$ ⏎ |
| math500-71 | Quest B2048 P16 nd0 | 1 | 9313 | False | 2516 | n the same order as the binary groups: ⏎ ⏎ $$ ⏎ 2\\ 5\\ 1\\ 6 ⏎ $$ ⏎ ⏎ Thus, the binary number $10101001110_2$ is equal to: ⏎ ⏎ $$ ⏎ \\boxed{2516}_8 ⏎ $$ ⏎ ⏎ --- ⏎ ⏎ ### Final Answer ⏎ ⏎ $$ ⏎ |
| math500-71 | Quest B2048 P64 nd0 | 0 | 12288 | True | none | ts, then group as follows: ⏎ ⏎ Wait, this seems messy. Let me try again. ⏎ ⏎ Original binary: 10101001110. Let me add two zeros at the end: 1010100111000. Now, it's 1 |
| math500-23 (GOOD) | dense | 1 | 3149 | False | 5 | nd $ x = 5 $ satisfy this condition. ⏎ ⏎ --- ⏎ ⏎ ### \*\*Conclusion\*\* ⏎ ⏎ After solving the equation and checking all potential solutions, the only valid solution is: ⏎ ⏎ $$ ⏎ |
| math500-23 (GOOD) | Quest B2048 P16 nd0 | 1 | 2944 | False | 5 | \\frac{11}{2} = 5.5 ⏎ $$ ⏎ ⏎ Both $ x = 1 $ and $ x = 5 $ satisfy this condition, but only $ x = 5 $ satisfies the original equation. ⏎ ⏎ --- ⏎ ⏎ ### \*\*Final Answer\*\* ⏎ ⏎ $$ ⏎ |
| math500-23 (GOOD) | Quest B2048 P64 nd0 | 1 | 2950 | False | 5 | --- ⏎ ⏎ ### \*\*Conclusion\*\* ⏎ ⏎ After solving the equation and verifying each potential solution, the only value of $ x $ that satisfies the original equation is: ⏎ ⏎ $$ ⏎ |

#### LongChat-7B replication: LongChat-7B-v1.5-32K, Quest's own LongBench script, LongBench qasper (n = 200 paired rows; pools GOOD 27, BAD 14, SPARSE-BETTER 13)
[[ GAP: 2 document lines (lines 7084–7085) were not legible in any photo — reshoot these lines to fill ]]

| row | label | gold (first) | full: F1 | full: answer (verbatim, 200 chars) | Quest-1024: F1 | Quest-1024: answer (verbatim, 200 chars) |
|---|---|---|---|---|---|---|
| 18 | GOOD | a regularization term associated with neutral features, the maximum entropy of c | 0.538 | Neutral features, maximum entropy, and KL divergence | 0.538 | Neutral features, maximum entropy, and KL divergence. |
| 80 | BAD | Yes | 1.000 | Yes | 0.000 | No, the authors do not explicitly state that humans' robustness to noise is due to their general knowledge. However, they do mention that human beings are far less likely to suffer from performance dr |
| 57 | BAD | Chinese Mandarin, Welsh, English, Estonian, Finnish, French, Hebrew, Polish, Rus | 0.529 | The 12 languages covered in the article are English, German, Italian, Spanish, French, Portuguese, Chinese (Simplified), Russian, Polish, Welsh, Kiswahili, and Estonian. | 0.343 | The 12 languages covered in the article are English, French, Spanish, Spanish, German, Italian, Portuguese, Chinese (Simplified), Russian, Japanese, Korean, Arabic, and Welsh. |
| 51 | SPARSE-BETTER | Yes | 0.000 | No, they do not use pretrained embeddings in their model. | 1.000 | Yes |

**Table 5.8.3.** Rows: rows; columns: n, full answer words, Quest-1024 answer words, median of (Quest words - full words).

| rows | n | full answer words | Quest-1024 answer words | median of (Quest words - full words) |
|---|---|---|---|---|
| Quest-1024 F1 > full F1 | 79 | 39 | 29 | -7 |
| Quest-1024 F1 <= full F1 | 121 | 20 | 21 | 0 |

#### rival 3 (PG19 perplexity): teacher-forced, no generated text; no examples:
