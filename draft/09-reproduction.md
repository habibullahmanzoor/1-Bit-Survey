# 10. Independent Re-Evaluation

## 10.1 Rationale and scope

Almost all the efficiency figures that motivate this approach are reported by the authors
themselves, and we know of little independent checking. Examples are the 0.4 GB, 29 ms,
and 0.028 J reported for BitNet b1.58 2B4T [web-bitnet2b4tCard] and the bitnet.cpp
speedups of 2.37 to 6.17 times [Wang2024-1bitAIInfra], all measured against a
half-precision baseline. This section re-measures a small, clearly defined set of these
claims on ordinary hardware, and adds the 8-bit and 4-bit baselines that users would
actually compare against. It verifies published claims; it does not train models or ablate methods. We do not
measure energy, so the published energy figures are neither confirmed nor questioned
here.

## 10.2 Setup

Fig. [fig:evaldesign] summarizes the design.

For Arm A (the accuracy arm), we use EleutherAI's lm-evaluation-harness at commit
`b954108` (pinned 4 September 2026) [web-lmEval], on a laptop RTX 4080 with 12 GB of memory shared
with other workloads, with the batch size capped so that memory use stays within budget.
The matched comparisons use the Spectra suite [Kaushal2024-Spectra] at 1.1, 1.5, 2.4,
and 3.9 billion parameters. At each size we run three base models with the same tokenizer and the same 300 billion
training tokens. FloatLM is trained in FP16, and TriLM is trained with ternary weights
from scratch. The 4-bit QuantLM is a GPTQ [Frantar2023-GPTQ] quantization of the FloatLM
of that size, with a group size of 128 and about 4.25 stored bits per quantized weight;
its embedding, output head, and activations are not quantized. The suite labels its 2.4B
4-bit repository 2.3B, but its architecture matches that of the other two 2.4B models.
Models are matched by parameter count, so the ternary and 4-bit models of one size do not
use the same number of bits.

Two further comparisons are less controlled. The first compares BitNet b1.58 2B4T
[Ma2025-BitNet2B4T], with about 2.4 billion parameters in total and 2.0 billion outside
the token embedding, with Qwen2.5-1.5B-Instruct, with about 1.5 billion. Qwen is one of
the full-precision models used for comparison in the BitNet report. The two differ in
parameter count, architecture, tokenizer, and training data, so the difference between
them is **not an effect of the weight format**. The second compares Qwen2.5-1.5B-Instruct
in bf16 with a 4-bit (nf4) quantization of the same weights [Dettmers2023-QLoRA]. We also ran
Falcon3-1B-Instruct in bf16 and 1.58-bit form. The 1.58-bit checkpoint is listed as a
quantized derivative of the full-precision model, and its card points to a recipe for
fine-tuning existing models to 1.58 bits [web-falcon3Card], so we report it as one
conversion and use it in no argument about native ternary training or model scale.
Instruction-tuned models are evaluated without a chat template, as the harness default;
the tables abbreviate Qwen2.5-1.5B-Instruct to Qwen2.5-1.5B.

The tasks are a seven-task zero-shot suite (ARC-Easy, ARC-Challenge, HellaSwag,
WinoGrande, PIQA, OpenBookQA, and BoolQ), plus WikiText-2 word perplexity and MMLU at
zero shot. Our primary score is the simple average of the seven tasks. It uses the length-normalized
accuracy `acc_norm` where the evaluation tool reports it, and plain accuracy `acc` for
WinoGrande and BoolQ, which is the choice made for each task in the BitNet b1.58 2B4T
report [Ma2025-BitNet2B4T]. We also report the average using `acc` for every task. To
check our setup, we compare the average of six tasks (without OpenBookQA) with the
published Spectra averages, and treat agreement within 0.5 points as a successful
reproduction.

For a difference between two models, we resample evaluation items within each task,
using the same items for both models, and average the seven task differences (10,000
paired bootstrap resamples). We set a parity margin of 1.0 point on the seven-task mean.
Two models are *equivalent* if the 90% interval of their difference lies entirely within
plus or minus 1.0 point, which corresponds to two one-sided tests at the 5% level. The
shortfall is *beyond the margin* if the whole interval lies below minus 1.0. Otherwise the
result is *inconclusive*; for the Spectra comparisons, no interval lay entirely above plus
1.0. A difference that is simply not significantly different from zero is not counted as
parity. The margin was **not chosen blind**: when we fixed this
plan we had already seen our own 2.4B FP16 and ternary runs and the published Spectra
averages, though no other run in the matched comparisons. We therefore also say where
margins of 0.5 or 2.0 points would change the reading. The intervals cover the sampling
of test items only. Each size has one trained model per format, so they say nothing
about variation between training runs, and we apply no correction for multiple
comparisons. Each model is run once. We repeated HellaSwag for BitNet, both Qwen forms,
both Falcon3 forms, and the 2.4B FP16 and ternary Spectra models; every repeat matched
exactly except the plain accuracy of the nf4 model, which moved by 0.01 points. We did
not repeat it for the other Spectra models.

We run MMLU without examples (zero shot), not with the five used on the model card.
BitNet's Hugging Face implementation recompiles for every new input shape, and the 57 MMLU
subjects each have a different five-shot length, which makes it very slow. Zero shot keeps
the shape fixed. GSM8K is also measured (Section 10.3), but under different conditions: it
requires multi-step text generation and the model's chat template, so we use five
examples, apply the template, and generate up to 256 tokens. Its results cannot be
compared with those of the tasks above, which use no template and score fixed answers. A build note: on Windows, that native layer only compiles at
all with a Triton build matching the installed PyTorch; without it it runs eagerly and
even the zero-shot suite is several times slower.

For Arm B (the efficiency arm), we build the reference bitnet.cpp runtime from source and
run every model with that one program. Its I2_S ternary kernel runs the BitNet checkpoint.
The llama.cpp code it is built on runs the Qwen2.5-1.5B baselines at seven quantization
levels: FP16, Q8_0, two lower-bit builds (Q3_K_M and Q2_K), and three 4-bit formats (Q4_0,
Q4_K_S, and Q4_K_M). The last is the k-quant format [web-llamacppKQuants] commonly used by
default for local inference. The Qwen FP16,
`Q8_0`, and `Q4_K_M` files are the ones published in Qwen's GGUF repository
[web-qwen25ggufCard]; we built `Q4_0`, `Q4_K_S`, `Q3_K_M`, and `Q2_K` from that FP16 file with
`llama-quantize`. We also time a BitNet file in which we re-encoded only the token
embedding (Section 10.4). The FP16 file is not an exact copy of the BF16 checkpoint used in the accuracy tests.
Several attention, feed-forward, and normalization weights are rescaled. Loading its
weights into transformers changes the model's output probabilities but not its accuracy on
our tasks (Section 10.3), so we score it as a separate file. The 4-bit comparison is on this
one x86 machine only; a GPU, a second CPU, and quantizers outside the GGUF family such as
AWQ [Lin2023-AWQ] or GPTQ [Frantar2023-GPTQ] would each be needed to generalize it further. Every measurement shares a
runtime, a machine, and a harness. The machine is an Intel Core i9-14900HX laptop, eight performance cores
and sixteen efficiency cores, on AC power. Throughput comes from the
bundled `llama-bench`: prefill of 512 tokens and decode of 128, at four and eight
threads, five repeats per run. The process is fixed to one logical processor on each of four or eight performance cores
and run at high priority. A run starts only when the laptop is on mains power, the battery
has finished charging, and processor load is at most 15%. Every file and thread count is
run in five rounds, each in a new random order, and we report the median and the range
across rounds. These controls were added after two
rounds under default scheduling proved unrepeatable (Section 10.4). Memory is measured
separately during an eight-thread decode of 256 tokens, with and without memory-mapped
loading, three repeats each, polling the process's working set and private bytes every
100 ms.

