# Accuracy of the timed GGUF files

## Per task, primary metric

| model | arc_easy | arc_challenge | hellaswag | winogrande | piqa | openbookqa | boolq | 7-task primary | 7-task acc |
|---|---|---|---|---|---|---|---|---|---|
| gguf:fp16 | 76.56 | 46.25 | 67.86 | 63.93 | 76.12 | 40.60 | 77.77 | 64.15 | 60.26 |
| gguf:i2s | 74.62 | 51.79 | 68.11 | 73.24 | 76.61 | 40.80 | 81.16 | 66.62 | 62.62 |
| gguf:i2sq8 | 74.71 | 51.28 | 68.14 | 72.06 | 76.50 | 40.40 | 80.92 | 66.29 | 62.34 |
| gguf:q4km | 73.23 | 44.97 | 67.41 | 62.27 | 76.06 | 40.40 | 74.62 | 62.71 | 58.68 |
| hf:bitnet-2b4t | 73.95 | 47.78 | 67.60 | 72.45 | 77.09 | 40.20 | 78.96 | 65.43 | 61.98 |
| hf:qwen2.5-1.5b | 76.01 | 46.76 | 68.29 | 62.75 | 75.63 | 40.40 | 78.01 | 63.98 | 60.00 |

## Paired differences (points)

| comparison | metric | difference | 95% CI | 90% CI | margin 0.5 | margin 1.0 | margin 2.0 |
|---|---|---|---|---|---|---|---|
| A: Q4_K_M file - Qwen BF16 | primary | -1.27 | [-1.78, -0.75] | [-1.70, -0.83] | worse than margin | inconclusive | equivalent |
| A: Q4_K_M file - Qwen BF16 | acc | -1.32 | [-1.85, -0.79] | [-1.77, -0.88] | worse than margin | inconclusive | equivalent |
| B: BitNet I2_S file - BitNet BF16 | primary | +1.19 | [+0.63, +1.74] | [+0.72, +1.66] | better than margin | inconclusive | equivalent |
| B: BitNet I2_S file - BitNet BF16 | acc | +0.65 | [+0.10, +1.20] | [+0.19, +1.10] | inconclusive | inconclusive | equivalent |
| C: BitNet I2_S file - Q4_K_M file | primary | +3.91 | [+3.04, +4.80] | [+3.17, +4.65] | better than margin | better than margin | better than margin |
| C: BitNet I2_S file - Q4_K_M file | acc | +3.94 | [+3.10, +4.82] | [+3.24, +4.67] | better than margin | better than margin | better than margin |
| D: Qwen FP16 GGUF - Qwen BF16 | primary | +0.18 | [-0.18, +0.54] | [-0.12, +0.48] | equivalent | equivalent | equivalent |
| D: Qwen FP16 GGUF - Qwen BF16 | acc | +0.26 | [-0.09, +0.62] | [-0.03, +0.55] | inconclusive | equivalent | equivalent |
| E: BitNet 8-bit-embedding file - BitNet I2_S file | primary | -0.33 | [-0.57, -0.10] | [-0.54, -0.14] | inconclusive | equivalent | equivalent |
| E: BitNet 8-bit-embedding file - BitNet I2_S file | acc | -0.28 | [-0.51, -0.04] | [-0.48, -0.08] | equivalent | equivalent | equivalent |

## Per-task paired differences, primary metric (standard error)

| comparison | arc_easy | arc_challenge | hellaswag | winogrande | piqa | openbookqa | boolq |
|---|---|---|---|---|---|---|---|
| A: Q4_K_M file - Qwen BF16 | -2.78 (0.53) | -1.79 (0.94) | -0.89 (0.19) | -0.47 (0.97) | +0.44 (0.48) | +0.00 (0.85) | -3.39 (0.59) |
| B: BitNet I2_S file - BitNet BF16 | +0.67 (0.59) | +4.01 (1.06) | +0.52 (0.19) | +0.79 (0.90) | -0.49 (0.58) | +0.60 (1.04) | +2.20 (0.49) |
| C: BitNet I2_S file - Q4_K_M file | +1.39 (0.88) | +6.83 (1.45) | +0.71 (0.33) | +10.97 (1.48) | +0.54 (0.87) | +0.40 (1.75) | +6.54 (0.83) |
| D: Qwen FP16 GGUF - Qwen BF16 | +0.55 (0.39) | -0.51 (0.64) | -0.44 (0.13) | +1.18 (0.66) | +0.49 (0.34) | +0.20 (0.60) | -0.24 (0.40) |
| E: BitNet 8-bit-embedding file - BitNet I2_S file | +0.08 (0.22) | -0.51 (0.45) | +0.03 (0.09) | -1.18 (0.45) | -0.11 (0.24) | -0.40 (0.40) | -0.24 (0.19) |

## WikiText-2, MMLU, GSM8K

- gguf:fp16 wikitext word_perplexity,none: 13.59
- gguf:i2s wikitext word_perplexity,none: 16.58
- gguf:i2s mmlu0 acc,none: 52.61
- gguf:i2s gsm8k exact_match,flexible-extract: 66.26
- gguf:i2s gsm8k exact_match,strict-match: 63.84
- gguf:i2sq8 wikitext word_perplexity,none: 16.58
- gguf:q4km wikitext word_perplexity,none: 14.19
- gguf:q4km mmlu0 acc,none: 59.19
- gguf:q4km gsm8k exact_match,flexible-extract: 57.01
- gguf:q4km gsm8k exact_match,strict-match: 28.13

## Pending

- gguf:i2sq8 mmlu0
- gguf:i2sq8 gsm8k
