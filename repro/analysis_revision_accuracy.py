"""Paired accuracy analysis for the Spectra comparisons.

Implements ../protocol/revision-accuracy-plan.md. Reads logs/acc_<model>_<pass>_<ts>.json
and the per-item logs/samples_<task>_<ts>.jsonl; writes tables/revision-accuracy.md and
tables/revision-accuracy.json. Sizes whose runs are incomplete are listed as pending.
"""
import glob
import json
import os

import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

TASKS = ["arc_easy", "arc_challenge", "hellaswag", "winogrande", "piqa", "openbookqa", "boolq"]
SIX = [t for t in TASKS if t != "openbookqa"]
SIZES = ["1.1b", "1.5b", "2.4b", "3.9b"]
# Published six-task averages, Kaushal et al. 2024, Table 7.
PUBLISHED = {
    ("floatlm", "1.1b"): 54.9, ("trilm", "1.1b"): 51.6,
    ("floatlm", "1.5b"): 56.7, ("trilm", "1.5b"): 52.5,
    ("floatlm", "2.4b"): 59.2, ("trilm", "2.4b"): 57.3, ("quantlm4", "2.4b"): 58.5,
    ("floatlm", "3.9b"): 61.4, ("trilm", "3.9b"): 60.7,
}
COMPARISONS = [("trilm", "floatlm"), ("quantlm4", "floatlm"), ("trilm", "quantlm4")]
N_BOOT, SEED, MARGINS, PRIMARY_MARGIN = 10_000, 0, [0.5, 1.0, 2.0], 1.0


def result_file(key, name):
    hits = sorted(glob.glob(f"logs/acc_{key}_{name}_*.json"))
    return hits[-1] if hits else None


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_items(key):
    """{task: {doc_id: (acc, acc_norm_or_acc, doc_hash)}} from the zero-shot sample logs."""
    path = result_file(key, "zeroshot")
    if path is None:
        return None
    stamp = os.path.basename(path)[len(f"acc_{key}_zeroshot_"):-len(".json")]
    agg = load_json(path)["results"]
    out = {}
    for task in TASKS:
        items = {}
        with open(f"logs/samples_{task}_{stamp}.jsonl", encoding="utf-8") as fh:
            for line in fh:
                d = json.loads(line)
                acc = float(d["acc"])
                items.setdefault(d["doc_id"], (acc, float(d.get("acc_norm", acc)), d["doc_hash"]))
        # the per-item logs must reproduce the harness aggregate
        for i, metric in enumerate(["acc,none", "acc_norm,none"]):
            want = agg[task].get(metric, agg[task]["acc,none"])
            got = np.mean([v[i] for v in items.values()])
            assert abs(got - want) < 1e-6, (key, task, metric, got, want)
        out[task] = items
    return out


def task_means(items, idx):
    return {t: 100 * float(np.mean([v[idx] for v in items[t].values()])) for t in TASKS}


def paired(a, b, idx, rng):
    diffs = {}
    for t in TASKS:
        assert a[t].keys() == b[t].keys(), f"item sets differ: {t}"
        ids = sorted(a[t])
        assert all(a[t][i][2] == b[t][i][2] for i in ids), f"documents differ: {t}"
        diffs[t] = 100 * np.array([a[t][i][idx] - b[t][i][idx] for i in ids])
    boot = np.zeros(N_BOOT)
    for d in diffs.values():
        n = len(d)
        for start in range(0, N_BOOT, 500):
            k = min(500, N_BOOT - start)
            boot[start:start + k] += d[rng.integers(0, n, size=(k, n))].mean(axis=1)
    boot /= len(TASKS)
    per_task = {}
    for t, d in diffs.items():
        se = d.std(ddof=1) / np.sqrt(len(d))
        per_task[t] = {"n": len(d), "diff": float(d.mean()), "se": float(se),
                       "ci95": [float(d.mean() - 1.96 * se), float(d.mean() + 1.96 * se)]}
    return {
        "diff": float(np.mean([d.mean() for d in diffs.values()])),
        "ci90": [float(x) for x in np.quantile(boot, [0.05, 0.95])],
        "ci95": [float(x) for x in np.quantile(boot, [0.025, 0.975])],
        "per_task": per_task,
    }, boot


def verdict(ci90, margin):
    lo, hi = ci90
    if lo > -margin and hi < margin:
        return "equivalent"
    if hi < -margin:
        return "worse than margin"
    if lo > margin:
        return "better than margin"
    return "inconclusive"