Three notes on getting the runtime to work. First, it cannot be built as a shared library with this compiler, because the core library
refers to an I2_S function that exists only in the CPU module; a static build solves this.
Second, it uses the SiLU activation in the BitNet feed-forward layers, whereas BitNet
b1.58 2B4T uses a gated squared-ReLU, so we changed this and rebuilt (Section 10.3);
throughput is the same either way. And the TL2
lookup-table kernel, which the project lists as supported for this checkpoint on x86, did
not build at the commit we use. With TL2 enabled and its kernel code generated, linking
fails: the CPU backend calls a matrix-multiplication function that the kernel source
defines only for the Arm TL1 path. We did not write that function ourselves, so the
ternary figures are I2_S only. We built
microsoft/BitNet at commit `0b341e5`, whose `3rdparty/llama.cpp` submodule was at
commit `390c307`; the one-line fix changes `LLM_FFN_SILU` to `LLM_FFN_RELU_SQR` in
`src/models/bitnet.cpp`.

## 10.3 Accuracy results

### Matched comparisons at four sizes

Table [tab:spectra-models] gives the twelve Spectra models. Where Spectra publishes a
six-task average for the same model [Kaushal2024-Spectra], ours is within 0.32 points of
it, inside the 0.5-point limit we set. Table [tab:acc-controlled] gives the paired
differences, Fig. [fig:controlledpairs] plots two of them against size, and Table
[tab:acc-pertask] breaks each down by task. Table [tab:spectra-tasks] gives each
model's score on each task with its standard error.

