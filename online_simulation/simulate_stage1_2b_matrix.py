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

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2


DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"

DEFAULT_STRATEGIES = [
    "scratch",
    "pretrained_no_update",
    "pretrained_online_ea",
    "pretrained_online_ea_upper_refit",
    "pretrained_upper_refit_no_ea",
]

WEIGHTED_REFIT_STRATEGIES = {
    "pretrained_online_ea_upper_refit_3factor",
    "pretrained_upper_refit_no_ea_3factor",
}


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


def load_source_stats(exclude_subject: int, data_root: str):
    train_x = []
    for mat_path in sorted(glob.glob(os.path.join(data_root, "B0*.mat"))):
        filename = os.path.basename(mat_path)
        sub_id = int(filename[1:3])
        if sub_id == exclude_subject or (not filename.endswith("T.mat")):
            continue
        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]
        train_x.append(x)

    x_tr = np.concatenate(train_x, axis=0)
    mean = float(x_tr.mean())
    std = float(x_tr.std())
    if std < 1e-6:
        std = 1.0
    return mean, std


def normalize_with_stats(x, mean: float, std: float):
    return ((x - mean) / std).astype(np.float32)


def compute_stats(x):
    mean = float(x.mean())
    std = float(x.std())
    if std < 1e-6:
        std = 1.0
    return mean, std


def compute_trial_covariance(trial_2d: np.ndarray):
    cov = trial_2d @ trial_2d.T
    denom = float(trial_2d.shape[1])
    if denom > 0:
        cov = cov / denom
    tr = float(np.trace(cov))
    if tr > 1e-8:
        cov = cov / tr
    return cov


def inverse_sqrtm_psd(mat: np.ndarray, eps: float = 1e-6):
    vals, vecs = np.linalg.eigh(mat)
    vals = np.clip(vals, eps, None)
    inv_sqrt = vecs @ np.diag(vals ** -0.5) @ vecs.T
    return inv_sqrt.astype(np.float32)


def compute_online_ea_matrix(hist_x: np.ndarray):
    # hist_x: [N, 1, C, T]
    c = hist_x.shape[2]
    if hist_x.shape[0] == 0:
        return np.eye(c, dtype=np.float32)

    covs = []
    for i in range(hist_x.shape[0]):
        trial = hist_x[i, 0]
        covs.append(compute_trial_covariance(trial))
    ref_cov = np.mean(np.stack(covs, axis=0), axis=0)
    ref_cov += np.eye(c, dtype=np.float32) * 1e-6
    return inverse_sqrtm_psd(ref_cov)


def apply_alignment(x: np.ndarray, align_mat: np.ndarray):
    out = np.empty_like(x, dtype=np.float32)
    for i in range(x.shape[0]):
        out[i, 0] = align_mat @ x[i, 0]
    return out


def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu"), sample_weights=None):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)

    total_loss, total_correct = 0.0, 0
    total_weight = 0.0
    batch_size = 16
    criterion = nn.CrossEntropyLoss(reduction="none")

    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        wb = sample_weights[idx] if sample_weights is not None else None
        _, logits = model(xb)
        loss_vec = criterion(logits, yb)
        if wb is not None:
            denom = wb.sum().clamp_min(1e-6)
            loss = (loss_vec * wb).sum() / denom
            total_loss += float((loss_vec.detach() * wb.detach()).sum().item())
            total_weight += float(denom.item())
        else:
            loss = loss_vec.mean()
            total_loss += loss.item() * yb.size(0)
            total_weight += float(yb.size(0))

        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    denom = max(total_weight, 1e-6)
    return total_loss / denom, total_correct / n


def safe_chrono_split(tx: torch.Tensor, ty: torch.Tensor, tw: torch.Tensor | None = None):
    n = tx.size(0)
    if n < 10:
        return tx, tx, ty, ty, tw, tw

    split_idx = max(int(n * 0.8), 1)
    if split_idx >= n:
        return tx, tx, ty, ty, tw, tw

    tx_sub, vx_sub = tx[:split_idx], tx[split_idx:]
    ty_sub, vy_sub = ty[:split_idx], ty[split_idx:]
    tw_sub = tw[:split_idx] if tw is not None else None
    vw_sub = tw[split_idx:] if tw is not None else None

    y_train = ty_sub.detach().cpu().numpy()
    y_val = vy_sub.detach().cpu().numpy()
    if len(np.unique(y_train)) < 2 or len(np.unique(y_val)) < 2:
        return tx, tx, ty, ty, tw, tw
    return tx_sub, vx_sub, ty_sub, vy_sub, tw_sub, vw_sub


