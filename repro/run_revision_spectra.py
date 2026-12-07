"""Revised accuracy arm: Spectra FloatLM / TriLM / QuantLM-4bit at four sizes.

Plan: ../protocol/revision-accuracy-plan.md. Run with the repro venv from any directory:
    .venv/Scripts/python.exe run_revision_spectra.py
Resumable: a (model, pass) with an existing result JSON is skipped. The 2.4B TriLM and
FloatLM results from September 2026 are reused.
"""
import glob
import os
import subprocess
import sys
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))
from huggingface_hub import snapshot_download
from huggingface_hub import file_download

# This Windows account cannot create symlinks. huggingface_hub's own probe can give the
# wrong answer when download threads run it at the same time (WinError 1314), so fix it.
file_download.are_symlinks_supported = lambda *args, **kwargs: False

# key -> (repository, pinned revision, batch size). Smallest first, so that a partial
# run still yields complete size triples.
MODELS = {
    "floatlm-1.1b": ("SpectraSuite/FloatLM_1.1B", "02e8ef024e678e7d0ced1f7592ebbf4554a32b67", 4),
    "trilm-1.1b": ("SpectraSuite/TriLM_1.1B_Unpacked", "9db7f7005e08a813472dbc306529031dd3b7fc7b", 4),
    "quantlm4-1.1b": ("SpectraSuite/QuantLM_1.1B_4bit_Unpacked", "8f3e7ece2ba19a7345c785ca58829019e9652023", 4),
    "floatlm-1.5b": ("SpectraSuite/FloatLM_1.5B", "54b6956ab3c24136c42a9551a3d3c0ef2846ff94", 4),
    "trilm-1.5b": ("SpectraSuite/TriLM_1.5B_Unpacked", "444d5b303d78ff34be544d5a7d0e7c7bd2545fbe", 4),
    "quantlm4-1.5b": ("SpectraSuite/QuantLM_1.5B_4bit_Unpacked", "8497af03a1ba92020724b46a937597cc6965a09d", 4),
    "quantlm4-2.4b": ("SpectraSuite/QuantLM_2.3B_4bit_Unpacked", "ff2277954146de8da709a7b3ac4c77ddde0576fc", 2),
    "floatlm-3.9b": ("SpectraSuite/FloatLM_3.9B", "0af8eaa5160285c2aca99ea6eafab09fbfb3f1a4", 1),
    "trilm-3.9b": ("SpectraSuite/TriLM_3.9B_Unpacked", "90dbbd12fe60ec9835890f61b5b6a2289ad827ac", 1),
    "quantlm4-3.9b": ("SpectraSuite/QuantLM_3.9B_4bit_Unpacked", "79317d69219345fdbff09dfbdf5c60b072934ed6", 1),
}
ZEROSHOT = "arc_easy,arc_challenge,hellaswag,winogrande,piqa,openbookqa,boolq"
# pass name -> (tasks, extra model args, batch override, extra CLI args)
PASSES = {
    "zeroshot": (ZEROSHOT, "", None, ["--log_samples"]),
    "wikitext": ("wikitext", ",max_length=2048", 1, []),
    "mmlu0": ("mmlu", "", None, []),
}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def done(key, name):
    return bool(glob.glob(f"logs/acc_{key}_{name}_*.json"))


failures = []
for key, (repo, rev, batch) in MODELS.items():
    todo = [p for p in PASSES if not done(key, p)]
    if not todo:
        log(f"skip {key}")
        continue
    log(f"download {repo}@{rev[:8]}")
    path = None
    for attempt in range(1, 6):
        try:
            path = snapshot_download(repo, revision=rev)
            break
        except Exception as exc:  # network or filesystem error; partial files are resumed
            log(f"download attempt {attempt} failed: {type(exc).__name__}: {str(exc)[:200]}")
            time.sleep(60)
    if path is None:
        failures.append(f"{key} download")
        continue
    for name in todo:
        tasks, extra, bs_override, cli = PASSES[name]
        log(f"run {key} {name}")
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
                   PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
                   HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1")
        cmd = [sys.executable, "-m", "lm_eval", "--model", "hf",
               "--model_args", f"pretrained={path},dtype=bfloat16{extra}",
               "--tasks", tasks, "--num_fewshot", "0",
               "--batch_size", str(bs_override or batch),
               "--output_path", f"logs/acc_{key}_{name}.json", *cli]
        with open(f"logs/acc_{key}_{name}.err", "w", encoding="utf-8") as err:
            rc = subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL, stderr=err).returncode
        if rc or not done(key, name):
            failures.append(f"{key} {name} rc={rc}")
            log(f"FAILED {key} {name} rc={rc}")
log(f"finished; failures: {failures or 'none'}")
sys.exit(1 if failures else 0)
