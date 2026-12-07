# 11. Challenges and Open Problems

Each of the following is stated as a gap that could be closed, not as a wish list.

## 11.1 The capacity ceiling and its dependence on the token budget

The first open problem is whether the parity of BitNet b1.58 with full precision still
holds at much larger scales and token budgets, or is specific to the range of two to four
trillion tokens in which it has been measured. The two bodies of evidence point in
opposite directions, although they measure different things (Section 6.6). Precision-aware
scaling laws and the study of quantization-induced degradation concern post-training
quantization of a fixed model. They find that the loss grows with training tokens, and
project that a model trained on 20 to 100 trillion tokens and then quantized to low bits
would fall further and further behind its FP16 version [Kumar2024-ScalingLawsPrecision],
[Ouyang2024-QiDScaling]. These findings are a reason to test whether native ternary
training suffers in the same way at very large token counts; they do not show that it
will. The native
ternary suites and ParetoQ report the opposite trend
within their range: ternary improves on a bits-for-bits basis as data scales, and a
600M ParetoQ ternary model beats a 3B prior-state-of-the-art ternary model
[Kaushal2024-Spectra], [Vaidhya2025-Spectra11], [Liu2025-ParetoQ]. In our matched re-run of Spectra's released models (Section 10.3), parity is not found
under a 1-point margin at 1.1 to 3.9B parameters and 300B tokens: the ternary shortfall
exceeds the margin at three sizes and is inconclusive at 3.9B. The gap is smallest at the
largest size, but one training run per size does not establish a trend, and all these
models are well within the range already studied. The two sides have not been reconciled
because no native 1-bit model has been trained with both a very large parameter count and
a very large token count. This is the most important missing experiment in the field. It
is expensive, but not out of reach.

## 11.2 Training stability at frontier scale

The second open problem is whether native 1.58-bit pre-training becomes unstable, with
loss spikes or divergence, once the model is much larger than today's and the token
budget grows with it, and whether the current mitigations only delay that instability.
The largest reported native run uses 4T tokens at 2B parameters [Ma2025-BitNet2B4T], so
every claim about stability comes from that scale or below. A native model with 20B or
200B parameters trained on tens of trillions of tokens has not been attempted. Continual quantization-aware training already reports loss spikes at the switch from full
precision to 1.58 bits, with partial remedies: keeping the optimizer state and increasing
quantization gradually [Nielsen2025-ContinualQAT], [Tu2025-Rethink1bitOpt]. Tequila's
analysis of deadzone trapping and HGF's gated low-rank correction address related
instabilities [Huang2025-Tequila], [Anon2026-HGF]. It is not known whether these remedies
together would keep a run ten times larger stable.

## 11.3 The activation-precision floor

The third open problem is whether four bits is the practical floor for activations
alongside roughly one-bit weights, or whether rotation together with sparsification can
reach two-bit activations. Native four-bit activations (A4) have been achieved by hybrid quantization with
sparsification [Wang2024-BitNetA48] and by an online Hadamard transform
[Wang2025-BitNetV2]. Post-training quantization mostly reaches A6 [Zhao2026-BWLA],
[Ye2025-DBellQuant]; one report of A4 using rotation [Zhao2026-TWLA] has not been
independently reproduced. QuEST shows one-bit weights and activations, but only below 1B
parameters [Panferov2025-QuEST]. Nobody has demonstrated W1.58A2 at multi-billion scale with
acceptable accuracy. Given that activation traffic now dominates once weights occupy
roughly one bit, this is where the next efficiency step must come from.

## 11.4 A theory of straight-through training

The fourth open problem is the absence of a general convergence theory for
straight-through training of 1-bit Transformers; only special cases are understood. CAGE
proves convergence for its curvature-corrected estimator in the smooth non-convex
setting [Tabesh2025-CAGE]; a kernel-limit analysis proves a scaling law for 1-bit
networks as width grows [Daliri2024-Theory1bit]; and precision-expressivity trade-offs
are being formalized [Anon2026-EveryBitCounts], [Anon2026-ExpressivePowerWQ]. What is
missing is an account that connects the estimator bias to the observed instabilities and
predicts which schedules and estimators avoid them.

