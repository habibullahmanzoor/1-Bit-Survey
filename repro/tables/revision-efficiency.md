# Revised efficiency measurements

## Throughput (tokens per second; round 1 / round 2, each the mean of five repeats)

| file | threads | decode r1 | decode r2 | prefill 512 r1 | prefill 512 r2 | busy before (%) | all quiet |
|---|---|---|---|---|---|---|---|
| bitnet_i2s | 4 | 20.2 | 39.2 | 245.0 | 201.4 | 6 | yes |
| bitnet_i2s | 8 | 24.1 | 49.4 | 148.1 | 188.0 | 14 | yes |
| bitnet_i2s_q8emb | 4 | 22.6 | 49.3 | 171.4 | 93.3 | 7 | yes |
| bitnet_i2s_q8emb | 8 | 24.6 | 62.3 | 255.6 | 350.3 | 8 | yes |
| qwen_q2_k | 4 | 27.0 | 62.1 | 106.1 | 124.8 | 7 | yes |
| qwen_q2_k | 8 | 83.5 | 88.6 | 203.4 | 202.1 | 14 | yes |
| qwen_q3_k_m | 4 | 50.5 | 50.4 | 115.6 | 115.9 | 5 | yes |
| qwen_q3_k_m | 8 | 68.5 | 68.1 | 198.2 | 195.4 | 11 | yes |
| qwen_q4_0 | 4 | 51.9 | 53.2 | 221.0 | 213.9 | 7 | yes |
| qwen_q4_0 | 8 | 67.0 | 68.6 | 336.4 | 332.1 | 5 | yes |
| qwen_q4_k_s | 4 | 46.8 | 47.7 | 234.6 | 232.7 | 6 | yes |
| qwen_q4_k_s | 8 | 56.4 | 56.8 | 357.0 | 362.6 | 5 | yes |
| qwen_q4_k_m | 4 | 45.1 | 45.7 | 190.0 | 211.5 | 7 | yes |
| qwen_q4_k_m | 8 | 55.5 | 56.0 | 318.2 | 331.1 | 6 | yes |
| qwen_q8_0 | 4 | 30.9 | 31.5 | 147.4 | 52.7 | 4 | yes |
| qwen_q8_0 | 8 | 41.1 | 41.7 | 180.2 | 127.5 | 5 | yes |
| qwen_fp16 | 4 | 16.9 | 17.1 | 124.0 | 114.9 | 7 | yes |
| qwen_fp16 | 8 | 22.0 | 22.5 | 210.7 | 212.0 | 7 | yes |

## Memory (GiB, median of repeats)

| file | file size | mmap: peak working set | mmap: peak private | no mmap: peak working set | no mmap: peak private |
|---|---|---|---|---|---|
| bitnet_i2s | 1.11 | 1.19 | 0.27 | 1.19 | 1.36 |
| bitnet_i2s_q8emb | 0.82 | 0.90 | 0.27 | 0.90 | 1.08 |
| qwen_q2_k | 0.70 | 0.70 | 0.27 | 0.76 | 0.96 |
| qwen_q3_k_m | 0.86 | 1.07 | 0.50 | 0.93 | 1.12 |
| qwen_q4_0 | 0.99 | 1.62 | 0.95 | 1.06 | 1.25 |
| qwen_q4_k_s | 1.00 | 1.60 | 0.93 | 1.06 | 1.26 |
| qwen_q4_k_m | 1.04 | 1.57 | 0.85 | 1.11 | 1.30 |
| qwen_q8_0 | 1.76 | 1.60 | 0.27 | 1.83 | 2.03 |
| qwen_fp16 | 3.32 | 2.95 | 0.27 | 3.38 | 3.58 |
