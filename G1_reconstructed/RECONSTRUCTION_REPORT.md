# G1 reconstruction - status report

Rebuilt from 940 phone photos (folder `G1_Images`) of the single file `G1_ALL_TABLES_AND_FIGURE_NUMBERS.md`.
Method: every photo's editor line-number gutter was read, each line keyed to its absolute line number, then all photos merged by line number (majority vote where photos overlapped).

## Completeness
- Document length: **7,103 lines**; reconstructed: **6889 lines (97.0%)**.
- **Parts 1-4 (every measured-result table): COMPLETE**, no gaps below line 5819.
- Remaining gaps: **214 lines in 43 ranges, all in Part 5** (the qualitative showcase: verbatim model-output examples, pass/fail grids). Marked inline with `[[ GAP: ... ]]`.
- **92 cells flagged `[?]`** (a best-guess reading the transcriber was unsure of); most are long repeated-digit strings in Part 5 model outputs.

## Part 5 gap ranges (reshoot these line numbers, or ask me to re-read the photos)
- lines 5819-5872
 (54)
- lines 5881-5897
 (17)
- lines 5965-5967
 (3)
- lines 5976-5997
 (22)
- lines 6015-6038
 (24)
- lines 6346-6365
 (20)
- lines 6419-6419
 (1)
- lines 6429-6429
 (1)
- lines 6453-6453
 (1)
- lines 6483-6484
 (2)
- lines 6509-6510
 (2)
- lines 6522-6525
 (4)
- lines 6538-6540
 (3)
- lines 6554-6557
 (4)
- lines 6569-6574
 (6)
- lines 6585-6587
 (3)
- lines 6599-6600
 (2)
- lines 6618-6618
 (1)
- lines 6631-6632
 (2)
- lines 6647-6647
 (1)
- lines 6669-6670
 (2)
- lines 6691-6692
 (2)
- lines 6701-6702
 (2)
- lines 6720-6721
 (2)
- lines 6723-6724
 (2)
- lines 6750-6750
 (1)
- lines 6762-6765
 (4)
- lines 6777-6778
 (2)
- lines 6790-6790
 (1)
- lines 6792-6792
 (1)
- lines 6803-6803
 (1)
- lines 6805-6805
 (1)
- lines 6821-6821
 (1)
- lines 6823-6823
 (1)
- lines 6861-6862
 (2)
- lines 6874-6876
 (3)
- lines 6893-6896
 (4)
- lines 6924-6924
 (1)
- lines 6937-6938
 (2)
- lines 6980-6980
 (1)
- lines 6995-6995
 (1)
- lines 7039-7040
 (2)
- lines 7084-7085
 (2)

