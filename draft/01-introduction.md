# 1. Introduction

## 1.1 The inference wall

The main cost of a deployed large language model (LLM) is no longer training but
inference. Every generated token requires a full forward pass. In autoregressive
decoding, the speed of that pass is limited mainly by how fast weights can be moved from
memory to the compute units, not by how fast the arithmetic runs. For a decade, the peak
compute rate of accelerators has grown much faster than memory bandwidth. The Spectra
analysis notes that GPU operations per second have doubled roughly every 1.26 years,
whereas memory bandwidth has doubled every 2.9 years [Kaushal2024-Spectra]. Hardware has
therefore moved steadily away from the balance that dense half-precision inference needs.
The consequences are familiar. Some models require multi-GPU servers when they would
otherwise fit on one card, the energy used by inference raises sustainability concerns,
and running a capable model locally on a phone, laptop, or embedded board remains largely
impractical.

Quantization addresses this problem directly. It reduces the number of bits per weight,
and therefore the number of bytes that must be read from memory. Eight-bit and four-bit
post-training quantization are now routine. Below four bits, however, accuracy falls
sharply when a model is quantized after training [Huang2024-BiLLM], [Shang2023-PBLLM].
Scaling-law studies also indicate that this is not a temporary engineering problem. For a
fixed architecture, the loss added by low-bit quantization grows with the number of
training tokens. In other words, the better trained the base model is, the more it suffers
from compression applied afterwards
[Ouyang2024-QiDScaling], [Kumar2024-ScalingLawsPrecision].

## 1.2 The native 1-bit paradigm

A separate line of work avoids this limit by building the low-bit constraint into the
model from the first training step. BitNet introduced the `BitLinear` layer, which
replaces a standard linear layer. It binarizes the weights in the forward pass and trains
through the non-differentiable quantizer with a straight-through estimator. The loss of
the resulting 1-bit Transformers improves with scale in parallel with that of
full-precision models [Wang2023-BitNet], [Wang2025-BitNetJMLR]. BitNet b1.58 then moved
from binary weights {-1,+1} to ternary weights {-1,0,+1}, which carry
$\log_2 3 \approx 1.58$ bits of information per parameter. It reported that, from about 3B
parameters upward, such models match a half-precision Transformer of the same size and
training-token budget, while using much less memory, time, and energy
[Ma2024-BitNetB158]. In 2025 this led to BitNet b1.58 2B4T, an openly released
2B-parameter model trained natively on 4T tokens, which is reported to match similarly
sized full-precision open models on standard benchmarks [Ma2025-BitNet2B4T].

A native 1-bit model is defined by when the low-bit constraint is applied: during
training, not afterwards. The argument for this approach is that it reaches an accuracy
that post-training quantization to the same bit-width does not (Section 8.2). The saving
in inference arithmetic is a separate matter. It depends on the final values of the
weights, not on how they were obtained. Whenever every weight is -1, 0, or +1, whether
from native or post-training quantization, matrix-vector products need no multiplication.
Each output element is a sum in which activation values are added, subtracted, or
skipped, according to the weight. This removes the multiplier, the largest and most
power-hungry part of a digital multiply-accumulate unit, from the inner loop, and so
changes what the ideal hardware looks like
[Malekar2024-MatmulOrNot], [Zhu2024-MatmulFree]. It also moves the bottleneck. Once
weights take about one bit, activation precision and the memory traffic of the key-value
(KV) cache dominate. Research has therefore moved toward activations of four bits or fewer
and toward three-bit KV caches [Wang2024-BitNetA48], [Wang2025-BitNetV2].

Fig. [fig:framework] follows ternary weights from training to measurement and
shows the breadth of the work surveyed.

## 1.3 Related surveys

The literature has grown from a few papers in 2023 to a steady stream through 2026. It
covers native pre-training methods, post-training routes toward one bit, optimization
theory, inference kernels, and early custom accelerators (Fig. [fig:timeline]). Four
existing surveys address parts of this area. Gong et al. [Gong2024-SurveyLowbit] review
low-bit LLMs broadly, from 8-bit integers down to binary, organized by systems and
algorithms and covering work up to mid-2024. Liu et al. [Liu2025-SurveyBNNLLM] survey the
binarization of LLMs, a framing that gives little weight to ternary representations,
although ternary is where native training has succeeded. Hao et al.
[Hao2025-LowPrecTrainingSurvey] survey low-precision training across all numerical formats
in IEEE TPAMI; they treat 1-bit models in one subsection and do not cover inference
systems or hardware. Jørgensen [Jorgensen2025-ResourceEfficientLMs] reviews quantization
for fast and accessible inference in general and mentions 1-bit models only briefly. None
of these surveys takes native 1-bit and 1.58-bit models as its main subject. Their
coverage does overlap with ours, including some recent work. For example, Liu et al.
discuss BitNet a4.8 under weight, activation, and KV-cache quantization
[Liu2025-SurveyBNNLLM]. Our contribution is therefore not the first coverage of
individual methods. It is a synthesis up to June 2026, a common way of counting
bit-widths, and independent measurements.

This paper adds two things that earlier surveys do not provide. The first is a comparison
on common axes. Every work is placed on a five-axis taxonomy (Section 4), which allows
otherwise incomparable results to be tabulated together. Reported accuracy is listed in
consistent columns. More importantly, reported bit-widths are restated under one set of
definitions that separates nominal width, stored bits per quantized weight, and the
footprint of the whole model. A post-training method described as "1.08-bit" is therefore
not assumed to need less storage than a ternary model (Section 8). The second, and
central, addition is an independent re-measurement.