## 11.5 Hardware co-design

The fifth open problem is that no commercial processor offers a ternary
matrix-multiplication instruction, and only five works in the corpus design the algorithm,
kernel, and hardware together [Ma2024-BitNetB158], [Ma2025-BitNet2B4T],
[Zhu2024-MatmulFree], [Zhang2026-SparseBitNet], [Ji2024-BMTBAT]. The accelerator
literature on lookup-table ASICs, compute-in-ROM, processing-in-memory, and edge FPGAs
[Shan2025-Platinum], [Guan2026-TOM], [Malekar2025-PIMLLM], [Qiao2025-TeLLMev2],
[Lin2026-VitaLLM], [Zhang2025-PDSwap] reports simulator and single-chip results. No one has built an add-and-subtract matrix-multiplication unit with a matching memory
layout and a small instruction-set extension, designed together with the training method
and sparsity pattern. It is untested whether such hardware would change the efficiency
comparison with general-purpose processors. Our re-evaluation (Section 10.4) cannot answer
this. On one ordinary CPU, the released ternary file showed no advantage in decode speed
or file size over 4-bit builds of a smaller model, but we did not isolate the effect of
the arithmetic path, and changing only the format of the file's 16-bit embedding altered
both results. Sparse-BitNet finds that ternary models tolerate structured sparsity much
better than full-precision models [Zhang2026-SparseBitNet], which suggests that hardware
design should target sparse rather than dense ternary models.

## 11.6 Reasoning, generation quality, and smoothness

The sixth open problem concerns generation quality. Heavy quantization reduces output
smoothness, that is, the variety of plausible next tokens, in a way that perplexity does
not capture [Xu2026-FittingNotEnough]. Two-bit reasoning models also fail by not
committing to an answer, which makes their output much longer
[Alimaskina2026-ExtremeReasoning]. It is open whether native 1.58-bit training has the
same problems as two-bit post-training quantization, and whether methods that preserve
smoothness solve them at scale.

## 11.7 Robustness, safety, and security

The seventh open problem is that the robustness and security of ternary models are
under-studied. GenBFA shows that three bit-flips can collapse a quantized
billion-parameter LLM [Das2024-GenBFA]; MatMul-free LM is reported as more robust to
word-level adversarial attacks than a standard Transformer, with a mixed picture at the
character level [Fan2024-ResilientEfficient]; and the
fault tolerance of compute-in-memory ternary LLMs is beginning to be studied. It is not known whether ternary weights are generally more or less fragile than FP16 under
bit-flips, adversarial inputs, backdoors, and membership inference attacks. Because these
models are meant to run on phones and in secure enclaves, the question is urgent.

## 11.8 Sub-1.58-bit and alternative representations

The eighth open problem is whether a representation past ternary is the better place to
push. Structural binarization below one bit [Dong2024-STBLLM], latent factorization to
about 0.1 bits [Lee2025-LittleBit], 1.25-bit regularized sparsity [Huang2026-Sherry], and
complex $\{\pm 1, \pm i\}$ codebooks [Wang2025-iFairy], [Wang2025-Fairy2i] all push past
1.58 bits. Whether any of these is a better operating point than ternary, once kernel
and hardware support is accounted for, is unresolved.

## 11.9 Evaluation and contamination

The ninth open problem is that the field lacks a standard evaluation harness and a
contamination control of its own. Native 1-bit models are small and heavily fine-tuned,
which raises the risk of benchmark contamination; different papers use different harness
versions, prompt formats, and few-shot counts (Section 8). A shared, versioned evaluation
protocol for 1-bit LLMs would make the literature comparable.
