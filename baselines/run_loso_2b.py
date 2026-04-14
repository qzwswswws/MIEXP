"""
Batch runner for Leave-One-Subject-Out (LOSO) cross-validation on BCI IV 2b.
"""

from __future__ import annotations

import csv
import datetime
import math
import os
import shutil
import subprocess
from pathlib import Path

PYTHON = "/home/woqiu/anaconda3/envs/eegconformer/bin/python"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conformer_2b_loso.py")

SUBJECTS = list(range(1, 10))
SEED = 42
EPOCHS = 100
WINDOW_SIZE = 8

def safe_mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")

def safe_std(values: list[float]) -> float:
    if len(values) <= 1:
        return 0.0
    mean_val = safe_mean(values)
    return math.sqrt(sum((v - mean_val) ** 2 for v in values) / (len(values) - 1))

def run_test_subject(base_dir: str, test_subject: int, seed: int) -> list[str]:
    cmd = [
        PYTHON,
        "-u",
        SCRIPT,
        "--test_subject", str(test_subject),
        "--epochs", str(EPOCHS),
        "--window_size", str(WINDOW_SIZE),
        "--seed", str(seed),
    ]

    print(f">>> Running LOSO testing on subject={test_subject}, training on others... (epochs={EPOCHS})")
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=base_dir,
    )

    if proc.stdout:
        print(proc.stdout[-1200:] if len(proc.stdout) > 1200 else proc.stdout)
    if proc.stderr:
        err_lines = proc.stderr.strip().split("\n")
        for line in err_lines[-5:]:
            print(f"  STDERR: {line}")

    result_row = None
    for line in proc.stdout.split("\n"):
        if line.startswith("RESULT_CSV:"):
            result_row = line.replace("RESULT_CSV: ", "").split(",")
            break

    if result_row is None:
        return [str(test_subject), str(seed), "b2_loso", "3", "2", "", "", "failed", ""]

    target_id, model_name, n_channels, n_classes, window_size, result_seed, epochs, best_acc, aver_acc, duration = result_row
    return [target_id, result_seed, model_name, n_channels, n_classes, best_acc, aver_acc, "fresh_run", duration]

def write_summary(raw_rows: list[list[str]], summary_path: Path) -> None:
    best_accs = []
    aver_accs = []
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["test_subject", "seed", "best_acc", "aver_acc"])
        for row in raw_rows:
            if row[7] == "failed":
                continue
            best = float(row[5])
            aver = float(row[6])
            best_accs.append(best)
            aver_accs.append(aver)
            writer.writerow([row[0], row[1], f"{best:.6f}", f"{aver:.6f}"])
        
        writer.writerow([])
        writer.writerow(["overall_loso", len(best_accs), f"{safe_mean(best_accs):.6f} ± {safe_std(best_accs):.6f}", f"{safe_mean(aver_accs):.6f} ± {safe_std(aver_accs):.6f}"])

def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    summary_dir = Path(base_dir).parent / "results_summaries"
    summary_dir.mkdir(exist_ok=True)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_path = summary_dir / f"bciiv2b_loso_9sub_raw_{ts}.csv"
    summary_path = summary_dir / f"bciiv2b_loso_9sub_summary_{ts}.csv"
    latest_raw = summary_dir / "bciiv2b_loso_9sub_raw_latest.csv"
    latest_summary = summary_dir / "bciiv2b_loso_9sub_summary_latest.csv"
    total_start = datetime.datetime.now()

    print(f"{'=' * 72}")
    print("  BCI IV 2b LOSO (Leave-One-Subject-Out) Batch Runner")
    print(f"  Test Subjects: {SUBJECTS}")
    print(f"  Seed:          {SEED}")
    print(f"  Epochs:        {EPOCHS}")
    print(f"  Start:         {total_start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'=' * 72}\n")

    raw_rows = []
    for test_subject in SUBJECTS:
        raw_rows.append(run_test_subject(base_dir, test_subject, SEED))

    with raw_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["test_subject", "seed", "model_name", "n_channels", "n_classes", "best_acc", "aver_acc", "source", "duration"])
        writer.writerows(raw_rows)

    write_summary(raw_rows, summary_path)
    shutil.copyfile(raw_path, latest_raw)
    shutil.copyfile(summary_path, latest_summary)

    total_end = datetime.datetime.now()
    print(f"\n{'=' * 72}")
    print(f"  LOSO finished. Total duration: {total_end - total_start}")
    print(f"  Summary saved to: {summary_path}")
    print(f"{'=' * 72}")

if __name__ == "__main__":
    main()