def build_model(pretrain_weights, device):
    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    if pretrain_weights:
        state = torch.load(pretrain_weights, map_location=device)
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        model.load_state_dict(state, strict=False)
    return model


def configure_upper_refit(model: ConformerB2, last_n_blocks: int):
    for p in model.parameters():
        p.requires_grad = False

    total_blocks = len(model.encoder)
    start_idx = max(total_blocks - last_n_blocks, 0)
    for idx in range(start_idx, total_blocks):
        for p in model.encoder[idx].parameters():
            p.requires_grad = True

    for p in model.head.parameters():
        p.requires_grad = True


def loss_beta_for_round(current_round: int) -> float:
    if current_round <= 3:
        return 0.0
    if current_round <= 10:
        return 0.6
    if current_round <= 20:
        return 0.8
    return 1.0


def proto_gamma_for_round(current_round: int) -> float:
    if current_round < 5:
        return 0.0
    if current_round <= 10:
        return 0.5
    if current_round <= 20:
        return 0.7
    return 0.9


def time_decay_for_round(current_round: int) -> float:
    if current_round <= 10:
        return 0.82
    if current_round <= 20:
        return 0.90
    return 0.96


def collect_features_and_losses(model, x_np, y_np, device):
    tx = torch.from_numpy(x_np).float().to(device)
    ty = torch.from_numpy(y_np).long().to(device)
    criterion = nn.CrossEntropyLoss(reduction="none")
    feats, losses = [], []
    model.eval()
    with torch.no_grad():
        for start in range(0, tx.size(0), 32):
            xb = tx[start:start + 32]
            yb = ty[start:start + 32]
            pooled, logits = model(xb)
            loss_vec = criterion(logits, yb)
            feats.append(pooled.cpu().numpy())
            losses.append(loss_vec.cpu().numpy())
    return np.concatenate(feats, axis=0), np.concatenate(losses, axis=0)


def update_loss_ema(prev_ema: np.ndarray, new_losses: np.ndarray):
    updated = prev_ema.astype(np.float32, copy=True)
    new_losses = new_losses.astype(np.float32, copy=False)
    nan_mask = np.isnan(updated)
    updated[nan_mask] = new_losses[nan_mask]
    updated[~nan_mask] = 0.7 * updated[~nan_mask] + 0.3 * new_losses[~nan_mask]
    return updated


