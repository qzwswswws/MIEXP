import argparse
import csv
import glob
import os
import random
import sys

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy.io
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2


DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)


def load_subject_data(subject_id: int, data_root: str):
    files = sorted(glob.glob(os.path.join(data_root, f"B0{subject_id}0*.mat")))
    all_x, all_y = [], []
    for f in files:
        mat = scipy.io.loadmat(f)
        data = np.asarray(mat["data"], dtype=np.float32)
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]
        all_x.append(x)
        all_y.append(label)

    x = np.concatenate(all_x, axis=0)
    y = np.concatenate(all_y, axis=0)
    return x, y


def normalize_data(x_train, x_test=None):
    mean = float(x_train.mean())
    std = float(x_train.std())
    if std < 1e-6:
        std = 1.0
    x_tr_norm = ((x_train - mean) / std).astype(np.float32)
    if x_test is not None:
        x_te_norm = ((x_test - mean) / std).astype(np.float32)
        return x_tr_norm, x_te_norm, mean, std
    return x_tr_norm, mean, std


def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)

    total_loss, total_correct = 0.0, 0
    batch_size = 16

    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        _, logits = model(xb)
        loss = nn.CrossEntropyLoss()(logits, yb)

        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        total_loss += loss.item() * yb.size(0)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


def safe_split(tx: torch.Tensor, ty: torch.Tensor, seed: int):
    y_np = ty.cpu().numpy()
    unique, counts = np.unique(y_np, return_counts=True)
    if len(unique) < 2 or counts.min() < 2 or len(y_np) < 10:
        return tx, tx, ty, ty

    tx_sub, vx_sub, ty_sub, vy_sub = train_test_split(
        tx.cpu().numpy(),
        y_np,
        test_size=0.2,
        random_state=seed,
        stratify=y_np,
    )
    tx_sub = torch.from_numpy(tx_sub).to(tx.device)
    ty_sub = torch.from_numpy(ty_sub).to(ty.device)
    vx_sub = torch.from_numpy(vx_sub).to(tx.device)
    vy_sub = torch.from_numpy(vy_sub).to(ty.device)
    return tx_sub, vx_sub, ty_sub, vy_sub


def train_sim_model(strategy, tr_x, tr_y, device, pretrain_weights=None, epochs=15, seed=42):
    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)

    if strategy in ["pretrained_full", "pretrained_frozen_head"] and pretrain_weights:
        state = torch.load(pretrain_weights, map_location=device)
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        model.load_state_dict(state, strict=False)

    if strategy == "pretrained_frozen_head":
        for name, param in model.named_parameters():
            if "head" not in name:
                param.requires_grad = False
        optimizer = torch.optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=1e-3)
    else:
        lr = 2e-4 if strategy == "scratch" else 1e-4
        optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    tx = torch.from_numpy(tr_x).float().to(device)
    ty = torch.from_numpy(tr_y).long().to(device)
    tx_sub, vx_sub, ty_sub, vy_sub = safe_split(tx, ty, seed=seed)

    best_state = None
    best_va = -1.0

    for _ in range(epochs):
        run_epoch(model, tx_sub, ty_sub, optimizer=optimizer, device=device)
        model.eval()
        with torch.no_grad():
            _, va_acc = run_epoch(model, vx_sub, vy_sub, optimizer=None, device=device)

        if va_acc >= best_va:
            best_va = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_state:
        model.load_state_dict(best_state)
    return model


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


def summarize_strategy(accs):
    arr = np.array(accs, dtype=float)
    summary = {
        "n_rounds": len(arr),
        "mean_raw_acc": float(arr.mean()) if len(arr) else float("nan"),
        "std_raw_acc": float(arr.std()) if len(arr) else float("nan"),
        "mean_abs_diff": float(np.abs(np.diff(arr)).mean()) if len(arr) > 1 else 0.0,
        "early5_mean": float(arr[:5].mean()) if len(arr) >= 1 else float("nan"),
        "early10_mean": float(arr[:10].mean()) if len(arr) >= 1 else float("nan"),
        "early20_mean": float(arr[:20].mean()) if len(arr) >= 1 else float("nan"),
        "first_round_ge_0p8": first_round_at_or_above(arr, 0.8),
        "count_ge_0p8_early20": int((arr[:20] >= 0.8).sum()) if len(arr) else 0,
    }
    return summary


