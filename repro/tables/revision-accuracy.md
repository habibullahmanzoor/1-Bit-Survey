# Revised accuracy comparison

## Models

| model | 7-task primary | 7-task acc | 6-task primary | published 6-task | difference | WikiText-2 ppl | MMLU |
|---|---|---|---|---|---|---|---|
| floatlm-1.1b | 51.96 | 48.89 | 54.98 | 54.9 | +0.08 | 15.18 | 24.17 |
| trilm-1.1b | 48.80 | 46.32 | 51.57 | 51.6 | -0.03 | 18.40 | 23.05 |
| quantlm4-1.1b | 51.34 | 48.17 | 54.33 | - | - | 16.15 | 24.83 |
| floatlm-1.5b | 53.39 | 49.77 | 56.45 | 56.7 | -0.25 | 14.42 | 23.28 |
| trilm-1.5b | 49.69 | 46.78 | 52.34 | 52.5 | -0.16 | 16.89 | 22.93 |
| quantlm4-1.5b | 52.80 | 49.37 | 55.67 | - | - | 15.21 | 23.29 |
| floatlm-2.4b | 55.84 | 52.05 | 58.94 | 59.2 | -0.26 | 13.06 | 25.18 |
| trilm-2.4b | 53.99 | 51.49 | 57.19 | 57.3 | -0.11 | 14.90 | 22.97 |
| quantlm4-2.4b | 55.09 | 51.22 | 58.21 | 58.5 | -0.29 | 13.89 | 25.49 |
| floatlm-3.9b | 57.61 | 54.01 | 61.08 | 61.4 | -0.32 | 11.98 | 25.27 |
| trilm-3.9b | 57.01 | 53.42 | 60.47 | 60.7 | -0.23 | 13.17 | 22.96 |
| quantlm4-3.9b | 57.29 | 54.10 | 60.64 | - | - | 12.37 | 25.41 |

## Paired differences on the seven-task mean (points)

| comparison | metric | difference | 95% CI | 90% CI | margin 0.5 | margin 1.0 (primary) | margin 2.0 |
|---|---|---|---|---|---|---|---|
| trilm - floatlm @ 1.1b | primary | -3.15 | [-3.96, -2.35] | [-3.83, -2.48] | worse than margin | worse than margin | worse than margin |
| trilm - floatlm @ 1.1b | acc | -2.57 | [-3.35, -1.78] | [-3.24, -1.91] | worse than margin | worse than margin | inconclusive |
| quantlm4 - floatlm @ 1.1b | primary | -0.61 | [-1.15, -0.08] | [-1.06, -0.17] | inconclusive | inconclusive | equivalent |
| quantlm4 - floatlm @ 1.1b | acc | -0.72 | [-1.22, -0.20] | [-1.14, -0.29] | inconclusive | inconclusive | equivalent |
| trilm - quantlm4 @ 1.1b | primary | -2.54 | [-3.35, -1.72] | [-3.21, -1.84] | worse than margin | worse than margin | inconclusive |
| trilm - quantlm4 @ 1.1b | acc | -1.86 | [-2.66, -1.03] | [-2.54, -1.17] | worse than margin | worse than margin | inconclusive |
| trilm - floatlm @ 1.5b | primary | -3.70 | [-4.52, -2.89] | [-4.38, -3.01] | worse than margin | worse than margin | worse than margin |
| trilm - floatlm @ 1.5b | acc | -3.00 | [-3.80, -2.19] | [-3.67, -2.32] | worse than margin | worse than margin | worse than margin |
| quantlm4 - floatlm @ 1.5b | primary | -0.59 | [-1.09, -0.09] | [-1.01, -0.16] | inconclusive | inconclusive | equivalent |
| quantlm4 - floatlm @ 1.5b | acc | -0.40 | [-0.90, +0.09] | [-0.82, -0.00] | inconclusive | equivalent | equivalent |
| trilm - quantlm4 @ 1.5b | primary | -3.11 | [-3.95, -2.28] | [-3.81, -2.40] | worse than margin | worse than margin | worse than margin |
| trilm - quantlm4 @ 1.5b | acc | -2.59 | [-3.41, -1.77] | [-3.27, -1.90] | worse than margin | worse than margin | inconclusive |
| trilm - floatlm @ 2.4b | primary | -1.84 | [-2.64, -1.05] | [-2.52, -1.18] | worse than margin | worse than margin | inconclusive |
| trilm - floatlm @ 2.4b | acc | -0.56 | [-1.36, +0.22] | [-1.25, +0.10] | inconclusive | inconclusive | equivalent |
| quantlm4 - floatlm @ 2.4b | primary | -0.74 | [-1.24, -0.25] | [-1.16, -0.33] | inconclusive | inconclusive | equivalent |
| quantlm4 - floatlm @ 2.4b | acc | -0.83 | [-1.34, -0.32] | [-1.26, -0.40] | inconclusive | inconclusive | equivalent |
| trilm - quantlm4 @ 2.4b | primary | -1.10 | [-1.87, -0.29] | [-1.75, -0.41] | inconclusive | inconclusive | equivalent |
| trilm - quantlm4 @ 2.4b | acc | +0.27 | [-0.55, +1.09] | [-0.41, +0.95] | inconclusive | equivalent | equivalent |
| trilm - floatlm @ 3.9b | primary | -0.60 | [-1.36, +0.16] | [-1.24, +0.04] | inconclusive | inconclusive | equivalent |
| trilm - floatlm @ 3.9b | acc | -0.59 | [-1.35, +0.17] | [-1.22, +0.05] | inconclusive | inconclusive | equivalent |
| quantlm4 - floatlm @ 3.9b | primary | -0.32 | [-0.79, +0.15] | [-0.71, +0.08] | inconclusive | equivalent | equivalent |
| quantlm4 - floatlm @ 3.9b | acc | +0.09 | [-0.38, +0.57] | [-0.30, +0.49] | equivalent | equivalent | equivalent |
| trilm - quantlm4 @ 3.9b | primary | -0.29 | [-1.07, +0.50] | [-0.94, +0.37] | inconclusive | equivalent | equivalent |
| trilm - quantlm4 @ 3.9b | acc | -0.68 | [-1.45, +0.10] | [-1.33, -0.03] | inconclusive | inconclusive | equivalent |

