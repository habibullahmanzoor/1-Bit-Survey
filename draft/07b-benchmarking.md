# 8. Performance and Benchmarking

## 8.1 The comparison problem

Results in this literature are hard to compare. Papers use different evaluation software
and versions, prompt formats, numbers of examples, and perplexity datasets (WikiText-2 or
C4 validation). Efficiency results also differ in hardware, thread count, kernel, and
baseline, for example FP16 or INT8, and a general framework or a custom kernel. The
reported number of bits per weight does not always include the same things (Section 2.1). We therefore report each claim in
the terms the source used, group claims by what is actually comparable, and flag cases
in which a direct comparison is not sound. Table 1 classifies every work on the taxonomy;
Table 2 collects the headline figures on common axes; and our own independent
measurements are in Section 10.

## 8.2 Perplexity and the parity claim

The central claim of the native line is parity with a full-precision model of equal size
and training-token budget. BitNet b1.58 reports parity from about 3B parameters. At 3B, its WikiText-2 and C4
perplexity and its zero-shot average match a reproduced FP16 LLaMA trained on the same
100B RedPajama tokens, and the gap to FP16 shrinks as size grows to 7B
[Ma2024-BitNetB158], [Wang2024-BitNetA48]. The Spectra
suites make the stronger claim that a ternary model can match a full-precision model of
equal parameter count: TriLM 3.9B matches FloatLM 3.9B across their benchmark set,
despite a higher perplexity and a size 5.9 times smaller in bits [Kaushal2024-Spectra].
Spectra 1.1 extends this to 1.2T tokens and finds that ternary models gain more from
data than from parameters [Vaidhya2025-Spectra11]. Using the released checkpoints, our seven-task comparison reproduces the published
averages but does not find parity under a 1-point margin. The ternary shortfall exceeds
the margin at 1.1, 1.5, and 2.4B, and the result is inconclusive at 3.9B, where the gap is
0.60 points (Section 10.3). There is also counter-evidence (Section 6.6): the loss from
post-training quantization grows with the number of training tokens. These parity results,
all obtained with four trillion tokens or fewer, may therefore not hold at larger budgets
[Kumar2024-ScalingLawsPrecision], [Ouyang2024-QiDScaling].

Post-training methods are usually compared by perplexity, and progress has been clear.
BiLLM reached 8.41 on LLaMA2-70B at a headline figure of about 1.08 bits
[Huang2024-BiLLM]. DB-LLM reduced two-bit perplexity from 9.64 to 7.23 [Chen2024-DBLLM]. A
variant of ARB-LLM that uses rotation and column bitmaps was the first binary
post-training method to beat a half-precision model of the same size [Li2024-ARBLLM].
PTQTP and PT2-LLM now produce ternary models without training whose accuracy is close to
that of 1.58-bit quantization-aware training, in about an hour instead of 10 to 14
GPU-days [Xiao2025-PTQTP], [Yan2025-PT2LLM].

## 8.3 Downstream benchmarks

The usual zero-shot set is ARC-Easy, ARC-Challenge, HellaSwag, WinoGrande, PIQA,
OpenBookQA, and BoolQ, run with a standard evaluation tool and averaged. Papers on native
training report this set, while post-training papers more often report perplexity and a
few of these tasks. For instruction-tuned models at the 2B scale, MMLU, GSM8K, and
HumanEval+ are added. The BitNet b1.58 2B4T report gives an average of 54.19, against 55.23 for a full-precision
Qwen2.5-1.5B, over a mix of zero-shot and few-shot benchmarks that includes five-shot MMLU
and four-shot GSM8K. The 1-bit model is ahead on GSM8K (58.38 against 56.79, the same
direction as our five-shot run in Section 10.3) and ARC-Challenge (49.91), and behind on
MMLU (53.17 against 60.25, again the same direction as our zero-shot run)
[Ma2025-BitNet2B4T]. A second table in the same report compares against four-bit GPTQ
[Frantar2023-GPTQ] and AWQ [Lin2023-AWQ] builds of Qwen2.5-1.5B over its own benchmark
list, with averages of 55.01 for BitNet, 52.15 for GPTQ, and 51.17 for AWQ
[Ma2025-BitNet2B4T]. ParetoQ is the most useful single reference point. Across 1-bit to 4-bit
quantization-aware training, it finds that ternary, two-bit, and three-bit models trade
size for accuracy better than both four-bit and binary ones. It also finds a sharp change
between two and three bits, below which the learned weights are reorganized, and reports
that a 600M ternary model beats the best earlier 3B ternary model [Liu2025-ParetoQ].

