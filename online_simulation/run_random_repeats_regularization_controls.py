import argparse
import gc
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

from pilot_filtered_loso_from_classical_consensus import DATA_ROOT_2B, ConformerB2, load_subject_files, set_seed
from pilot_source_pattern_helpful_weight_sub9 import build_final_classical_scores, weight_array_for_rows
from run_self_paced_source_weighting import make_pivot, rows_to_x4d_y, target_detail_rows
from run_unified_source_quality_controls import build_basic_weight_columns, build_random_weight_column


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
FIG_DIR = ROOT / "visualization"
REPORT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"

BASELINE_DIRS = {
    42: ROOT / "online_simulation" / "unified_source_quality_controls_seed42_s1_s5_s9",
    43: ROOT / "online_simulation" / "unified_source_quality_controls_seed43_44_s1_s5_s9_core",
    44: ROOT / "online_simulation" / "unified_source_quality_controls_seed43_44_s1_s5_s9_core",
}

CONTEXT_VARIANTS = ["unweighted", "classic_weighted", "loss_drop_protected"]
REGULARIZATION_VARIANTS = [
    ("weight_decay_1e-3", {"weight_decay": 1e-3, "label_smoothing": 0.0}),
    ("label_smoothing_0.1", {"weight_decay": 0.0, "label_smoothing": 0.1}),
]


def run_weighted_epoch_reg(
    model,
    x,
    y,
    optimizer,
    sample_weights,
    device,
    label_smoothing: float,
):
    model.train()
    criterion = nn.CrossEntropyLoss(reduction="none", label_smoothing=label_smoothing)
    perm = torch.randperm(x.size(0), device=device)
    batch_size = 64
    total_correct = 0
    total_loss = 0.0

    for start in range(0, x.size(0), batch_size):
        idx = perm[start : start + batch_size]
        xb, yb = x[idx].contiguous(), y[idx].contiguous()
        wb = sample_weights[idx]
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        losses = criterion(logits, yb)
        loss = (losses * wb).sum() / torch.clamp(wb.sum(), min=1e-8)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += float(loss.item()) * len(idx)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


@torch.no_grad()
def predict_with_metrics_reg(model, x, y, device):
    model.eval()
    criterion = nn.CrossEntropyLoss(reduction="none")
    batch_size = 128
    losses, preds, confs = [], [], []
    total_correct = 0
    total_loss = 0.0
    for start in range(0, x.size(0), batch_size):
        xb = x[start : start + batch_size].contiguous()
        yb = y[start : start + batch_size].contiguous()
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        loss_vec = criterion(logits, yb)
        prob = torch.softmax(logits, dim=1)
        pred = prob.argmax(dim=1)
        conf = torch.abs(prob[:, 1] - prob[:, 0])
        losses.append(loss_vec.detach().cpu().numpy())
        preds.append(pred.detach().cpu().numpy())
        confs.append(conf.detach().cpu().numpy())
        total_loss += float(loss_vec.sum().item())
        total_correct += int((pred == yb).sum().item())
    n = max(x.size(0), 1)
    return (
        total_loss / n,
        total_correct / n,
        np.concatenate(losses),
        np.concatenate(preds).astype(np.int64),
        np.concatenate(confs).astype(float),
    )


def train_and_predict_conformer_static_reg(
    train_rows,
    target_rows,
    seed: int,
    epochs: int,
    sample_weights=None,
    weight_decay: float = 0.0,
    label_smoothing: float = 0.0,
):
    set_seed(seed)
    x_train, y_train = rows_to_x4d_y(train_rows)
    x_test, y_test = rows_to_x4d_y(target_rows)
    mean = float(x_train.mean())
    std = float(x_train.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train[tr_idx], x_train[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    if sample_weights is None:
        w_tr = np.ones(len(tr_idx), dtype=np.float32)
    else:
        w_tr = np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)
    weight_tensor = torch.from_numpy(w_tr).float().to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4, weight_decay=weight_decay)
    best_val_acc = -1.0
    best_state = None

    for _ in range(epochs):
        run_weighted_epoch_reg(model, v_tr, l_tr, optimizer, weight_tensor, device, label_smoothing)
        _, val_acc, _, _, _ = predict_with_metrics_reg(model, v_va, l_va, device)
        if val_acc > best_val_acc:
            best_val_acc = float(val_acc)
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    _, test_acc, _, pred, conf = predict_with_metrics_reg(model, v_te, l_te, device)
    result = (float(test_acc), float(best_val_acc), pred, conf)

    del model, optimizer, v_tr, l_tr, v_va, l_va, v_te, l_te, weight_tensor
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()

    return result


