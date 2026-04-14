import argparse
import csv
import datetime
import os
import subprocess
import sys


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PRETRAIN_SCRIPT = os.path.join(SCRIPT_DIR, "pretrain_loso_2b_generic.py")
SIM_SCRIPT = os.path.join(SCRIPT_DIR, "simulate_fewshot_2b_generic.py")


def parse_args():
    parser = argparse.ArgumentParser(description="Overnight 2b online-simulation baseline sweep.")
    parser.add_argument("--subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pretrain_epochs", type=int, default=15)
    parser.add_argument("--sim_epochs", type=int, default=20)
    parser.add_argument("--batch_size_online", type=int, default=10)
    parser.add_argument("--max_rounds", type=int, default=70)
    parser.add_argument("--output_root", type=str, default="")
    return parser.parse_args()


def run_and_stream(cmd, log_path):
    with open(log_path, "w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(
            cmd,
            cwd=SCRIPT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="")
            log_file.write(line)
        return proc.wait()


def main():
    args = parse_args()
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    if args.output_root:
        run_dir = args.output_root
    else:
        run_dir = os.path.join(SCRIPT_DIR, "overnight_runs", f"no_ea_subject_sweep_{timestamp}")
    os.makedirs(run_dir, exist_ok=True)

    manifest_csv = os.path.join(run_dir, "manifest.csv")
    python_exec = sys.executable

    with open(manifest_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "weights_path", "pretrain_log", "sim_log", "rounds_csv", "summary_csv", "curve_png"])

        for subject in args.subjects:
            subject_dir = os.path.join(run_dir, f"sub{subject}")
            os.makedirs(subject_dir, exist_ok=True)
            weights_path = os.path.join(subject_dir, f"loso_exclude_sub{subject}.pt")
            pretrain_log = os.path.join(subject_dir, "pretrain.log")
            sim_log = os.path.join(subject_dir, "simulate.log")
            rounds_csv = os.path.join(subject_dir, f"sub{subject}_rounds.csv")
            summary_csv = os.path.join(subject_dir, f"sub{subject}_summary.csv")
            curve_png = os.path.join(subject_dir, f"sub{subject}_curve.png")

            print(f"\n{'=' * 72}")
            print(f"Subject {subject}: LOSO pretrain -> chronological online simulation")
            print(f"{'=' * 72}")

            pretrain_cmd = [
                python_exec,
                "-u",
                PRETRAIN_SCRIPT,
                "--exclude_subject", str(subject),
                "--save_path", weights_path,
                "--epochs", str(args.pretrain_epochs),
                "--seed", str(args.seed),
            ]
            code = run_and_stream(pretrain_cmd, pretrain_log)
            if code != 0:
                raise RuntimeError(f"Pretraining failed for subject {subject}. See {pretrain_log}")

            sim_cmd = [
                python_exec,
                "-u",
                SIM_SCRIPT,
                "--target_subject", str(subject),
                "--pretrain_weights", weights_path,
                "--seed", str(args.seed),
                "--train_epochs", str(args.sim_epochs),
                "--batch_size_online", str(args.batch_size_online),
                "--max_rounds", str(args.max_rounds),
                "--output_dir", subject_dir,
            ]
            code = run_and_stream(sim_cmd, sim_log)
            if code != 0:
                raise RuntimeError(f"Simulation failed for subject {subject}. See {sim_log}")

            writer.writerow([subject, weights_path, pretrain_log, sim_log, rounds_csv, summary_csv, curve_png])
            f.flush()

    print(f"\nRUN_DIR: {run_dir}")
    print(f"MANIFEST: {manifest_csv}")


if __name__ == "__main__":
    main()
