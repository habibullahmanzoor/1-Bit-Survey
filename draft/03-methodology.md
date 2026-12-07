# 3. Scope and Corpus

## 3.1 Scope and eligibility

A work is in scope if it primarily concerns binary or ternary language models, or a
method, kernel, or hardware design that targets weights of two bits or fewer. The bit-width rule applies to the **nominal or targeted** weight precision. A work is
eligible if it targets two bits or fewer, whether binary, ternary, two-bit, or a partial
scheme that keeps some weights at higher precision. A study that covers a range, such as
one-to-four-bit or two-to-four-bit training, is eligible if the range reaches two bits or
fewer. A method that targets only three bits or more is not. The rule deliberately ignores
stored bits per weight (Section 3.3), because the gap between nominal and stored figures
is one of our findings. Some eligible works store well above two bits once overhead is
counted (BiLLM about 2.88, STBLLM about 4.13); Table 2 is meant to show this, so they are
not excluded.
We include work first made public between January 2023
and June 2026 that makes an empirical or theoretical contribution and for which a freely
downloadable full text exists; a local copy of every included work is archived. Work that targets only three bits or more, or that has no language-model component, is
cited only where it bears directly on the low-bit case and is not counted in the corpus.
Systems, analysis, and survey works that define no model of their own are listed in the
tables with the weight, paradigm, and component axes marked "not applicable".
Foundational work on binary networks and the straight-through estimator from 2013 to
2022 is discussed for context and marked separately from the in-window corpus.

The open-access restriction is deliberate. It lets any reader re-check every technical
claim without a paywall, and it lets the re-evaluation of Section 10 run on the exact
released artifacts. Its cost is the possible omission of paywalled work with no preprint.
Three works appeared, from their abstracts, to meet all other criteria, but we could not
retrieve and archive an open-access copy, so they were excluded. We checked their
abstracts, and those of the paywalled records found by the search, against every main
conclusion of the paper; none would change.

## 3.2 How the corpus was assembled

The search ran as four passes, all falling between 3 and 5 September 2026, and covers
work public on or before 30 June 2026; the final of the four, a raw arXiv API re-harvest
against the full query set, closed the window on 5 September. The primary source was
arXiv, queried through its API over cs.CL,
cs.LG, cs.AI, and cs.AR with a Boolean query over bit-width terms ("1-bit", "1.58-bit",
"ternary", "binariz*", "sub-2-bit"), model terms, and technique terms ("BitNet",
"BitLinear", "quantization-aware training", "matmul-free", and others), plus fifteen
exact-name queries for known systems. We added two rounds of backward and forward citation tracing from eight key papers using
the Semantic Scholar citation graph, targeted web searches for named methods, and
monitoring of Hugging Face Papers and official release notes. This was not an exhaustive
search of many databases. In a fast-moving field that publishes mostly as preprints, arXiv
and citation tracing capture recent work, and the open-access rule already excludes
paywalled work without a preprint.

Candidate records were de-duplicated, screened on title and abstract, then screened in
full text, with the open-access copy retrieved in the same pass and a failure to
retrieve treated as an exclusion. Screening removed three kinds of record. The first was off-topic work, usually with a main
contribution outside language modeling (for example error-correcting codes or high-energy
physics) and a 1-bit model as a side example. The second targeted no weight precision of
two bits or fewer. The third became public after the cutoff.

The flow below is the funnel for the final consolidation pass, a raw arXiv API
re-harvest with no summarizer in the loop, together with the cumulative outcome across
all four search passes. The 145 in-window primary studies are not spread
evenly over the four search years; Fig. [fig:growth] gives the year-by-year count.

| stage | count |
|---|---|
| Unique arXiv records, final raw re-harvest (core query + 15 name queries, cs.CL/LG/AI/AR, Jan 2023 to Jun 2026) | 109 |
| Already in the corpus from earlier passes | 69 |
| New, sent to full-text screening | 40 |
| New records included at full text | 15 |
| New records excluded: outside language modeling (EC-1) | 16 |
| New records excluded at that time for bit width (EC-2; re-assessed in December 2026) | 7 |
| New records excluded: duplicate or re-confirmed prior exclusion | 2 |
| Cumulative full-text eligible, all passes | 136 |
| Excluded, no obtainable open-access copy (IC-5) | 1 |
| Delayed 20% re-screen (28 sampled, 26 confirmed): removed on second reading | 1 |
| Delayed 20% re-screen: re-included after an open-access copy was located | 1 |
| Revision, November 2026: moved out of the corpus under the bit-width rule (a W3A3 and W4A4 method) | 1 |
| Revision, November 2026: set aside earlier as borderline, re-assessed and included (BitCPM4 in the MiniCPM4 report) | 1 |
| Revision, December 2026: excluded earlier for bit width, re-assessed under Section 3.1 and included | 6 |
| Revision, December 2026: borderline records never given a decision, assessed and included | 4 |
| **In-window primary studies included** | **145** |
| Pre-2023 foundational works, classified in Table 1 for context | 5 |
| **Rows in Table 1** | **150** |
| Non-paper sources kept as dated snapshots (model cards, repositories, issue and pull-request pages, a release post) | 8 |
| Post-cutoff records excluded from this version of the corpus | ~5 |
Table*: **Corpus-assembly funnel.** The final consolidation pass (a raw arXiv API re-harvest with no summarizer in the loop), shown with the cumulative outcome across all four search passes.