def load_existing_detail(seed: int, target_subject: int) -> pd.DataFrame:
    root = BASELINE_DIRS[seed]
    path = root / f"seed{seed}" / f"target{target_subject}" / f"target{target_subject}_unified_source_quality_trial_detail_long.csv"
    df = pd.read_csv(path)
    return df[df["variant"].isin(CONTEXT_VARIANTS)].copy()


def load_or_build_final_weights(args, subject_cache: dict, seed: int, target_subject: int, source_subjects: list[int]) -> pd.DataFrame:
    out_dir = Path(args.output_root) / f"seed{seed}" / f"target{target_subject}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / "final_source_trial_weights.csv"
    if args.resume and out_csv.exists():
        return pd.read_csv(out_csv)

    for base_root in [BASELINE_DIRS.get(seed)]:
        if base_root is None:
            continue
        base_csv = base_root / f"seed{seed}" / f"target{target_subject}" / "final_source_trial_weights.csv"
        if base_csv.exists():
            df = pd.read_csv(base_csv)
            # Rebuild random weights in this script, but reuse the classical score columns.
            for col in ["weight_random_weighted", "random_is_bottom_frac"]:
                if col in df.columns:
                    df = df.drop(columns=[col])
            df.to_csv(out_csv, index=False)
            return df

    final_score_df = build_final_classical_scores(subject_cache, source_subjects, args.downweight_frac)
    df = build_basic_weight_columns(final_score_df, seed=seed)
    for col in ["weight_random_weighted", "random_is_bottom_frac"]:
        if col in df.columns:
            df = df.drop(columns=[col])
    df.to_csv(out_csv, index=False)
    return df


def summarize_variant(variant, kind, seed, target_subject, acc, val_acc, weights, extra=None):
    row = {
        "seed": int(seed),
        "target_subject": int(target_subject),
        "variant": variant,
        "kind": kind,
        "test_acc": float(acc),
        "best_val_acc": float(val_acc),
        "effective_weight_sum": float(np.asarray(weights, dtype=float).sum()),
        "downweighted_trials": int((np.asarray(weights, dtype=float) < 1.0).sum()),
    }
    if extra:
        row.update(extra)
    return row


