import argparse
import csv
import glob
import os
import random

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy.io
from scipy.linalg import eigh


DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def rolling_avg(arr, window_size=7):
    arr = np.array(arr, dtype=float)
    if len(arr) == 0:
        return arr
    if len(arr) < window_size:
        return np.array([np.mean(arr[:i + 1]) for i in range(len(arr))], dtype=float)
    ret = np.cumsum(arr, dtype=float)
    ret[window_size:] = ret[window_size:] - ret[:-window_size]
    avg = ret[window_size - 1:] / window_size
    prefix = [np.mean(arr[:i + 1]) for i in range(window_size - 1)]
    return np.concatenate((prefix, avg))


def first_round_at_or_above(accs, threshold=0.8):
    for idx, val in enumerate(accs, start=1):
        if val >= threshold:
            return idx
    return ""


def normalized_aulc(accs, first_n):
    if len(accs) == 0:
        return float("nan")
    arr = np.asarray(accs[: min(first_n, len(accs))], dtype=float)
    if len(arr) == 1:
        return float(arr[0])
    x = np.arange(len(arr), dtype=float)
    area = np.trapz(arr, x=x)
    return float(area / max(len(arr) - 1, 1))


def instability_window(accs, start_round=6, end_round=20):
    if len(accs) < start_round + 1:
        return float("nan")
    start_idx = max(start_round - 1, 0)
    end_idx = min(end_round, len(accs))
    arr = np.asarray(accs[start_idx:end_idx], dtype=float)
    if len(arr) < 2:
        return float("nan")
    return float(np.mean(np.abs(np.diff(arr))))


def summarize_strategy(accs):
    arr = np.array(accs, dtype=float)
    return {
        "n_rounds": len(arr),
        "mean_raw_acc": float(arr.mean()) if len(arr) else float("nan"),
        "std_raw_acc": float(arr.std()) if len(arr) else float("nan"),
        "mean_abs_diff": float(np.abs(np.diff(arr)).mean()) if len(arr) > 1 else 0.0,
        "meanacc_at_5": float(arr[:5].mean()) if len(arr) else float("nan"),
        "meanacc_at_10": float(arr[:10].mean()) if len(arr) else float("nan"),
        "meanacc_at_20": float(arr[:20].mean()) if len(arr) else float("nan"),
        "aulc10": normalized_aulc(arr, 10),
        "aulc20": normalized_aulc(arr, 20),
        "ttt_0p8": first_round_at_or_above(arr, 0.8),
        "instability_6_20": instability_window(arr, 6, 20),
        "tailacc_last10": float(arr[-10:].mean()) if len(arr) >= 1 else float("nan"),
    }


def load_subject_data(subject_id: int, data_root: str):
    files = sorted(glob.glob(os.path.join(data_root, f"B0{subject_id}0*.mat")))
    all_x, all_y = [], []
    for f in files:
        mat = scipy.io.loadmat(f)
        data = np.asarray(mat["data"], dtype=np.float32)
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))
        all_x.append(x)
        all_y.append(label)
    x = np.concatenate(all_x, axis=0)
    y = np.concatenate(all_y, axis=0)
    return x, y


def load_source_training(exclude_subject: int, data_root: str):
    train_x, train_y = [], []
    for mat_path in sorted(glob.glob(os.path.join(data_root, "B0*.mat"))):
        filename = os.path.basename(mat_path)
        sub_id = int(filename[1:3])
        if sub_id == exclude_subject or (not filename.endswith("T.mat")):
            continue
        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))
        train_x.append(x)
        train_y.append(label)
    x = np.concatenate(train_x, axis=0)
    y = np.concatenate(train_y, axis=0)
    return x, y


def sym_eig(mat: np.ndarray):
    vals, vecs = eigh(mat)
    vals = np.clip(vals, 1e-10, None)
    return vals, vecs


def mat_log_spd(mat: np.ndarray) -> np.ndarray:
    vals, vecs = sym_eig(mat)
    return (vecs * np.log(vals)) @ vecs.T


def mat_exp_sym(mat: np.ndarray) -> np.ndarray:
    vals, vecs = eigh(mat)
    return (vecs * np.exp(vals)) @ vecs.T


def mat_inv_sqrt_spd(mat: np.ndarray) -> np.ndarray:
    vals, vecs = sym_eig(mat)
    return (vecs * (1.0 / np.sqrt(vals))) @ vecs.T


