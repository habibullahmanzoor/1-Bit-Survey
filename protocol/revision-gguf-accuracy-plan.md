# Analysis plan: accuracy of the files whose speed is reported (step 3)

Written 2026-12-01, before any full run of a GGUF file on these tasks.

## Already seen when this was written

- All transformers results (BitNet bf16, Qwen bf16 and nf4, Spectra).
- llama.cpp WikiText-2 perplexity and a 1000-item HellaSwag subset for Qwen FP16, Q8_0,
  Q4_K_M and for BitNet I2_S (September 2026).
- 100-item ARC-Challenge smoke tests through the new scorer for the Qwen FP16 and
  Q4_K_M files and the BitNet I2_S file.

## Why a new scorer

`gguf-score` (scorer/score.cpp) links the same static llama.cpp libraries as the timed
`llama-bench`. The harness's own Hugging Face code does tokenisation, windowing and chat
templating (scorer/lm_gguf.py), so the forward pass is what differs from the
transformers runs.

Checks done before the full runs: scoring a continuation alone, beside others, or one
token at a time agrees within 0.006 in log-probability. Loading the weights of the Qwen
FP16 GGUF into transformers (fp32) reproduces the scorer within 0.01 on a four-answer
probe. The same probe shows that the official Qwen FP16 GGUF does **not** compute the
same function as the pinned BF16 checkpoint (differences up to 0.74). The FP16 GGUF is
therefore not used as the full-precision reference. The reference is the pinned BF16
checkpoint in transformers.

## File provenance

- Downloaded from Qwen/Qwen2.5-1.5B-Instruct-GGUF: FP16, Q8_0, Q4_K_M.
- Built here with llama-quantize from that FP16 file: Q4_0, Q4_K_S.
- BitNet I2_S from microsoft/bitnet-b1.58-2B-4T-gguf.
- SHA-256 values in repro/env/model-revisions.txt.

## Runs, in priority order

1. Seven-task zero-shot suite: Qwen Q4_K_M, BitNet I2_S, Qwen FP16 GGUF.
2. WikiText-2 word perplexity (max_length 2048): the same three.
3. MMLU zero-shot: Q4_K_M and BitNet I2_S.
4. GSM8K five-shot with chat template, 256 new tokens: Q4_K_M and BitNet I2_S.

CPU only, 8 threads, one run per file. Q8_0, Q4_0 and Q4_K_S are not run; no accuracy
statement will be made about them beyond the September llama.cpp checks.

## Metrics and decision rule

Same as revision-accuracy-plan.md: primary seven-task mean (`acc_norm` where reported),
`acc` as sensitivity, paired item bootstrap (10,000 resamples, seed 0), margin 1.0 on the
90% interval, also reported at 0.5 and 2.0.

Comparisons:

- A. Q4_K_M file minus Qwen BF16 (what the deployed 4-bit file loses).
- B. BitNet I2_S file minus BitNet BF16 in transformers (does the file match the model).
- C. BitNet I2_S file minus Q4_K_M file (the two files compared for speed and size).
  This mixes model, size and training data and is a statement about two files only.
- D. Qwen FP16 GGUF minus Qwen BF16 (does the official FP16 file match its source).

No multiplicity correction. All four are reported whatever the result.