def run_one(args, subject_cache: dict, seed: int, target_subject: int):
    out_dir = Path(args.output_root) / f"seed{seed}" / f"target{target_subject}"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_csv = out_dir / f"target{target_subject}_random_reg_summary.csv"
    detail_csv = out_dir / f"target{target_subject}_random_reg_trial_detail_long.csv"
    pivot_csv = out_dir / f"target{target_subject}_random_reg_trial_detail_pivot.csv"
    random_weight_csv = out_dir / f"target{target_subject}_random_repeat_source_weights.csv"

    if args.resume and summary_csv.exists() and detail_csv.exists() and pivot_csv.exists():
        print(f"Resume seed{seed} target S{target_subject}: using existing CSVs")
        pivot_df = pd.read_csv(pivot_csv)
        if "seed" not in pivot_df.columns:
            pivot_df.insert(0, "seed", int(seed))
        return pd.read_csv(summary_csv), pd.read_csv(detail_csv), pivot_df

    source_subjects = [s for s in range(1, 10) if s != target_subject]
    source_rows = []
    for subject in source_subjects:
        source_rows.extend(subject_cache[subject][0])
    target_rows = subject_cache[target_subject][1]
    final_weight_df = load_or_build_final_weights(args, subject_cache, seed, target_subject, source_subjects)

    detail_rows = []
    summary_rows = []

    existing_detail = load_existing_detail(seed, target_subject)
    detail_rows.extend(existing_detail.to_dict("records"))
    for variant in CONTEXT_VARIANTS:
        group = existing_detail[existing_detail["variant"] == variant]
        if group.empty:
            continue
        weights = np.ones(len(source_rows), dtype=np.float32)
        if variant == "classic_weighted":
            weights = weight_array_for_rows(source_rows, final_weight_df, "weight_classic_weighted")
        summary_rows.append(
            summarize_variant(
                variant,
                "context_existing",
                seed,
                target_subject,
                group["correct"].mean(),
                np.nan,
                weights,
                {"repeat": -1, "weight_decay": 0.0, "label_smoothing": 0.0},
            )
        )

    random_weight_frames = []
    for repeat in range(args.random_repeats):
        variant = f"random_repeat_{repeat:02d}"
        repeat_seed = args.random_base_seed + seed * 1000 + target_subject * 100 + repeat
        repeat_df = build_random_weight_column(final_weight_df, seed=repeat_seed)
        weights = weight_array_for_rows(source_rows, repeat_df, "weight_random_weighted")
        random_weight_frames.append(
            repeat_df[["subject", "file", "local_trial_idx", "label", "weight_random_weighted", "random_is_bottom_frac"]]
            .assign(seed=seed, target_subject=target_subject, repeat=repeat, random_seed=repeat_seed)
        )
        acc, val_acc, pred, conf = train_and_predict_conformer_static_reg(
            source_rows,
            target_rows,
            seed=seed,
            epochs=args.epochs,
            sample_weights=weights,
        )
        summary_rows.append(
            summarize_variant(
                variant,
                "random_repeat",
                seed,
                target_subject,
                acc,
                val_acc,
                weights,
                {"repeat": repeat, "random_seed": repeat_seed, "weight_decay": 0.0, "label_smoothing": 0.0},
            )
        )
        detail_rows.extend(target_detail_rows(variant, seed, target_subject, target_rows, pred, conf))
        print(f"seed={seed} S{target_subject} {variant}: acc={acc:.4f}, val={val_acc:.4f}")

    if random_weight_frames:
        pd.concat(random_weight_frames, ignore_index=True).to_csv(random_weight_csv, index=False)

    one_weights = np.ones(len(source_rows), dtype=np.float32)
    for variant, params in REGULARIZATION_VARIANTS:
        acc, val_acc, pred, conf = train_and_predict_conformer_static_reg(
            source_rows,
            target_rows,
            seed=seed,
            epochs=args.epochs,
            sample_weights=one_weights,
            weight_decay=params["weight_decay"],
            label_smoothing=params["label_smoothing"],
        )
        summary_rows.append(
            summarize_variant(
                variant,
                "regularization",
                seed,
                target_subject,
                acc,
                val_acc,
                one_weights,
                {"repeat": -1, **params},
            )
        )
        detail_rows.extend(target_detail_rows(variant, seed, target_subject, target_rows, pred, conf))
        print(f"seed={seed} S{target_subject} {variant}: acc={acc:.4f}, val={val_acc:.4f}")

    summary_df = pd.DataFrame(summary_rows)
    detail_df = pd.DataFrame(detail_rows)
    pivot_df = make_pivot(detail_df)
    if "seed" not in pivot_df.columns:
        pivot_df.insert(0, "seed", int(seed))
    summary_df.to_csv(summary_csv, index=False)
    detail_df.to_csv(detail_csv, index=False)
    pivot_df.to_csv(pivot_csv, index=False)
    return summary_df, detail_df, pivot_df


