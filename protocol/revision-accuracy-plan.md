# Analysis plan for the revised accuracy comparison

Written 2026-11-30, before any new model in this plan was run.

## This is not a blind pre-registration

Already seen when this plan was written:

- Our own 2.4B TriLM and FloatLM runs (September 2026). TriLM minus FloatLM on the
  seven-task mean: -0.56 points on `acc` (95% bootstrap interval -1.34 to +0.23) and
  -1.84 points on `acc_norm` where available (-2.63 to -1.05).
- The published six-task averages (Kaushal et al. 2024, Table 7). FloatLM / TriLM:
  1.1B 54.9 / 51.6; 1.5B 56.7 / 52.5; 2.4B 59.2 / 57.3; 3.9B 61.4 / 60.7.
  QuantLM 4-bit at 2.4B: 58.5.

Not yet seen: any run of ours at 1.1B, 1.5B or 3.9B, or of any QuantLM model; any
item-level interval for those; their WikiText-2 perplexity and MMLU on our harness.

## Models

For each of 1.1B, 1.5B, 2.4B and 3.9B: FloatLM (FP16 reference), TriLM (native
ternary), and QuantLM 4-bit (GPTQ of the matching FloatLM, group size 128, about 4.25
effective bits; embedding, output head and activations unquantized). Spectra labels the
2.4B QuantLM repository "2.3B"; its architecture config is identical to the 2.4B pair.
The 2.4B TriLM and FloatLM runs from September are reused, not repeated.

## Harness

lm-evaluation-harness at the commit in `repro/env/harness-commit.txt`, `dtype=bfloat16`,
zero shot, unpacked checkpoints, one run per model. Checkpoint revisions are pinned in
`repro/run_revision_spectra.py`.

## Metrics

- **Primary:** unweighted mean over seven tasks (ARC-Easy, ARC-Challenge, HellaSwag,
  WinoGrande, PIQA, OpenBookQA, BoolQ), using `acc_norm` where the harness reports it
  and `acc` for WinoGrande and BoolQ.
- **Sensitivity:** the same mean using `acc` for every task.
- **Reproduction check:** the six-task mean without OpenBookQA, against the published
  Table 7. Agreement within 0.5 points counts as reproduced.
- **Secondary, reported without a parity test:** per-task differences, WikiText-2
  perplexity, zero-shot MMLU.

## Uncertainty

Paired bootstrap over evaluation items. Items are resampled within each task, the same
items for both models, then the task means are averaged. 10,000 resamples, seed 0.
These intervals cover item sampling only. There is one training run per model, so they
do not cover training-seed variance, and no statement about the training method in
general can rest on them alone.

## Parity rule

Margin: 1.0 point on the primary seven-task mean. It was chosen with the numbers listed
under "already seen" in view. Results are also reported at 0.5 and 2.0 points.

For a comparison A minus FloatLM, using the 90% interval (two one-sided tests at 5%):

- **equivalent:** the whole interval lies within -1.0 to +1.0;
- **worse than the margin:** the whole interval lies below -1.0;
- **better than the margin:** the whole interval lies above +1.0;
- **inconclusive:** anything else.

A difference not significantly different from zero is never reported as parity.

## Comparisons

1. TriLM minus FloatLM at each of the four sizes.
2. QuantLM 4-bit minus FloatLM at each size.
3. TriLM minus QuantLM 4-bit at each size.
4. Scale: whether the TriLM-FloatLM gap at 3.9B differs from the gap at 1.1B, 1.5B and
   2.4B. This is descriptive: four sizes, one seed each, and the authors report large
   training-loss spikes for TriLM 2.4B and 3.9B.

No correction is applied for multiple comparisons; all of them are reported.

## Falcon3

The Falcon3-1B 1.58-bit and bf16 pair is dropped from every scale and parity argument.
Its model card does not establish native ternary pre-training.
