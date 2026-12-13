"""Hand-written notes for the project page and the figures zip.

WHY[label] is one or two sentences on why the figure matters. The caption ("what it shows") is not here:
it is read from the paper sources, so the page and the paper cannot drift apart. Every number below also
appears in the paper.
"""

WHY = {
    "journey": "The whole gain comes from how the work is executed. The weights are the same in all four rows.",
    "roadmap": "Each step answers one question, and the answer is the reason for the next step. The paper has "
               "one section per step, with the same names.",
    "problem": "Fit, speed and accuracy are one problem: the shortest request time under a memory limit, a "
               "cache limit and an accuracy limit.",
    "levers": "The first three levers change how the work is executed and should cost no accuracy. Precision "
              "and attention budget change what the model computes, so accuracy is their expected cost.",
    "flipidea": "A count of correct answers can stay the same while individual answers change. This is why we "
                "count flips in both directions.",
    "moe": "Plan memory with the total parameter count (122B), not with the active count (about 10B). Every "
           "expert has to be loaded.",
    "weights": "With 16-bit weights the model needs all eight 40 GB GPUs. Each halving of the bits halves the "
               "number of GPUs.",
    "ledger": "The weights take 28.66 of 40 GiB on every GPU before any token is read. One 256K prompt then "
              "fits, with 3.5 GiB to spare.",
    "peak": "Peak memory cannot show what a change saved, because the engine turns all free memory into cache.",
    "kvcap": "To see what a memory lever gave, read the cache capacity that the engine reports. It differs by a "
             "factor of 15 across our runs.",
    "phase": "Find the phase that takes the time before tuning anything. Prefill and decode need different fixes.",
    "layersplit": "With a layer split, seven of the eight GPUs wait at any moment. Tuning inside one GPU cannot "
                  "fix that.",
    "gaps": "The baseline loses time in two ways: GPUs wait for each other, and the GPU that works waits between "
            "its kernels for as long as it computes.",
    "decodestep": "A decode step of the baseline takes 12.5 times as long as reading its weights. The hardware is "
                  "not the limit.",
    "threelayouts": "An idealized comparison of the three ways to split a model: 64, 15 and 8 time slots for the "
                    "same work.",
    "timeline": "The trace shows why a pipeline stays below its ideal speedup: later chunks take longer, and one "
                "chain of dependent work sets the total time.",
    "chunkgrowth": "The cost of a chunk grows in a straight line with the prompt already read, in proportion to "
                   "the number of full-attention layers on the GPU.",
    "pipebound": "The pipeline was not badly implemented. It ran within 1% of the limit that its structure allows "
                 "for this request.",
    "busybound": "The pipeline keeps a GPU busy 36.9% of prefill, against an ideal 53.3%. In decode it stays at "
                 "the one-in-eight limit.",
    "busygpu": "GPUs with two full-attention layers are busy about 43% of prefill, and GPUs with one layer about "
               "27%. The fast GPUs wait for the slow ones.",
    "staircase": "A pipeline cannot speed up the decoding of a single sequence: one token still visits the eight "
                 "GPUs in order.",
    "smi": "A utilization reading of 91% went together with 3% of the time spent computing. The reading does not "
           "tell whether a GPU computes.",
    "kernels": "CUDA graphs replace the separate launch of every kernel with one launch for the whole step. "
               "Without them a decode step took 97.0 ms instead of 9.9 ms.",
    "toggles": "Two defaults carry the speed: CUDA graphs and the FlashAttention kernel. The other two settings "
               "make no measurable difference.",
    "togglephase": "CUDA graphs matter only for decode. The attention kernel matters for both phases.",
    "roofline": "With the default chunk of 2K tokens, prefill of this MoE model is limited by reading weights, "
                "not by arithmetic.",
    "chunkidea": "The work on the prompt is the same for any chunk size. What changes is how often the fixed cost "
                 "of a pass is paid: 64 times or 8 times.",
    "chunkttft": "Going from 2K to 16K chunks cuts the time to first token from 10.60 s to 6.78 s. A larger chunk "
                 "would gain at most 0.4 s and lose the longest prompt.",
    "prectime": "Only Int4 weights were faster than their reference, by 9.5%. FP8 weights were slower on this "
                "GPU, which has no FP8 arithmetic.",
    "scorechange": "The mean score does not show the damage: every interval includes zero.",
    "flips": "Int4 weights lost three correct answers and gained three others, so the count of correct answers "
             "stayed at 340.",
    "gate": "The category ratio is the check that found the losses: question answering fell to 0.953 with Int4 "
            "weights and to 0.984 with FP8 weights on four GPUs.",
    "context": "Each doubling of the prompt costs more than the one before: 2.20×, 2.41×, then 2.84×.",
    "sparse": "A sparse-attention budget has to grow with the prompt. A fixed 1,024 tokens lost 22.5 points at "
              "256K; a budget of T/32 lost none.",
    "tputlat": "For long prompts, four requests at a time give the same throughput at four times the wait. A "
               "second node raises the throughput at the same wait.",
    "outlen": "TP4×PP2 is faster only for short answers. Above about 361 output tokens, TP8-16K is faster.",
    "replicas": "A second node as a second replica gives 1.88× the throughput, with the same latency and the "
                "same output.",
    "ledger_all": "All gains without an accuracy cost came from execution. The only changes that lost correct "
                  "answers were the ones that lowered the precision of the weights.",
    "pareto_ttft": "TP8-16K sits at the corner of the front: an earlier first token costs decode speed, and a "
                   "faster decode costs seconds to the first token.",
    "pareto_acc": "No configuration trades accuracy for speed in our data. The fastest runs all have 16-bit "
                  "weights and keep every category at 1.000.",
    "pareto_cap": "Cache capacity is the one goal where lower precision reaches the front: FP8 weights hold 4.7× "
                  "the tokens at 1.6× the request time.",
    "gpuh": "With one request at a time, the fastest configuration is also the cheapest: 15.8 GPU-hours per 1,000 "
            "requests for TP8-16K.",
    "flow": "The order of work we recommend, with what each step gave in this study.",
    "fitgrid": "The memory calculation of Step 1, repeated for other models: a 9B model fits on one GPU, and "
               "models above 100B need all eight.",
    "alltimes": "Every 128K timing in one chart, from 105.89 s for the baseline to 6.89 s.",
    "pertask": "On the operational run the pipeline is 3.49× to 5.91× faster on each of the nine tasks.",
    "pertaskscore": "The score difference between the two Hugging Face runners is within its interval on every "
                    "task.",
    "scout": "The pipeline also works on a second model: prefill on Llama-4-Scout fell from 54.99 s to 13.17 s.",
    "mix": "A quarter of the compute time is spent in many small normalization and elementwise kernels, which is "
           "where launch gaps add up.",
    "roofshare": "With attention and cache reads counted, the tuned configuration uses about a third of the "
                 "node's peak compute in prefill.",
}

# Short names of the eight steps, as in the strip under each step heading of the paper.
STEP_SHORT = ["Fit", "Why slow", "All GPUs", "Engine", "Chunk size", "Precision", "Context", "Scale"]