def transition_summary(pivot_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (seed, target_subject), group in pivot_df.groupby(["seed", "target_subject"], sort=True):
        variants = [col.replace("correct_", "") for col in group.columns if col.startswith("correct_")]
        for variant in variants:
            if variant == "unweighted":
                continue
            col = f"transition_{variant}_vs_unweighted"
            if col not in group.columns:
                continue
            counts = group[col].value_counts().to_dict()
            rows.append(
                {
                    "seed": int(seed),
                    "target_subject": int(target_subject),
                    "variant": variant,
                    "wrong_to_right": int(counts.get("wrong_to_right", 0)),
                    "right_to_wrong": int(counts.get("right_to_wrong", 0)),
                    "same_right": int(counts.get("same_right", 0)),
                    "same_wrong": int(counts.get("same_wrong", 0)),
                    "net_gain": int(counts.get("wrong_to_right", 0) - counts.get("right_to_wrong", 0)),
                }
            )
    return pd.DataFrame(rows)


def hce_summary(detail_df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    rows = []
    for keys, group in detail_df.groupby(["seed", "target_subject", "variant"], sort=True):
        seed, target_subject, variant = keys
        hce = ((group["correct"].astype(int) == 0) & (group["confidence"].astype(float) >= threshold)).mean()
        rows.append(
            {
                "seed": int(seed),
                "target_subject": int(target_subject),
                "variant": variant,
                "high_conf_error_rate": float(hce),
            }
        )
    return pd.DataFrame(rows)


def aggregate_report(summary_df: pd.DataFrame, transition_df: pd.DataFrame, hce_df: pd.DataFrame, args):
    acc = summary_df.pivot_table(index=["seed", "target_subject"], columns="variant", values="test_acc", aggfunc="first")
    delta = acc.sub(acc["unweighted"], axis=0)
    random_cols = [c for c in acc.columns if str(c).startswith("random_repeat_")]
    reg_cols = [name for name, _ in REGULARIZATION_VARIANTS]

    random_pair_rows = []
    for idx, row in acc.iterrows():
        random_vals = row[random_cols].astype(float)
        classic = float(row["classic_weighted"])
        unweighted = float(row["unweighted"])
        random_pair_rows.append(
            {
                "seed": int(idx[0]),
                "target_subject": int(idx[1]),
                "unweighted_acc": unweighted,
                "classic_weighted_acc": classic,
                "random_mean_acc": float(random_vals.mean()),
                "random_std_acc": float(random_vals.std(ddof=0)),
                "random_min_acc": float(random_vals.min()),
                "random_max_acc": float(random_vals.max()),
                "random_mean_delta_vs_unweighted": float(random_vals.mean() - unweighted),
                "random_win_rate_vs_unweighted": float((random_vals > unweighted).mean()),
                "random_win_rate_vs_classic": float((random_vals > classic).mean()),
                "classic_percentile_within_random": float((random_vals <= classic).mean()),
            }
        )
    random_pair_df = pd.DataFrame(random_pair_rows)

    control_rows = []
    for variant in ["classic_weighted", "loss_drop_protected", *reg_cols]:
        control_rows.append(
            {
                "variant": variant,
                "mean_acc": float(acc[variant].mean()),
                "mean_delta_vs_unweighted": float(delta[variant].mean()),
                "std_delta_vs_unweighted": float(delta[variant].std(ddof=0)),
                "wins_vs_unweighted": int((delta[variant] > 0).sum()),
                "ties_vs_unweighted": int((delta[variant] == 0).sum()),
                "losses_vs_unweighted": int((delta[variant] < 0).sum()),
            }
        )
    random_flat = acc[random_cols].stack().reset_index(name="test_acc")
    random_flat["delta_vs_unweighted"] = [
        float(v - acc.loc[(seed, target_subject), "unweighted"])
        for seed, target_subject, _, v in random_flat.itertuples(index=False)
    ]
    random_control_row = {
        "variant": "random_repeat_distribution",
        "mean_acc": float(random_flat["test_acc"].mean()),
        "mean_delta_vs_unweighted": float(random_flat["delta_vs_unweighted"].mean()),
        "std_delta_vs_unweighted": float(random_flat["delta_vs_unweighted"].std(ddof=0)),
        "wins_vs_unweighted": int((random_flat["delta_vs_unweighted"] > 0).sum()),
        "ties_vs_unweighted": int((random_flat["delta_vs_unweighted"] == 0).sum()),
        "losses_vs_unweighted": int((random_flat["delta_vs_unweighted"] < 0).sum()),
    }
    control_df = pd.DataFrame([random_control_row, *control_rows])

    trans_agg = (
        transition_df.assign(group=transition_df["variant"].where(~transition_df["variant"].str.startswith("random_repeat_"), "random_repeat_distribution"))
        .groupby("group", sort=False)
        .agg(
            n_pairs=("variant", "size"),
            total_wrong_to_right=("wrong_to_right", "sum"),
            total_right_to_wrong=("right_to_wrong", "sum"),
            total_net_gain=("net_gain", "sum"),
        )
        .reset_index()
        .rename(columns={"group": "variant"})
    )
    hce_agg = (
        hce_df.assign(group=hce_df["variant"].where(~hce_df["variant"].str.startswith("random_repeat_"), "random_repeat_distribution"))
        .groupby("group", sort=False)
        .agg(mean_hce=("high_conf_error_rate", "mean"), std_hce=("high_conf_error_rate", "std"))
        .reset_index()
        .rename(columns={"group": "variant"})
    )

    return acc, delta, random_pair_df, control_df, trans_agg, hce_agg


def plot_results(random_pair_df: pd.DataFrame, control_df: pd.DataFrame, acc: pd.DataFrame, args):
    random_cols = [c for c in acc.columns if str(c).startswith("random_repeat_")]
    reg_cols = [name for name, _ in REGULARIZATION_VARIANTS]
    delta = acc.sub(acc["unweighted"], axis=0)

    fig, axes = plt.subplots(2, 1, figsize=(13.5, 8.8), gridspec_kw={"height_ratios": [1.0, 1.25]})
    fig.patch.set_facecolor("#F7F4EE")
    for ax in axes:
        ax.set_facecolor("#FFFDF8")

    order = ["random_repeat_distribution", "classic_weighted", "loss_drop_protected", *reg_cols]
    sub = control_df.set_index("variant").loc[order]
    x = np.arange(len(order))
    colors = ["#7570B3", "#1B9E77", "#E7298A", "#B86B2B", "#4C78A8"]
    axes[0].bar(x, sub["mean_delta_vs_unweighted"], yerr=sub["std_delta_vs_unweighted"], capsize=4, color=colors, alpha=0.9)
    axes[0].axhline(0, color="#333333", lw=1)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(
        ["random repeats", "classic weighted", "loss-drop protected", "weight decay", "label smoothing"],
        rotation=10,
        ha="right",
    )
    axes[0].set_ylabel("delta vs unweighted")
    axes[0].set_title("Aggregate effect across seeds 42/43/44 and targets S1/S5/S9")
    axes[0].grid(axis="y", alpha=0.25)

    pair_labels = [f"{seed}-S{target}" for seed, target in acc.index]
    pair_x = np.arange(len(pair_labels))
    random_values = [delta.loc[idx, random_cols].to_numpy(dtype=float) for idx in acc.index]
    axes[1].boxplot(
        random_values,
        positions=pair_x,
        widths=0.55,
        patch_artist=True,
        boxprops={"facecolor": "#DAD7F0", "edgecolor": "#5B5299"},
        medianprops={"color": "#3B317A", "lw": 1.5},
        whiskerprops={"color": "#5B5299"},
        capprops={"color": "#5B5299"},
        flierprops={"marker": ".", "markerfacecolor": "#5B5299", "markeredgecolor": "#5B5299", "alpha": 0.5},
    )
    axes[1].scatter(pair_x - 0.18, delta["classic_weighted"], marker="x", s=70, color="#1B9E77", label="classic weighted")
    axes[1].scatter(pair_x, delta["loss_drop_protected"], marker="s", s=36, color="#E7298A", label="loss-drop protected")
    axes[1].scatter(pair_x + 0.18, delta["weight_decay_1e-3"], marker="^", s=52, color="#B86B2B", label="weight decay")
    axes[1].scatter(pair_x + 0.32, delta["label_smoothing_0.1"], marker="D", s=40, color="#4C78A8", label="label smoothing")
    axes[1].axhline(0, color="#333333", lw=1)
    axes[1].set_xticks(pair_x)
    axes[1].set_xticklabels(pair_labels, rotation=20, ha="right")
    axes[1].set_ylabel("delta vs unweighted")
    axes[1].set_title("Random repeat distribution per seed-target pair")
    axes[1].legend(frameon=False, ncol=4, loc="upper left")
    axes[1].grid(axis="y", alpha=0.25)

    fig.suptitle("Random downweight repeats and regularization controls", fontsize=14, weight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    out_png = FIG_DIR / f"random_repeats_regularization_controls_seed{'_'.join(map(str, args.seeds))}_s{'_'.join(map(str, args.target_subjects))}.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_png


def write_report(paths, args, random_pair_df, control_df, trans_agg, hce_agg, plot_png):
    lines = [
        "# Random Repeats and Regularization Controls",
        "",
        "This experiment tests whether random source-trial downweighting is a lucky draw, a stable sample-level regularizer, or replaceable by ordinary regularization.",
        "",
        f"- Seeds: `{','.join(map(str, args.seeds))}`",
        f"- Target subjects: `{','.join(map(str, args.target_subjects))}`",
        f"- Random repeats per seed-target: `{args.random_repeats}`",
        f"- Epochs: `{args.epochs}`",
        f"- Downweight frac: `{args.downweight_frac}`",
        "- Baseline and classic/loss-drop context are read from existing unified 15-epoch runs.",
        "",
        "## Aggregate Controls",
        "",
        control_df.to_string(index=False),
        "",
        "## Random Repeat Distribution by Seed x Target",
        "",
        random_pair_df.to_string(index=False),
        "",
        "## Transition Counts vs Unweighted",
        "",
        trans_agg.to_string(index=False),
        "",
        "## High-confidence Error",
        "",
        hce_agg.to_string(index=False),
        "",
        "## Interpretation Guide",
        "",
        "- If `random_repeat_distribution` stays above zero with low variance, random downweighting has a stable regularization effect.",
        "- If `classic_weighted` falls below the random distribution, the current classical probe is not adding useful source-quality information for Conformer.",
        "- If weight decay or label smoothing matches random repeats, the gain may be ordinary regularization rather than sample selection.",
        "",
        "## Artifacts",
        "",
        f"- Summary CSV: `{paths['summary']}`",
        f"- Trial detail CSV: `{paths['detail']}`",
        f"- Pivot CSV: `{paths['pivot']}`",
        f"- Random-pair CSV: `{paths['random_pair']}`",
        f"- Control summary CSV: `{paths['control']}`",
        f"- Transition CSV: `{paths['transition']}`",
        f"- HCE CSV: `{paths['hce']}`",
        f"- Plot: `{plot_png}`",
    ]
    Path(paths["report"]).write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Random repeats and regularization controls for unified source-quality experiments.")
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44])
    parser.add_argument("--target_subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--random_repeats", type=int, default=10)
    parser.add_argument("--random_base_seed", type=int, default=20260410)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--high_conf_margin", type=float, default=0.6)
    parser.add_argument(
        "--output_root",
        type=str,
        default=str(ROOT / "online_simulation" / "random_repeats_regularization_controls_seed42_43_44_s1_s5_s9"),
    )
    parser.add_argument("--resume", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    subject_cache = {subject: load_subject_files(subject, DATA_ROOT_2B) for subject in range(1, 10)}

    summary_frames = []
    detail_frames = []
    pivot_frames = []
    for seed in args.seeds:
        for target_subject in args.target_subjects:
            summary_df, detail_df, pivot_df = run_one(args, subject_cache, seed, target_subject)
            summary_frames.append(summary_df)
            detail_frames.append(detail_df)
            pivot_frames.append(pivot_df)

    summary_df = pd.concat(summary_frames, ignore_index=True)
    detail_df = pd.concat(detail_frames, ignore_index=True)
    pivot_df = pd.concat(pivot_frames, ignore_index=True)
    transition_df = transition_summary(pivot_df)
    hce_df = hce_summary(detail_df, args.high_conf_margin)

    paths = {
        "summary": output_root / "random_repeats_regularization_summary.csv",
        "detail": output_root / "random_repeats_regularization_trial_detail_long.csv",
        "pivot": output_root / "random_repeats_regularization_trial_detail_pivot.csv",
        "transition": output_root / "random_repeats_regularization_transition_counts.csv",
        "hce": output_root / "random_repeats_regularization_hce.csv",
        "random_pair": output_root / "random_repeats_pair_distribution.csv",
        "control": output_root / "regularization_control_summary.csv",
        "report": REPORT_DIR
        / f"Random_Repeats_Regularization_Controls_seed{'_'.join(map(str, args.seeds))}_s{'_'.join(map(str, args.target_subjects))}.md",
    }

    summary_df.to_csv(paths["summary"], index=False)
    detail_df.to_csv(paths["detail"], index=False)
    pivot_df.to_csv(paths["pivot"], index=False)
    transition_df.to_csv(paths["transition"], index=False)
    hce_df.to_csv(paths["hce"], index=False)

    acc, delta, random_pair_df, control_df, trans_agg, hce_agg = aggregate_report(summary_df, transition_df, hce_df, args)
    random_pair_df.to_csv(paths["random_pair"], index=False)
    control_df.to_csv(paths["control"], index=False)
    plot_png = plot_results(random_pair_df, control_df, acc, args)
    write_report(paths, args, random_pair_df, control_df, trans_agg, hce_agg, plot_png)

    print("=== Aggregate Controls ===")
    print(control_df.to_string(index=False))
    print("\n=== Random Pair Distribution ===")
    print(random_pair_df.to_string(index=False))
    print(f"REPORT: {paths['report']}")
    print(f"PLOT: {plot_png}")


if __name__ == "__main__":
    main()
