"""Summarise logs/rev_eff (run_efficiency_revision.py) into tables/revision-efficiency.md and .json.

Throughput: per file and thread count, the mean tokens per second of each round's five repeats,
so a between-round difference is visible. Memory: median over repeats of the peak working set,
peak private bytes and file size, with and without memory mapping.
"""
import glob
import json
import os
from collections import defaultdict

import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["bitnet_i2s", "bitnet_i2s_q8emb", "qwen_q2_k", "qwen_q3_k_m", "qwen_q4_0", "qwen_q4_k_s",
         "qwen_q4_k_m", "qwen_q8_0", "qwen_fp16"]


def speed():
    out = defaultdict(lambda: defaultdict(list))   # (model, threads) -> {"tg": [...], "pp": [...]}, per round
    meta = defaultdict(list)
    for path in sorted(glob.glob("logs/rev_eff/speed_r*_*.json")):
        d = json.load(open(path, encoding="utf-8"))
        key = (d["model"], d["threads"])
        for row in d["rows"]:
            n_gen, n_prompt = int(row["n_gen"]), int(row["n_prompt"])
            kind = "tg" if n_gen > 0 else "pp"
            out[key][kind].append((d["round"], float(row["avg_ts"]), float(row["stddev_ts"])))
        meta[key].append((d["round"], d["busy_before_pct"], d["quiet"]))
    return out, meta


def memory():
    rows = defaultdict(list)
    for path in glob.glob("logs/rev_eff/mem_mmap*_*.json"):
        d = json.load(open(path, encoding="utf-8"))
        rows[(d["model"], d["mmap"])].append(d)
    return rows


def main():
    sp, meta = speed()
    mem = memory()
    md = ["# Revised efficiency measurements", "",
          "## Throughput (tokens per second; round 1 / round 2, each the mean of five repeats)", "",
          "| file | threads | decode r1 | decode r2 | prefill 512 r1 | prefill 512 r2 | busy before (%) | all quiet |",
          "|---|---|---|---|---|---|---|---|"]
    summary = {}
    for model in ORDER:
        for t in (4, 8):
            if (model, t) not in sp:
                continue
            tg = {r: v for r, v, _ in sp[(model, t)]["tg"]}
            pp = {r: v for r, v, _ in sp[(model, t)]["pp"]}
            busy = [b for _, b, _ in meta[(model, t)]]
            quiet = all(q for _, _, q in meta[(model, t)])
            f = lambda d, r: "%.1f" % d[r] if r in d else "-"
            md.append(f"| {model} | {t} | {f(tg, 1)} | {f(tg, 2)} | {f(pp, 1)} | {f(pp, 2)} | "
                      f"{max(busy):.0f} | {'yes' if quiet else 'NO'} |")
            summary[f"{model} t{t}"] = {"decode": tg, "prefill512": pp, "busy_max": max(busy), "quiet": quiet}
    md += ["", "## Memory (GiB, median of repeats)", "",
           "| file | file size | mmap: peak working set | mmap: peak private | no mmap: peak working set | no mmap: peak private |",
           "|---|---|---|---|---|---|"]
    for model in ORDER:
        cells = []
        size = None
        for mm in (1, 0):
            rs = mem.get((model, mm), [])
            if rs:
                size = rs[0]["file_gib"]
                cells += ["%.2f" % np.median([r["peak_working_set_gib"] for r in rs]),
                          "%.2f" % np.median([r["peak_private_gib"] for r in rs])]
            else:
                cells += ["-", "-"]
        if size is not None:
            md.append(f"| {model} | {size:.2f} | " + " | ".join(cells) + " |")
            summary[f"{model} memory"] = {str(mm): [(r["peak_working_set_gib"], r["peak_private_gib"], r["quiet"])
                                                     for r in mem.get((model, mm), [])] for mm in (1, 0)}
    with open("tables/revision-efficiency.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open("tables/revision-efficiency.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print("\n".join(md))


if __name__ == "__main__":
    main()