## 8.4 Reasoning and generation quality

Two findings from 2025 and 2026 complicate the downstream picture. First, heavy quantization reduces output smoothness, meaning the number of plausible next
tokens at each step. This is separate from perplexity and harms generation quality; adding
a term that preserves smoothness recovers accuracy in both post-training quantization and
quantization-aware training [Xu2026-FittingNotEnough]. Second, two-bit reasoning models
often fail not because they lose the answer but because they do not commit to it. This
makes their reasoning much longer and cancels the per-token speed gain. Planning with a
small FP16 component and breaking repetitive loops recover most of the gap
[Alimaskina2026-ExtremeReasoning]. Whether native 1.58-bit training suffers the
same pathologies as post-hoc two-bit quantization is an open question.

## 8.5 Efficiency

Efficiency is where the numbers are largest and least standardized. On memory, BitNet b1.58 2B4T needs 0.4 GB without the embedding, against 2.6 GB for an
FP16 model of similar size [Ma2025-BitNet2B4T], and a TriLM is about six times smaller in
bits than an FP16 model with the same parameter count [Kaushal2024-Spectra]. On latency,
the same report gives 29 ms for CPU decoding against 65 ms. On GPU, BitNet b1.58 at 3B is
2.71 times faster than FP16 LLaMA, rising to 4.1 times at 70B as the linear layers take a
larger share of the work [Ma2024-BitNetB158]. On throughput, BitNet b1.58 70B supports
about eleven times the batch size and about 8.9 times the throughput of FP16 LLaMA 70B on
two A100 GPUs [Ma2024-BitNetB158]. On energy, matrix multiplication alone uses about 71
times less on a 7-nanometre process, and decoding with the 2B model uses 0.028 J, against
0.186 J to 0.649 J for full-precision models [Ma2024-BitNetB158], [Ma2025-BitNet2B4T]. At
the kernel level, bitnet.cpp reports speedups over FP16 of 2.37 to 6.17 times on x86 and
1.37 to 5.07 times on ARM, energy reductions of 72% to 82% and 55% to 70%, and a 100B
model running at reading speed on one CPU [Wang2024-1bitAIInfra], [Wang2025-BitNetCPP].
Our own test of the 2B model on an x86 laptop gives a decode speedup over FP16 of 2.2 to
2.4 times, at or just below the low end of that range (Section 10.4). On GPUs, the TriRun
kernel of Spectra 1.1 gives a 4.9-times end-to-end speedup for a 70B model on one L40S,
and up to about seven to eight times on the ternary linear layers of 70B to 405B models at
batch sizes of 16 to 32 [Vaidhya2025-Spectra11]. LittleBit reports an 11.6-times inference
speedup over FP16 at 0.1 bits per weight, with Llama2-13B compressed below 0.9 GB
[Lee2025-LittleBit].

## 8.6 A common-axis comparison

Table 2 lists the field on one set of columns: representation, weight and activation
setting, nominal bits per weight and, where a source gives it, stored bits (Section 3.3),
the main accuracy result in the source's own terms, and the main efficiency claim. Each
row also shows its evidence basis, that is, the venue and whether the result has an
independent check (Section 3.3). All numbers
are author-reported; Section 10 substitutes independent measurements for a subset.

