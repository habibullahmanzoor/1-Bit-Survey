# 7. Inference Systems and Hardware

## 7.1 The need for a software stack

Storing ternary weights in two bits already reduces memory traffic by about eight times
compared with BF16. However, a simple kernel converts the weights back to floating point
and runs an ordinary matrix multiplication, so it gains nothing from the cheaper
arithmetic.
Realizing the add-and-subtract inner product requires either bit-serial computation or
lookup tables, and both need dedicated kernels. The dominant cost in ternary inference
is the mixed-precision matrix multiplication of ternary weights against INT8
activations, so this is what the kernels target [Wang2025-BitNetCPP].

## 7.2 bitnet.cpp and CPU kernels

bitnet.cpp is the reference CPU stack for BitNet b1.58 and ternary models
[Wang2024-1bitAIInfra], [Wang2025-BitNetCPP]. It provides two kernel families. The I2_S
kernel packs ternary weights as two-bit integers with a shared scale and performs
lossless integer inference. The TL1 and TL2 kernels are ternary lookup tables: TL1
precomputes the products of a small block of ternary weights against the possible
activation values and indexes into them, and TL2 refines the packing to reduce the
spatial footprint of the table. Compared with an FP16 baseline, the reported speedups are 2.37 to 6.17 times on x86 and
1.37 to 5.07 times on ARM, and energy use falls by 72% to 82% on x86 and 55% to 70% on
ARM. The main demonstration is a 100B-parameter BitNet b1.58 model running on a single CPU
at five to seven tokens per second, which is close to human reading speed
[Wang2024-1bitAIInfra]. A 2026 update adds parallel kernels with
configurable tiling for a further 1.15 to 2.1 times [web-microsoftBitNet]. Other CPU frameworks pursue the same goal in different ways. Litespark uses hand-tuned
SIMD code [Anon2026-Litespark]. FairyFuse uses fused ternary kernels that do not write out
intermediate results [Zuo2026-FairyFuse]. T-SAR generates lookup tables inside the SIMD
registers with a small change to the instruction set [Oh2025-TSAR]. RSR-core implements
the Redundant Segment Reduction algorithm as CPU and CUDA kernels and reports a 62-times
CPU speedup on ternary LLMs [Dehghankar2026-RSRcore]. A more general theoretical result gives an
$O(n^2 / \log n)$ matrix-vector algorithm for binary and ternary matrices by
preprocessing the fixed weight matrix into an index [Dehghankar2024-EfficientMatmul].

## 7.3 GPU

GPUs are optimized for dense floating-point matrix multiplication, so ternary weights
initially offered little benefit on them. This has changed. An official GPU kernel for
BitNet shipped in 2025 [web-microsoftBitNet]; the TriRun kernel of Spectra 1.1
accelerates end-to-end ternary inference by up to five times over a floating-point
baseline by packing two ternary weights per byte [Vaidhya2025-Spectra11]; and QuEST
provides GPU kernels for its W1 through W4 models [Panferov2025-QuEST]. The
matrix-multiplication-free design sidesteps the question altogether by removing the
operation that GPUs are built for [Zhu2024-MatmulFree].

## 7.4 Custom accelerators

Ternary weights change what the ideal processor looks like, and a first wave of designs
explores the space. Lookup-table ASICs precompute partial products and index into them.
Platinum builds its lookup tables along paths prepared offline and switches between
bit-serial and ternary-weight execution. In under one square millimetre of chip area, it
reports a 73-times speedup over a spiking baseline and a 2.15-times speedup over a
16-thread CPU implementation [Shan2025-Platinum]; TENET is a sparsity-aware, lookup-table-centric edge
architecture [Anon2025-TENET]; and Vec-LUT vectorizes the table lookup for parallelism
[Li2025-VecLUT]. Compute-in-ROM designs store the ternary base model, which rarely changes, as fixed logic,
and save area because zero weights need none. A small SRAM holds low-rank adapters for
on-device adaptation. BitROM targets models with billions of parameters
[Zhang2025-BitROM], and TOM reports 3,306 tokens per second on a BitNet-2B model,
switching off ROM banks that are not in use [Guan2026-TOM]. Processing-in-memory designs [Malekar2025-PIMLLM], [Ortega2024-PIMAI]
and edge-FPGA accelerators with table-lookup matrix multiplication for both the prefill
and decode phases [Xu2025-TeLLMe], [Qiao2025-TeLLMev2], [Chen2025-TerEffic] complete the
picture. The fault tolerance of compute-in-memory ternary LLMs, which can exploit the
natural redundancy of the zero state, is itself a research topic.

Other designs are not ternary-only. ADiP is a reconfigurable systolic array that multiplies
eight-bit activations by eight-, four-, or two-bit weights and reports latency and energy
gains on BitNet attention workloads [Abdelmaksoud2025-ADiP], and D-Legion scales the idea
to many cores [Abdelmaksoud2026-DLegion]. SPARQLe splits each activation into a dense
low half and a sparse high half, reporting 13.5% to 23.4% lower decode latency across a
BitNet 3B and two Llama models [Parvathy2026-SPARQLe]. The 370M MatMul-free model has also
been adapted to Intel's Loihi 2 neuromorphic processor, with preliminary throughput and
energy gains [Abreu2025-Loihi2].

## 7.5 Summary of the systems corpus

Three observations stand out. First, CPU support is mature. The reference stack reports speedups of about two to six
times over FP16, with no loss of accuracy relative to the ternary model itself
[Wang2025-BitNetCPP], and several other frameworks pursue the same goal. Capable models
can run without a GPU, although our own measured speedup is at the low end of this range
(Section 10.4). Second, work on GPUs and custom chips is at an early stage. The accelerator papers report
results from simulators or single chips rather than products, and no commercial processor
offers a ternary matrix-multiplication instruction. Third, only five works in the entire corpus co-design
across algorithm, kernel, and hardware (Fig. [fig:systemsvenn]); the rest optimize one layer while assuming the
others. The clearest systems opportunity is to close this gap: to build an add-and-subtract
matrix-multiplication unit with a matching memory layout and instruction-set extension,
designed together with the training method (Section 11). Section 10 reports
our own CPU measurements against the figures cited above.
