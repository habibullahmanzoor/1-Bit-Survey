# 2. Background and Preliminaries

## 2.1 Number formats and bit-widths

A dense linear layer multiplies an input vector by a weight matrix to produce an
output vector, and that weight matrix is stored in some numeric format. Full-precision
training uses 32-bit floating point (FP32) or, in practice, the 16-bit BF16 or FP16
formats, each consisting of a sign, an exponent, and a mantissa. Integer quantization
replaces each weight with an integer code multiplied by a shared floating-point scale;
8-bit and 4-bit integer codes are the common operating points. Binary quantization
restricts the code to the two values -1 and +1, that is, one bit. Ternary quantization
restricts the code to the three values -1, 0, and +1, which carries
$\log_2 3 \approx 1.58$ bits of information and is usually stored in two bits, or in
packed schemes that approach the information bound [Kaushal2024-Spectra],
[Anon2026-NativeTernary].

The reported number of bits per weight is not always the nominal code width. Partial
schemes keep a small fraction of salient columns in higher precision: BiLLM reports
about 1.08 bits by its own count and PB-LLM a tunable figure above one [Huang2024-BiLLM],
[Shang2023-PBLLM]. Structural-sparsity schemes push below one bit by storing only the
nonzero ternary positions [Dong2024-STBLLM], [Lee2025-LittleBit]. Packing choices for
ternary weights trade a fraction of a bit against kernel speed [Vaidhya2025-Spectra11],
[Huang2026-Sherry]. Comparing methods therefore requires keeping three quantities apart. The first is the
nominal code width, or information content, of a weight. The second is the number of bits
actually stored for each quantized weight, including packing and a share of the cost of
scales, masks, and codebooks. The third is the size of the whole model, which also counts
the embedding, the output head, and anything else left in higher precision. Section 3.3 states how each is used.

The first benefit of a small code width is lower memory use and bandwidth. A 2B-parameter
model takes four to five GB in BF16 and about 0.4 GB with ternary weights, not counting
the embedding. Because decoding is limited by memory, it speeds up in roughly the same
proportion [Ma2025-BitNet2B4T]. Section 10.4 measures total resident memory, including the
embedding and runtime buffers. The second benefit is arithmetic. With each weight restricted to
-1, 0, or +1, the per-weight multiplication becomes a conditional add or subtract, so the
inner product reduces to a masked accumulation [Malekar2024-MatmulOrNot].

## 2.2 The binary neural network lineage

Training networks with binary weights predates LLMs. BinaryConnect binarizes weights in
the forward and backward pass while retaining a full-precision "shadow" copy in which
gradients accumulate, and it observes a regularizing effect
[Courbariaux2015-BinaryConnect]. XNOR-Net binarizes both weights and activations so that
a convolution becomes a bitwise XNOR followed by a population count, and it introduces
per-filter scaling factors to reduce the approximation error [Rastegari2016-XNORNet].
The transfer to language models proved harder. BinaryBERT finds the loss landscape of a
directly binarized BERT too rugged to optimize and instead initializes the model by
splitting a trained half-width ternary network [Bai2021-BinaryBERT]. BiBERT identifies
information loss in the forward pass and gradient-direction mismatch in the backward
pass as the two failure modes, and addresses them with an information-preserving
attention operator and a direction-matching distillation loss [Qin2022-BiBERT]. Three lessons carried over to LLMs. First, a full-precision shadow weight is what makes
gradient-based training of discrete values work. Second, ternary is much easier to
optimize than binary. Third, distillation from a full-precision teacher is often what
closes the remaining accuracy gap.

## 2.3 The straight-through estimator and its pathologies

The quantizer maps a full-precision weight to a quantized code. It is a step function, so
its gradient is zero almost everywhere and training cannot back-propagate through it. The
straight-through estimator (STE) treats the quantizer as the identity in the backward
pass, often only within a clipping range. The forward pass therefore uses the quantized
value, while the backward pass updates the shadow weight as if the quantizer were absent
[Bengio2013-STE] (Fig. [fig:ste]).
Practically all native 1-bit training uses a scaled STE. BitNet's `BitLinear` layer
centers the weights and divides by their mean absolute value before applying the sign
function, quantizes activations to INT8 per token, and applies the STE through both
[Wang2023-BitNet], [Wang2025-BitNetJMLR]. BitNet b1.58 uses an absolute-mean ternary
rule [Ma2024-BitNetB158], and small-model studies find the median a more
outlier-robust divisor [Nielsen2024-Reloaded].

