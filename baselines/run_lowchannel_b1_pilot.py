"""
Low-channel Batch 1 pilot 运行器

Batch 1 原则:
- 只改分类头
- 其余结构保持与 baseline 退化脚本一致

优先验证场景:
- c3c4 / 2分类
- c3czc4 / 4分类
- c3c4 / 4分类
"""

import csv
import datetime
import os
import subprocess

PYTHON = "/home/woqiu/anaconda3/envs/eegconformer/bin/python"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conformer_lowchannel_b1_poolhead.py")

SUBJECTS = [1, 3, 5, 8, 9]
EXPERIMENTS = [
    {"channel_config": "c3c4", "classes": "1,2", "tag": "c3c4_cls2"},
    {"channel_config": "c3czc4", "classes": "1,2,3,4", "tag": "c3czc4_cls4"},
    {"channel_config": "c3c4", "classes": "1,2,3,4", "tag": "c3c4_cls4"},
]

EPOCHS = 250
WINDOW_SIZE = 8
SEED = 42


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    summary_dir = os.path.join(base_dir, "..", "results_summaries")
    os.makedirs(summary_dir, exist_ok=True)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_path = os.path.join(summary_dir, f"lowchannel_b1_pilot_{ts}.csv")
    results = []
    total_start = datetime.datetime.now()

    print(f"{'=' * 72}")
    print("  Low-Channel Batch 1 pilot")
    print(f"  Subjects: {SUBJECTS}")
    print(f"  Experiments: {[exp['tag'] for exp in EXPERIMENTS]}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  Start: {total_start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'=' * 72}\n")

    for exp in EXPERIMENTS:
        for subject in SUBJECTS:
            cmd = [
                PYTHON, "-u", SCRIPT,
                "--subject", str(subject),
                "--channel_config", exp["channel_config"],
                "--classes", exp["classes"],
                "--epochs", str(EPOCHS),
                "--window_size", str(WINDOW_SIZE),
                "--seed", str(SEED),
            ]

            print(f">>> Running subject={subject}, tag={exp['tag']}")
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=base_dir,
            )

            if proc.stdout:
                print(proc.stdout[-800:] if len(proc.stdout) > 800 else proc.stdout)
            if proc.stderr:
                err_lines = proc.stderr.strip().split('\n')
                for line in err_lines[-5:]:
                    print(f"  STDERR: {line}")

            result_row = None
            for line in proc.stdout.split('\n'):
                if line.startswith("RESULT_CSV:"):
                    result_row = line.replace("RESULT_CSV: ", "").split(",")
                    break

            if result_row is None:
                results.append([
                    "lowchannel_b1_poolhead",
                    subject,
                    exp["channel_config"],
                    exp["classes"],
                    "",
                    "",
                    "FAILED",
                ])
            else:
                subject_id, channel_config, n_channels, n_classes, window_size, seed, epochs, best_acc, aver_acc, duration = result_row
                results.append([
                    "lowchannel_b1_poolhead",
                    subject_id,
                    channel_config,
                    exp["classes"],
                    best_acc,
                    aver_acc,
                    duration,
                ])

    with open(summary_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "model_tag",
            "subject",
            "channel_config",
            "classes",
            "best_acc",
            "aver_acc",
            "duration",
        ])
        writer.writerows(results)

    total_end = datetime.datetime.now()
    print(f"\n{'=' * 72}")
    print(f"  Pilot finished. Total duration: {total_end - total_start}")
    print(f"  Summary saved to: {summary_path}")
    print(f"{'=' * 72}")


if __name__ == "__main__":
    main()
