# 6. Training Methodology and Theory

## 6.1 The native training loop

Native 1-bit training keeps a full-precision shadow weight in the optimizer and derives
the quantized weight from it on the fly in every forward pass. The forward pass uses
the quantized weight; the backward pass computes gradients with respect to the
quantized weight and applies them to the shadow weight through the straight-through
estimator, usually clipped to the active range of the quantizer
[Wang2023-BitNet], [Ma2024-BitNetB158]. At the end of training, the shadow weights are quantized once and discarded. The final
model stores about 1.58 bits per weight and, with a suitable kernel, replaces matrix
multiplications with integer additions. The cost of this method is memory during training.
The shadow weights and their optimizer state are kept in full precision on top of the
quantized forward pass, so the memory saving appears only at inference. Direct Quantized Training removes the shadow copy. It keeps only low-precision weights and
uses random rounding to carry small updates between steps. It reports that ternary-only
training is feasible, and that using eight-bit weights matches BitNet b1.58 with less
training memory [Zhao2024-DQT].

## 6.2 Recipes

The published training recipes are similar. They use a two-stage schedule for learning
rate and weight decay, with higher values early, when the quantized loss surface is rough,
and lower values later. They also increase the strength of quantization gradually.
Instruction-tuned models add supervised fine-tuning followed by direct preference
optimization, with the weights kept ternary [Ma2025-BitNet2B4T].
Data scale matters more than parameter scale for ternary models: the Spectra suites
find that TriLM performance improves faster with training tokens than with parameters,
and Spectra 1.1 trains to 1.2T tokens on that basis [Kaushal2024-Spectra],
[Vaidhya2025-Spectra11]. Continual schemes accept a small loss of accuracy for a large saving in training cost:
most of pre-training runs in full precision and only the final phase uses 1.58 bits. The
loss spike at the switch can be reduced by keeping the optimizer state and by increasing
the quantization strength gradually [Nielsen2025-ContinualQAT], [Tu2025-Rethink1bitOpt]. BitCPM4 applies the same idea of full precision first to ternary weights. It starts
quantization-aware training from a high-precision checkpoint, raises the learning rate
again at the switch, and trains for about twice as many tokens as the decay phase of the
first run (350B tokens in the reported run). Activations are not quantized
[MiniCPM2025-MiniCPM4]. A different way to save cost is to fix and share some layers of the MatMul-free model, as
in reservoir computing. At a few hundred million parameters, this is reported to need up
to 19% fewer parameters and 9.9% less training time [Shiratsuchi2025-ReservoirMMF].

## 6.3 The straight-through estimator and its alternatives

The straight-through estimator is biased: the gradient it provides is not the true
gradient of the expected quantized loss. The error grows as the bit-width falls, which
leads to slow convergence and instability. Recent work therefore tries to improve the
estimator itself, in several ways.

The first line is curvature-aware estimation. CAGE is a three- and four-bit method, cited here for its estimator and not counted in the
corpus. It treats quantization-aware training as the joint minimization of the task loss
and the quantization error, derives a condition for Pareto optimality, and adds a
curvature-based correction to the STE gradient. It proves convergence for smooth
non-convex objectives and at W3A3 matches the accuracy of an earlier W4A4 method
[Tabesh2025-CAGE].

The second line is trust-region estimation. QuEST first normalizes weights and activations with a Hadamard transform and fits them to
a grid that minimizes mean squared error. It then uses a trust gradient that keeps the
training gradient close to the unknown true gradient. This allows stable training with
one-bit weights and activations [Panferov2025-QuEST].

The third line adds zeroth-order information: a finite-difference estimate of the true
gradient, added to the STE gradient, reduces its bias at low bit-width
[Anon2025-STE-ZerothOrder]. A fourth line replaces the uniform quantizer with a
non-uniform one; a k-means codebook improves low-bit quantization-aware training by
placing levels where the weight mass is [Maskey2026-1BitWonder].

A final line moves beyond the STE for fine-tuning. PV-Tuning shows that the STE is not the best choice for fine-tuning at very low
bit-widths. It replaces it with a coordinate descent method that alternates between
updating the discrete codes and the continuous parameters, and produces the first
Pareto-optimal 2-bit Llama-2 [Malinovskii2024-PVTuning]. LC-QAT makes vector-quantized training
differentiable by parameterizing each codeword as a linear map of a discrete vector,
which avoids the codebook lookup in the training forward pass [Wang2026-LCQAT].

## 6.4 Distillation

Distillation from a full-precision teacher is the most common way to close the last
accuracy gap. FBI-LLM trains a binary model from scratch with an autoregressive
distillation loss and finds that a pretrained initialization is not required
[Ma2024-FBILLM]; Bi-Mamba does the same for state-space models [Tang2024-BiMamba].
BitDistiller pairs quantization-aware training with a confidence-aware
Kullback-Leibler objective in a self-distillation loop for sub-four-bit weights
[Du2024-BitDistiller]; token-scaled logit distillation was the first method to bring
ternary quantization-aware training of large generative models to within one perplexity
point of the teacher [Kim2023-TSLD]. BitNet Distillation adds SubLN, a short
continued-pretraining phase, and combined logit-and-attention distillation to convert a
full-precision LLM into a 1.58-bit task model [Wu2025-BitNetDistillation]. LBLLM works in three stages: initialization by post-training quantization, layer-by-layer
distillation of the weights, and finally learning of the activation scales
[Song2026-LBLLM].