## Per-task paired differences, primary metric (points, standard error)

| comparison | arc_easy | arc_challenge | hellaswag | winogrande | piqa | openbookqa | boolq |
|---|---|---|---|---|---|---|---|
| trilm - floatlm @ 1.1b | -4.46 (0.81) | -2.73 (1.06) | -6.06 (0.33) | -1.18 (1.50) | -2.61 (0.76) | -1.60 (1.62) | -3.43 (0.89) |
| quantlm4 - floatlm @ 1.1b | -0.55 (0.54) | +0.77 (0.71) | -0.34 (0.21) | -1.82 (0.91) | -0.60 (0.55) | -0.40 (1.06) | -1.35 (0.65) |
| trilm - quantlm4 @ 1.1b | -3.91 (0.83) | -3.50 (1.06) | -5.73 (0.34) | +0.63 (1.55) | -2.01 (0.81) | -1.20 (1.60) | -2.08 (0.94) |
| trilm - floatlm @ 1.5b | -3.45 (0.80) | -0.94 (1.11) | -4.69 (0.32) | -2.84 (1.51) | -3.70 (0.77) | -1.20 (1.44) | -9.08 (1.19) |
| quantlm4 - floatlm @ 1.5b | -1.43 (0.48) | +0.26 (0.73) | -1.04 (0.21) | -1.18 (0.98) | -1.03 (0.52) | +0.60 (0.96) | -0.28 (0.47) |
| trilm - quantlm4 @ 1.5b | -2.02 (0.79) | -1.19 (1.14) | -3.65 (0.33) | -1.66 (1.56) | -2.67 (0.77) | -1.80 (1.51) | -8.81 (1.22) |
| trilm - floatlm @ 2.4b | -2.69 (0.79) | -2.73 (1.10) | -3.69 (0.32) | -0.79 (1.46) | -2.94 (0.71) | -2.40 (1.52) | +2.35 (1.07) |
| quantlm4 - floatlm @ 2.4b | -1.01 (0.52) | +0.26 (0.69) | -0.61 (0.20) | +0.16 (0.94) | -0.27 (0.45) | -0.80 (0.94) | -2.94 (0.66) |
| trilm - quantlm4 @ 2.4b | -1.68 (0.79) | -2.99 (1.13) | -3.09 (0.32) | -0.95 (1.47) | -2.67 (0.71) | -1.60 (1.50) | +5.29 (1.15) |
| trilm - floatlm @ 3.9b | -2.19 (0.77) | +1.02 (1.06) | -1.29 (0.30) | -0.95 (1.38) | -0.98 (0.71) | -0.60 (1.54) | +0.76 (0.97) |
| quantlm4 - floatlm @ 3.9b | -1.64 (0.47) | +0.77 (0.70) | -0.94 (0.19) | -0.32 (0.94) | -0.22 (0.47) | +0.40 (0.90) | -0.28 (0.49) |
| trilm - quantlm4 @ 3.9b | -0.55 (0.78) | +0.26 (1.14) | -0.36 (0.30) | -0.63 (1.40) | -0.76 (0.71) | -1.00 (1.54) | +1.04 (0.97) |

## Scale contrast (descriptive)

- primary: gap(3.9b) - gap(1.1b): +2.55 [+1.45, +3.66]
- primary: gap(3.9b) - gap(1.5b): +3.10 [+2.00, +4.21]
- primary: gap(3.9b) - gap(2.4b): +1.24 [+0.14, +2.32]
- acc: gap(3.9b) - gap(1.1b): +1.98 [+0.87, +3.05]
- acc: gap(3.9b) - gap(1.5b): +2.40 [+1.31, +3.50]
- acc: gap(3.9b) - gap(2.4b): -0.03 [-1.11, +1.08]

## Pending