def compute_three_factor_weights(
    model,
    hist_x_proc: np.ndarray,
    hist_y: np.ndarray,
    hist_round_added: np.ndarray,
    hist_loss_ema: np.ndarray,
    current_round: int,
    device,
):
    n = len(hist_y)
    if n == 0:
        empty = np.zeros(0, dtype=np.float32)
        return {
            "time": empty,
            "loss": empty,
            "proto": empty,
            "final": empty,
        }

    time_decay = time_decay_for_round(current_round)
    deltas = np.maximum(current_round - hist_round_added.astype(np.int32), 0)
    w_time = np.power(time_decay, deltas, dtype=np.float64)

    beta = loss_beta_for_round(current_round)
    if beta <= 0.0:
        w_loss = np.ones(n, dtype=np.float64)
    else:
        valid = hist_loss_ema[~np.isnan(hist_loss_ema)]
        if len(valid) == 0:
            w_loss = np.ones(n, dtype=np.float64)
        else:
            median_loss = float(np.median(valid))
            if median_loss < 1e-6:
                median_loss = 1.0
            q = hist_loss_ema.astype(np.float64) / median_loss
            q[np.isnan(q)] = 1.0
            w_loss = np.exp(-beta * np.maximum(0.0, q - 1.0))
            w_loss = np.clip(w_loss, 0.35, 1.0)

    gamma = proto_gamma_for_round(current_round)
    class_counts = [int((hist_y == cls).sum()) for cls in np.unique(hist_y)]
    enable_proto = gamma > 0.0 and len(class_counts) >= 2 and min(class_counts) >= 8
    w_proto = np.ones(n, dtype=np.float64)
    if enable_proto:
        features, _ = collect_features_and_losses(model, hist_x_proc, hist_y, device)
        for cls in np.unique(hist_y):
            idx = np.where(hist_y == cls)[0]
            cls_feats = features[idx]
            center = cls_feats.mean(axis=0, keepdims=True)
            dists = np.linalg.norm(cls_feats - center, axis=1)
            median_dist = float(np.median(dists))
            if median_dist < 1e-6:
                median_dist = 1.0
            scaled = dists / median_dist
            cls_w = np.exp(-gamma * np.maximum(0.0, scaled - 1.0))
            w_proto[idx] = np.clip(cls_w, 0.4, 1.0)

    weights = w_time * w_loss * w_proto
    weights = weights.astype(np.float64)
    for cls in np.unique(hist_y):
        idx = hist_y == cls
        cls_mean = float(weights[idx].mean())
        if cls_mean > 1e-6:
            weights[idx] = weights[idx] / cls_mean

    global_mean = float(weights.mean())
    if global_mean > 1e-6:
        weights = weights / global_mean
    final_weights = np.clip(weights, 0.25, 2.5).astype(np.float32)
    return {
        "time": w_time.astype(np.float32),
        "loss": w_loss.astype(np.float32),
        "proto": w_proto.astype(np.float32),
        "final": final_weights,
    }


def train_model_for_strategy(
    strategy,
    tr_x,
    tr_y,
    device,
    pretrain_weights,
    epochs,
    seed,
    refit_last_n_blocks,
    sample_weights=None,
):
    if strategy == "scratch":
        model = build_model(pretrain_weights=None, device=device)
        optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)
    elif strategy in [
        "pretrained_online_ea_upper_refit",
        "pretrained_upper_refit_no_ea",
        "pretrained_online_ea_upper_refit_3factor",
        "pretrained_upper_refit_no_ea_3factor",
    ]:
        model = build_model(pretrain_weights=pretrain_weights, device=device)
        configure_upper_refit(model, last_n_blocks=refit_last_n_blocks)
        trainable = [p for p in model.parameters() if p.requires_grad]
        optimizer = torch.optim.Adam(trainable, lr=1e-4)
    else:
        raise ValueError(f"Training strategy not supported: {strategy}")

    tx = torch.from_numpy(tr_x).float().to(device)
    ty = torch.from_numpy(tr_y).long().to(device)
    tw = torch.from_numpy(sample_weights).float().to(device) if sample_weights is not None else None
    tx_sub, vx_sub, ty_sub, vy_sub, tw_sub, _ = safe_chrono_split(tx, ty, tw)

    best_state = None
    best_va = -1.0
    for _ in range(epochs):
        run_epoch(model, tx_sub, ty_sub, optimizer=optimizer, device=device, sample_weights=tw_sub)
        model.eval()
        with torch.no_grad():
            _, va_acc = run_epoch(model, vx_sub, vy_sub, optimizer=None, device=device)
        if va_acc >= best_va:
            best_va = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_state:
        model.load_state_dict(best_state)
    return model


