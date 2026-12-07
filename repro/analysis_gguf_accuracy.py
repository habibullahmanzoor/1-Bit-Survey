"""Step 3 analysis, following ../protocol/revision-gguf-accuracy-plan.md.

Reads logs/gguf/<file>_<pass>_<ts>.json and samples_<task>_<ts>.jsonl, and the
September transformers runs in logs/. Writes tables/gguf-accuracy.md and .json.
Reuses the item loading checks, paired bootstrap and margin rule of the Spectra analysis.
"""
import glob
import json
import os

import numpy as np

import analysis_revision_accuracy as base

os.chdir(os.path.dirname(os.path.abspath(__file__)))
TASKS = base.TASKS
COMPARISONS = [  # label, A, B
    ("A: Q4_K_M file - Qwen BF16", "gguf:q4km", "hf:qwen2.5-1.5b"),
    ("B: BitNet I2_S file - BitNet BF16", "gguf:i2s", "hf:bitnet-2b4t"),
    ("C: BitNet I2_S file - Q4_K_M file", "gguf:i2s", "gguf:q4km"),
    ("D: Qwen FP16 GGUF - Qwen BF16", "gguf:fp16", "hf:qwen2.5-1.5b"),
    ("E: BitNet 8-bit-embedding file - BitNet I2_S file", "gguf:i2sq8", "gguf:i2s"),
]


def paths(name):
    kind, key = name.split(":")
    root, prefix = ("logs/gguf", key) if kind == "gguf" else ("logs", f"acc_{key}")
    return root, prefix


def latest(name, run):
    root, prefix = paths(name)
    hits = sorted(glob.glob(f"{root}/{prefix}_{run}_*.json"))
    return hits[-1] if hits else None


def load_items(name):
    path = latest(name, "zeroshot")
    if path is None:
        return None
    root, prefix = paths(name)
    stamp = os.path.basename(path)[len(f"{prefix}_zeroshot_"):-len(".json")]
    agg = base.load_json(path)["results"]
    out = {}
    for task in TASKS:
        items = {}
        with open(f"{root}/samples_{task}_{stamp}.jsonl", encoding="utf-8") as fh:
            for line in fh:
                d = json.loads(line)
                acc = float(d["acc"])
                items.setdefault(d["doc_id"], (acc, float(d.get("acc_norm", acc)), d["doc_hash"]))
        for i, metric in enumerate(["acc,none", "acc_norm,none"]):
            want = agg[task].get(metric, agg[task]["acc,none"])
            got = np.mean([v[i] for v in items.values()])
            assert abs(got - want) < 1e-6, (name, task, metric, got, want)
        out[task] = items
    return out


def main():
    rng = np.random.default_rng(base.SEED)
    names = sorted({n for _, a, b in COMPARISONS for n in (a, b)})
    items = {n: load_items(n) for n in names}
    out = {"models": {}, "comparisons": {}, "other": {}, "pending": []}
    md = ["# Accuracy of the timed GGUF files", "", "## Per task, primary metric", "",
          "| model | " + " | ".join(TASKS) + " | 7-task primary | 7-task acc |", "|---" * (len(TASKS) + 3) + "|"]
    for n in names:
        if items[n] is None:
            out["pending"].append(f"{n} zeroshot")
            continue
        norm, raw = base.task_means(items[n], 1), base.task_means(items[n], 0)
        rec = {"acc_norm": norm, "acc": raw, "mean7_primary": float(np.mean(list(norm.values()))),
               "mean7_acc": float(np.mean(list(raw.values())))}
        out["models"][n] = rec
        md.append(f"| {n} | " + " | ".join("%.2f" % norm[t] for t in TASKS)
                  + f" | {rec['mean7_primary']:.2f} | {rec['mean7_acc']:.2f} |")
    md += ["", "## Paired differences (points)", "",
           "| comparison | metric | difference | 95% CI | 90% CI | margin 0.5 | margin 1.0 | margin 2.0 |",
           "|---|---|---|---|---|---|---|---|"]
    per_task = ["", "## Per-task paired differences, primary metric (standard error)", "",
                "| comparison | " + " | ".join(TASKS) + " |", "|---" * (len(TASKS) + 1) + "|"]
    for label, a, b in COMPARISONS:
        if items.get(a) is None or items.get(b) is None:
            continue
        rec = {}
        for metric, idx in [("primary", 1), ("acc", 0)]:
            res, _ = base.paired(items[a], items[b], idx, rng)
            res["verdicts"] = {str(m): base.verdict(res["ci90"], m) for m in base.MARGINS}
            rec[metric] = res
            md.append(f"| {label} | {metric} | {res['diff']:+.2f} | [{res['ci95'][0]:+.2f}, {res['ci95'][1]:+.2f}] | "
                      f"[{res['ci90'][0]:+.2f}, {res['ci90'][1]:+.2f}] | " + " | ".join(res["verdicts"].values()) + " |")
        out["comparisons"][label] = rec
        per_task.append(f"| {label} | " + " | ".join(
            f"{rec['primary']['per_task'][t]['diff']:+.2f} ({rec['primary']['per_task'][t]['se']:.2f})" for t in TASKS) + " |")
    md += per_task + ["", "## WikiText-2, MMLU, GSM8K", ""]
    for n in names:
        if n.startswith("hf:"):
            continue
        for run, task, metric, scale in [("wikitext", "wikitext", "word_perplexity,none", 1),
                                         ("mmlu0", "mmlu", "acc,none", 100),
                                         ("gsm8k", "gsm8k", "exact_match,flexible-extract", 100),
                                         ("gsm8k", "gsm8k", "exact_match,strict-match", 100)]:
            if (n, run) in [("gguf:fp16", "mmlu0"), ("gguf:fp16", "gsm8k")]:
                continue
            p = latest(n, run)
            if p is None:
                out["pending"].append(f"{n} {run}")
                continue
            value = base.load_json(p)["results"][task][metric] * scale
            out["other"][f"{n} {metric}"] = value
            md.append(f"- {n} {run} {metric}: {value:.2f}")
    md += ["", "## Pending", ""] + [f"- {p}" for p in dict.fromkeys(out["pending"])]
    os.makedirs("tables", exist_ok=True)
    with open("tables/gguf-accuracy.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    with open("tables/gguf-accuracy.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
