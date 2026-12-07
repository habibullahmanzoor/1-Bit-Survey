"""Item-level agreement between two harness sample logs of the same task.

usage: check_agreement.py samples_A.jsonl samples_B.jsonl
Compares the per-continuation log-likelihoods and the chosen answers on shared doc ids.
"""
import json
import sys

import numpy as np


def load(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            lls = []
            for r in d["filtered_resps"]:
                lls.append(float(r[0]))
            out.setdefault(d["doc_id"], (np.array(lls), d))
    return out


a, b = load(sys.argv[1]), load(sys.argv[2])
ids = sorted(set(a) & set(b))
diff = np.concatenate([a[i][0] - b[i][0] for i in ids])
same_pick = np.mean([a[i][0].argmax() == b[i][0].argmax() for i in ids])
for m in ["acc", "acc_norm"]:
    if m in a[ids[0]][1]:
        print(m, "A %.4f  B %.4f" % tuple(np.mean([float(x[i][1][m]) for i in ids]) for x in (a, b)))
print("items", len(ids), "| continuations", len(diff))
print("log-likelihood difference: median abs %.4f, 99th pct %.4f, max %.4f, mean %.4f"
      % (np.median(np.abs(diff)), np.quantile(np.abs(diff), 0.99), np.abs(diff).max(), diff.mean()))
print("same top raw log-likelihood choice: %.1f%%" % (100 * same_pick))
