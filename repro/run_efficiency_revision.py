"""Step 4: repeat the efficiency measurements with background load recorded, interleaved
order, memory with and without memory mapping, and extra files.

Plan: ../protocol/revision-efficiency-plan.md. Run on an otherwise idle machine, on AC power:
    .venv/Scripts/python.exe -u run_efficiency_revision.py
Resumable: a finished (round, model, threads) or (model, mmap, repeat) result is skipped.
"""
import csv
import ctypes
import ctypes.wintypes as wt
import glob
import json
import os
import subprocess
import sys
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))
BIN = "./BitNet/build-static/bin/llama-bench.exe"
MODELS = {  # key -> file
    "bitnet_i2s": "models/bitnet-b1.58-2B-4T.i2_s.gguf",
    "bitnet_i2s_q8emb": "models/bitnet-b1.58-2B-4T.i2_s-q8emb.gguf",
    "qwen_q2_k": "models/qwen2.5-1.5b-instruct.q2_k.gguf",
    "qwen_q3_k_m": "models/qwen2.5-1.5b-instruct.q3_k_m.gguf",
    "qwen_q4_0": "models/qwen2.5-1.5b-instruct.q4_0.gguf",
    "qwen_q4_k_s": "models/qwen2.5-1.5b-instruct.q4_k_s.gguf",
    "qwen_q4_k_m": "models/qwen2.5-1.5b-instruct.q4_k_m.gguf",
    "qwen_q8_0": "models/qwen2.5-1.5b-instruct.q8_0.gguf",
    "qwen_fp16": "models/qwen2.5-1.5b-instruct.fp16.gguf",
}
THREADS = [4, 8]
ROUNDS = 2          # round 2 runs the models in reverse order
MEM_REPEATS = 3
IDLE_LIMIT = float(os.environ.get("IDLE_LIMIT", "8"))   # percent of CPU busy before a measurement
WAIT_MAX_MIN = float(os.environ.get("WAIT_MAX_MIN", "30"))
OUT = "logs/rev_eff"
os.makedirs(OUT, exist_ok=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)


class FILETIME(ctypes.Structure):
    _fields_ = [("lo", wt.DWORD), ("hi", wt.DWORD)]


def _ticks(ft):
    return (ft.hi << 32) | ft.lo


def system_busy_percent(seconds=3.0):
    idle0, kern0, user0 = FILETIME(), FILETIME(), FILETIME()
    kernel32.GetSystemTimes(ctypes.byref(idle0), ctypes.byref(kern0), ctypes.byref(user0))
    time.sleep(seconds)
    idle1, kern1, user1 = FILETIME(), FILETIME(), FILETIME()
    kernel32.GetSystemTimes(ctypes.byref(idle1), ctypes.byref(kern1), ctypes.byref(user1))
    total = (_ticks(kern1) - _ticks(kern0)) + (_ticks(user1) - _ticks(user0))   # kernel includes idle
    idle = _ticks(idle1) - _ticks(idle0)
    return 100.0 * (total - idle) / max(total, 1)


def on_ac():
    class SPS(ctypes.Structure):
        _fields_ = [("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte),
                    ("BatteryLifePercent", ctypes.c_ubyte), ("SystemStatusFlag", ctypes.c_ubyte),
                    ("BatteryLifeTime", wt.DWORD), ("BatteryFullLifeTime", wt.DWORD)]
    s = SPS()
    kernel32.GetSystemPowerStatus(ctypes.byref(s))
    return s.ACLineStatus == 1


def wait_for_idle(tag):
    """Block until the machine is quiet; return (busy_percent_before, waited_minutes, quiet)."""
    start = time.time()
    while True:
        busy = system_busy_percent()
        if busy <= IDLE_LIMIT:
            return busy, (time.time() - start) / 60, True
        if (time.time() - start) / 60 > WAIT_MAX_MIN:
            print(f"  {tag}: machine still busy ({busy:.0f}%), measuring anyway", flush=True)
            return busy, (time.time() - start) / 60, False
        time.sleep(20)


class PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t), ("PrivateUsage", ctypes.c_size_t)]


def memory_run(path, mmap):
    """One decode run; peak working set and peak private bytes of the process, polled at 100 ms."""
    cmd = [BIN, "-m", path, "-t", "8", "-p", "0", "-n", "256", "-r", "1", "-mmp", str(mmap), "-o", "csv"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    h = kernel32.OpenProcess(0x0400 | 0x0010, False, proc.pid)   # QUERY_INFORMATION | VM_READ
    peak_ws = peak_priv = peak_commit = 0
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    while proc.poll() is None:
        if psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb):
            peak_ws = max(peak_ws, pmc.PeakWorkingSetSize)
            peak_priv = max(peak_priv, pmc.PrivateUsage)
            peak_commit = max(peak_commit, pmc.PeakPagefileUsage)
        time.sleep(0.1)
    kernel32.CloseHandle(h)
    out, err = proc.communicate()
    return {"peak_working_set_gib": peak_ws / 2**30, "peak_private_gib": peak_priv / 2**30,
            "peak_commit_gib": peak_commit / 2**30, "rc": proc.returncode}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def main():
    if not on_ac():
        sys.exit("not on AC power; plug in the charger and rerun")
    keys = list(MODELS)
    for rnd in range(1, ROUNDS + 1):
        order = keys if rnd % 2 == 1 else keys[::-1]
        for key in order:
            for t in THREADS:
                out = f"{OUT}/speed_r{rnd}_{key}_t{t}.json"
                if os.path.exists(out):
                    continue
                busy, waited, quiet = wait_for_idle(f"r{rnd} {key} t{t}")
                log(f"round {rnd} {key} threads {t} (busy before {busy:.1f}%)")
                res = subprocess.run([BIN, "-m", MODELS[key], "-t", str(t), "-p", "512", "-n", "128",
                                      "-r", "5", "-o", "csv"], capture_output=True, text=True)
                rows = list(csv.DictReader(res.stdout.splitlines()))
                json.dump({"round": rnd, "model": key, "threads": t, "busy_before_pct": busy,
                           "waited_min": waited, "quiet": quiet, "rc": res.returncode, "rows": rows},
                          open(out, "w", encoding="utf-8"), indent=1)
    for mmap in (1, 0):
        for key in keys:
            for rep in range(1, MEM_REPEATS + 1):
                out = f"{OUT}/mem_mmap{mmap}_{key}_{rep}.json"
                if os.path.exists(out):
                    continue
                busy, waited, quiet = wait_for_idle(f"mem {key} mmap{mmap}")
                log(f"memory {key} mmap {mmap} repeat {rep}")
                res = memory_run(MODELS[key], mmap)
                res.update({"model": key, "mmap": mmap, "repeat": rep, "busy_before_pct": busy, "quiet": quiet,
                            "file_gib": os.path.getsize(MODELS[key]) / 2**30})
                json.dump(res, open(out, "w", encoding="utf-8"), indent=1)
    log("finished")


if __name__ == "__main__":
    main()