Placing the numbers side by side shows three things. First, a nominal bit-width can
understate storage by a wide margin. The figure of about 1.08 bits quoted for BiLLM, and
for the matching ARB-LLM setting, counts only the codes. When group scales and bitmaps are
included, the stored bits per weight are about 2.88 for BiLLM, 2.51 for ARB-LLM (its
rotation-and-column variant), and 4.13 for STBLLM [Chong2026-NanoQuant]. Native ternary has its own gap: 1.58 bits is its
information content, whereas a stored ternary weight takes 2.00 bits in the I2_S and TQ2
packings, 1.6 in TQ1, and 1.25 only in a structured-sparsity scheme that constrains the
weights themselves. Fig. [fig:effbits] shows nominal and stored values separately.
Neither is a model footprint, which also depends on what stays in higher precision
(Section 10.4). Second, "1-bit post-training quantization" and "native ternary" do not operate at the same
point. Post-training methods that claim about one bit almost always keep something in
higher precision: important columns (PTQ1.61 at 1.61, PB-LLM at 1.70), an extra residual
branch (RaBiT at a nominal two bits and an effective 2.02), or higher-precision
activations (DBellQuant and BWLA at A6). True one-bit weights and activations have been
shown only with native training, and only below about 1B parameters [Panferov2025-QuEST]. Third, the strongest claim across methods is relative, not absolute. ParetoQ is again the
reference: ternary, two-bit, and three-bit models trade size for accuracy better than
four-bit and binary ones [Liu2025-ParetoQ]. Most results from 2025 and 2026 aim to reach
similar accuracy at lower cost rather than higher accuracy. For example, CAT-Q reaches
accuracy comparable to BitNet v2 by post-training quantization with 100,000 times fewer
tokens [Wang2026-CATQ], HESTIA matches 100B-token native training with 10B tokens
[Wang2026-HESTIA], and LC-QAT matches quantization-aware training with 1% to 10% of the
data [Wang2026-LCQAT].

Splitting Table 2 by evidence basis (Section 3.3) shows that the central claims do not
rest on the weakest sources. Thirty-eight of the 57 rows are corroborated, meaning peer
reviewed or independently checked. All the sources behind the parity claim are among them:
BitNet b1.58, BitNet b1.58 2B4T, both Spectra suites, and ParetoQ. Spectra, ParetoQ, and
the original BitNet b1.58 support one another, and the first Spectra study appeared at
ICLR and ParetoQ at NeurIPS. Section 10 re-runs the released BitNet b1.58 2B4T checkpoint
and compares Spectra's TriLM and FloatLM models at four sizes. These comparisons do not
find parity under a 1-point margin on a seven-task mean: the shortfall exceeds the margin
from 1.1 to 2.4B and is inconclusive at 3.9B. A corroborated source therefore does not
mean that each of its claims is confirmed. Our test covers sizes up to 3.9B; whether
parity holds at the largest scales is a separate, open question (Section 11.1). The other 19 rows are single preprints that have not been reproduced. They include six
works built directly on BitNet (BitNet a4.8, BitNet v2, Q-Sparse, Sparse-BitNet, BitNet
Distillation, and BitVLA), twelve other method and analysis results (among them PTQTP,
Tequila, HESTIA, DBellQuant, and BitCPM4), and the bitnet.cpp infrastructure report. The
last moved into this group when we found that its reference runtime, as built, does not
compute this model correctly (Section 10). As stated in Section 3.3, any statement here
that rests only on such preprints is marked.

## 8.7 Summary of the benchmarking evidence

The evidence supports three statements. First, native ternary training is reported to
match full precision on standard benchmarks at up to about 7B parameters and 4T tokens,
and the largest of these figures come only from the authors. In our re-run of the Spectra
models at 1.1 to 3.9B, the ternary shortfall exceeds a 1-point margin at three sizes and
is inconclusive at the largest (Section 10.3). Parity at the largest scales is untested
and disputed. Second, post-training methods have closed most of the accuracy gap to
1.58-bit quantization-aware training at a fraction of the cost, but only down to the
equivalent of two bits; true one-bit post-training quantization still lags. Third, the efficiency gains on CPU are large compared with FP16, although in our test they
did not extend to a comparison with 4-bit builds. Gains on GPUs and custom chips come from
kernels and simulators rather than deployed systems. Section 10 tests a limited set of the
CPU claims on one machine.
