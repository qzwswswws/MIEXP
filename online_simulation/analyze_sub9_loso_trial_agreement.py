import argparse
import csv
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split

from quick_self_inclusion_trial_effect import (
    DATA_ROOT_2B,
    evaluate_csp_lda,
    evaluate_mdm,
    load_subject_split,
    load_training_pool,
    set_seed,
)
from pilot_filtered_loso_from_classical_consensus import (
    ConformerB2,
    EEGNet,
    evaluate_diag_lda,
)
from pilot_weighted_loso_raw_patch_transformer import RawPatchTransformer
from pilot_weighted_loso_from_classical_consensus import build_weight_table, score_source_trials


def run_epoch_generic(model, x, y, optimizer=None, sample_weights=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    criterion = torch.nn.CrossEntropyLoss(reduction="none")
    batch_size = 128
    total_correct = 0
    if sample_weights is not None and not torch.is_tensor(sample_weights):
        sample_weights = torch.as_tensor(sample_weights, dtype=torch.float32, device=device)
    elif torch.is_tensor(sample_weights):
        sample_weights = sample_weights.to(device=device, dtype=torch.float32)
    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        losses = criterion(logits, yb)
        if train_mode and sample_weights is not None:
            wb = sample_weights[idx]
            loss = (losses * wb).sum() / torch.clamp(wb.sum(), min=1e-8)
        else:
            loss = losses.mean()
        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())
    return total_correct / max(x.size(0), 1)