## 6.5 Post-training routes toward one bit

The post-training-quantization branch, 33 works on the training-paradigm axis of
Section 4.2, approaches one bit without gradient updates. The techniques cluster into a few families. The first is salient-
weight handling with binary residual approximation, as in the roughly 1.08 headline
bits of BiLLM [Huang2024-BiLLM] and the partial binarization of PB-LLM
[Shang2023-PBLLM]. The second is alternating refinement of the binarization parameters,
as in ARB-LLM, which was the first binary post-training method to beat a half-precision
model of equal size [Li2024-ARBLLM]. The third is ternary-specific quantizers with
iterative grid fitting and column reordering [Yan2025-PT2LLM], [Xiao2025-PTQTP]. The
fourth is explicit outlier handling, whether by index coding at a 0.3-bit overhead
[Li2025-ICQuant] or by learned distribution transforms [Ye2025-DBellQuant],
[Zhao2026-BWLA]. The fifth is to align model outputs in a way that corrects two problems of simple output
matching at one bit: errors that build up across layers and uneven distortion of the
representation space [Hoang2025-OutputAlign1bit]. A
sixth attacks the average bit count or its overhead directly. Squeeze10-LLM stores about 80% of weights at one bit and the rest at four, an average of
1.6 bits. It reports raising the mean of six zero-shot tasks from 43% to 56% compared with
earlier sub-two-bit post-training methods [Zhu2025-Squeeze10]. MemeBQ lets groups of
similar rows share one flag bitmap and reports half the extra bitmap storage at similar
accuracy [Wang2026-MemeBQ]. LUQ mixes one-bit and four-bit layers in multimodal models
according to activation entropy. It reports 40% and 31% less memory than four-bit
LLaVA-1.5 and Qwen2.5-VL, with under 10% degradation on one benchmark [Bhatnagar2025-LUQ]. Not every model tolerates these
settings: a study of openPangu on Ascend processors found its two-bit and binary
configurations unreliable under the flows tested [Shi2026-OpenPangu].

## 6.6 Scaling laws at one bit

Whether native 1.58-bit models genuinely match full precision, or only appear to do so
under limited training-token budgets, is the central empirical dispute in the field.
Precision-aware scaling laws treat low-precision training as a reduction in the effective
number of parameters. They predict that the loss from post-training quantization grows
with pre-training data, so that at some point more data harms a model that will be
quantized [Kumar2024-ScalingLawsPrecision]. A study of more than 1,500 checkpoints reaches
a compatible conclusion: the loss caused by quantization grows with the number of training
tokens, and projections to models trained on 100 trillion tokens are pessimistic for
low-bit quantization [Ouyang2024-QiDScaling]. On the other side, the native ternary suites report that TriLMs overtake quantized and
full-precision models of the same size in bits beyond about 1B parameters
[Kaushal2024-Spectra], [Vaidhya2025-Spectra11]. ParetoQ, which studies 1-bit to 4-bit
training in one framework, finds a change in learning behavior between two and three bits,
and finds that ternary, two-bit, and three-bit models trade size for accuracy better than
four-bit and binary ones [Liu2025-ParetoQ]. The two sides can be partly reconciled,
because they measure different things: one quantizes a fixed model after training, and the
other trains under the constraint. In practice, what matters is where one approach
overtakes the other, not whether it does. Theory is beginning to bear on this: a kernel-limit
analysis proves a scaling law for 1-bit networks [Daliri2024-Theory1bit], and
precision-expressivity trade-offs are being formalized for quantized transformers
[Anon2026-EveryBitCounts], [Anon2026-ExpressivePowerWQ].

## 6.7 Training stability and smoothness

Apart from the loss value, heavily quantized models lose smoothness. The number of
plausible next tokens at each step falls quickly, which narrows the choices during
decoding and harms generation quality in a way that perplexity does not capture. A smoothness-preserving term added to either post-training
quantization or quantization-aware training recovers additional accuracy
[Xu2026-FittingNotEnough]. Tequila identifies a problem it calls deadzone trapping: some ternary weights become stuck
between the {-1,0} or {0,+1} levels and receive only noisy gradients. It reuses these
weights as dynamic biases so that they receive a useful signal, at almost no extra
inference cost [Huang2025-Tequila]. HGF stabilizes 1.58-bit
training with a per-layer gated low-rank correction [Anon2026-HGF]. These are early
steps toward the training stability that a native 1-bit model an order of magnitude
larger than today's 2B, 4T-token ceiling would require (Section 11).