For accuracy, we run a controlled comparison that vendor reports do not include. We
compare native ternary, FP16, and GPTQ 4-bit models from the open Spectra suite that share
a tokenizer and training data and have matched parameter counts of 1.1, 1.5, 2.4, and 3.9
billion. We average seven zero-shot tasks and use a margin of 1 point, which was fixed
after the 2.4-billion results were known. At the three smaller sizes, the ternary model
falls short of FP16 by more than this margin, by 3.15, 3.70, and 1.84 points. At 3.9
billion the difference is 0.60 points and the result is inconclusive. Under this margin,
we do not find parity at any size. At 2.4 billion the answer depends on the metric,
because with plain accuracy the gap falls to 0.56 points. The ternary gap is smallest at
3.9 billion, and the perplexity penalty shrinks as size increases, but one training run
per size cannot establish a scaling trend. The 4-bit models, which use more bits per
weight, trail FP16 by 0.32 to 0.74 points.

For efficiency, our measurements cover a narrower setting than the claims in the
literature. We rebuild the reference runtime and, on one ordinary x86 laptop, time the
main open 1-bit model against half-precision, 8-bit, 4-bit, and lower-bit builds of a
smaller full-precision model. We also score the main files for accuracy through the same
runtime. The released ternary file decodes 2.2 to 2.4 times as fast as the FP16 build.
However, it shows no advantage in decode speed or file size over three 4-bit builds, and
it uses less memory than they do only with memory-mapped loading. Much of this is due to
packaging. Storing only its 16-bit embedding in 8 bits gives a file that is smaller than
those builds, uses less memory, is at least as fast, and is within 0.33 points of the
released file's accuracy. The released file scores 3.91 points above the 4-bit k-quant
file on a seven-task mean, but this compares two different models, not two weight formats.
In addition, the reference runtime does not run this model correctly when built as
documented. It applies the wrong feed-forward activation until one line of source code is
changed for this model (Section 10.3). These are the main empirical findings of the paper.

## 1.4 Contributions

1. **An independent re-evaluation.** For accuracy, we compare matched native ternary,
 FP16, and GPTQ 4-bit models at four sizes, with paired uncertainty for each task and a
 stated parity margin. We also check individual task results in the BitNet b1.58 2B4T
 report, compare bf16 with nf4, and run MMLU and GSM8K separately (Section 10.3). Under
 a 1-point margin, parity is not found at any size: the ternary shortfall exceeds the
 margin from 1.1 to 2.4B and is inconclusive at 3.9B. For efficiency, we rebuild the
 reference bitnet.cpp runtime and measure decode and prefill speed with controlled core
 placement, memory use with and without memory mapping, and file size. We also account for
 each tensor in the files and check the accuracy of the files we time (Sections 10.3 and
 10.4). The released ternary file is faster than FP16 but not than the 4-bit builds, and
 its size and memory use relative to them depend on how files are packaged and loaded.
 Finally, we document that the reference runtime, built as described, produces almost
 unusable output for this model until one activation line is changed.
2. **A comparison on common axes.** Reported accuracy is re-tabulated in consistent
 columns, still in each source's own evaluation terms. Reported bit-widths are restated
 under one set of definitions, with nominal width and stored bits per weight in separate
 columns. This prevents methods with incompatible setups from being read as if they
 shared one basis (Section 8, Table 2).
3. **A curated review and taxonomy.** We survey 145 open-access works on native 1-bit and
 1.58-bit models from January 2023 to June 2026, with five earlier works from 2013 to
 2022 for context. Each is classified on five axes (weight representation, training
 paradigm, quantized components, optimization mechanism, and systems stack), with a
 secondary grouping by modality (Section 4, Fig. [fig:taxonomy], Table 1). This is a
 curated review based mainly on arXiv, not a systematic review (Section 3.2).
4. **A research agenda** of concrete, testable open problems: the capacity limit and how
 it depends on the training-token budget, training stability at very large parameter
 counts, the lower limit of activation precision, a convergence theory for
 straight-through training, the lack of any commercial processor with a ternary
 matrix-multiplication instruction, and the robustness and safety of 1-bit models
 (Section 11).

## 1.5 Scope

This paper covers the native approach, in which the sub-two-bit constraint is present
during training. It also covers post-training and quantization-aware methods that
explicitly target 1.58 bits or fewer, the kernels and hardware that run such models, and
the theory that explains their behavior. General sub-four-bit quantization, pruning,
distillation for speed, and work on long contexts or serving systems are cited only where
they bear directly on the 1-bit case.

The corpus contains open-access work only. Every work has a freely downloadable version on
arXiv, JMLR, PMLR, the ACL Anthology, OpenReview, a gold open-access journal page, or an
official model or framework repository, and we archived a local copy. This choice means
that every technical claim can be checked without a paywall, and that the re-measurement
in Section 10 can use the exact released files. Three works appeared, from their
abstracts, to meet all other criteria, but we could not retrieve and archive an
open-access copy, so they were excluded. We checked their abstracts, and those of the
paywalled records found by the search, against every major conclusion; none would change
(Section 3).

## 1.6 Organization

Fig. [fig:roadmap] maps the paper. Section 2 gives notation and background. Section 3
describes the scope and how the corpus was assembled. Section 4 presents the taxonomy.
Sections 5, 6, and 7 cover architecture, training, and inference systems. Section 8
presents the comparison on common axes. Section 9 surveys applications and extensions.
Section 10 reports the independent re-evaluation, which together with Section 8 forms the
analytical core of the paper. Section 11 sets out the open problems, and Section 12
concludes.
