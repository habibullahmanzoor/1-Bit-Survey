"""Controlled-placement throughput rounds (amendment of 2026-12-03 in
../protocol/revision-efficiency-plan.md). Resumable.

    .venv/Scripts/python.exe -u run_efficiency_controlled.py
"""
import csv
import ctypes
import ctypes.wintypes as wt
import json
import os
import random
import subprocess
import sys
import time

import run_efficiency_revision as base

os.chdir(os.path.dirname(os.path.abspath(__file__)))
ROUNDS, SEED = 5, 0
MASKS = {4: 0x55, 8: 0x5555}     # one logical processor on each of 4 / 8 performance cores
HIGH_PRIORITY_CLASS = 0x00000080
OUT = "logs/rev_eff_pinned"
os.makedirs(OUT, exist_ok=True)
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = ctypes.c_void_p
k32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
k32.CloseHandle.argtypes = [ctypes.c_void_p]


class SPS(ctypes.Structure):
    _fields_ = [("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte),
                ("BatteryLifePercent", ctypes.c_ubyte), ("SystemStatusFlag", ctypes.c_ubyte),
                ("BatteryLifeTime", wt.DWORD), ("BatteryFullLifeTime", wt.DWORD)]


def power():
    s = SPS()
    k32.GetSystemPowerStatus(ctypes.byref(s))
    return s.ACLineStatus == 1, bool(s.BatteryFlag & 8), s.BatteryLifePercent


def wait_ready(tag):
    start, noted = time.time(), False
    while True:
        ac, charging, pct = power()
        if ac and not charging:
            busy = base.system_busy_percent()
            if busy <= 15:
                return busy, pct
        elif not noted:
            base.log(f"{tag}: waiting (on AC {ac}, charging {charging}, battery {pct}%)")
            noted = True
        if time.time() - start > 3 * 3600:
            sys.exit("machine not ready after three hours; rerun later")
        time.sleep(30)


def bench(path, threads):
    cmd = [base.BIN, "-m", path, "-t", str(threads), "-p", "512", "-n", "128", "-r", "5", "-o", "csv"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                            creationflags=HIGH_PRIORITY_CLASS)
    handle = k32.OpenProcess(0x0200 | 0x0400, False, proc.pid)
    ok = bool(k32.SetProcessAffinityMask(handle, MASKS[threads]))
    k32.CloseHandle(handle)
    out = proc.communicate()[0]
    return proc.returncode, ok, list(csv.DictReader(out.splitlines()))


def main():
    rng = random.Random(SEED)
    combos = [(k, t) for k in base.MODELS for t in base.THREADS]
    for rnd in range(1, ROUNDS + 1):
        order = combos[:]
        rng.shuffle(order)
        for pos, (key, t) in enumerate(order):
            out = f"{OUT}/speed_r{rnd}_{key}_t{t}.json"
            if os.path.exists(out):
                continue
            busy, pct = wait_ready(f"r{rnd} {key} t{t}")
            base.log(f"round {rnd} ({pos + 1}/{len(order)}) {key} threads {t} busy {busy:.1f}% battery {pct}%")
            rc, pinned, rows = bench(base.MODELS[key], t)
            assert rc == 0 and pinned and rows, (rc, pinned, len(rows))
            json.dump({"round": rnd, "position": pos, "model": key, "threads": t, "busy_before_pct": busy,
                       "battery_pct": pct, "rows": rows}, open(out, "w", encoding="utf-8"), indent=1)
    base.log("finished")


if __name__ == "__main__":
    main()