def trial_covariance(trial_2d: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    cov = trial_2d @ trial_2d.T
    cov = cov / max(np.trace(cov), eps)
    cov = cov + eps * np.eye(cov.shape[0], dtype=np.float64)
    return cov.astype(np.float64)


def logeuclid_mean(covs: np.ndarray) -> np.ndarray:
    logs = np.stack([mat_log_spd(c) for c in covs], axis=0)
    return mat_exp_sym(logs.mean(axis=0))


def riemann_distance(a: np.ndarray, b: np.ndarray) -> float:
    a_inv_sqrt = mat_inv_sqrt_spd(a)
    middle = a_inv_sqrt @ b @ a_inv_sqrt
    vals, _ = sym_eig(middle)
    return float(np.sqrt(np.sum(np.log(vals) ** 2)))


def parse_args():
    parser = argparse.ArgumentParser(description="Stage-1 MDM no-update chronological replay for BCI IV 2b.")
    parser.add_argument("--target_subject", type=int, required=True)
    parser.add_argument("--data_root", type=str, default=DATA_ROOT_2B)
    parser.add_argument("--init_trials", type=int, default=20)
    parser.add_argument("--batch_size_online", type=int, default=10)
    parser.add_argument("--max_rounds", type=int, default=69)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    os.makedirs(args.output_dir, exist_ok=True)

    rounds_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_mdm_stage1_rounds.csv")
    summary_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_mdm_stage1_summary.csv")
    output_png = os.path.join(args.output_dir, f"sub{args.target_subject}_mdm_stage1_curve.png")

    x_src, y_src = load_source_training(args.target_subject, args.data_root)
    x_tgt, y_tgt = load_subject_data(args.target_subject, args.data_root)

    covs_src = np.stack([trial_covariance(trial) for trial in x_src], axis=0)
    covmean0 = logeuclid_mean(covs_src[y_src == 0])
    covmean1 = logeuclid_mean(covs_src[y_src == 1])

    remaining = len(x_tgt) - args.init_trials
    n_batches = min(remaining // args.batch_size_online, args.max_rounds)

    accs = []
    with open(rounds_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["target_subject", "seed", "strategy", "round", "history_trials", "current_trials", "test_acc"])
        for k in range(n_batches):
            start_idx = args.init_trials + k * args.batch_size_online
            end_idx = start_idx + args.batch_size_online
            cur_x = x_tgt[start_idx:end_idx]
            cur_y = y_tgt[start_idx:end_idx]
            preds = []
            for trial in cur_x:
                cov = trial_covariance(trial)
                d0 = riemann_distance(cov, covmean0)
                d1 = riemann_distance(cov, covmean1)
                preds.append(0 if d0 <= d1 else 1)
            pred = np.asarray(preds, dtype=np.int64)
            acc = float((pred == cur_y).mean())
            accs.append(acc)
            writer.writerow([args.target_subject, args.seed, "mdm_pretrained_no_update", k + 1, start_idx, len(cur_x), f"{acc:.6f}"])
            f.flush()
            print(f"Round {k + 1:02d} | HistTrials: {start_idx} -> CurTrials: {len(cur_x)} | Test Acc: {acc:.4f}")

    stats = summarize_strategy(accs)
    with open(summary_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "target_subject", "seed", "strategy", "n_rounds", "mean_raw_acc", "std_raw_acc",
            "mean_abs_diff", "meanacc_at_5", "meanacc_at_10", "meanacc_at_20",
            "aulc10", "aulc20", "ttt_0p8", "instability_6_20", "tailacc_last10",
        ])
        writer.writerow([
            args.target_subject, args.seed, "mdm_pretrained_no_update", stats["n_rounds"],
            f"{stats['mean_raw_acc']:.6f}", f"{stats['std_raw_acc']:.6f}", f"{stats['mean_abs_diff']:.6f}",
            f"{stats['meanacc_at_5']:.6f}", f"{stats['meanacc_at_10']:.6f}", f"{stats['meanacc_at_20']:.6f}",
            f"{stats['aulc10']:.6f}", f"{stats['aulc20']:.6f}", stats["ttt_0p8"],
            f"{stats['instability_6_20']:.6f}" if not np.isnan(stats["instability_6_20"]) else "",
            f"{stats['tailacc_last10']:.6f}",
        ])

    rounds = np.arange(1, len(accs) + 1)
    plt.figure(figsize=(10, 5))
    plt.plot(rounds, accs, "o--", color="#e66101", alpha=0.3)
    plt.plot(rounds, rolling_avg(accs, 7), "-", color="#e66101", linewidth=2.2, label="MDM no-update")
    plt.axhline(y=0.5, color="gray", linestyle=":", alpha=0.7)
    plt.xlabel("Online round")
    plt.ylabel("Accuracy")
    plt.title(f"MDM Stage-1 No-Update Replay (Sub{args.target_subject})")
    plt.ylim(0.2, 1.0)
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.savefig(output_png, dpi=220, bbox_inches="tight")
    plt.close()

    print(f"ROUNDS_CSV: {rounds_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"PLOT_PNG: {output_png}")


if __name__ == "__main__":
    main()