## `[?]` flagged lines (verbatim best-guess; verify against photo if critical)
- L765: ### Table 31. Every measured value of the decode-step time on qwen3.5-9b (one a100-40gb) study.[?]
- L776: | Quest | 128K | 41.31 ms, speed-up ×1.0086 |  | [?]
- L961: ### Table 36. Every measured value of the needle kept per layer (qwen3.5-9b) study. 78 values [?]
- L1048: ### Table 37. Every measured value of the budget sweep study. 23 values; 37 further cells were not run or cann
- L1105: ### Table 39. Every measured value of the context length study. 24 values; 6 further cells were not run or can
- L1133: | oracle-token, B/T = 1/32 | 64K | +0.6 [-0.6, +1.7] pp | 360 | [?]
- L1183: | H2O | Llama-4-Scout | -48.9 [-52.1, -45.6] pp | 360 | [?]
- L1196: ### Table 42. Every measured value of the model (32k, b = 1,024) (attention) study. 12 values;[?]
- L1958: | LServe B = 4,096 | 32K | 13.32 | 12.60[?] | 17.34 | 3 | not recorded | median of the timing runs | measured 
- L1972: | HF dense | 128K | 38.55 | -- | -- | 3[?] | not recorded | measured |
- L2103: **Same as:** Table 12 and Table 13 of Part 1 for the measured values; this table adds every[?]
- L2854: | 9B 32K: oracle-page B1024 (the 9B 32K method-by-budget run) - Quest B1024 (scorer swap, same items) | [4.5, 
- L3666: | oracle-page B4096 | 92.5 [82.5, 100.0] | 0.940 [0.932, 0.948] | 1.000 [1.000, 1.000] | 0.943 [?]
- L4614: ### Experiment 4.24. LServe at 1,024 tokens against the same engine's dense on[?]
- L4618: **What it shows:** rows are the arm; the columns are accuracy.[?]
- L4623: | Gradient-1048k (OmniServe, w8a8kv8): LServe B1024 | [70.9, 66.5, 75.2, 181] |[?]
- L4931: | 122B 32K vs Quest: oracle-page B1024 - Quest B1024 | {"acc": [-1.2593[?], -6.4444, 2.2222, 45], "mass_sel": 
- L5001: ### Experiment 4.32. Quest at 1,024 tokens across the Qwen3.5 sizes (2B, 9B, 27B), chat and raw[?]
- L5423: | 131072 | StreamingLLM | 512 | 0.0 | 0.07158 | 39.615 | 1.0518 | 39.615 | 1.0518 |[?]
- L5570: | GOOD 2 | vt-8 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |  | 1 | 1 | 0 | 1 | 0 | [?]
- L5616: special magic number for annoying-doorbell mentioned in the text is 2839607. The special magic number for anno
- L5619: | run 3 | Quest B2048 P16 G1 kernel path | kernel | q sparse (tail-32) | 1 | 1.000 | : 2839607. \n\nThis numbe
- L5633: | run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 1 | 1.000 | 2839607. 2839607. 2839607
- L5678: #### GOOD item 2: `vt-8` (vt; first-run dense score 1.0, Quest B1024 score 1.0; reused by 3 [?]
- L5774: | run 1 | Quest B256 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | :\n\nFor \*\*3563, 3577983, 35
- L5775: [?]as follows:\n\n1. For beautiful-hydrocarb: 3563646\n2. For delightful-military: 7963421\n3. For weary-saili
- L5778: | run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 1 | 1.000 | as [?]
- L5818: | run 2 | SnapKV B1024 evict at prompt end selhead [window fixed, evict at prompt end] | - | q sparse (tail-32
- L5873: | run 8 | Quest B1024 P16 G1 eval path half2 | eval | q sparse (tail-32) | 0 | 0.000 | is 5399457. 5399457. 53
- L5877: | run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | is 5121374. 5121374. 5121374.
- L5878: | run 5 | Quest B1024 P16 G1 eval path nd3 | eval | q sparse (tail-32) | 0 | 0.000 | is 2401310. 2401313101310
- L5880: | run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.000 | 81163459. 8116345991163459. 8
- L5953: | 75 | run 11 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399.
- L5955: | 75 | run 13 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399.
- L5958: | 75 | run 14 | Quest B1024 P16 G1 eval path | q sparse (tail-32) | 0 | is 9671399. 9671399. 9671399. 9671399.
- L5959: | 75 | run 14 | Quest B1024 P16 G1 eval path needle force du31 | q dense (du31) | 0 | 60.\n\nTo determine the 
- L5975: | 95 | run 13 | oracle-page B1024 P16 G1 eval path needle exclude | q sparse (tail-32) | 0 | 8999999.\nOkay, l
- L6002: | gradientai__Llama-3-8B-Instruct-Gradient | niah_multikey_2-0-d25 | run 15 | Quest B1024 P16 G1 eval path du3
- L6054: | meta-llama__Llama-3.1-8B-Instruct | niah_multikey_2-0-d50 | run 16 | Quest B1024 P16 G1 eval path | q sparse
- L6155: Other models on `niah_multivalue-0` (prompt text byte-identical to the Qwen3 item, in the Gradient-1048k run ≡
- L6213: #### BAD item 4: `qa_1-17` (qa_1; first-run dense score 1.0, Quest B1024 score 0.0; reused by 2 later runs) [?
- L6301: | run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.250 | : 867033195773, 6033195773, 63
- L6302: | run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 6
- L6307: | run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 867033115, 603311577319, 31
- L6318: | run 8 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 6
- L6324: | run 5 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 6
- L6327: | run 6 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 6
- L6328: | run 9 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.500 | : 8670955, 6033115, 630457, 6
- L6337: | run 1 | oracle-token B1024 | - | q sparse (tail-32) | 1 | 1.000 | :\n\n1. 8670955\n2. 6033115\n3. 6304573\n4
- L6345: | run 1 | StreamingLLM B4096 | - | q sparse (tail-32) | 0 | 0.250 | : 1. 1000000 2. 3195773 3. [?]
- L6368: #### Overview: correct (1/0) per panel item and key configuration (blank = configuration not [?]
- L6368: #### Overview: correct (1/0) per panel item and key configuration (blank = configuration not run on this item)
- L6378: | BAD 2 | lb_hotpotqa-9 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 0 | | | [?]
- L6378: | BAD 2 | lb_hotpotqa-9 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 0 | | | [?]
- L6379: | BAD 3 | lb_qasper-5 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 1 | | | [?]
- L6379: | BAD 3 | lb_qasper-5 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | | | | 1 | | 0 | 1 | | | [?]
- L6380: | BAD 4 | lb_multifieldqa_en-18 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | | | | | | 0 | 0 | | | [?]
- L6380: | BAD 4 | lb_multifieldqa_en-18 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | | | | | | 0 | 0 | | | [?]
- L6381: | CONTROL 1 | lb_qasper-24 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | | | | 0 | | 0 | 0 | | | [?]
- L6381: | CONTROL 1 | lb_qasper-24 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | | | | 0 | | 0 | 0 | | | [?]
- L6385: - Question (verbatim, last line of the prompt): ` question based on the above article as concisely as you can,
- L6385: - Question (verbatim, last line of the prompt): ` question based on the above article as [?]
- L6387: - Gold: `\["by training an autocomplete system on 500K randomly sampled sentences from Yelp reviews", "efficie
- L6387: - Gold: `\["by training an autocomplete system on 500K randomly sampled sentences from Yelp reviews", "efficie
- L6396: | run 1 | Quest B512 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.148 | The models are [?]
- L6402: | run 2 | Quest B256 P16 G1 kernel path | kernel | q sparse (tail-32) | 0 | 0.271 | The models are evaluated b
- L6408: | run 1 | random-pages B1024 P16 G1 eval path | - | q sparse (tail-32) | 0 | 0.074 | I am\nSup this model's\nI
- L6418: **Table 5.2.3.** Rows: run; columns: configuration, path, question read, correct, official score, output (firs
- L6428: | run 1 | Quest B2048 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.320 | The maximum [?]
- L6441: **Table 5.2.4.** Rows: run; columns: configuration, path, question read, correct, official score, output (firs
- L6518: - Question (verbatim, last line of the prompt): ` the question based on the above article as concisely as you 
- L6558: | run 1 | Quest B1024 P16 G1 eval path | eval | q sparse (tail-32) | 0 | 0.182 | 70-75 metres | n/l | n/l | 0.
- L6568: #### CONTROL item 1: `lb_qasper-24` (lb_qasper; first-run dense score 0.4, Quest B1024 score 0. [?]
- L6584: | run 1 | Quest B1024 P16 G3 eval path | eval | q sparse (tail-32) | 0 | 0.182 | The attention module is a mod
- L6608: | Qwen3-8B | Quest B256 | run 1 | 0 | is 4479914434399944 is 44 is 44 is 44 44 is 44 is 4 4 4 4 4 4 4 4 4 4 4 
- L6690: | Qwen3-8B | dense | run 1 | 1 | : ⏎ ⏎ 1. 7264956 ⏎ 2. 7693979 ⏎ 3. 8350099 ⏎ 4. 6229731 ⏎ ⏎ These numbers are
- L6700: | Qwen3-8B | H2O B1024 (window fixed) | run 2 | 0 | : ⏎ ⏎ 1. 123456789 ⏎ 2. 987654321 ⏎ 3. 111111111 ⏎ 4. 2222
- L6722: #### Showcase L-2: `lb_qasper-42` (panel slot GOOD 1, GOOD; output variety 7 distinct openings [?]
- L6735: | Qwen3-8B | StreamingLLM B1024 | run 1 | 0 | Models are evaluated through user studies measuring completion t
- L6749: | Quest B1024 | 1: `28396070707. The special magic number for annoying-doorbel` | 0: `is 5121374. 5121374. 512
- L6779: #### 4. the kernel-path study: the Quest kernel path (current page always kept) removes most of [?]
- L6793: (BAD), `cwe-35` (BAD). [?]
- L6804: #### 6. the scorer-ladder study (Note 1, cross-model): the same two causes on two Llama models, [?]
- L6822: ### Part 5.6. Failure types on a common item set (108 RULER-9 items that dense answers [?]
- L6846: | Quest B1024 G1m | 108 | 23/108 (21%) | 41/108 (38%) | 15/108 (14%) | 12/108 (11%) | 6/108 [?]
- L6847: (0%) | 13/108 (12%) | 10/108 (9%) | 8/108 (7%) | 1/108 (1%) | [?]
- L6860: | oracle-page B1024, question dense | 108 | 14 | 10 (71%) | 1 (7%) | 2 (14%) | 0 (0%) | 0 [?]
- L6923: | Quest B1024, question dense | 175 | 40 | 24 (60%) | 3 (8%) | 5 (12%) | 0 (0%) | 0 (0%) | 4 [?]
- L6939: | configuration | rows | DISTRACTOR | CORRUPTED_GOLD | HALLUCINATED | DEGENERATE | NO_ANSWER | of DISTRACTOR: 
- L6994: | CORRUPTED_GOLD | 48 | Quest B1024 G1m | niah_multivalue-8 | \["2375453", "8033426", [?]
- L7003: | FORMAT | 25 | oracle-token B1024 | qa_2-25 | \["Barton Lee Hazlewood"\] |  Lee Hazlewood ⏎ Okay, let's tackl
- L7004: originally Norse pagans, gradually conv | less specific answer (Christianity) | [?]