def main():
    rng = np.random.default_rng(SEED)
    out = {"models": {}, "comparisons": {}, "pending": []}
    items, boots = {}, {}
    for size in SIZES:
        for fam in ["floatlm", "trilm", "quantlm4"]:
            key = f"{fam}-{size}"
            it = load_items(key)
            if it is None:
                out["pending"].append(f"{key} zeroshot")
                continue
            items[key] = it
            norm, raw = task_means(it, 1), task_means(it, 0)
            rec = {"acc_norm": norm, "acc": raw,
                   "mean7_primary": float(np.mean([norm[t] for t in TASKS])),
                   "mean7_acc": float(np.mean([raw[t] for t in TASKS])),
                   "mean6_primary": float(np.mean([norm[t] for t in SIX])),
                   "published6": PUBLISHED.get((fam, size))}
            for name, task, metric in [("wikitext", "wikitext", "word_perplexity,none"), ("mmlu0", "mmlu", "acc,none")]:
                p = result_file(key, name)
                if p is None:
                    out["pending"].append(f"{key} {name}")
                    continue
                res = load_json(p)["results"]
                rec[name] = res[task][metric] * (100 if name == "mmlu0" else 1)
            out["models"][key] = rec
        for a, b in COMPARISONS:
            ka, kb = f"{a}-{size}", f"{b}-{size}"
            if ka not in items or kb not in items:
                continue
            name = f"{a} - {b} @ {size}"
            rec = {}
            for label, idx in [("primary", 1), ("acc", 0)]:
                res, boot = paired(items[ka], items[kb], idx, rng)
                res["verdicts"] = {str(m): verdict(res["ci90"], m) for m in MARGINS}
                rec[label] = res
                boots[(a, b, size, label)] = boot
            out["comparisons"][name] = rec
    # descriptive scale contrast: gap at 3.9B minus gap at each smaller size
    out["scale"] = {}
    for label in ["primary", "acc"]:
        top = boots.get(("trilm", "floatlm", "3.9b", label))
        for size in SIZES[:-1]:
            other = boots.get(("trilm", "floatlm", size, label))
            if top is None or other is None:
                continue
            d = (out["comparisons"]["trilm - floatlm @ 3.9b"][label]["diff"]
                 - out["comparisons"][f"trilm - floatlm @ {size}"][label]["diff"])
            out["scale"][f"{label}: gap(3.9b) - gap({size})"] = {
                "diff": d, "ci95": [float(x) for x in np.quantile(top - other, [0.025, 0.975])]}

    os.makedirs("tables", exist_ok=True)
    with open("tables/revision-accuracy.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    md = ["# Revised accuracy comparison", "", "## Models", "",
          "| model | 7-task primary | 7-task acc | 6-task primary | published 6-task | difference | WikiText-2 ppl | MMLU |",
          "|---|---|---|---|---|---|---|---|"]
    for k, r in out["models"].items():
        pub = r["published6"]
        gap = "-" if pub is None else "%+.2f" % (r["mean6_primary"] - pub)
        ppl = "%.2f" % r["wikitext"] if "wikitext" in r else "-"
        mmlu = "%.2f" % r["mmlu0"] if "mmlu0" in r else "-"
        md.append(f"| {k} | {r['mean7_primary']:.2f} | {r['mean7_acc']:.2f} | {r['mean6_primary']:.2f} | "
                  f"{'-' if pub is None else pub} | {gap} | {ppl} | {mmlu} |")
    md += ["", "## Paired differences on the seven-task mean (points)", "",
           "| comparison | metric | difference | 95% CI | 90% CI | margin 0.5 | margin 1.0 (primary) | margin 2.0 |",
           "|---|---|---|---|---|---|---|---|"]
    for k, r in out["comparisons"].items():
        for label, v in r.items():
            md.append(f"| {k} | {label} | {v['diff']:+.2f} | [{v['ci95'][0]:+.2f}, {v['ci95'][1]:+.2f}] | "
                      f"[{v['ci90'][0]:+.2f}, {v['ci90'][1]:+.2f}] | " + " | ".join(v["verdicts"].values()) + " |")
    md += ["", "## Per-task paired differences, primary metric (points, standard error)", "",
           "| comparison | " + " | ".join(TASKS) + " |", "|---" * (len(TASKS) + 1) + "|"]
    for k, r in out["comparisons"].items():
        md.append(f"| {k} | " + " | ".join(f"{r['primary']['per_task'][t]['diff']:+.2f} ({r['primary']['per_task'][t]['se']:.2f})"
                                             for t in TASKS) + " |")
    md += ["", "## Scale contrast (descriptive)", ""]
    md += [f"- {k}: {v['diff']:+.2f} [{v['ci95'][0]:+.2f}, {v['ci95'][1]:+.2f}]" for k, v in out["scale"].items()]
    md += ["", "## Pending", ""] + [f"- {p}" for p in out["pending"]]
    with open("tables/revision-accuracy.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