| model | seven-task, primary | seven-task, acc | six-task, ours | six-task, published | WikiText-2 ppl | MMLU |
|---|---|---|---|---|---|---|
| FloatLM 1.1B | 51.96 | 48.89 | 54.98 | 54.9 | 15.18 | 24.17 |
| TriLM 1.1B | 48.80 | 46.32 | 51.57 | 51.6 | 18.40 | 23.05 |
| QuantLM 4-bit 1.1B | 51.34 | 48.17 | 54.33 | -- | 16.15 | 24.83 |
| FloatLM 1.5B | 53.39 | 49.77 | 56.45 | 56.7 | 14.42 | 23.28 |
| TriLM 1.5B | 49.69 | 46.78 | 52.34 | 52.5 | 16.89 | 22.93 |
| QuantLM 4-bit 1.5B | 52.80 | 49.37 | 55.67 | -- | 15.21 | 23.29 |
| FloatLM 2.4B | 55.84 | 52.05 | 58.94 | 59.2 | 13.06 | 25.18 |
| TriLM 2.4B | 53.99 | 51.49 | 57.19 | 57.3 | 14.90 | 22.97 |
| QuantLM 4-bit 2.4B | 55.09 | 51.22 | 58.21 | 58.5 | 13.89 | 25.49 |
| FloatLM 3.9B | 57.61 | 54.01 | 61.08 | 61.4 | 11.98 | 25.27 |
| TriLM 3.9B | 57.01 | 53.42 | 60.47 | 60.7 | 13.17 | 22.96 |
| QuantLM 4-bit 3.9B | 57.29 | 54.10 | 60.64 | -- | 12.37 | 25.41 |
Table: {#tab:spectra-models} The matched Spectra models on our harness: seven-task zero-shot means under the primary score and under plain accuracy (*acc*), the six-task mean without OpenBookQA beside the published figure, WikiText-2 word perplexity, and zero-shot MMLU. MMLU is at or near the 25% chance level for all twelve models.

| model | ARCe | ARCc | HS | WG | PIQA | OBQA | BoolQ |
|---|---|---|---|---|---|---|---|
| FloatLM 1.1B | 54.25 (1.02) | 29.01 (1.33) | 55.16 (0.50) | 56.99 (1.39) | 72.03 (1.05) | 33.80 (2.12) | 62.45 (0.85) |
| TriLM 1.1B | 49.79 (1.03) | 26.28 (1.29) | 49.09 (0.50) | 55.80 (1.40) | 69.42 (1.07) | 32.20 (2.09) | 59.02 (0.86) |
| QuantLM 4-bit 1.1B | 53.70 (1.02) | 29.78 (1.34) | 54.82 (0.50) | 55.17 (1.40) | 71.44 (1.05) | 33.40 (2.11) | 61.10 (0.85) |
| FloatLM 1.5B | 56.61 (1.02) | 29.27 (1.33) | 57.74 (0.49) | 58.56 (1.38) | 73.61 (1.03) | 35.00 (2.14) | 62.94 (0.84) |
| TriLM 1.5B | 53.16 (1.02) | 28.33 (1.32) | 53.05 (0.50) | 55.72 (1.40) | 69.91 (1.07) | 33.80 (2.12) | 53.85 (0.87) |
| QuantLM 4-bit 1.5B | 55.18 (1.02) | 29.52 (1.33) | 56.70 (0.49) | 57.38 (1.39) | 72.58 (1.04) | 35.60 (2.14) | 62.66 (0.85) |
| FloatLM 2.4B | 60.69 (1.00) | 32.76 (1.37) | 62.73 (0.48) | 60.54 (1.37) | 75.19 (1.01) | 37.20 (2.16) | 61.74 (0.85) |
| TriLM 2.4B | 58.00 (1.01) | 30.03 (1.34) | 59.03 (0.49) | 59.75 (1.38) | 72.25 (1.04) | 34.80 (2.13) | 64.10 (0.84) |
| QuantLM 4-bit 2.4B | 59.68 (1.01) | 33.02 (1.37) | 62.12 (0.48) | 60.69 (1.37) | 74.92 (1.01) | 36.40 (2.15) | 58.81 (0.86) |
| FloatLM 3.9B | 62.92 (0.99) | 34.22 (1.39) | 66.01 (0.47) | 62.35 (1.36) | 75.46 (1.00) | 36.80 (2.16) | 65.50 (0.83) |
| TriLM 3.9B | 60.73 (1.00) | 35.24 (1.40) | 64.72 (0.48) | 61.40 (1.37) | 74.48 (1.02) | 36.20 (2.15) | 66.27 (0.83) |
| QuantLM 4-bit 3.9B | 61.28 (1.00) | 34.98 (1.39) | 65.08 (0.48) | 62.04 (1.36) | 75.24 (1.01) | 37.20 (2.16) | 65.23 (0.83) |
Table: {#tab:spectra-tasks} Per-task scores of the matched Spectra models under the primary metric (*acc_norm* where reported, *acc* for WinoGrande and BoolQ), with the standard error of each score over test items in parentheses. Paired differences between models are in Table [tab:acc-pertask].

| comparison | size | primary: difference (95% interval) | primary: 90% interval | primary: reading | acc: difference (95% interval) | acc: reading |
|---|---|---|---|---|---|---|
| ternary minus FP16 | 1.1B | -3.15 (-3.96, -2.35) | -3.83, -2.48 | beyond | -2.57 (-3.35, -1.78) | beyond |
| ternary minus FP16 | 1.5B | -3.70 (-4.52, -2.89) | -4.38, -3.01 | beyond | -3.00 (-3.80, -2.19) | beyond |
| ternary minus FP16 | 2.4B | -1.84 (-2.64, -1.05) | -2.52, -1.18 | beyond | -0.56 (-1.36, +0.22) | inconclusive |
| ternary minus FP16 | 3.9B | -0.60 (-1.36, +0.16) | -1.24, +0.04 | inconclusive | -0.59 (-1.35, +0.17) | inconclusive |
| 4-bit minus FP16 | 1.1B | -0.61 (-1.15, -0.08) | -1.06, -0.17 | inconclusive | -0.72 (-1.22, -0.20) | inconclusive |
| 4-bit minus FP16 | 1.5B | -0.59 (-1.09, -0.09) | -1.01, -0.16 | inconclusive | -0.40 (-0.90, +0.09) | equivalent |
| 4-bit minus FP16 | 2.4B | -0.74 (-1.24, -0.25) | -1.16, -0.33 | inconclusive | -0.83 (-1.34, -0.32) | inconclusive |
| 4-bit minus FP16 | 3.9B | -0.32 (-0.79, +0.15) | -0.71, +0.08 | equivalent | +0.09 (-0.38, +0.57) | equivalent |
| ternary minus 4-bit | 1.1B | -2.54 (-3.35, -1.72) | -3.21, -1.84 | beyond | -1.86 (-2.66, -1.03) | beyond |
| ternary minus 4-bit | 1.5B | -3.11 (-3.95, -2.28) | -3.81, -2.40 | beyond | -2.59 (-3.41, -1.77) | beyond |
| ternary minus 4-bit | 2.4B | -1.10 (-1.87, -0.29) | -1.75, -0.41 | inconclusive | +0.27 (-0.55, +1.09) | equivalent |
| ternary minus 4-bit | 3.9B | -0.29 (-1.07, +0.50) | -0.94, +0.37 | equivalent | -0.68 (-1.45, +0.10) | inconclusive |
Table: {#tab:acc-controlled} Paired differences in the seven-task mean between matched Spectra models, in points. A negative value means the first model scores lower. Readings use the 1.0-point margin and the 90% interval: *beyond* means the whole interval is below -1.0, *equivalent* means it lies wholly within plus or minus 1.0, and everything else is *inconclusive*.

| comparison and size | ARCe | ARCc | HS | WG | PIQA | OBQA | BoolQ |
|---|---|---|---|---|---|---|---|
| ternary minus FP16, 1.1B | -4.46 (0.81) | -2.73 (1.06) | -6.06 (0.33) | -1.18 (1.50) | -2.61 (0.76) | -1.60 (1.62) | -3.43 (0.89) |
| ternary minus FP16, 1.5B | -3.45 (0.80) | -0.94 (1.11) | -4.69 (0.32) | -2.84 (1.51) | -3.70 (0.77) | -1.20 (1.44) | -9.08 (1.19) |
| ternary minus FP16, 2.4B | -2.69 (0.79) | -2.73 (1.10) | -3.69 (0.32) | -0.79 (1.46) | -2.94 (0.71) | -2.40 (1.52) | +2.35 (1.07) |
| ternary minus FP16, 3.9B | -2.19 (0.77) | +1.02 (1.06) | -1.29 (0.30) | -0.95 (1.38) | -0.98 (0.71) | -0.60 (1.54) | +0.76 (0.97) |
| 4-bit minus FP16, 1.1B | -0.55 (0.54) | +0.77 (0.71) | -0.34 (0.21) | -1.82 (0.91) | -0.60 (0.55) | -0.40 (1.06) | -1.35 (0.65) |
| 4-bit minus FP16, 1.5B | -1.43 (0.48) | +0.26 (0.73) | -1.04 (0.21) | -1.18 (0.98) | -1.03 (0.52) | +0.60 (0.96) | -0.28 (0.47) |
| 4-bit minus FP16, 2.4B | -1.01 (0.52) | +0.26 (0.69) | -0.61 (0.20) | +0.16 (0.94) | -0.27 (0.45) | -0.80 (0.94) | -2.94 (0.66) |
| 4-bit minus FP16, 3.9B | -1.64 (0.47) | +0.77 (0.70) | -0.94 (0.19) | -0.32 (0.94) | -0.22 (0.47) | +0.40 (0.90) | -0.28 (0.49) |
| ternary minus 4-bit, 1.1B | -3.91 (0.83) | -3.50 (1.06) | -5.73 (0.34) | +0.63 (1.55) | -2.01 (0.81) | -1.20 (1.60) | -2.08 (0.94) |
| ternary minus 4-bit, 1.5B | -2.02 (0.79) | -1.19 (1.14) | -3.65 (0.33) | -1.66 (1.56) | -2.67 (0.77) | -1.80 (1.51) | -8.81 (1.22) |
| ternary minus 4-bit, 2.4B | -1.68 (0.79) | -2.99 (1.13) | -3.09 (0.32) | -0.95 (1.47) | -2.67 (0.71) | -1.60 (1.50) | +5.29 (1.15) |
| ternary minus 4-bit, 3.9B | -0.55 (0.78) | +0.26 (1.14) | -0.36 (0.30) | -0.63 (1.40) | -0.76 (0.71) | -1.00 (1.54) | +1.04 (0.97) |
Table: {#tab:acc-pertask} Per-task paired differences under the primary score, in points, with the paired standard error in parentheses.

**Ternary against FP16.** At 1.1, 1.5, and 2.4B the ternary model's shortfall is beyond
the 1.0-point margin. At 3.9B the result is inconclusive: the difference is 0.60 points,
the 95% interval includes zero, and the 90% interval reaches past minus 1.0. At that size
the two would count as equivalent under a 2.0-point margin but not under the 1.0-point
one. We therefore do not find parity under our margin at any of the four sizes, and we
find a shortfall larger than the margin at three. At 1.1 and 1.5B that shortfall also
exceeds the margin under plain accuracy.

**The metric matters at 2.4B.** On the same runs the 2.4B gap is 1.84 points under the
primary score and 0.56 under plain accuracy, which on its own is inconclusive. Per-task
differences move most on OpenBookQA (-2.40 against +1.60), ARC-Challenge (-2.73 against
-0.43), HellaSwag (-3.69 against -1.71), and ARC-Easy (-2.69 against -1.85). The
published six-task averages, 59.2 and 57.3, differ by 1.9 points, close to our six-task
difference of 1.75 under the primary score. Reporting plain accuracy alone at this one
size would therefore suggest parity that the length-normalized score does not support.

**Size.** The ternary gap is smaller at 3.9B than at each smaller size under the primary
score: by 2.55 points against 1.1B (95% interval 1.45 to 3.66), 3.10 against 1.5B (2.00
to 4.21), and 1.24 against 2.4B (0.14 to 2.32). The pattern is not a steady trend,
because the gap is larger at 1.5B than at 1.1B, and under plain accuracy the 2.4B and
3.9B gaps are the same to within 0.03 points. The ternary perplexity penalty does fall at
each step, from 21% at 1.1B to 17%, 14%, and 10% at 3.9B. Spectra's authors report that
a ternary model can match its FP16 counterpart at 3.9B, and also report a large
training-loss spike in both their 2.4B and 3.9B ternary runs [Kaushal2024-Spectra]. With
one run per size, these data are consistent with a gap that narrows as models grow, but
they do not establish a scaling law, and they do not reach beyond 3.9B or 300 billion
tokens.

**Ternary against 4-bit.** At matched parameter count, the 4-bit model keeps more of the
FP16 score at 1.1 and 1.5B, where the ternary model's deficit to it is beyond the
margin. At 2.4B the comparison is inconclusive under the primary score and equivalent
under plain accuracy, and at 3.9B it is equivalent under the primary score and
inconclusive under plain accuracy. The 4-bit models themselves trail FP16 by 0.32 to 0.74
points under the primary score, with WikiText-2 perplexity 3% to 6% higher; only at 3.9B
do they meet the equivalence criterion under that score. The published averages show the
same ordering at 2.4B, where 4-bit loses 0.7 points and ternary 1.9
[Kaushal2024-Spectra]. This is a comparison per parameter. The 4-bit model spends about
4.25 bits on each quantized weight against 1.58 nominal for ternary, so it does not
test claims about accuracy per bit, such as the size-accuracy frontier of ParetoQ
(Section 8.3). MMLU sits at or near chance for all twelve models and does not
discriminate among them.

### Less-controlled pairings

Table [tab:acc-primary] gives per-task scores for BitNet b1.58 2B4T and for
Qwen2.5-1.5B-Instruct in bf16 and nf4. Under the primary score BitNet is 1.46 points
above bf16 Qwen (95% interval 0.59 to 2.34), but this pairing mixes weight format with
model size, architecture, and training data, so we draw no conclusion about ternary
weights from it. The nf4 quantization of Qwen loses 2.37 points (95% interval 1.74 to
3.00), a shortfall beyond the margin, and 2.68 under plain accuracy. That is several
times the loss of the GPTQ models in the Spectra suite. The two cases differ in
quantizer, base model, and tuning, so neither figure is a general cost of "4-bit".

| model | ARCe | ARCc | HS | WG | PIQA | OBQA | BoolQ | primary mean | acc mean | ppl | MMLU |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BitNet b1.58 2B4T | 73.95 | 47.78 | 67.60 | 72.45 | 77.09 | 40.20 | 78.96 | 65.43 | 61.98 | 16.67 | 52.07 |
| Qwen2.5-1.5B, bf16 | 76.01 | 46.76 | 68.29 | 62.75 | 75.63 | 40.40 | 78.01 | 63.98 | 60.00 | 13.48 | 60.03 |
| Qwen2.5-1.5B, nf4 4-bit | 72.05 | 43.52 | 66.10 | 62.51 | 75.35 | 39.60 | 72.11 | 61.61 | 57.33 | 14.59 | 58.06 |
Table: {#tab:acc-primary} Per-task zero-shot scores under the primary metric (*acc_norm* where reported, *acc* for WinoGrande and BoolQ), with both seven-task means, WikiText-2 word perplexity at a 2048-token stride, and zero-shot MMLU. One run per model.

For the Falcon3 conversion, the 1.58-bit checkpoint scores 48.89 against 60.78 for the
bf16 model under the primary score (a difference of 11.89 points, 95% interval 10.93 to
12.86), with WikiText-2 perplexity 32.82 against 18.85 and MMLU at chance. This
describes that one released conversion.

### The files we timed

The efficiency arm times GGUF files, not the Hugging Face checkpoints scored above, so
we also scored the files themselves, through the same runtime that is timed. We link a small scoring program against the static build of Section 10.2. The evaluation
tool still handles tokenization, perplexity windows, and chat templates, using the same
tokenizers as the transformers runs, so only the model computation differs. An answer
scored alone, together with others, or one token at a time gives the same log-probability
to within 0.006. Loading the Qwen FP16 file's weights into transformers in 32-bit floating
point reproduces the program's scores to within 0.01 on a small test with four answers. We scored the Qwen FP16 and `Q4_K_M` files, the released BitNet file, and our
8-bit-embedding variant of it on the seven-task suite (Tables [tab:gguf-acc] and
[tab:gguf-paired]) and WikiText-2, and the `Q4_K_M` and released BitNet files also on
MMLU and GSM8K, one run per file with eight threads on the CPU.

| file | ARCe | ARCc | HS | WG | PIQA | OBQA | BoolQ | primary mean | ppl | MMLU | GSM8K flexible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B FP16 | 76.56 | 46.25 | 67.86 | 63.93 | 76.12 | 40.60 | 77.77 | 64.15 | 13.59 | -- | -- |
| Qwen2.5-1.5B `Q4_K_M` | 73.23 | 44.97 | 67.41 | 62.27 | 76.06 | 40.40 | 74.62 | 62.71 | 14.19 | 59.19 | 57.0 |
| BitNet b1.58 2B4T I2_S | 74.62 | 51.79 | 68.11 | 73.24 | 76.61 | 40.80 | 81.16 | 66.62 | 16.58 | 52.61 | 66.3 |
| BitNet I2_S, 8-bit embedding | 74.71 | 51.28 | 68.14 | 72.06 | 76.50 | 40.40 | 80.92 | 66.29 | 16.58 | -- | -- |
Table: {#tab:gguf-acc} GGUF files scored through the timed runtime: per-task zero-shot scores under the primary metric, their seven-task mean, WikiText-2 word perplexity, zero-shot MMLU, and five-shot GSM8K (flexible-extract, with chat template). One run per file.

| comparison | primary: difference (95% interval) | primary: reading | acc: difference (95% interval) | acc: reading |
|---|---|---|---|---|
| Qwen FP16 file minus Qwen BF16 | +0.18 (-0.18, +0.54) | equivalent | +0.26 (-0.09, +0.62) | equivalent |
| Qwen `Q4_K_M` file minus Qwen BF16 | -1.27 (-1.78, -0.75) | inconclusive | -1.32 (-1.85, -0.79) | inconclusive |
| BitNet I2_S file minus BitNet BF16 | +1.19 (+0.63, +1.74) | inconclusive | +0.65 (+0.10, +1.20) | inconclusive |
| BitNet I2_S file minus Qwen `Q4_K_M` file | +3.91 (+3.04, +4.80) | BitNet higher | +3.94 (+3.10, +4.82) | BitNet higher |
| BitNet 8-bit-embedding file minus BitNet I2_S file | -0.33 (-0.57, -0.10) | equivalent | -0.28 (-0.51, -0.04) | equivalent |
Table: {#tab:gguf-paired} Paired differences in the seven-task mean between timed files and between a file and its transformers counterpart, in points, with the readings defined as in Table [tab:acc-controlled] (1.0-point margin, 90% interval).

**The official FP16 file.** It matches the BF16 checkpoint on accuracy (equivalent
under the margin) even though its answer-level scores differ: across the 69,106 answer
options the median absolute difference in log-likelihood is 0.45, and the top-scoring
option differs for 3.0% of options. Part of that follows from the file's rescaled weights
(Section 10.2), and we did not isolate the rest.

**The 4-bit file.** The `Q4_K_M` file we timed scores 1.27 points below the BF16
checkpoint on the seven-task mean, which is inconclusive against the 1-point margin
(beyond a 0.5-point margin, equivalent under a 2-point one). Its WikiText-2 perplexity
is 4.4% above that of the FP16 file (14.19 against 13.59), its zero-shot MMLU is 59.19
against 60.03 for the checkpoint, and its GSM8K flexible score is 57.0 against 57.5. The
largest per-task losses are on BoolQ (3.39 points) and ARC-Easy (2.78 points). This
file is also a different quantizer from the nf4 model of the preceding subsection.

**The BitNet file.** The released I2_S file scores 1.19 points above the transformers
BF16 run on the seven-task mean (inconclusive against the margin, above a 0.5-point
one), with the largest differences on ARC-Challenge (+4.01) and BoolQ (+2.20), and 66.3
on GSM8K against 61.9. Perplexity (16.58 against 16.67) and MMLU (52.61 against 52.07)
are close. We do not know why the file scores higher; the two runs differ in
activation handling and numeric format, and the answer-level log-likelihoods
differ by a median of 1.12. The transformers figures above are therefore not a
precise measure of the accuracy of the file whose speed is reported.

**The two files side by side.** The BitNet file scores 3.91 points above the `Q4_K_M`
file on the seven-task mean (95% interval 3.04 to 4.80), a gap driven by WinoGrande
(+10.97), ARC-Challenge (+6.83), and BoolQ (+6.54), and 9.3 points ahead on GSM8K,
while `Q4_K_M` is 6.6 points ahead on MMLU and has a lower perplexity (14.19 against
16.58). The two are different models of different sizes (2.4B and 1.5B parameters)
trained on different data, so this difference is a property of the two files, not of
ternary against 4-bit weights.

**The 8-bit embedding.** Re-encoding only the BitNet file's embedding in 8 bits changes
the seven-task mean by -0.33 points (95% interval -0.57 to -0.10), within the margin,
and leaves WikiText-2 perplexity at 16.58. The largest per-task change is on WinoGrande
(-1.18). We did not run MMLU or GSM8K on this variant.

### Comparison with the BitNet b1.58 2B4T report

The report runs these seven tasks at zero shot with the same per-task choice of metric
as our primary score [Ma2025-BitNet2B4T], so its figures can be compared task by task
(Table [tab:card]). For Qwen2.5-1.5B, every task is within 0.5 points. For BitNet,
every task is within 2.2 points and five of the seven are within 1.3. Averaged over the
seven tasks, our means are 0.84 points below the report's for BitNet and 0.13 below for
Qwen. We have not traced the larger BitNet differences to a cause.

| source | ARCe | ARCc | HS | WG | PIQA | OBQA | BoolQ | mean |
|---|---|---|---|---|---|---|---|---|
| BitNet b1.58 2B4T, report | 74.79 | 49.91 | 68.44 | 71.90 | 77.09 | 41.60 | 80.18 | 66.27 |
| BitNet b1.58 2B4T, ours | 73.95 | 47.78 | 67.60 | 72.45 | 77.09 | 40.20 | 78.96 | 65.43 |
| Qwen2.5-1.5B, report | 76.01 | 46.67 | 68.28 | 62.83 | 76.12 | 40.80 | 78.04 | 64.11 |
| Qwen2.5-1.5B, ours | 76.01 | 46.76 | 68.29 | 62.75 | 75.63 | 40.40 | 78.01 | 63.98 |
Table: {#tab:card} The seven zero-shot tasks as reported for BitNet b1.58 2B4T and Qwen2.5-1.5B, beside our measurements. The seven-task means of the report's figures are our arithmetic.

The report's headline average, 54.19 for BitNet against 55.23 for Qwen, is a different
quantity. It covers 16 benchmarks with between zero and ten shots, including five-shot
MMLU, four-shot GSM8K, code generation, instruction following, and MT-bench
[Ma2025-BitNet2B4T]. We did not run that list and do not compare our means with it. On
MMLU our zero-shot figures, 52.07 for BitNet and 60.03 for Qwen, are close to the
report's five-shot figures of 53.17 and 60.25, although the protocols differ.

### GSM8K

GSM8K needs multi-step generation, so we run it separately at five shot with each
instruction-tuned model's chat template and greedy generation to 256 tokens (Table
[tab:gsm8k]); the report uses four shot, so only the direction can be compared. The two
extraction rules of the harness diverge sharply for some models, which reach a right
answer without ending in the canonical form; flexible-extract takes the last number in
the output, and we compare on it. BitNet scores 61.9 against 57.5 for our
Qwen2.5-1.5B, the same direction as the report's 58.38 against 56.79. The nf4
quantization of Qwen loses 7.8 points here, more than on the seven-task mean. The
Falcon3 conversion loses 17.0 points against its bf16 source. The 2.4B Spectra base
models sit near zero, so GSM8K says nothing about that pair, and we did not run it for
the other Spectra models.

| model | flexible-extract | strict-match |
|---|---|---|
| BitNet b1.58 2B4T | 61.9 | 59.6 |
| Qwen2.5-1.5B-Instruct, bf16 | 57.5 | 35.0 |
| Qwen2.5-1.5B-Instruct, nf4 4-bit | 49.7 | 36.8 |
| Falcon3-1B-Instruct, bf16 | 44.7 | 42.6 |
| Falcon3-1B-Instruct, 1.58-bit conversion | 27.7 | 7.4 |
|---|---|---|
| Spectra TriLM 2.4B, no template | 3.0 | 1.9 |
| Spectra FloatLM 2.4B, no template | 1.9 | 1.3 |
Table: {#tab:gsm8k} GSM8K exact-match accuracy at five shot, with generation and the chat template for the instruction-tuned models above the rule (the Spectra base models below the rule carry no template, are run template-free, and sit near zero). flexible-extract takes the last number in the output; strict-match accepts only the canonical answer line. These numbers use a different protocol from the loglikelihood suite and are not folded into any mean.

### Quantized builds in the C++ runtime

We separately checked the accuracy cost of the quantizations used in the efficiency arm,
running WikiText-2 perplexity and a HellaSwag subset (the first 1000 of 10042 items)
through the C++ runtime's own batched evaluators (`llama-perplexity`, whose HellaSwag
mode averages log-probability per ending token) so the three Qwen levels are measured
against each other under one scorer. This is a narrow check with two metrics rather than the full set of seven tasks (Table
[tab:quant-cost]). It was run before the `Q4_K_M` file was scored on the full set, as
reported above, and it is the only accuracy check of the `Q8_0` file. On these two tasks the 8-bit build costs 0.1% on
perplexity, and the 4-bit k-quant costs 4.5% on perplexity (9.25 against 8.85). On the
HellaSwag subset the observed differences were small, 0.5 points for the 8-bit build and
0.3 for the 4-bit k-quant against half precision's 65.3%, within the marginal confidence
intervals; we did not run a paired significance test, so this rules out a large accuracy
drop but not a small one.

| model | WikiText-2 ppl | HellaSwag (n=1000) |
|---|---|---|
| Qwen2.5-1.5B, FP16 | 8.85 | 65.3% |
| Qwen2.5-1.5B, Q8_0 | 8.86 | 65.8% |
| Qwen2.5-1.5B, Q4_K_M | 9.25 | 65.6% |
Table: {#tab:quant-cost} Accuracy cost of the GGUF quantizations used in the efficiency arm, scored through the C++ runtime's own batched evaluators so the three Qwen levels are measured alike: WikiText-2 perplexity and a 1000-item HellaSwag subset.

### A runtime fix needed for BitNet

The BitNet checkpoint needed a change to the runtime's source code before it produced
sensible output. When built as documented (commit `0b341e5`, `llama.cpp` submodule at
`390c307`, Section 10.2), the runtime applies a SiLU activation in the feed-forward
layers, although BitNet b1.58 2B4T uses a gated squared-ReLU, as its released
configuration states. The same problem and fix were reported on the project's issue
tracker in July 2026, before our runs [web-bitnetIssue588]. For this checkpoint the fix is a one-line change to the activation selector in the
BitNet model source, from SiLU to squared-ReLU (`LLM_FFN_SILU` to `LLM_FFN_RELU_SQR` in
`src/models/bitnet.cpp`). It is
not a safe general patch: commenters on that issue report that other released models
loaded under the same architecture name do use SiLU, so the activation has to be chosen
per model, for instance from model metadata [web-bitnetIssue588]. We did not test those
other models. Left uncorrected, WikiText-2 perplexity through the runtime is 86.9 and
HellaSwag is 38.7%, far below any working model. After changing that one line and rebuilding, token-level WikiText-2 perplexity is 12.99
and HellaSwag is 62.4%. Both agree with the transformers version of the same weights
(16.67 word-level perplexity, and HellaSwag between about 62 and 68 depending on the
metric). The throughput and memory figures in Section 10.4 are unchanged, because a
squared-ReLU costs no more than a SiLU. The released weights are therefore correct, and
the fault we traced is in the reference runtime. We did not notice it until we examined
the results closely. One user report questions the checkpoint itself, interpreting its size of 1,187,801,280
bytes as an incomplete upload with empty feed-forward weights [web-bitnetIssue608]. In
fact, the size reflects the design of the model, which uses the embedding as the output
layer and so stores no separate output matrix. Moreover, a model with zero feed-forward
weights could not reach a perplexity in the low teens with any activation. The
file used is pinned to Hugging Face revision `a1f2f1c765812aa8af3f6eda4a313707064bba15`,
SHA-256 `4221b252fdd5fd25e15847adfeb5ee88886506ba50b8a34548374492884c2162`. A separate, minor issue remains. The GGUF file lacks the `tokenizer.ggml.pre` field, so
the runtime warns the user and applies a default pre-tokenizer. We did not test its effect
directly, but the perplexity and HellaSwag scores after the activation fix are in the
expected range, which suggests the effect is small. The two runtime perplexities that can be
stated, 12.99 from llama.cpp and 16.67 from transformers (the accuracy table above), are
not directly comparable, since one is a token-level and the other a word-level figure on
different tokenizations; both are in the range the model card implies.

## 10.4 Efficiency results

Table [tab:efficiency] and Fig. [fig:efficiency] give decode and prefill throughput under
controlled placement, and Table [tab:memory] gives file sizes and memory. All sizes are in
GiB.

| file | decode, 4 threads | decode, 8 threads | prefill, 4 threads | prefill, 8 threads |
|---|---|---|---|---|
| BitNet b1.58 2B4T, I2_S | 39.6 (38.3-41.3) | 50.4 (46.8-53.1) | 214 (107-255) | 202 (172-397) |
| BitNet I2_S, 8-bit embedding | 52.0 (49.9-54.1) | 65.8 (65.1-68.0) | 167 (93-218) | 403 (248-419) |
| Qwen2.5-1.5B, Q2_K | 64.0 (58.7-65.9) | 90.8 (80.0-91.7) | 124 (120-127) | 231 (220-237) |
| Qwen2.5-1.5B, Q3_K_M | 52.4 (49.8-53.4) | 69.1 (60.5-71.9) | 119 (116-123) | 223 (223-230) |
| Qwen2.5-1.5B, Q4_0 | 52.8 (51.4-55.8) | 68.4 (61.8-71.6) | 226 (223-226) | 420 (417-433) |
| Qwen2.5-1.5B, Q4_K_S | 47.9 (45.2-48.9) | 55.2 (52.0-59.0) | 240 (231-256) | 436 (429-472) |
| Qwen2.5-1.5B, Q4_K_M | 46.2 (44.7-48.4) | 54.1 (51.7-57.3) | 215 (207-221) | 392 (375-401) |
| Qwen2.5-1.5B, Q8_0 | 32.4 (28.8-32.5) | 43.1 (38.0-44.2) | 152 (142-153) | 270 (102-277) |
| Qwen2.5-1.5B, FP16 | 16.6 (15.9-17.9) | 23.1 (21.3-23.9) | 131 (128-134) | 238 (218-248) |
Table: {#tab:efficiency} Throughput in tokens per second on one x86 laptop under controlled placement: the median of five rounds, with the minimum and maximum in parentheses. Each round value is the mean of five repeats; decode generates 128 tokens and prefill processes 512.

| file | file size | peak working set, mapped | private bytes, mapped | peak working set, not mapped | private bytes, not mapped |
|---|---|---|---|---|---|
| BitNet b1.58 2B4T, I2_S | 1.11 | 1.19 | 0.27 | 1.19 | 1.36 |
| BitNet I2_S, 8-bit embedding | 0.82 | 0.90 | 0.27 | 0.90 | 1.08 |
| Qwen2.5-1.5B, Q2_K | 0.70 | 0.70 | 0.27 | 0.76 | 0.96 |
| Qwen2.5-1.5B, Q3_K_M | 0.86 | 1.07 | 0.50 | 0.93 | 1.12 |
| Qwen2.5-1.5B, Q4_0 | 0.99 | 1.62 | 0.95 | 1.06 | 1.25 |
| Qwen2.5-1.5B, Q4_K_S | 1.00 | 1.60 | 0.93 | 1.06 | 1.26 |
| Qwen2.5-1.5B, Q4_K_M | 1.04 | 1.57 | 0.85 | 1.11 | 1.30 |
| Qwen2.5-1.5B, Q8_0 | 1.76 | 1.60 | 0.27 | 1.83 | 2.03 |
| Qwen2.5-1.5B, FP16 | 3.32 | 2.95 | 0.27 | 3.38 | 3.58 |
Table: {#tab:memory} File size and process memory in GiB during an eight-thread decode run, with memory-mapped loading (the default) and without it: peak working set and peak private bytes, median of three repeats, which agreed to the precision shown.

**Against half precision.** The ternary file decodes 2.4 times as fast as the FP16 build
at four threads and 2.2 times at eight, close to the roughly 2.2-times ratio implied by
the model card's latency figures. The 2.37-to-6.17-times bitnet.cpp speedups quoted
elsewhere [Wang2024-1bitAIInfra] are measured at 3B parameters and above; this 2B point
is at or just below the lower end. Its peak working set is smaller by 2.5 times with
mapped loading and 2.8 times without. The card's 0.4 GB against 2.6 GB, a 6.5-times
advantage, counts non-embedding weights only, not what the running process holds.

**Against 4-bit, the file as released.** The ternary file has no decode-speed advantage
over the three 4-bit builds. At four threads its range lies below all three. At eight it
lies below `Q4_0` and overlaps `Q4_K_S` and `Q4_K_M`. It is also the larger file, 1.11
against 0.99 to 1.04 GiB. Its prefill figures vary too much between rounds, by more than
a factor of two, to rank. It does decode faster than the `Q8_0` build at both thread
counts.

**Memory depends on how the file is loaded.** With mapped loading the ternary run's peak
working set is 24% to 27% below those of the three 4-bit builds. Without mapping the order
reverses: 1.19 GiB against 1.06 to 1.11, and 1.36 against 1.25 to 1.30 in private bytes.
The runtime's load log indicates why mapped 4-bit runs hold more: for `Q4_0` and `Q4_K_M`
it builds a repacked copy of most weights (0.69 and 0.58 GiB) in addition to the mapped
file, and none for `I2_S` or `Q8_0`. A peak working set below the file size, as for FP16
and `Q8_0` when mapped, shows that this counter is not a full footprint. We therefore
claim no general memory advantage for the released ternary file over 4-bit builds.

**Most of the size result is the embedding.** A tensor-by-tensor reading of the two GGUF
files (Table [tab:bytes]) shows that the BitNet file's token embedding is stored in 16
bits and is 0.61 GiB, 55% of the file, while its 2.08 billion ternary weights take 0.49
GiB at exactly 2.00 bits each. The model has no separate output matrix: the embedding also
serves as the output projection. The `Q4_K_M` file instead stores a quantized embedding
and a separate quantized output matrix, 0.30 GiB together.

| file and tensor group | parameters (billions) | size (GiB) | bits per parameter |
|---|---|---|---|
| BitNet I2_S: ternary linear matrices | 2.084 | 0.485 | 2.00 |
| BitNet I2_S: token embedding, also the output projection | 0.328 | 0.612 | 16.00 |
| BitNet I2_S: whole file | 2.413 | 1.106 | 3.94 |
| Qwen Q4_K_M: linear matrices | 1.310 | 0.734 | 4.81 |
| Qwen Q4_K_M: token embedding | 0.233 | 0.122 | 4.50 |
| Qwen Q4_K_M: output matrix | tied in the source model | 0.178 | 6.56 |
| Qwen Q4_K_M: whole file | 1.544 | 1.041 | 5.79 |
Table: {#tab:bytes} Where the bytes are in the two files compared, read from the GGUF tensor directory. Whole-file rows also include normalization weights and metadata and divide by the number of parameters in the source model.

We built a variant of the released file in which only that embedding is re-encoded in 8
bits (`Q8_0`); every other tensor is byte for byte the same. It is 0.82 GiB, smaller than
the three 4-bit builds, and has a lower peak working set than each of them in both loading
modes. It decodes 31% faster than the released file at both thread counts, is faster than
`Q4_K_S` and `Q4_K_M`, and overlaps `Q4_0`. Its seven-task mean is 0.33 points below the
released file's, within the 1-point margin (Section 10.3). This is our modification, not
a published release, and the comparison with Qwen still sets a 2.4B model against a 1.5B
one.

**Lower-bit builds of the baseline.** The `Q2_K` and `Q3_K_M` builds of Qwen are smaller
than the released ternary file (0.70 and 0.86 GiB) and decode faster than it (90.8 and
69.1 tokens per second at eight threads against 50.4). We did not run the accuracy suite
on either, so they show what is available in speed and size, not at what cost.

**Repeatability.** Before fixing the processor placement, we ran two rounds with the operating system's
default scheduling, with low recorded load. Decode speed for the same file and thread
count then differed by up to 2.5 times between runs, although the five repeats within one
run had a standard deviation below 11% of their mean. When the process was fixed to one
logical processor on each of four or eight performance cores, at high priority and with a
full battery, decode speed in every round stayed within 13% of the median.
We report only the controlled rounds, and we call two files different in speed only when
their ranges do not overlap. Single-session throughput figures from a hybrid-core laptop should be read with this in
mind. The
ternary results are for the `I2_S` kernel only: TL1 targets Arm processors and TL2 did not
build (Section 10.2). We also tested no GPU and no second machine.

## 10.5 Summary of findings

On the accuracy arm, our six-task means reproduce the published Spectra figures within
0.32 points. Compared with FP16 at the same parameter count and training tokens, the native ternary
model's shortfall on the seven-task mean exceeds our 1.0-point margin at 1.1, 1.5, and
2.4B (3.15, 3.70, and 1.84 points) and is inconclusive at 3.9B (0.60 points). We therefore
do not find parity under this margin at any of the four sizes. The gap is smallest at 3.9B
and the perplexity penalty shrinks with size, from 21% to 10%, but one run per size
cannot establish how the gap scales. The GPTQ 4-bit models of the same suite trail FP16
by 0.32 to 0.74 points. They are ahead of the ternary models by more than the margin at
1.1 and 1.5B, while at 2.4B the comparison depends on the metric and at 3.9B the two are
close. These are comparisons per parameter, with the 4-bit models using more bits. The
choice of metric changes the answer at 2.4B: plain accuracy gives a 0.56-point gap that
is inconclusive, and the primary score a 1.84-point gap beyond the margin.

Our per-task scores for Qwen2.5-1.5B are within 0.5 points of those in the BitNet b1.58
2B4T report, and those for BitNet are within 2.2 points. We did not recompute the
report's 16-benchmark headline average. GSM8K, at five shot, agrees in direction with the
report's four-shot result. Post-hoc nf4 quantization of Qwen costs 2.37 points on the
seven-task mean and 7.8 on GSM8K.

On the efficiency arm, the findings apply to particular files on one x86 laptop. The
released BitNet file decodes 2.2 to 2.4 times as fast as the Qwen FP16 build and faster
than the `Q8_0` build. Against the three 4-bit builds it shows no decode-speed or
file-size advantage. Its memory advantage over them, 24% to 27% in peak working set,
holds only with memory-mapped loading, where the runtime keeps a repacked copy of the
4-bit weights; without mapping it uses more than they do. Much of the file-size result is due to the 16-bit embedding. Storing only that part in 8
bits gives a 0.82 GiB file that is smaller than the 4-bit builds and uses less memory. It
decodes faster than two of them and as fast as the third, and loses 0.33 points on the
seven-task mean. The
lower-bit Qwen builds are smaller and faster still, with accuracy we did not measure.

These results do not rank deployments. The released BitNet file scores 3.91 points above
the `Q4_K_M` file on the seven-task mean and higher on GSM8K, but lower on MMLU and
perplexity, while decoding no faster; the two are different models of different sizes.
Accuracy was not measured on the `Q4_0` and `Q4_K_S` builds, and we tested no GPU and no
second machine.

Finally, the reference CPU runtime, built from the project as documented, does not
produce correct output for BitNet b1.58 2B4T until its feed-forward activation is
changed, an issue already reported on the project's tracker. Uncorrected, WikiText-2
perplexity is 86.9 and HellaSwag 38.7%; the one-line change brings these to 12.99 and
62.4% (Section 10.3). The change is specific to this model.

## 10.6 Reproducibility audit

For the checkpoints in the accuracy arm we record, as a by-product, what license
governs reuse, whether the weights load under a stock harness, and whether our numbers
land near the published ones. The twelve Spectra checkpoints and the nf4 quantization of
Qwen loaded through the stock `AutoModelForCausalLM` path with no special handling. For
the Spectra models, agreement with the published averages is given in Table
[tab:spectra-models]; Table [tab:repro-audit] covers the others.

| checkpoint / artifact | license | loads and runs | reproduces |
|---|---|---|---|
| BitNet b1.58 2B4T, bf16 weights (transformers) | MIT | yes | seven tasks within 2.2 points; headline average not rerun |
| BitNet b1.58 2B4T, released I2_S GGUF (bitnet.cpp) | MIT | needs a source change | sensible once changed (ppl 12.99) |
| Falcon3-1B-Instruct-1.58bit | Falcon LLM License 2.0 | yes | no per-task baseline compared |
| Qwen2.5-1.5B-Instruct | Apache-2.0 | yes | seven tasks within 0.5 points |
Table: {#tab:repro-audit} Reproducibility audit for the accuracy-arm checkpoints outside the Spectra suite: governing license, whether the weights load and run, and whether our measurements land near published ones.

The BitNet rows are the most important result of this audit. The bf16 weights load as a
built-in transformers model type, so the model card's `trust_remote_code` instruction is
out of date, and on Windows the layer compiles only with a matching Triton version. The
released GGUF file, on which the efficiency claims rest, loads but gives almost unusable
output with the reference runtime as built, because the wrong feed-forward activation is
applied (Section 10.3). A one-line change fixes this, but a user following the documented
steps would not know to make it. Falcon3 and Qwen
load through the stock `AutoModelForCausalLM` path. License terms vary across the corpus,
with MIT, Apache, and vendor-specific licenses all appearing, which matters for any
downstream reuse. A full audit across every released model in the corpus is beyond this
paper's scope.

## 10.7 Threats

Both arms run on a single laptop. The accuracy intervals cover only the sampling of test
items. Each Spectra size has one training run per format, so differences between sizes or
formats may include training-run variation that we cannot estimate. The Spectra models
are small base models trained on 300 billion tokens, with MMLU at or near chance, and
their results need not carry over to larger or longer-trained models. The 1.0-point
margin was set after we had seen the 2.4B ternary and FP16 results and the published
averages, and no multiplicity correction is applied. For accuracy the GPU is shared with
other workloads, which we mitigate with a capped batch size. For efficiency, throughput on this hybrid-core laptop was repeatable only after we bound
the process to performance cores; the figures are specific to that placement, to this
part, and to its thermal and power policy, and prefill remained erratic for some files.  Benchmark
contamination is a risk for all these models and we did not test for it.

The efficiency findings are for a CPU datapath and may not transfer to a GPU. Ternary and 4-bit kernels differ in how they unpack weights, how much data they move, and
which arithmetic units they use. Prefill and large-batch decoding are also limited more by
computation than by memory bandwidth. The ranking we measured for single-user decoding may
therefore not hold on a GPU. We tested none of this; a comparison against a production 4-bit GPU kernel is an
obvious next step.

Every part of this reproduction is fixed to a specific commit or file. The evaluation tool
is at commit `b954108` (Section 10.2). microsoft/BitNet is at commit `0b341e5`, with its
`llama.cpp` submodule at `390c307` and the one-line `LLM_FFN_SILU`-to-`LLM_FFN_RELU_SQR`
activation fix (Section 10.3). The BitNet GGUF file is identified by its Hugging Face
revision and SHA-256 hash (Section 10.3). The Qwen FP16, `Q8_0`, and `Q4_K_M` files are the published ones; `Q4_0`, `Q4_K_S`,
`Q3_K_M`, and `Q2_K` were produced from that FP16 file with `llama-quantize`; the
8-bit-embedding BitNet file was derived from the released one by re-encoding that tensor
alone; and the nf4 quantization with
bitsandbytes 0.50.2. Every accuracy and efficiency number reported in this section is the
direct output of that pinned pipeline on the machine described in Section 10.2, run once
per configuration except where a repeat count is stated.
