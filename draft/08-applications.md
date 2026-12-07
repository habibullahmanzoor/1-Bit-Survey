# 9. Applications and Extensions

Native 1-bit methods were developed for text-decoder LLMs, but between 2024 and 2026 they
were applied to more types of data and deployment settings. This section reviews these
areas. Each is still small but growing, and together they are the fastest-moving part of
the field.

## 9.1 On-device and edge deployment

The common goal in this area is to run capable models without a data center. Examples
include BitNet b1.58 2B4T with open CPU and GPU inference [Ma2025-BitNet2B4T]; a 100B
model running at reading speed on one CPU [Wang2024-1bitAIInfra]; tests of BitNet Q1.58
against k-quantized models on a Raspberry Pi [Ardakani2025-LLMPi]; and studies of when
ordinary CPUs are faster than GPUs for on-device use [Anon2025-CPUvsGPU]. The security of the deployed weights is a
separate concern: TZ-LLM protects on-device model parameters inside an Arm TrustZone
enclave, using pipelined restoration to hide decryption latency [Wang2025-TZLLM].

## 9.2 Embedding models

Embedding models are good candidates for ternary weights, because the approximate
nearest-neighbor search that uses their outputs tolerates quantized vectors well. One
ternary fine-tuning framework with self-distillation keeps retrieval quality while
reducing memory and latency, and works with approximate nearest-neighbor indexes
[Chen2024-TernaryEmbedding]. Ultra-Quantisation applies 1.58-bit codes directly to
embedding search [Connor2025-UltraQuantisation]. BitNet Text Embeddings is a family of
native 1-bit embedding models with 0.27B and 0.6B parameters, released for the I2_S kernel
of bitnet.cpp [Li2026-BitNetTextEmbeddings], [web-microsoftBitNet].

## 9.3 Speech

BitTTS applies 1.58-bit quantization-aware training to both the acoustic model and the
vocoder of a text-to-speech system, and stores five ternary weights in each 8-bit integer.
The model is 83% smaller and sounds better than an unquantized model of the same size
[Kawamura2025-BitTTS]. On
the recognition side, an extremely low-bit Conformer is trained toward one bit with
co-training and stochastic precision [Anon2025-OneBitASR].

## 9.4 Vision-language and vision-language-action models

LLaVaOLMoBitnet1B was the first ternary multimodal LLM, pairing a full-precision vision
encoder with a ternary OLMo-Bitnet backbone [Sundaram2024-LLaVaOLMoBitnet]. BitVLA extends this to robotics. It builds on BitNet b1.58 2B4T and compresses the vision
encoder to 1.58-bit weights and eight-bit activations, using quantization followed by
distillation, before fine-tuning for robot tasks. It keeps task performance with much less
memory [Wang2025-BitVLA]. TernaryCLIP compresses a CLIP vision-language model to ternary weights
with distilled knowledge [Zhang2025-TernaryCLIP]; TeTRA ternarizes a vision-transformer
backbone and binarizes its embedding head for compact visual place recognition on drones
[Grainge2025-TeTRAVPR]; and BitMar explores low-bit multimodal fusion with an episodic
memory for edge devices [Aman2025-BitMar].

## 9.5 Mixture-of-experts

MoTE trains many ternary experts instead of a few full-precision ones. The number of
active parameters stays the same, and the memory cost of full-precision experts is
avoided. It is competitive with a full-precision MoE-LLaVA using the same expert memory,
and its advantage grows as the memory budget becomes tighter [Wang2025-MoTE].

State-space models are a further target. Beyond the natively trained one-bit and ternary
Mamba variants [Tang2024-BiMamba], [Ganesaraja2026-TernaryMamba], DF-SSM distills a 1.3B
Mamba-2 into a one-bit scaffold with an eight-bit low-rank correction, reporting a 278 MB
model, from 2.7 GB, within two to four points of a natively trained 1.58-bit Mamba on
downstream tasks [Shinde2026-DFSSM].

## 9.6 Ecosystem beyond a single laboratory

The paradigm is no longer confined to one laboratory. TII has released ternary models of two different origins. The Falcon-Edge (Falcon-E)
models at 1B and 3B, in base and instruction-tuned versions, are described as pre-trained
with ternary weights and come with a fine-tuning library [web-falconEdge]. The earlier
Falcon3 1.58-bit releases are different: the 1B instruction model is listed as a quantized
version of the full-precision Falcon3 model, and its card links to a method for
fine-tuning existing models to 1.58 bits [web-falcon3Card]. NolanoOrg's Spectra suites
release more than 500 intermediate TriLM checkpoints from 99M to 3.9B parameters
[Kaushal2024-Spectra], [Vaidhya2025-Spectra11]. Independent groups have also produced
binary and ternary versions of the OPT, Llama, Qwen, and Mistral families [Li2024-ARBLLM],
[Dong2024-STBLLM], [Xiao2025-PTQTP].

## 9.7 Environmental framing

Several works motivate 1-bit LLMs explicitly on energy and carbon grounds
[Wang2023-BitNet], [Ansar2024-BEExformer], and the reported 70% to 96% energy
reductions for CPU inference [Wang2024-1bitAIInfra], [web-bitnet2b4tCard] are the
strongest lever for that argument. A rigorous life-cycle account, one that includes the
higher training-time cost of native 1-bit models, has not yet been published and is
noted here as a gap.