The re-screen removed one W4A4 scaling-law study that fails the bit-width criterion and
recovered one native-ternary encoding study once its open-access copy was found; both
revisions are in the counts above. In a later revision in November 2026, we applied the bit-width rule of Section 3.1
consistently. CAGE [Tabesh2025-CAGE], which targets three and four bits, is now cited only
as context, and the MiniCPM4 report, whose BitCPM4 models are ternary
[MiniCPM2025-MiniCPM4], was included. This step did not change the total. A second revision, in
December 2026, found that the rule had still not been applied to all earlier decisions. We
re-read in full every record that had been excluded for its bit width and every borderline
record that had never been given a decision. Ten met the criteria and were added
[Zhu2025-Squeeze10], [Bhatnagar2025-LUQ], [Abdelmaksoud2025-ADiP],
[Abdelmaksoud2026-DLegion], [Parvathy2026-SPARQLe], [Shi2026-OpenPangu],
[Abreu2025-Loihi2], [Shinde2026-DFSSM], [Shiratsuchi2025-ReservoirMMF],
[Wang2026-MemeBQ]. The others remained excluded. Three target no weights of two bits or fewer, two study no
language model, one is not a quantization method, one had been withdrawn by its author,
one could not be assessed because there was no open copy, and two met the criteria but
could not be archived. Our process differs from the written protocol (`survey-protocol.md`) in three ways. One
reviewer screened the records instead of two. The 20% re-screen was done a few days after
the first pass, not after the two-week gap in the protocol (Section 3.4). There was no
exhaustive multi-database search and no public pre-registration.

## 3.3 Bit-width accounting and evidence basis

Reported bit-widths in this literature are not comparable as stated, so we keep three
quantities apart. **Nominal width** is the code width, or for ternary weights the
information content of $\log_2 3 \approx 1.58$ bits. **Stored bits per quantized weight**
are what the quantized matrices occupy, including packing and the amortized cost of group
scales, bitmaps, and codebooks: for example 2.00 bits for the I2_S ternary packing and
1.6 for TQ1. **Model footprint** is the size of the whole model divided by its parameter
count, so it also reflects the embedding, the output head, and any other part held in
higher precision. A value in one column cannot be compared with a value in another. Most
papers report only a nominal width. Where a source's own accounting or an independent one
gives a stored figure, Table 2 lists it in its own column beside the nominal one. We state model footprint only for the files we measured (Section 10.4).

Rather than collapse source quality into one graded number, each work carries an
**evidence basis** made of two facts that a reader can check directly in Table 1's
"Evidence basis" column. The first is the **venue**: a peer-reviewed conference or journal, or "preprint"
if the only version is on arXiv or under review. The second is whether the **central result has an independent check**, meaning our own reproduction in Section 10 or a separate open study that reaches the same finding; most works have neither. Artifact
availability, whether an open model, code, or weights exist, is recorded as a free-text
note per row where known, since it could not be verified uniformly across all 150 works.

For synthesis we use a single derived split. A source is **corroborated** if it is peer reviewed or has an independent check; otherwise it is a **single unreproduced preprint**. Venue status reflects each work's
published record as of September 2026, or December 2026 for the works added then, so a work first posted as a preprint and later
accepted is counted under the venue that accepted it. Seventy-seven of the 150 works are
corroborated. This split describes how reliable a source and its released files are, not whether its
main claim is settled. A corroborated source can still make a disputed claim. The parity claim of the
native line is the clearest example. Its sources (BitNet b1.58, BitNet b1.58 2B4T, both Spectra suites, and ParetoQ) are all
corroborated and support one another; the first Spectra study appeared at ICLR and ParetoQ
at NeurIPS. Our re-run of the released BitNet b1.58 2B4T checkpoint in Section 10 confirms
that it loads, runs, and is competitive on a common set of tasks. However, our matched
Spectra comparisons at 1.1 to 3.9B do not find parity under a 1-point margin (Section
10.3). None of
that tests parity at frontier scale, which remains an open problem (Section 11.1). Any
statement in the synthesis that rests only on single unreproduced preprints is marked as
such.

## 3.4 Limitations

About half the corpus (76 of the 150 works) has no peer-reviewed version, because the
field publishes faster than papers can be reviewed. We reduce this risk in three ways: by
separating corroborated sources from single preprints (Section 3.3), by citing
peer-reviewed versions where they exist (BitNet in JMLR; OneBit, BinaryMoS, PV-Tuning,
ParetoQ, and LittleBit at NeurIPS; Spectra, ARB-LLM, and PT2-LLM at ICLR; BiLLM, QuEST,
and LC-QAT at ICML; ICQuant at COLM), and by the re-evaluation in Section 10. The search is arXiv-primary rather than exhaustive, so
open-access work in society and publisher venues with no preprint may be missed.
Screening was done by one reviewer; a re-screen of a random 20% sample (28
studies) confirmed 26 of the 28 inclusion decisions (93% raw intra-rater agreement), and
the two revisions it prompted are folded into the counts above. That re-screen followed
the first pass by a few days rather than the two-week washout the protocol specified, so
it measures the stability of the eligibility criteria more than blind intra-rater
agreement. One automated citation list retrieved during the
search contained unverifiable entries, which were discarded; every archived record was
confirmed against its primary source. Finally, some relevant work will appear between the
cutoff and publication; that is an inherent limitation of any fixed-cutoff survey.
