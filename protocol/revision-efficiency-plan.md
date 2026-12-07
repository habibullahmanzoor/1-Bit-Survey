# Plan: efficiency re-measurement (step 4)

Written 2026-12-02, before any of these runs.

## Already seen

The September 2026 sweeps (threads 1 to 16, five repeats) and polled peak working-set
readings for BitNet I2_S and Qwen FP16, Q8_0, Q4_0, Q4_K_S, Q4_K_M; the GGUF tensor
directory of the BitNet and Q4_K_M files (Table `tab:bytes`).

## What changes and why

1. **Background load is recorded and gated.** Before each measurement the script waits
   for the machine to be quiet (at most 8% of CPU busy, 30 minutes maximum) and stores
   the busy fraction, so a run made on a loaded machine is labelled. Reason: the
   September runs recorded no background load, and other jobs shared the laptop during
   the accuracy runs.
2. **Interleaved order.** Two rounds, the second in reverse order of the first.
3. **Memory with and without memory mapping**, three repeats each, reporting peak
   working set, peak private bytes, peak commit, and file size. Reason: a peak working
   set below the file size is not a footprint.
4. **More files.** The BitNet I2_S file with an 8-bit token embedding (only that tensor
   changed, `make_bitnet_q8emb.py`), and Qwen `Q3_K_M` and `Q2_K` (built from the Qwen
   FP16 file with `llama-quantize`). Speed and size only; accuracy is tested only for the
   8-bit embedding BitNet file (seven tasks and WikiText-2).
5. **Not done:** the TL1/TL2 lookup-table kernels (they need a model-specific code
   generation step and a separate build, not available for this checkpoint's shapes in
   the shipped presets), and a GPU. The paper will say the ternary results are for the
   I2_S kernel only.

## Measurements

Per model: `llama-bench` at 4 and 8 threads, prefill 512 tokens and decode 128 tokens,
five repetitions, two rounds. Memory: eight threads, 256 decoded tokens, `-mmp 1` and
`-mmp 0`, three repeats, working set polled every 100 ms. AC power throughout.

## Reporting rules

- Throughput is the mean of the five repeats within a round; between-round differences
  are reported. A difference between two files is called a difference only if it exceeds
  the larger of the two rounds' spread, otherwise a tie.
- Rows measured with the machine busy are marked.
- Energy is not measured here. Existing battery data stay in the paper as descriptive and
  inconclusive, or are removed (decision pending).

## Amendment, 2026-12-03, after the two default-placement rounds

Seen before this amendment: both rounds above, and a short BitNet-only test with process
affinity. Throughput under default placement was not repeatable: the same file at the same
thread count differed by up to about 2.6 times between runs on a machine measured as quiet,
while the five repeats inside a run agreed closely. Restricting the process to one logical
processor per performance core narrowed BitNet decode to about 29-41 tokens per second;
its prefill stayed erratic. The battery was charging during the affinity test.

Added condition ("controlled"):

- process affinity to one logical processor per performance core (mask 0x55 at 4 threads,
  0x5555 at 8), high priority class;
- a run starts only when the battery is not charging and CPU load is at most 15%;
- five rounds, each in a new random order of all file and thread combinations (seed 0);
- per file and thread count: median of the five run means, with minimum and maximum;
- two files are called different in speed only if their min-max ranges do not overlap.

Both conditions are reported. Memory results are unaffected.

## Note, 2026-12-07: TL2 was attempted

The statement above that TL2 is not available for this checkpoint's shapes was wrong: the
project lists TL2 as supported for BitNet b1.58 2B4T on x86, and setup_env.py generates its
kernels with the 3B shapes. A TL2 build of the pinned commit was attempted and fails to link
(repro/env/tl2-link-failure.txt). No TL2 measurement exists.
