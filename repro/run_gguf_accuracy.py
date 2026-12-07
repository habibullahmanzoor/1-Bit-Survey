"""Step 3: accuracy of the GGUF files whose speed is reported.

Plan: ../protocol/revision-gguf-accuracy-plan.md. Run with the repro venv:
    .venv/Scripts/python.exe -u run_gguf_accuracy.py
Resumable twice over: a pass with a result JSON is skipped, and within a pass the
harness request cache (logs/gguf/cache_*) keeps every answer already scored.
"""
import glob
import os
import subprocess
import sys
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))
THREADS = int(os.environ.get("THREADS", "8"))
QWEN, BITNET = "Qwen/Qwen2.5-1.5B-Instruct", "microsoft/bitnet-b1.58-2B-4T-bf16"
FILES = {
    "q4km": ("models/qwen2.5-1.5b-instruct.q4_k_m.gguf", QWEN),
    "i2s": ("models/bitnet-b1.58-2B-4T.i2_s.gguf", BITNET),
    "fp16": ("models/qwen2.5-1.5b-instruct.fp16.gguf", QWEN),
    "i2sq8": ("models/bitnet-b1.58-2B-4T.i2_s-q8emb.gguf", BITNET),
}
ZEROSHOT = "arc_easy,arc_challenge,hellaswag,winogrande,piqa,openbookqa,boolq"
PASSES = {  # name -> (tasks, num_fewshot, max_length, extra CLI args)
    "zeroshot": (ZEROSHOT, 0, 4096, ["--log_samples"]),
    "wikitext": ("wikitext", 0, 2048, []),
    "mmlu0": ("mmlu", 0, 4096, []),
    "gsm8k": ("gsm8k", 5, 4096, ["--log_samples", "--apply_chat_template",
                                 "--fewshot_as_multiturn", "--gen_kwargs", "max_gen_toks=256"]),
}
ORDER = [("q4km", "zeroshot"), ("i2s", "zeroshot"), ("fp16", "zeroshot"),
         ("q4km", "wikitext"), ("i2s", "wikitext"), ("fp16", "wikitext"),
         ("q4km", "mmlu0"), ("i2s", "mmlu0"), ("q4km", "gsm8k"), ("i2s", "gsm8k"),
         ("i2sq8", "zeroshot"), ("i2sq8", "wikitext")]  # added after the first ten: 8-bit embedding file


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def done(key, name):
    return bool(glob.glob(f"logs/gguf/{key}_{name}_*.json"))


os.makedirs("logs/gguf", exist_ok=True)
failures = []
for key, name in ORDER:
    if done(key, name):
        log(f"skip {key} {name}")
        continue
    gguf, tokenizer = FILES[key]
    tasks, shots, max_length, extra = PASSES[name]
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
    cmd = [sys.executable, "scorer/lm_gguf.py", "--model", "gguf-score",
           "--model_args", f"gguf={gguf},tokenizer={tokenizer},threads={THREADS},max_length={max_length}",
           "--tasks", tasks, "--num_fewshot", str(shots),
           "--use_cache", f"logs/gguf/cache_{key}_{name}",
           "--output_path", f"logs/gguf/{key}_{name}.json", *extra]
    log(f"run {key} {name}")
    with open(f"logs/gguf/{key}_{name}.err", "a", encoding="utf-8") as err:
        rc = subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL, stderr=err).returncode
    if rc or not done(key, name):
        failures.append(f"{key} {name} rc={rc}")
        log(f"FAILED {key} {name} rc={rc}")
    else:
        log(f"done {key} {name}")
log(f"finished; failures: {failures or 'none'}")
sys.exit(1 if failures else 0)