The STE is biased. This bias causes slow convergence and instability, which become worse
as the bit-width decreases. Recent work treats the estimator itself as the
object of study. CAGE adds a correction term based on curvature, derived by treating quantization-aware
training (QAT) as a multi-objective problem, and proves convergence for smooth non-convex
objectives [Tabesh2025-CAGE]. QuEST normalizes weights and activations with a Hadamard transform and fits them to a grid
that minimizes mean squared error. It also introduces a "trust gradient" that keeps the
gradient used in training close to the true gradient, and reports stable training down to
one-bit weights and activations [Panferov2025-QuEST]. A further line augments the STE with zeroth-order information
[Anon2025-STE-ZerothOrder]. An orthogonal alternative removes the STE entirely: Direct
Quantized Training keeps only low-precision weights and uses stochastic rounding to
carry information between steps, eliminating the shadow copy and its memory cost
[Zhao2024-DQT]. For extreme fine-tuning specifically, PV-Tuning shows that the STE
assumption is suboptimal and replaces it with a representation-agnostic
coordinate-descent procedure [Malinovskii2024-PVTuning].

## 2.4 Transformer-specific obstacles

Two properties of Transformers make sub-two-bit quantization harder than the
convolutional case.

The first is activation outliers. A small number of channels in the attention output
and in the feed-forward down-projection carry values one to two orders of magnitude
larger than the rest. Quantizing weights to roughly one bit sharply increases
sensitivity to these outliers, so most 1-bit-weight methods keep activations at INT8
[Ma2024-BitNetB158]. Two routes go lower. The first is a hybrid scheme. BitNet a4.8 uses INT4 for the attention
and feed-forward inputs, but keeps 8 bits for the intermediate states that contain many
outliers, after sparsifying them. The result is a W1.58A4 model with only 55% of
parameters active and a three-bit KV cache [Wang2024-BitNetA48]. The second route is
rotation. The `H-BitLinear` layer of BitNet v2 applies a Hadamard transform that spreads
large values across all coordinates before quantization, which makes native four-bit
activations possible [Wang2025-BitNetV2].
Learnable and data-adaptive rotations generalize the fixed Hadamard [Zagitov2026-HARP],
[Zhao2026-TWLA], [Zhao2026-BWLA], and the same idea drives several post-training routes
toward one-bit weights.

The second obstacle is the placement of normalization relative to the quantized
projection, which affects stability. `BitLinear` places a LayerNorm or SubLN before
quantization, and inserting an additional RMSNorm has been reported to stabilize
fine-tuning to 1.58 bits [Steinmetz2025-ExtraRMSNorm]. Continual schemes that begin in
full precision and transition to 1.58-bit training part-way through pre-training must
manage loss spikes at the switch; both retaining the optimizer state and phasing in the
quantization strength mitigate them [Nielsen2025-ContinualQAT].

## 2.5 Scaling behavior

It is disputed whether the parity of BitNet b1.58 with full precision holds at larger
scales or results from limited training data. This question is central to the open
problems of Section 11. Precision-aware scaling laws treat low-precision training as a
reduction in the effective number of parameters, and predict that post-training
quantization loses more accuracy as pre-training data increases
[Kumar2024-ScalingLawsPrecision], [Ouyang2024-QiDScaling]. Against this, native ternary
suites show ternary models overtaking quantized and even full-precision models on a
bits-for-bits basis beyond about 1B parameters, with gains that grow when training data
rather than parameter count is scaled [Kaushal2024-Spectra], [Vaidhya2025-Spectra11].
ParetoQ studies one-bit to four-bit QAT in one framework. It reports a change in learning
behavior between two and three bits, below which the weights are reorganized
substantially. It also finds that ternary, two-bit, and three-bit models offer a similar
trade-off between size and accuracy, generally better than four-bit and binary
[Liu2025-ParetoQ].
Theory has begun to catch up: a kernel-limit analysis establishes a scaling law for
1-bit networks [Daliri2024-Theory1bit], and precision-expressivity trade-offs are being
formalized [Anon2026-EveryBitCounts], [Anon2026-ExpressivePowerWQ].

## 2.6 Evaluation metrics

The corpus reports, with varying completeness, the following quantities. On the accuracy
side: perplexity on WikiText-2 and C4; zero-shot accuracy on ARC-Easy, ARC-Challenge,
HellaSwag, WinoGrande, PIQA, OpenBookQA, and BoolQ, usually reported as an average; and,
for instruction-tuned models at the 2B scale, MMLU, GSM8K, and HumanEval or HumanEval+.
On the systems side: decode throughput in tokens per second and time per output token;
prefill latency and time to first token; peak resident memory; and energy per token or
per inference. Comparing papers is difficult because they use different evaluation software, prompt
formats, and numbers of examples. Efficiency results also differ in hardware, thread
count, and baseline, for example FP16 or INT8, and a general inference framework or a
custom kernel. Section 3.3 defines the three bit-width quantities, Section 8 gives the
axes used to place these results side by side, and Section 10
reports independently measured values for a subset.
