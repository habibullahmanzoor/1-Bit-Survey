"""Item-level agreement of each timed GGUF file with its transformers counterpart, all seven tasks.

Writes tables/gguf-agreement.md. A pair of runs is compared on every answer option of every
shared question: |difference in log-likelihood|, and whether the best-scoring option is the same.
"""
import json
import os

import numpy as np

import analysis_gguf_accuracy as g

os.chdir(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [("gguf:fp16", "hf:qwen2.5-1.5b"), ("gguf:q4km", "hf:qwen2.5-1.5b"),
         ("gguf:i2s", "hf:bitnet-2b4t"), ("gguf:q4km", "gguf:fp16")]


def lls(name):
    path = g.latest(name, "zeroshot")
    root, prefix = g.paths(name)
    stamp = os.path.basename(path)[len(f"{prefix}_zeroshot_"):-len(".json")]
    out = {}
    for task in g.TASKS:
        docs = {}
        with open(f"{root}/samples_{task}_{stamp}.jsonl", encoding="utf-8") as fh:
            for line in fh:
                d = json.loads(line)
                docs.setdefault(d["doc_id"], np.array([float(r[0]) for r in d["filtered_resps"]]))
        out[task] = docs
    return out


md = ["# Agreement of log-likelihoods between runs (all seven tasks)", "",
      "| pair | answer options | median abs diff | 90th pct | 99th pct | same top choice |", "|---|---|---|---|---|---|"]
cache = {}
for a, b in PAIRS:
    for n in (a, b):
        cache.setdefault(n, lls(n))
    diffs, same = [], []
    for t in g.TASKS:
        for i in sorted(set(cache[a][t]) & set(cache[b][t])):
            x, y = cache[a][t][i], cache[b][t][i]
            diffs.append(np.abs(x - y))
            same.append(x.argmax() == y.argmax())
    d = np.concatenate(diffs)
    md.append(f"| {a} vs {b} | {len(d)} | {np.median(d):.3f} | {np.quantile(d, .9):.3f} | "
              f"{np.quantile(d, .99):.3f} | {100 * np.mean(same):.1f}% |")
open("tables/gguf-agreement.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