def plot_results(results_acc, target_subject, output_png):
    plt.figure(figsize=(12, 6))
    rounds = np.arange(1, len(next(iter(results_acc.values()))) + 1)

    configs = [
        ("scratch", "Scratch (Random Init)", "#9E9E9E", "o"),
        ("pretrained_full", "Pretrained + Full Finetune", "#2E7D32", "s"),
        ("pretrained_frozen_head", "Pretrained + Frozen Head", "#D32F2F", "^"),
    ]
    for key, label, color, marker in configs:
        raw_acc = results_acc[key]
        smooth_acc = rolling_avg(raw_acc, window_size=7)
        plt.plot(rounds, raw_acc, marker=marker, ls="--", color=color, alpha=0.2, lw=1)
        plt.plot(rounds, smooth_acc, ls="-", color=color, lw=2.3, label=f"{label} (Smoothed)")

    plt.axhline(y=0.5, color="gray", linestyle=":", alpha=0.7)
    plt.title(
        f"Online Few-Shot Adaptation (BCI 2b Sub{target_subject})\n"
        f"Chronological raw-per-round accuracy",
        fontsize=14,
        pad=15,
    )
    plt.xlabel("Online round", fontsize=12)
    plt.ylabel("Accuracy on incoming batch", fontsize=12)
    plt.ylim(0.3, 1.0)
    plt.grid(True, color="white", linewidth=1.5, alpha=0.7)
    plt.gca().set_facecolor("#F5F5F5")
    plt.legend(facecolor="white", framealpha=0.9, loc="lower right")
    plt.savefig(output_png, dpi=200, bbox_inches="tight")
    plt.close()


def parse_args():
    parser = argparse.ArgumentParser(description="Generic chronological online few-shot simulation for BCI IV 2b.")
    parser.add_argument("--target_subject", type=int, required=True)
    parser.add_argument("--data_root", type=str, default=DATA_ROOT_2B)
    parser.add_argument("--pretrain_weights", type=str, default="")
    parser.add_argument("--batch_size_online", type=int, default=10)
    parser.add_argument("--max_rounds", type=int, default=70)
    parser.add_argument("--train_epochs", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)

    os.makedirs(args.output_dir, exist_ok=True)
    rounds_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_rounds.csv")
    summary_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_summary.csv")
    output_png = os.path.join(args.output_dir, f"sub{args.target_subject}_curve.png")

    print(f"Loading data for Subject {args.target_subject}...")
    x, y = load_subject_data(args.target_subject, args.data_root)
    print(f"Total Trials: {len(x)}")

    n_batches = len(x) // args.batch_size_online
    n_batches = min(n_batches, args.max_rounds)

    strategies = ["scratch", "pretrained_full", "pretrained_frozen_head"]
    results_acc = {s: [] for s in strategies}

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Running chronological online simulation using {device}...")

    with open(rounds_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["target_subject", "seed", "strategy", "round", "history_trials", "current_trials", "test_acc"])

        for strategy in strategies:
            print(f"\n--- Strategy: {strategy} ---")
            cumulative_x = []
            cumulative_y = []

            for k in range(n_batches):
                start_idx = k * args.batch_size_online
                end_idx = start_idx + args.batch_size_online

                cur_x = x[start_idx:end_idx]
                cur_y = y[start_idx:end_idx]

                if k == 0:
                    cumulative_x.append(cur_x)
                    cumulative_y.append(cur_y)
                    continue

                hist_x = np.concatenate(cumulative_x, axis=0)
                hist_y = np.concatenate(cumulative_y, axis=0)
                tr_x_norm, te_x_norm, _, _ = normalize_data(hist_x, cur_x)

                model = train_sim_model(
                    strategy,
                    tr_x_norm,
                    hist_y,
                    device=device,
                    pretrain_weights=args.pretrain_weights,
                    epochs=args.train_epochs,
                    seed=args.seed,
                )

                model.eval()
                te_x_t = torch.from_numpy(te_x_norm).float().to(device)
                te_y_t = torch.from_numpy(cur_y).long().to(device)
                with torch.no_grad():
                    _, acc = run_epoch(model, te_x_t, te_y_t, device=device)

                print(
                    f"Round {k:02d} | HisTrials: {len(hist_x)} -> CurTrials: {len(cur_x)} | "
                    f"Test Acc: {acc:.4f}"
                )
                results_acc[strategy].append(acc)
                writer.writerow([args.target_subject, args.seed, strategy, k, len(hist_x), len(cur_x), f"{acc:.6f}"])
                f.flush()

                cumulative_x.append(cur_x)
                cumulative_y.append(cur_y)

                del model
                del te_x_t
                del te_y_t
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

    with open(summary_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "target_subject",
            "seed",
            "strategy",
            "n_rounds",
            "mean_raw_acc",
            "std_raw_acc",
            "mean_abs_diff",
            "early5_mean",
            "early10_mean",
            "early20_mean",
            "first_round_ge_0p8",
            "count_ge_0p8_early20",
        ])
        for strategy in strategies:
            stats = summarize_strategy(results_acc[strategy])
            writer.writerow([
                args.target_subject,
                args.seed,
                strategy,
                stats["n_rounds"],
                f"{stats['mean_raw_acc']:.6f}",
                f"{stats['std_raw_acc']:.6f}",
                f"{stats['mean_abs_diff']:.6f}",
                f"{stats['early5_mean']:.6f}",
                f"{stats['early10_mean']:.6f}",
                f"{stats['early20_mean']:.6f}",
                stats["first_round_ge_0p8"],
                stats["count_ge_0p8_early20"],
            ])

    plot_results(results_acc, args.target_subject, output_png)
    print(f"ROUNDS_CSV: {rounds_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"PLOT_PNG: {output_png}")


if __name__ == "__main__":
    main()
