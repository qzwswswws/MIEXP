"""
批量通道退化实验运行器
用法: nohup python -u run_degradation.py > run_degradation.log 2>&1 &
"""
import os
import sys
import subprocess
import datetime

PYTHON = "/home/woqiu/anaconda3/envs/eegconformer/bin/python"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conformer_degradation.py")

# 只跑尚未有 baseline 的 3 种配置（full 已在阶段B完成）
CONFIGS = ["central8", "c3czc4", "c3c4"]
SUBJECTS = list(range(1, 10))
EPOCHS = 250
WINDOW_SIZE = 8
SEED = 42

def main():
    results = []
    total_start = datetime.datetime.now()

    print(f"{'='*70}")
    print(f"  通道退化批量实验")
    print(f"  配置: {CONFIGS}")
    print(f"  被试: {SUBJECTS}")
    print(f"  Epochs: {EPOCHS}")
    print(f"  开始时间: {total_start.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")

    for config in CONFIGS:
        for sub in SUBJECTS:
            cmd = [
                PYTHON, "-u", SCRIPT,
                "--subject", str(sub),
                "--channel_config", config,
                "--epochs", str(EPOCHS),
                "--window_size", str(WINDOW_SIZE),
                "--seed", str(SEED),
            ]
            print(f"\n>>> 运行: Subject {sub}, Config {config}")
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  cwd=os.path.dirname(os.path.abspath(__file__)))

            # 打印 stdout
            print(proc.stdout[-500:] if len(proc.stdout) > 500 else proc.stdout)
            if proc.stderr:
                # 只打印最后几行 stderr (过滤掉 warnings)
                err_lines = proc.stderr.strip().split('\n')
                for line in err_lines[-5:]:
                    print(f"  STDERR: {line}")

            # 提取 RESULT_CSV 行
            for line in proc.stdout.split('\n'):
                if line.startswith('RESULT_CSV:'):
                    results.append(line.replace('RESULT_CSV: ', ''))

    total_end = datetime.datetime.now()
    print(f"\n\n{'='*70}")
    print(f"  全部完成! 总耗时: {total_end - total_start}")
    print(f"{'='*70}")

    # 保存汇总
    summary_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "results_summaries", "degradation_4class.csv"
    )
    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    with open(summary_path, 'w') as f:
        f.write("subject,channel_config,n_channels,n_classes,window_size,seed,epochs,best_acc,aver_acc,duration\n")
        for r in results:
            f.write(r + '\n')
    print(f"\n结果已保存到: {summary_path}")


if __name__ == '__main__':
    main()
