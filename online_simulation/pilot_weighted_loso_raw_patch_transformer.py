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
import torch.nn as nn
from sklearn.model_selection import train_test_split

from pilot_filtered_loso_from_classical_consensus import set_seed
from pilot_weighted_loso_from_classical_consensus import (
    BASE_WEIGHT_MAP,
    build_weight_table,
    run_epoch_logits_weighted,
    score_source_trials,
)


class RawPatchTransformer(nn.Module):
    """A more data-driven attention backbone for low-channel MI EEG.

    Compared with EEGNet/Conformer variants in this repo, this model:
    - does not use handcrafted temporal filter banks,
    - does not use depthwise spatial convolution or diff-branch expansion,
    - only performs raw patch projection followed by self-attention.
    """

    def __init__(
        self,
        n_channels: int = 2,
        n_classes: int = 2,
        n_samples: int = 1000,
        patch_size: int = 50,
        stride: int = 25,
        emb_size: int = 64,
        depth: int = 4,
        num_heads: int = 4,
        dropout: float = 0.3,
        mlp_ratio: int = 2,
    ) -> None:
        super().__init__()
        self.patch_proj = nn.Conv2d(
            1,
            emb_size,
            kernel_size=(n_channels, patch_size),
            stride=(1, stride),
            bias=True,
        )
        num_tokens = (n_samples - patch_size) // stride + 1
        self.pos_embed = nn.Parameter(torch.zeros(1, num_tokens, emb_size))
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=emb_size,
            nhead=num_heads,
            dim_feedforward=emb_size * mlp_ratio,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=depth)
        self.norm = nn.LayerNorm(emb_size)
        self.attn_pool = nn.Linear(emb_size, 1)
        self.classifier = nn.Sequential(
            nn.Linear(emb_size, 64),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(64, n_classes),
        )

    def forward(self, x: torch.Tensor):
        x = self.patch_proj(x)
        x = x.squeeze(2).transpose(1, 2).contiguous()
        x = x + self.pos_embed[:, : x.size(1)]
        x = self.encoder(x)
        x = self.norm(x)
        weights = torch.softmax(self.attn_pool(x), dim=1)
        pooled = torch.sum(weights * x, dim=1)
        logits = self.classifier(pooled)
        return pooled, logits


def train_and_eval_raw_patch(
    x_train_4d,
    y_train,
    x_test_4d,
    y_test,
    seed: int,
    epochs: int,
    sample_weights=None,
):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train_4d[tr_idx], x_train_4d[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]

    if sample_weights is None:
        w_tr = None
    else:
        w_tr = np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)
    w_tr_t = None if w_tr is None else torch.from_numpy(w_tr).float().to(device)

    model = RawPatchTransformer(n_channels=2, n_classes=2, n_samples=1000).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-3)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits_weighted(
            model,
            v_tr,
            l_tr,
            optimizer=optimizer,
            sample_weights=w_tr_t,
            device=device,
        )
        with torch.no_grad():
            _, va_acc = run_epoch_logits_weighted(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    with torch.no_grad():
        _, te_acc = run_epoch_logits_weighted(model, v_te, l_te, device=device)
    return float(te_acc), float(best_val_acc)


def train_and_predict_raw_patch(
    x_train_4d,
    y_train,
    x_test_4d,
    y_test,
    seed: int,
    epochs: int,
    sample_weights=None,
):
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
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    w_tr_t = None if w_tr is None else torch.from_numpy(w_tr).float().to(device)

    model = RawPatchTransformer(n_channels=2, n_classes=2, n_samples=1000).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-3)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits_weighted(
            model,
            v_tr,
            l_tr,
            optimizer=optimizer,
            sample_weights=w_tr_t,
            device=device,
        )
        with torch.no_grad():
            _, va_acc = run_epoch_logits_weighted(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)

    model.eval()
    with torch.no_grad():
        outputs = model(v_te)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        prob = torch.softmax(logits, dim=1).cpu().numpy()
        pred = prob.argmax(axis=1).astype(np.int64)
        conf = np.abs(prob[:, 1] - prob[:, 0]).astype(float)
    te_acc = float((pred == y_test).mean())
    return te_acc, float(best_val_acc), pred, conf


