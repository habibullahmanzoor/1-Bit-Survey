"""Self-consistency of gguf-score and agreement with transformers on one request.

usage: check_scorer.py model.gguf hf_model
"""
import subprocess
import sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import os
EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gguf-score.exe")
gguf, hf = sys.argv[1], sys.argv[2]
tok = AutoTokenizer.from_pretrained(hf)
proc = subprocess.Popen([EXE, gguf, "8"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
print(proc.stdout.readline().strip())


def fmt(t):
    return " ".join(map(str, [len(t), *t]))


def score(ctx, conts):
    proc.stdin.write(" ".join(["L", fmt(ctx), str(len(conts)), *map(fmt, conts)]) + "\n")
    proc.stdin.flush()
    return [float(proc.stdout.readline().split()[0]) for _ in conts]


ctx = tok.encode("Question: Which gas do plants absorb from the air during photosynthesis?\nAnswer:")
conts = [tok.encode(" " + a, add_special_tokens=False) for a in
         ["carbon dioxide from the surrounding air", "oxygen", "pure nitrogen gas", "helium"]]
print("context ids", ctx)
together = score(ctx, conts)
alone = [score(ctx, [c])[0] for c in conts]
# the same quantity built one token at a time: each step is a fresh one-token continuation
stepwise = [sum(score(ctx + c[:j], [c[j:j + 1]])[0] for j in range(len(c))) for c in conts]

model = AutoModelForCausalLM.from_pretrained(hf, dtype=torch.float32).eval()
ref = []
with torch.no_grad():
    for c in conts:
        ids = torch.tensor([ctx + c])
        lp = model(ids).logits[0].log_softmax(-1)
        ref.append(sum(float(lp[len(ctx) - 1 + j, t]) for j, t in enumerate(c)))
for name, v in [("together", together), ("alone", alone), ("stepwise", stepwise), ("transformers fp32", ref)]:
    print("%-18s" % name, ["%.4f" % x for x in v])
proc.stdin.write("Q\n")
proc.stdin.flush()