def train_predict_nn(model_ctor, x_train_4d, y_train, x_eval_4d, y_eval, seed: int, epochs: int, lr: float, sample_weights=None):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train_4d[tr_idx], x_train_4d[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    w_tr = None if sample_weights is None else np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_ev = torch.from_numpy(((x_eval_4d - mean) / std).astype(np.float32)).to(device)
    w_tr_t = None if w_tr is None else torch.from_numpy(w_tr).float().to(device)

    model = model_ctor().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_generic(model, v_tr, l_tr, optimizer=optimizer, sample_weights=w_tr_t, device=device)
        with torch.no_grad():
            va_acc = run_epoch_generic(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    model.eval()
    with torch.no_grad():
        outputs = model(v_ev)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        prob = torch.softmax(logits, dim=1).cpu().numpy()
        pred = prob.argmax(axis=1).astype(np.int64)
        conf = np.abs(prob[:, 1] - prob[:, 0]).astype(float)
    return pred, conf, float((pred == y_eval).mean())


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    if not union:
        return 1.0
    return len(a & b) / len(union)


def parse_args():
    parser = argparse.ArgumentParser(description="Analyze LOSO no-update trial agreement on a held-out target subject.")
    parser.add_argument("--target_subject", type=int, default=9)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--eegnet_epochs", type=int, default=4)
    parser.add_argument("--conformer_epochs", type=int, default=4)
    parser.add_argument("--raw_patch_epochs", type=int, default=4)
    parser.add_argument("--bad_threshold", type=int, default=2)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--layout_mode", type=str, default="full", choices=["full", "split"])
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    _, _, _, x_eval_2d, x_eval_4d, y_eval = load_subject_split(args.target_subject, DATA_ROOT_2B)
    x_train_2d, x_train_4d, y_train = load_training_pool(args.target_subject, DATA_ROOT_2B, include_self=False)

    score_df, subject_cache = score_source_trials(args.target_subject)
    weight_df = build_weight_table(score_df, args.downweight_frac)
    source_subjects = [s for s in range(1, 10) if s != args.target_subject]
    source_train_rows = []
    for src_subject in source_subjects:
        source_train_rows.extend(subject_cache[src_subject][0])
    filtered_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): int(row["n_wrong_methods"] >= args.bad_threshold)
        for _, row in weight_df.iterrows()
    }
    weight_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): float(row["sample_weight"])
        for _, row in weight_df.iterrows()
    }
    filtered_rows = [
        row for row in source_train_rows
        if filtered_key.get((row["subject"], row["file"], row["local_trial_idx"]), 0) == 0
    ]
    weighted_rows = list(source_train_rows)
    weighted_weights = np.asarray(
        [weight_key.get((row["subject"], row["file"], row["local_trial_idx"]), 1.0) for row in weighted_rows],
        dtype=np.float32,
    )

    x_train_unf_4d = np.stack([row["x4d"] for row in source_train_rows], axis=0)
    y_train_unf = np.asarray([row["label"] for row in source_train_rows], dtype=np.int64)
    x_train_flt_4d = np.stack([row["x4d"] for row in filtered_rows], axis=0)
    y_train_flt = np.asarray([row["label"] for row in filtered_rows], dtype=np.int64)
    x_train_wgt_4d = np.stack([row["x4d"] for row in weighted_rows], axis=0)
    y_train_wgt = np.asarray([row["label"] for row in weighted_rows], dtype=np.int64)

    results = []

    pred, conf, acc = evaluate_csp_lda(x_train_2d, y_train, x_eval_2d, y_eval)
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "csp_lda", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = evaluate_mdm(x_train_2d, y_train, x_eval_2d, y_eval)
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "mdm", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf = evaluate_diag_lda(x_train_2d, y_train, x_eval_2d)
    acc = float((pred == y_eval).mean())
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "diag_lda", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
        x_train_unf_4d,
        y_train_unf,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.eegnet_epochs,
        lr=1e-3,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "eegnet_unfiltered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
        x_train_flt_4d,
        y_train_flt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.eegnet_epochs,
        lr=1e-3,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "eegnet_filtered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
        x_train_wgt_4d,
        y_train_wgt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.eegnet_epochs,
        lr=1e-3,
        sample_weights=weighted_weights,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "eegnet_weighted", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
        x_train_unf_4d,
        y_train_unf,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.conformer_epochs,
        lr=2e-4,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "conformer_b2_unfiltered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
        x_train_flt_4d,
        y_train_flt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.conformer_epochs,
        lr=2e-4,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "conformer_b2_filtered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
        x_train_wgt_4d,
        y_train_wgt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.conformer_epochs,
        lr=2e-4,
        sample_weights=weighted_weights,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "conformer_b2_weighted", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: RawPatchTransformer(n_channels=2, n_classes=2, n_samples=1000),
        x_train_unf_4d,
        y_train_unf,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.raw_patch_epochs,
        lr=3e-4,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "raw_patch_transformer_unfiltered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: RawPatchTransformer(n_channels=2, n_classes=2, n_samples=1000),
        x_train_flt_4d,
        y_train_flt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.raw_patch_epochs,
        lr=3e-4,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "raw_patch_transformer_filtered", int(y_hat), int(y_hat == y_true), float(c)])

    pred, conf, acc = train_predict_nn(
        lambda: RawPatchTransformer(n_channels=2, n_classes=2, n_samples=1000),
        x_train_wgt_4d,
        y_train_wgt,
        x_eval_4d,
        y_eval,
        seed=args.seed,
        epochs=args.raw_patch_epochs,
        lr=3e-4,
        sample_weights=weighted_weights,
    )
    for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
        results.append([args.target_subject, trial_idx, int(y_true), "raw_patch_transformer_weighted", int(y_hat), int(y_hat == y_true), float(c)])

    detail_df = pd.DataFrame(
        results,
        columns=["target_subject", "trial_idx", "label", "method", "pred", "correct", "confidence"],
    )
    detail_csv = output_dir / f"sub{args.target_subject}_loso_no_update_trial_detail.csv"
    detail_df.to_csv(detail_csv, index=False)

    method_order = [
        "diag_lda",
        "csp_lda",
        "mdm",
        "eegnet_unfiltered",
        "eegnet_filtered",
        "eegnet_weighted",
        "conformer_b2_unfiltered",
        "conformer_b2_filtered",
        "conformer_b2_weighted",
        "raw_patch_transformer_unfiltered",
        "raw_patch_transformer_filtered",
        "raw_patch_transformer_weighted",
    ]
    summary_rows = []
    wrong_sets = {}
    right_sets = {}
    for method in method_order:
        sub = detail_df[detail_df["method"] == method].sort_values("trial_idx")
        wrong = set(sub.loc[sub["correct"] == 0, "trial_idx"].tolist())
        right = set(sub.loc[sub["correct"] == 1, "trial_idx"].tolist())
        wrong_sets[method] = wrong
        right_sets[method] = right
        summary_rows.append(
            {
                "method": method,
                "test_acc": float(sub["correct"].mean()),
                "n_wrong_trials": int((sub["correct"] == 0).sum()),
                "mean_confidence": float(sub["confidence"].mean()),
            }
        )
    summary_df = pd.DataFrame(summary_rows)
    summary_csv = output_dir / f"sub{args.target_subject}_loso_no_update_trial_summary.csv"
    summary_df.to_csv(summary_csv, index=False)

    pair_rows = []
    for i, m1 in enumerate(method_order):
        s1 = detail_df[detail_df["method"] == m1].sort_values("trial_idx")
        for m2 in method_order[i + 1:]:
            s2 = detail_df[detail_df["method"] == m2].sort_values("trial_idx")
            pair_rows.append(
                {
                    "method_a": m1,
                    "method_b": m2,
                    "prediction_agreement": float((s1["pred"].values == s2["pred"].values).mean()),
                    "correctness_agreement": float((s1["correct"].values == s2["correct"].values).mean()),
                    "wrong_trial_jaccard": float(jaccard(wrong_sets[m1], wrong_sets[m2])),
                    "right_trial_jaccard": float(jaccard(right_sets[m1], right_sets[m2])),
                }
            )
    pair_df = pd.DataFrame(pair_rows)
    pair_csv = output_dir / f"sub{args.target_subject}_loso_no_update_pairwise.csv"
    pair_df.to_csv(pair_csv, index=False)

    n_trials = int(detail_df["trial_idx"].max())
    consensus_df = pd.DataFrame({"trial_idx": np.arange(1, n_trials + 1), "label": y_eval.astype(int)})
    for method in method_order:
        sub = detail_df[detail_df["method"] == method].sort_values("trial_idx")
        consensus_df[f"{method}_correct"] = sub["correct"].astype(int).to_numpy()
    correct_cols = [f"{m}_correct" for m in method_order]
    consensus_df["n_correct_methods"] = consensus_df[correct_cols].sum(axis=1)
    consensus_df["n_wrong_methods"] = len(method_order) - consensus_df["n_correct_methods"]
    consensus_csv = output_dir / f"sub{args.target_subject}_loso_no_update_consensus.csv"
    consensus_df.to_csv(consensus_csv, index=False)

    corr_matrix = np.zeros((len(method_order), len(method_order)), dtype=float)
    for i, m1 in enumerate(method_order):
        s1 = detail_df[detail_df["method"] == m1].sort_values("trial_idx")["correct"].to_numpy(dtype=float)
        for j, m2 in enumerate(method_order):
            s2 = detail_df[detail_df["method"] == m2].sort_values("trial_idx")["correct"].to_numpy(dtype=float)
            corr_matrix[i, j] = np.corrcoef(s1, s2)[0, 1] if np.std(s1) > 0 and np.std(s2) > 0 else 1.0

    if args.layout_mode == "split":
        top_method_order = [
            "diag_lda",
            "csp_lda",
            "mdm",
            "eegnet_unfiltered",
            "conformer_b2_unfiltered",
            "raw_patch_transformer_unfiltered",
        ]
        bottom_method_order = [
            "eegnet_filtered",
            "eegnet_weighted",
            "conformer_b2_filtered",
            "conformer_b2_weighted",
            "raw_patch_transformer_filtered",
            "raw_patch_transformer_weighted",
        ]
        top_correct_cols = [f"{m}_correct" for m in top_method_order]
        consensus_df["n_wrong_top_methods"] = len(top_method_order) - consensus_df[top_correct_cols].sum(axis=1)

        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 1, height_ratios=[1.7, 0.7, 1.7], hspace=0.25)
        cmap = matplotlib.colors.ListedColormap(["#d73027", "#1a9850"])

        ax0 = fig.add_subplot(gs[0])
        top_correct_matrix = np.stack(
            [detail_df[detail_df["method"] == m].sort_values("trial_idx")["correct"].to_numpy(dtype=int) for m in top_method_order],
            axis=0,
        )
        ax0.imshow(top_correct_matrix, aspect="auto", interpolation="nearest", cmap=cmap, vmin=0, vmax=1)
        ax0.set_yticks(np.arange(len(top_method_order)))
        ax0.set_yticklabels(top_method_order)
        ax0.set_xticks(np.arange(0, n_trials, 20))
        ax0.set_xticklabels([])
        ax0.set_xlim(-0.5, n_trials - 0.5)
        ax0.set_title("Sub9 LOSO no-update: unfiltered methods (green=correct, red=wrong)")

        ax1 = fig.add_subplot(gs[1], sharex=ax0)
        x = np.arange(n_trials)
        ax1.bar(x, consensus_df["n_wrong_top_methods"].to_numpy(), color="#e15759", width=1.0)
        ax1.set_xlim(-0.5, n_trials - 0.5)
        ax1.set_ylim(0, len(top_method_order))
        ax1.set_ylabel("# wrong")
        ax1.set_xticks(np.arange(0, n_trials, 20))
        ax1.set_xticklabels([])
        ax1.set_title("Wrong-count summary for top unfiltered methods only")

        ax2 = fig.add_subplot(gs[2], sharex=ax0)
        bottom_correct_matrix = np.stack(
            [detail_df[detail_df["method"] == m].sort_values("trial_idx")["correct"].to_numpy(dtype=int) for m in bottom_method_order],
            axis=0,
        )
        ax2.imshow(bottom_correct_matrix, aspect="auto", interpolation="nearest", cmap=cmap, vmin=0, vmax=1)
        ax2.set_yticks(np.arange(len(bottom_method_order)))
        ax2.set_yticklabels(bottom_method_order)
        ax2.set_xticks(np.arange(0, n_trials, 20))
        ax2.set_xticklabels(np.arange(1, n_trials + 1, 20))
        ax2.set_xlim(-0.5, n_trials - 0.5)
        ax2.set_xlabel("Sub9 E-trial index")
        ax2.set_title("Filtered / weighted variants aligned to the same trials")
    else:
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 1, height_ratios=[2.3, 0.9, 1.3], hspace=0.35)

        ax0 = fig.add_subplot(gs[0])
        correct_matrix = np.stack(
            [detail_df[detail_df["method"] == m].sort_values("trial_idx")["correct"].to_numpy(dtype=int) for m in method_order],
            axis=0,
        )
        cmap = matplotlib.colors.ListedColormap(["#d73027", "#1a9850"])
        ax0.imshow(correct_matrix, aspect="auto", interpolation="nearest", cmap=cmap, vmin=0, vmax=1)
        ax0.set_yticks(np.arange(len(method_order)))
        ax0.set_yticklabels(method_order)
        ax0.set_xticks(np.arange(0, n_trials, 20))
        ax0.set_xticklabels(np.arange(1, n_trials + 1, 20))
        ax0.set_xlabel("Sub9 E-trial index")
        ax0.set_title("Sub9 LOSO no-update: per-trial correctness (green=correct, red=wrong)")

        ax1 = fig.add_subplot(gs[1])
        x = consensus_df["trial_idx"].to_numpy()
        ax1.bar(x, consensus_df["n_wrong_methods"].to_numpy(), color="#e15759", width=1.0)
        ax1.set_xlim(0.5, n_trials + 0.5)
        ax1.set_ylim(0, len(method_order))
        ax1.set_ylabel("# wrong")
        ax1.set_xlabel("Sub9 E-trial index")
        ax1.set_title("How many methods are wrong on each trial")

        ax2 = fig.add_subplot(gs[2])
        im = ax2.imshow(corr_matrix, vmin=0.0, vmax=1.0, cmap="viridis")
        ax2.set_xticks(np.arange(len(method_order)))
        ax2.set_xticklabels(method_order, rotation=45, ha="right")
        ax2.set_yticks(np.arange(len(method_order)))
        ax2.set_yticklabels(method_order)
        ax2.set_title("Pairwise correctness correlation")
        for i in range(len(method_order)):
            for j in range(len(method_order)):
                ax2.text(j, i, f"{corr_matrix[i, j]:.2f}", ha="center", va="center", color="white", fontsize=8)
        fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)

    plot_path = output_dir / f"sub{args.target_subject}_loso_no_update_trial_agreement.png"
    plt.savefig(plot_path, dpi=220, bbox_inches="tight")
    plt.close(fig)

    consensus_counts = {
        "ge4_wrong_trials_all_methods": int((consensus_df["n_wrong_methods"] >= 4).sum()),
        "ge5_wrong_trials_all_methods": int((consensus_df["n_wrong_methods"] >= 5).sum()),
        "ge6_wrong_trials_all_methods": int((consensus_df["n_wrong_methods"] >= 6).sum()),
        "ge4_wrong_trials_top_block": int((consensus_df["n_wrong_top_methods"] >= 4).sum()) if "n_wrong_top_methods" in consensus_df.columns else None,
        "ge5_wrong_trials_top_block": int((consensus_df["n_wrong_top_methods"] >= 5).sum()) if "n_wrong_top_methods" in consensus_df.columns else None,
        "all6_wrong_trials_top_block": int((consensus_df["n_wrong_top_methods"] >= 6).sum()) if "n_wrong_top_methods" in consensus_df.columns else None,
    }

    md_lines = [
        f"# Sub{args.target_subject} LOSO No-Update Trial Agreement",
        "",
        "All methods are trained once on source-subject `T.mat` only and evaluated on held-out target `E.mat` trial-by-trial.",
        f"Filtered / weighted variants use classical-consensus bad-trial scoring with `bad_threshold={args.bad_threshold}` and `downweight_frac={args.downweight_frac:.0%}`.",
        "",
        "## Per-method summary",
        "",
        summary_df.to_markdown(index=False),
        "",
        "## Consensus counts",
        "",
    ]
    for k, v in consensus_counts.items():
        if v is not None:
            md_lines.append(f"- `{k}`: `{v}`")
    md_lines += [
        "",
        "## Files",
        "",
        f"- Detail CSV: `{detail_csv}`",
        f"- Summary CSV: `{summary_csv}`",
        f"- Pairwise CSV: `{pair_csv}`",
        f"- Consensus CSV: `{consensus_csv}`",
        f"- Plot: `{plot_path}`",
    ]
    md_path = output_dir / f"sub{args.target_subject}_loso_no_update_trial_agreement.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"DETAIL_CSV: {detail_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"PAIRWISE_CSV: {pair_csv}")
    print(f"CONSENSUS_CSV: {consensus_csv}")
    print(f"PLOT_PNG: {plot_path}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