def parse_args():
    parser = argparse.ArgumentParser(description="Weighted LOSO pilot for a raw-patch transformer.")
    parser.add_argument("--target_subject", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bad_threshold", type=int, default=2)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--epochs", type=int, default=4)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    score_df, subject_cache = score_source_trials(args.target_subject)
    weight_df = build_weight_table(score_df, args.downweight_frac)

    source_subjects = [s for s in range(1, 10) if s != args.target_subject]
    source_train_rows = []
    for src_subject in source_subjects:
        source_train_rows.extend(subject_cache[src_subject][0])
    target_eval_rows = subject_cache[args.target_subject][1]

    score_csv = output_dir / f"sub{args.target_subject}_source_trial_scores.csv"
    weight_csv = output_dir / f"sub{args.target_subject}_weighted_trial_scores.csv"
    score_df.to_csv(score_csv, index=False)
    weight_df.to_csv(weight_csv, index=False)

    weight_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): float(row["sample_weight"])
        for _, row in weight_df.iterrows()
    }
    filtered_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): int(row["n_wrong_methods"] >= args.bad_threshold)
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

    x_test_4d = np.stack([row["x4d"] for row in target_eval_rows], axis=0)
    y_test = np.asarray([row["label"] for row in target_eval_rows], dtype=np.int64)

    x_train_unf = np.stack([row["x4d"] for row in source_train_rows], axis=0)
    y_train_unf = np.asarray([row["label"] for row in source_train_rows], dtype=np.int64)
    x_train_flt = np.stack([row["x4d"] for row in filtered_rows], axis=0)
    y_train_flt = np.asarray([row["label"] for row in filtered_rows], dtype=np.int64)
    x_train_wgt = np.stack([row["x4d"] for row in weighted_rows], axis=0)
    y_train_wgt = np.asarray([row["label"] for row in weighted_rows], dtype=np.int64)

    result_rows = []
    detail_rows = []
    te, va, pred, conf = train_and_predict_raw_patch(x_train_unf, y_train_unf, x_test_4d, y_test, args.seed, args.epochs)
    result_rows.append(
        {
            "model": "raw_patch_transformer",
            "setting": "unfiltered",
            "target_subject": args.target_subject,
            "test_acc": te,
            "best_val_acc": va,
            "train_trials": len(y_train_unf),
            "effective_weight_sum": float(len(y_train_unf)),
        }
    )
    for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
        detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": "raw_patch_transformer", "setting": "unfiltered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
    te, va, pred, conf = train_and_predict_raw_patch(x_train_flt, y_train_flt, x_test_4d, y_test, args.seed, args.epochs)
    result_rows.append(
        {
            "model": "raw_patch_transformer",
            "setting": "filtered",
            "target_subject": args.target_subject,
            "test_acc": te,
            "best_val_acc": va,
            "train_trials": len(y_train_flt),
            "effective_weight_sum": float(len(y_train_flt)),
        }
    )
    for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
        detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": "raw_patch_transformer", "setting": "filtered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
    te, va, pred, conf = train_and_predict_raw_patch(
        x_train_wgt,
        y_train_wgt,
        x_test_4d,
        y_test,
        args.seed,
        args.epochs,
        sample_weights=weighted_weights,
    )
    result_rows.append(
        {
            "model": "raw_patch_transformer",
            "setting": "weighted",
            "target_subject": args.target_subject,
            "test_acc": te,
            "best_val_acc": va,
            "train_trials": len(y_train_wgt),
            "effective_weight_sum": float(weighted_weights.sum()),
        }
    )
    for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
        detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": "raw_patch_transformer", "setting": "weighted", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})

    result_df = pd.DataFrame(result_rows)
    result_csv = output_dir / f"sub{args.target_subject}_raw_patch_transformer_compare.csv"
    result_df.to_csv(result_csv, index=False)
    detail_df = pd.DataFrame(detail_rows)
    detail_csv = output_dir / f"sub{args.target_subject}_raw_patch_transformer_trial_detail.csv"
    detail_df.to_csv(detail_csv, index=False)

    group_summary = (
        weight_df.groupby(["scored_subject", "label"])
        .agg(
            n_trials=("sample_weight", "size"),
            hard_bad_count=("n_wrong_methods", lambda s: int((s >= args.bad_threshold).sum())),
            downweighted_count=("sample_weight", lambda s: int((s < 1.0).sum())),
            min_weight=("sample_weight", "min"),
            mean_weight=("sample_weight", "mean"),
        )
        .reset_index()
    )
    group_summary_csv = output_dir / f"sub{args.target_subject}_weight_group_summary.csv"
    group_summary.to_csv(group_summary_csv, index=False)

    plt.figure(figsize=(6.5, 5))
    settings = ["unfiltered", "filtered", "weighted"]
    colors = {"unfiltered": "#4C78A8", "filtered": "#E45756", "weighted": "#59A14F"}
    vals = [
        float(result_df[result_df.setting == setting]["test_acc"].iloc[0])
        for setting in settings
    ]
    plt.bar(np.arange(3), vals, color=[colors[s] for s in settings])
    plt.xticks(np.arange(3), ["Unfiltered", "Hard Filtered", "Soft Weighted"])
    plt.ylabel("Target E accuracy")
    plt.ylim(0.2, 1.0)
    plt.title(
        f"Sub{args.target_subject} raw-patch transformer\n"
        f"data-driven attention backbone"
    )
    for idx, value in enumerate(vals):
        plt.text(idx, value + 0.01, f"{value:.3f}", ha="center", va="bottom", fontsize=10)
    plt.grid(axis="y", alpha=0.2)
    plot_path = output_dir / f"sub{args.target_subject}_raw_patch_transformer_compare.png"
    plt.tight_layout()
    plt.savefig(plot_path, dpi=180, bbox_inches="tight")
    plt.close()

    removed = len(source_train_rows) - len(filtered_rows)
    downweighted = int((weighted_weights < 1.0).sum())
    md_lines = [
        f"# Raw-Patch Transformer Weighted LOSO Pilot on Sub{args.target_subject}",
        "",
        "This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:",
        "- no handcrafted temporal filter bank",
        "- no depthwise spatial convolution",
        "- no diff-branch feature expansion",
        "- only raw patch projection + self-attention + attention pooling",
        "",
        f"- Source T trials total: `{len(source_train_rows)}`",
        f"- Hard-filter removed: `{removed}` ({removed / max(len(source_train_rows),1):.2%})",
        f"- Weighted-downweighted trials: `{downweighted}` ({downweighted / max(len(source_train_rows),1):.2%})",
        f"- Weighted effective sample sum: `{weighted_weights.sum():.1f}`",
        f"- Weighted rule: bottom `{args.downweight_frac:.0%}` within each subject×class get weights by wrong-count map `{BASE_WEIGHT_MAP}`",
        "",
        "## Model comparison",
        "",
        result_df.to_markdown(index=False),
        "",
        "## Group summary",
        "",
        group_summary.to_markdown(index=False),
        "",
        f"- Raw score CSV: `{score_csv}`",
        f"- Weighted score CSV: `{weight_csv}`",
        f"- Result CSV: `{result_csv}`",
        f"- Trial detail CSV: `{detail_csv}`",
        f"- Plot: `{plot_path}`",
    ]
    md_path = output_dir / f"sub{args.target_subject}_raw_patch_transformer_compare.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"SCORE_CSV: {score_csv}")
    print(f"WEIGHT_CSV: {weight_csv}")
    print(f"RESULT_CSV: {result_csv}")
    print(f"DETAIL_CSV: {detail_csv}")
    print(f"GROUP_SUMMARY_CSV: {group_summary_csv}")
    print(f"PLOT_PNG: {plot_path}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