def evaluate_model(model, x_eval, y_eval, device):
    te_x_t = torch.from_numpy(x_eval).float().to(device)
    te_y_t = torch.from_numpy(y_eval).long().to(device)
    model.eval()
    with torch.no_grad():
        _, acc = run_epoch(model, te_x_t, te_y_t, optimizer=None, device=device)
    return acc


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
    summary = {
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
    return summary


def plot_results(results_acc, target_subject, output_png):
    plt.figure(figsize=(12, 7))
    rounds = np.arange(1, len(next(iter(results_acc.values()))) + 1)
    configs = [
        ("scratch", "Scratch", "#9E9E9E", "o"),
        ("pretrained_no_update", "Pretrained No-Update", "#1E88E5", "D"),
        ("pretrained_online_ea", "Pretrained + Online EA", "#2E7D32", "s"),
        ("pretrained_online_ea_upper_refit", "Pretrained + EA + Upper Refit", "#F4511E", "^"),
        ("pretrained_upper_refit_no_ea", "Pretrained + Upper Refit (No EA)", "#8E24AA", "v"),
        ("pretrained_online_ea_upper_refit_3factor", "Pretrained + EA + Upper Refit + 3Factor", "#D81B60", "P"),
        ("pretrained_upper_refit_no_ea_3factor", "Pretrained + Upper Refit + 3Factor", "#5E35B1", "X"),
    ]
    for key, label, color, marker in configs:
        if key not in results_acc:
            continue
        raw_acc = results_acc[key]
        smooth_acc = rolling_avg(raw_acc, window_size=7)
        plt.plot(rounds, raw_acc, marker=marker, ls="--", color=color, alpha=0.18, lw=1)
        plt.plot(rounds, smooth_acc, ls="-", color=color, lw=2.2, label=label)

    plt.axhline(y=0.5, color="gray", linestyle=":", alpha=0.7)
    plt.title(
        f"Stage-1 Chronological Simulation (BCI 2b Sub{target_subject})\n"
        f"Raw-per-round accuracy",
        fontsize=14,
        pad=15,
    )
    plt.xlabel("Online round", fontsize=12)
    plt.ylabel("Accuracy on incoming batch", fontsize=12)
    plt.ylim(0.3, 1.0)
    plt.grid(True, color="white", linewidth=1.5, alpha=0.7)
    plt.gca().set_facecolor("#F5F5F5")
    plt.legend(facecolor="white", framealpha=0.9, loc="lower right")
    plt.savefig(output_png, dpi=220, bbox_inches="tight")
    plt.close()


def parse_args():
    parser = argparse.ArgumentParser(description="Stage-1 chronological online simulation for BCI IV 2b.")
    parser.add_argument("--target_subject", type=int, required=True)
    parser.add_argument("--data_root", type=str, default=DATA_ROOT_2B)
    parser.add_argument("--pretrain_weights", type=str, required=True)
    parser.add_argument("--strategies", nargs="+", default=DEFAULT_STRATEGIES)
    parser.add_argument("--init_trials", type=int, default=20)
    parser.add_argument("--batch_size_online", type=int, default=10)
    parser.add_argument("--max_rounds", type=int, default=70)
    parser.add_argument("--train_epochs", type=int, default=20)
    parser.add_argument("--refit_last_n_blocks", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output_dir", type=str, required=True)
    parser.add_argument("--resume", action="store_true", help="Resume from saved per-strategy state when available.")
    return parser.parse_args()


def strategy_slug(strategy: str) -> str:
    return strategy.replace("/", "_").replace(" ", "_")


def state_path_for(output_dir: str, target_subject: int, strategy: str) -> str:
    return os.path.join(
        output_dir,
        f"sub{target_subject}_stage1_state_{strategy_slug(strategy)}.npz",
    )


def load_existing_rounds(rounds_csv: str, strategy: str):
    if not os.path.exists(rounds_csv) or os.path.getsize(rounds_csv) == 0:
        return []

    rows = []
    with open(rounds_csv, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("strategy") != strategy:
                continue
            try:
                round_idx = int(row["round"])
                acc = float(row["test_acc"])
            except (KeyError, TypeError, ValueError):
                continue
            rows.append((round_idx, acc))
    rows.sort(key=lambda x: x[0])
    return rows


def load_resume_bundle(output_dir: str, target_subject: int, strategy: str, rounds_csv: str):
    state_path = state_path_for(output_dir, target_subject, strategy)
    results = []
    completed_rounds = 0
    hist_round_added = None
    hist_loss_ema = None

    if os.path.exists(state_path):
        data = np.load(state_path, allow_pickle=False)
        results = [float(v) for v in data.get("results_acc", np.zeros(0, dtype=np.float32)).tolist()]
        completed_rounds = int(data.get("completed_rounds", np.asarray([len(results)], dtype=np.int32))[0])
        if "hist_round_added" in data and data["hist_round_added"].size > 0:
            hist_round_added = data["hist_round_added"].astype(np.int32, copy=False)
        if "hist_loss_ema" in data and data["hist_loss_ema"].size > 0:
            hist_loss_ema = data["hist_loss_ema"].astype(np.float32, copy=False)
    else:
        existing_rows = load_existing_rounds(rounds_csv, strategy)
        if existing_rows:
            results = [acc for _, acc in existing_rows]
            completed_rounds = len(results)

    if strategy in WEIGHTED_REFIT_STRATEGIES and completed_rounds > 0:
        if hist_round_added is None or hist_loss_ema is None:
            print(
                f"[resume-warning] Strategy `{strategy}` has partial rounds but no saved weighting state; "
                "falling back to restart for this strategy."
            )
            results = []
            completed_rounds = 0
            hist_round_added = None
            hist_loss_ema = None

    if completed_rounds != len(results):
        completed_rounds = len(results)

    return {
        "state_path": state_path,
        "results": results,
        "completed_rounds": completed_rounds,
        "hist_round_added": hist_round_added,
        "hist_loss_ema": hist_loss_ema,
    }


def save_resume_bundle(state_path: str, results: list[float], completed_rounds: int,
                       hist_round_added: np.ndarray | None, hist_loss_ema: np.ndarray | None):
    payload = {
        "results_acc": np.asarray(results, dtype=np.float32),
        "completed_rounds": np.asarray([completed_rounds], dtype=np.int32),
    }
    payload["hist_round_added"] = (
        hist_round_added.astype(np.int32, copy=False)
        if hist_round_added is not None
        else np.zeros(0, dtype=np.int32)
    )
    payload["hist_loss_ema"] = (
        hist_loss_ema.astype(np.float32, copy=False)
        if hist_loss_ema is not None
        else np.zeros(0, dtype=np.float32)
    )
    np.savez_compressed(state_path, **payload)


def main():
    args = parse_args()
    set_seed(args.seed)
    os.makedirs(args.output_dir, exist_ok=True)

    rounds_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_stage1_rounds.csv")
    summary_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_stage1_summary.csv")
    output_png = os.path.join(args.output_dir, f"sub{args.target_subject}_stage1_curve.png")
    weight_trace_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_stage1_weight_trace.csv")
    weight_round_csv = os.path.join(args.output_dir, f"sub{args.target_subject}_stage1_weight_round_summary.csv")

    print(f"Loading data for Subject {args.target_subject}...")
    x, y = load_subject_data(args.target_subject, args.data_root)
    print(f"Total Trials: {len(x)}")
    if len(x) <= args.init_trials:
        raise ValueError("Not enough trials for the requested init_trials.")

    source_mean, source_std = load_source_stats(args.target_subject, args.data_root)
    remaining = len(x) - args.init_trials
    n_batches = remaining // args.batch_size_online
    n_batches = min(n_batches, args.max_rounds)

    results_acc = {s: [] for s in args.strategies}
    resume_bundles = {}
    if args.resume:
        for strategy in args.strategies:
            bundle = load_resume_bundle(args.output_dir, args.target_subject, strategy, rounds_csv)
            results_acc[strategy] = bundle["results"]
            resume_bundles[strategy] = bundle

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Running stage-1 simulation using {device}...")

    has_weighted = any(s in WEIGHTED_REFIT_STRATEGIES for s in args.strategies)
    rounds_append_mode = (
        args.resume and os.path.exists(rounds_csv) and os.path.getsize(rounds_csv) > 0
    )
    rounds_mode = "a" if rounds_append_mode else "w"
    rounds_f = open(rounds_csv, rounds_mode, newline="", encoding="utf-8")
    weight_trace_mode = "a" if (args.resume and has_weighted and os.path.exists(weight_trace_csv) and os.path.getsize(weight_trace_csv) > 0) else "w"
    weight_round_mode = "a" if (args.resume and has_weighted and os.path.exists(weight_round_csv) and os.path.getsize(weight_round_csv) > 0) else "w"
    weight_trace_f = open(weight_trace_csv, weight_trace_mode, newline="", encoding="utf-8") if has_weighted else None
    weight_round_f = open(weight_round_csv, weight_round_mode, newline="", encoding="utf-8") if has_weighted else None
    try:
        writer = csv.writer(rounds_f)
        if rounds_mode == "w":
            writer.writerow([
                "target_subject",
                "seed",
                "strategy",
                "round",
                "history_trials",
                "current_trials",
                "test_acc",
            ])

            for strategy in args.strategies:
                for round_idx, acc in enumerate(results_acc[strategy], start=1):
                    writer.writerow([
                        args.target_subject,
                        args.seed,
                        strategy,
                        round_idx,
                        args.init_trials + (round_idx - 1) * args.batch_size_online,
                        args.batch_size_online,
                        f"{acc:.6f}",
                    ])
        rounds_f.flush()

        if weight_trace_f is not None and weight_round_f is not None:
            weight_trace_writer = csv.writer(weight_trace_f)
            weight_round_writer = csv.writer(weight_round_f)
            if weight_trace_mode == "w":
                weight_trace_writer.writerow([
                    "target_subject",
                    "seed",
                    "strategy",
                    "round",
                    "hist_index",
                    "label",
                    "round_added",
                    "age_rounds",
                    "loss_ema",
                    "w_time",
                    "w_loss",
                    "w_proto",
                    "w_final",
                ])
            if weight_round_mode == "w":
                weight_round_writer.writerow([
                    "target_subject",
                    "seed",
                    "strategy",
                    "round",
                    "history_trials",
                    "mean_w_time",
                    "mean_w_loss",
                    "mean_w_proto",
                    "mean_w_final",
                    "std_w_final",
                    "min_w_final",
                    "max_w_final",
                    "p25_w_final",
                    "p50_w_final",
                    "p75_w_final",
                ])
        else:
            weight_trace_writer = None
            weight_round_writer = None

        for strategy in args.strategies:
            print(f"\n--- Strategy: {strategy} ---")
            bundle = resume_bundles.get(strategy, {
                "completed_rounds": 0,
                "hist_round_added": None,
                "hist_loss_ema": None,
                "state_path": state_path_for(args.output_dir, args.target_subject, strategy),
            })
            completed_rounds = int(bundle.get("completed_rounds", 0))
            hist_count = args.init_trials + completed_rounds * args.batch_size_online
            hist_x = x[:hist_count].copy()
            hist_y = y[:hist_count].copy()
            if strategy in WEIGHTED_REFIT_STRATEGIES:
                hist_round_added = bundle.get("hist_round_added")
                hist_loss_ema = bundle.get("hist_loss_ema")
                if hist_round_added is None or len(hist_round_added) != len(hist_y):
                    hist_round_added = np.zeros(len(hist_y), dtype=np.int32)
                    if completed_rounds > 0:
                        for prev_round in range(1, completed_rounds + 1):
                            start_added = args.init_trials + (prev_round - 1) * args.batch_size_online
                            end_added = start_added + args.batch_size_online
                            hist_round_added[start_added:end_added] = prev_round
                if hist_loss_ema is None or len(hist_loss_ema) != len(hist_y):
                    hist_loss_ema = np.full(len(hist_y), np.nan, dtype=np.float32)

            if completed_rounds >= n_batches:
                print(f"Resume hit complete state for strategy `{strategy}` ({completed_rounds}/{n_batches} rounds).")
                continue

            if completed_rounds > 0:
                print(f"Resuming strategy `{strategy}` from round {completed_rounds + 1}/{n_batches}.")

            for k in range(completed_rounds, n_batches):
                start_idx = args.init_trials + k * args.batch_size_online
                end_idx = start_idx + args.batch_size_online
                cur_x = x[start_idx:end_idx]
                cur_y = y[start_idx:end_idx]

                use_ea = strategy in [
                    "pretrained_online_ea",
                    "pretrained_online_ea_upper_refit",
                    "pretrained_online_ea_upper_refit_3factor",
                ]
                if use_ea:
                    ea_mat = compute_online_ea_matrix(hist_x)
                    hist_x_aligned = apply_alignment(hist_x, ea_mat)
                    cur_x_aligned = apply_alignment(cur_x, ea_mat)
                    hist_mean, hist_std = compute_stats(hist_x_aligned)
                    hist_x_proc = normalize_with_stats(hist_x_aligned, hist_mean, hist_std)
                    cur_x_proc = normalize_with_stats(cur_x_aligned, hist_mean, hist_std)
                else:
                    hist_x_proc = hist_x
                    cur_x_proc = cur_x

                if strategy == "scratch":
                    hist_mean, hist_std = compute_stats(hist_x_proc)
                    hist_x_proc = normalize_with_stats(hist_x_proc, hist_mean, hist_std)
                    cur_x_proc = normalize_with_stats(cur_x_proc, hist_mean, hist_std)
                    model = train_model_for_strategy(
                        strategy=strategy,
                        tr_x=hist_x_proc,
                        tr_y=hist_y,
                        device=device,
                        pretrain_weights="",
                        epochs=args.train_epochs,
                        seed=args.seed,
                        refit_last_n_blocks=args.refit_last_n_blocks,
                    )
                    acc = evaluate_model(model, cur_x_proc, cur_y, device)

                elif strategy == "pretrained_no_update":
                    cur_x_norm = normalize_with_stats(cur_x, source_mean, source_std)
                    model = build_model(args.pretrain_weights, device)
                    acc = evaluate_model(model, cur_x_norm, cur_y, device)

                elif strategy == "pretrained_online_ea":
                    model = build_model(args.pretrain_weights, device)
                    acc = evaluate_model(model, cur_x_proc, cur_y, device)

                elif strategy in [
                    "pretrained_online_ea_upper_refit",
                    "pretrained_upper_refit_no_ea",
                    "pretrained_online_ea_upper_refit_3factor",
                    "pretrained_upper_refit_no_ea_3factor",
                ]:
                    if not use_ea:
                        hist_mean, hist_std = compute_stats(hist_x_proc)
                        hist_x_proc = normalize_with_stats(hist_x_proc, hist_mean, hist_std)
                        cur_x_proc = normalize_with_stats(cur_x_proc, hist_mean, hist_std)

                    if strategy in WEIGHTED_REFIT_STRATEGIES:
                        weight_model = build_model(args.pretrain_weights, device)
                        weight_bundle = compute_three_factor_weights(
                            model=weight_model,
                            hist_x_proc=hist_x_proc,
                            hist_y=hist_y,
                            hist_round_added=hist_round_added,
                            hist_loss_ema=hist_loss_ema,
                            current_round=k + 1,
                            device=device,
                        )
                        sample_weights = weight_bundle["final"]
                        del weight_model
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()

                        if weight_trace_writer is not None and weight_round_writer is not None:
                            ages = np.maximum((k + 1) - hist_round_added.astype(np.int32), 0)
                            for idx_hist in range(len(hist_y)):
                                weight_trace_writer.writerow([
                                    args.target_subject,
                                    args.seed,
                                    strategy,
                                    k + 1,
                                    idx_hist,
                                    int(hist_y[idx_hist]),
                                    int(hist_round_added[idx_hist]),
                                    int(ages[idx_hist]),
                                    "" if np.isnan(hist_loss_ema[idx_hist]) else f"{hist_loss_ema[idx_hist]:.6f}",
                                    f"{weight_bundle['time'][idx_hist]:.6f}",
                                    f"{weight_bundle['loss'][idx_hist]:.6f}",
                                    f"{weight_bundle['proto'][idx_hist]:.6f}",
                                    f"{weight_bundle['final'][idx_hist]:.6f}",
                                ])
                            wf = weight_bundle["final"]
                            weight_round_writer.writerow([
                                args.target_subject,
                                args.seed,
                                strategy,
                                k + 1,
                                len(hist_y),
                                f"{weight_bundle['time'].mean():.6f}",
                                f"{weight_bundle['loss'].mean():.6f}",
                                f"{weight_bundle['proto'].mean():.6f}",
                                f"{wf.mean():.6f}",
                                f"{wf.std():.6f}",
                                f"{wf.min():.6f}",
                                f"{wf.max():.6f}",
                                f"{np.quantile(wf, 0.25):.6f}",
                                f"{np.quantile(wf, 0.50):.6f}",
                                f"{np.quantile(wf, 0.75):.6f}",
                            ])
                            weight_trace_f.flush()
                            weight_round_f.flush()
                    else:
                        sample_weights = None

                    model = train_model_for_strategy(
                        strategy=strategy,
                        tr_x=hist_x_proc,
                        tr_y=hist_y,
                        device=device,
                        pretrain_weights=args.pretrain_weights,
                        epochs=args.train_epochs,
                        seed=args.seed,
                        refit_last_n_blocks=args.refit_last_n_blocks,
                        sample_weights=sample_weights,
                    )
                    acc = evaluate_model(model, cur_x_proc, cur_y, device)

                    if strategy in WEIGHTED_REFIT_STRATEGIES:
                        seen_x_proc = np.concatenate([hist_x_proc, cur_x_proc], axis=0)
                        seen_y = np.concatenate([hist_y, cur_y], axis=0)
                        _, seen_losses = collect_features_and_losses(model, seen_x_proc, seen_y, device)
                        hist_loss_ema = update_loss_ema(hist_loss_ema, seen_losses[: len(hist_y)])
                        cur_loss_ema = seen_losses[len(hist_y):].astype(np.float32)

                else:
                    raise ValueError(f"Unsupported strategy: {strategy}")

                print(
                    f"Round {k + 1:02d} | HistTrials: {len(hist_x)} -> CurTrials: {len(cur_x)} | "
                    f"Test Acc: {acc:.4f}"
                )
                results_acc[strategy].append(acc)
                writer.writerow([
                    args.target_subject,
                    args.seed,
                    strategy,
                    k + 1,
                    len(hist_x),
                    len(cur_x),
                    f"{acc:.6f}",
                ])
                rounds_f.flush()

                hist_x = np.concatenate([hist_x, cur_x], axis=0)
                hist_y = np.concatenate([hist_y, cur_y], axis=0)
                if strategy in WEIGHTED_REFIT_STRATEGIES:
                    cur_round_tags = np.full(len(cur_y), k + 1, dtype=np.int32)
                    hist_round_added = np.concatenate([hist_round_added, cur_round_tags], axis=0)
                    hist_loss_ema = np.concatenate([hist_loss_ema, cur_loss_ema], axis=0)

                save_resume_bundle(
                    bundle["state_path"],
                    results_acc[strategy],
                    k + 1,
                    hist_round_added if strategy in WEIGHTED_REFIT_STRATEGIES else None,
                    hist_loss_ema if strategy in WEIGHTED_REFIT_STRATEGIES else None,
                )

                del model
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
    finally:
        rounds_f.close()
        if weight_trace_f is not None:
            weight_trace_f.close()
        if weight_round_f is not None:
            weight_round_f.close()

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
            "meanacc_at_5",
            "meanacc_at_10",
            "meanacc_at_20",
            "aulc10",
            "aulc20",
            "ttt_0p8",
            "instability_6_20",
            "tailacc_last10",
        ])
        for strategy in args.strategies:
            stats = summarize_strategy(results_acc[strategy])
            writer.writerow([
                args.target_subject,
                args.seed,
                strategy,
                stats["n_rounds"],
                f"{stats['mean_raw_acc']:.6f}",
                f"{stats['std_raw_acc']:.6f}",
                f"{stats['mean_abs_diff']:.6f}",
                f"{stats['meanacc_at_5']:.6f}",
                f"{stats['meanacc_at_10']:.6f}",
                f"{stats['meanacc_at_20']:.6f}",
                f"{stats['aulc10']:.6f}",
                f"{stats['aulc20']:.6f}",
                stats["ttt_0p8"],
                f"{stats['instability_6_20']:.6f}" if not np.isnan(stats["instability_6_20"]) else "",
                f"{stats['tailacc_last10']:.6f}",
            ])

    plot_results(results_acc, args.target_subject, output_png)
    print(f"ROUNDS_CSV: {rounds_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"PLOT_PNG: {output_png}")
    if has_weighted:
        print(f"WEIGHT_TRACE_CSV: {weight_trace_csv}")
        print(f"WEIGHT_ROUND_CSV: {weight_round_csv}")


if __name__ == "__main__":
    main()
