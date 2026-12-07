# 12. Conclusion

In three years, native 1-bit and 1.58-bit large language models have grown from a
single proof of concept into a coherent research program. It now includes an open
2B-parameter model, a CPU inference stack, early custom-chip proposals, and extensions to
embeddings, speech, vision-language-action, mixture-of-experts, and state-space models.
Its defining idea is a change of arithmetic rather than stronger compression. When every
weight is ternary, matrix multiplication becomes addition. This raises questions that
differ in kind from those of four-bit quantization: how to train through a discrete
constraint, how far activation precision can fall, and what the ideal hardware looks like.
We surveyed 145 open-access works on a five-axis taxonomy, re-tabulated their reported
numbers in consistent columns, and re-evaluated accuracy and efficiency ourselves. In our
accuracy comparison of matched Spectra models, native ternary was not shown to match FP16
within 1 point on a seven-task zero-shot mean at any of the four sizes. Its shortfall
exceeded this margin at 1.1, 1.5, and 2.4 billion parameters. At 3.9 billion the gap was
0.6 points and the result was inconclusive. Three limits apply: the margin was set after
the 2.4-billion results were known, each size has only one trained model per format, and
at 2.4 billion the conclusion depends on using length-normalized accuracy. The gap and the
perplexity penalty were smaller at 3.9 billion, so it remains open whether larger models
close the difference. GPTQ 4-bit models from the same suite, which use more bits per
weight, stayed closer to FP16. On the one x86 laptop we tested, the released flagship file
decoded 2.2 to 2.4 times as fast as a half-precision build of a smaller baseline model. It
showed no advantage in decode speed or file size over three 4-bit builds of that baseline,
and it used less memory than they did only with memory-mapped loading. Storing its 16-bit
embedding in 8 bits, with no other change, gave a file that was smaller than those builds,
used less memory, and was at least as fast, at a cost of 0.33 points on the seven-task
mean. A conclusion about 1-bit efficiency can therefore depend on how the file is packaged
as much as on the weights. The released file also scored 3.91 points above the 4-bit
k-quant file on the same mean, although these are two different models. Throughput on this
hybrid-core processor was repeatable only when the process was bound to the performance
cores, and the reference CPU runtime needed a one-line, model-specific fix before it ran
the flagship model correctly. Overall, the evidence supports a working approach with large
reported savings over half precision, but not an unqualified claim of parity at the sizes
we tested. The main open problems are whether native 1.58-bit training reaches
full-precision accuracy with more parameters and training tokens, whether training stays
stable at the largest scales, how low activation precision can go below four bits, how to
prove that straight-through training converges, and how much benefit hardware with a
ternary matrix-multiplication instruction would deliver.
