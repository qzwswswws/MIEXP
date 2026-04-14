import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
ONLINE_DIR = ROOT / "online_simulation"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
FIG_DIR = ROOT / "visualization"


EXPERIMENT_LABELS = {
    "classic_probe_loso": "Classic probe LOSO",
    "protected_keep1": "Protected source",
    "self_paced": "Self-paced",
}


def reconstruct_probabilities(df: pd.DataFrame, high_conf_margin: float):
    out = df.copy()
    conf = out["confidence"].astype(float).clip(0.0, 0.999999).to_numpy()
    pred = out["pred"].astype(int).to_numpy()
    label = out["label"].astype(int).to_numpy()

    pred_prob = (1.0 + conf) / 2.0
    p1 = np.where(pred == 1, pred_prob, 1.0 - pred_prob)
    p_true = np.where(label == 1, p1, 1.0 - p1)
    p_true = np.clip(p_true, 1e-6, 1.0 - 1e-6)

    out["p_class1_reconstructed"] = p1
    out["p_true_reconstructed"] = p_true
    out["nll_reconstructed"] = -np.log(p_true)
    out["brier_reconstructed"] = (p1 - label) ** 2
    out["pred_confidence_prob"] = pred_prob
    out["high_conf_error"] = ((out["correct"].astype(int) == 0) & (out["confidence"].astype(float) >= high_conf_margin)).astype(int)
    return out


def normalize_long_detail(df: pd.DataFrame, experiment: str, default_model: str, high_conf_margin: float):
    out = df.copy()
    if "variant" in out.columns:
        out["variant"] = out["variant"].astype(str)
    elif "setting" in out.columns:
        out["variant"] = out["setting"].astype(str)
    else:
        raise ValueError("Expected either `variant` or `setting` column")

    if "model" not in out.columns:
        out["model"] = default_model
    out["model"] = out["model"].astype(str)
    out["experiment"] = experiment
    out["experiment_label"] = EXPERIMENT_LABELS.get(experiment, experiment)

    if "round" not in out.columns:
        out["round"] = ((out["trial_idx"].astype(int) - 1) // 10 + 1).astype(int)
    if "position_in_round" not in out.columns:
        out["position_in_round"] = ((out["trial_idx"].astype(int) - 1) % 10 + 1).astype(int)

    keep_cols = [
        "experiment",
        "experiment_label",
        "target_subject",
        "seed",
        "model",
        "variant",
        "trial_idx",
        "round",
        "position_in_round",
        "file",
        "local_trial_idx",
        "label",
        "pred",
        "correct",
        "confidence",
    ]
    out = out[keep_cols]
    return reconstruct_probabilities(out, high_conf_margin=high_conf_margin)


def load_classic_probe_loso(seed: int, subjects):
    frames = []
    missing = []
    for subject in subjects:
        path = ONLINE_DIR / f"pilot_weighted_loso_sub{subject}_seed{seed}" / f"sub{subject}_weighted_loso_trial_detail.csv"
        if not path.exists():
            missing.append(str(path))
            continue
        frames.append(pd.read_csv(path))
    return frames, missing


def load_protected_keep1(seed: int, subjects):
    frames = []
    missing = []
    root = ONLINE_DIR / f"source_pattern_keep1_all_targets_seed{seed}"
    for subject in subjects:
        path = root / f"target{subject}_seed{seed}_helpful1" / f"target{subject}_static_loso_trial_detail_long.csv"
        if not path.exists():
            missing.append(str(path))
            continue
        frames.append(pd.read_csv(path))
    return frames, missing


def load_self_paced(seed: int, subjects, self_paced_root: Path):
    frames = []
    missing = []
    for subject in subjects:
        path = self_paced_root / f"target{subject}_seed{seed}" / f"target{subject}_self_paced_trial_detail_long.csv"
        if not path.exists():
            missing.append(str(path))
            continue
        frames.append(pd.read_csv(path))
    return frames, missing


def expected_calibration_error(group: pd.DataFrame, n_bins: int = 10):
    if len(group) == 0:
        return np.nan
    conf = group["pred_confidence_prob"].astype(float).to_numpy()
    correct = group["correct"].astype(float).to_numpy()
    edges = np.linspace(0.5, 1.0, n_bins + 1)
    ece = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        if hi == edges[-1]:
            mask = (conf >= lo) & (conf <= hi)
        else:
            mask = (conf >= lo) & (conf < hi)
        if not np.any(mask):
            continue
        ece += float(mask.mean()) * abs(float(conf[mask].mean()) - float(correct[mask].mean()))
    return ece


def balanced_accuracy(group: pd.DataFrame):
    vals = []
    for label in sorted(group["label"].dropna().unique()):
        sub = group[group["label"] == label]
        if len(sub) == 0:
            continue
        vals.append(float(sub["correct"].mean()))
    return float(np.mean(vals)) if vals else np.nan


def absolute_metrics(detail: pd.DataFrame):
    rows = []
    group_cols = ["experiment", "experiment_label", "target_subject", "seed", "model", "variant"]
    for keys, group in detail.groupby(group_cols, sort=True):
        correct = group["correct"].astype(int)
        wrong = group[correct == 0]
        right = group[correct == 1]
        rows.append(
            {
                **dict(zip(group_cols, keys)),
                "n_trials": int(len(group)),
                "accuracy": float(correct.mean()),
                "balanced_accuracy": balanced_accuracy(group),
                "mean_confidence": float(group["confidence"].mean()),
                "mean_confidence_correct": float(right["confidence"].mean()) if len(right) else np.nan,
                "mean_confidence_wrong": float(wrong["confidence"].mean()) if len(wrong) else np.nan,
                "high_conf_error_count": int(group["high_conf_error"].sum()),
                "high_conf_error_rate": float(group["high_conf_error"].mean()),
                "nll": float(group["nll_reconstructed"].mean()),
                "brier": float(group["brier_reconstructed"].mean()),
                "ece": expected_calibration_error(group),
            }
        )
    return pd.DataFrame(rows)


def pairwise_metrics(detail: pd.DataFrame):
    rows = []
    trial_cols = ["target_subject", "seed", "trial_idx", "file", "local_trial_idx", "label"]
    group_cols = ["experiment", "experiment_label", "target_subject", "seed", "model"]

    for keys, group in detail.groupby(group_cols, sort=True):
        group_meta = dict(zip(group_cols, keys))
        baseline_name = "unfiltered" if "unfiltered" in set(group["variant"]) else "unweighted"
        base = group[group["variant"] == baseline_name]
        if base.empty:
            continue
        base_cols = trial_cols + [
            "correct",
            "confidence",
            "high_conf_error",
            "nll_reconstructed",
            "brier_reconstructed",
        ]
        base = base[base_cols].rename(
            columns={
                "correct": "base_correct",
                "confidence": "base_confidence",
                "high_conf_error": "base_high_conf_error",
                "nll_reconstructed": "base_nll",
                "brier_reconstructed": "base_brier",
            }
        )
        for variant, var in group.groupby("variant", sort=True):
            if variant == baseline_name:
                continue
            merged = base.merge(
                var[
                    trial_cols
                    + [
                        "correct",
                        "confidence",
                        "high_conf_error",
                        "nll_reconstructed",
                        "brier_reconstructed",
                    ]
                ].rename(
                    columns={
                        "correct": "variant_correct",
                        "confidence": "variant_confidence",
                        "high_conf_error": "variant_high_conf_error",
                        "nll_reconstructed": "variant_nll",
                        "brier_reconstructed": "variant_brier",
                    }
                ),
                on=trial_cols,
                how="inner",
            )
            if merged.empty:
                continue

            base_correct = merged["base_correct"].astype(int)
            variant_correct = merged["variant_correct"].astype(int)
            wrong_to_right = int(((base_correct == 0) & (variant_correct == 1)).sum())
            right_to_wrong = int(((base_correct == 1) & (variant_correct == 0)).sum())
            same_right = int(((base_correct == 1) & (variant_correct == 1)).sum())
            same_wrong = int(((base_correct == 0) & (variant_correct == 0)).sum())
            base_wrong = int((base_correct == 0).sum())
            base_right = int((base_correct == 1).sum())
            rows.append(
                {
                    **group_meta,
                    "baseline_variant": baseline_name,
                    "variant": variant,
                    "n_trials": int(len(merged)),
                    "baseline_accuracy": float(base_correct.mean()),
                    "variant_accuracy": float(variant_correct.mean()),
                    "accuracy_delta": float(variant_correct.mean() - base_correct.mean()),
                    "wrong_to_right": wrong_to_right,
                    "right_to_wrong": right_to_wrong,
                    "same_right": same_right,
                    "same_wrong": same_wrong,
                    "net_gain": int(wrong_to_right - right_to_wrong),
                    "rescue_rate": wrong_to_right / max(base_wrong, 1),
                    "harm_rate": right_to_wrong / max(base_right, 1),
                    "high_conf_error_delta": float(
                        merged["variant_high_conf_error"].mean() - merged["base_high_conf_error"].mean()
                    ),
                    "nll_delta": float(merged["variant_nll"].mean() - merged["base_nll"].mean()),
                    "brier_delta": float(merged["variant_brier"].mean() - merged["base_brier"].mean()),
                    "mean_confidence_delta": float(merged["variant_confidence"].mean() - merged["base_confidence"].mean()),
                }
            )
    return pd.DataFrame(rows)


def round_metrics(detail: pd.DataFrame):
    rows = []
    group_cols = ["experiment", "experiment_label", "target_subject", "seed", "model", "variant", "round"]
    for keys, group in detail.groupby(group_cols, sort=True):
        rows.append(
            {
                **dict(zip(group_cols, keys)),
                "round_trials": int(len(group)),
                "round_accuracy": float(group["correct"].mean()),
                "round_high_conf_error_rate": float(group["high_conf_error"].mean()),
                "round_nll": float(group["nll_reconstructed"].mean()),
                "round_brier": float(group["brier_reconstructed"].mean()),
            }
        )
    return pd.DataFrame(rows)


def transition_detail(detail: pd.DataFrame):
    frames = []
    trial_cols = ["target_subject", "seed", "trial_idx", "round", "position_in_round", "file", "local_trial_idx", "label"]
    group_cols = ["experiment", "experiment_label", "target_subject", "seed", "model"]
    for keys, group in detail.groupby(group_cols, sort=True):
        meta = dict(zip(group_cols, keys))
        baseline_name = "unfiltered" if "unfiltered" in set(group["variant"]) else "unweighted"
        base = group[group["variant"] == baseline_name]
        if base.empty:
            continue
        base = base[trial_cols + ["pred", "correct", "confidence", "high_conf_error"]].rename(
            columns={
                "pred": "base_pred",
                "correct": "base_correct",
                "confidence": "base_confidence",
                "high_conf_error": "base_high_conf_error",
            }
        )
        for variant, var in group.groupby("variant", sort=True):
            if variant == baseline_name:
                continue
            merged = base.merge(
                var[trial_cols + ["pred", "correct", "confidence", "high_conf_error"]].rename(
                    columns={
                        "pred": "variant_pred",
                        "correct": "variant_correct",
                        "confidence": "variant_confidence",
                        "high_conf_error": "variant_high_conf_error",
                    }
                ),
                on=trial_cols,
                how="inner",
            )
            merged["transition"] = "same"
            merged.loc[(merged["base_correct"] == 0) & (merged["variant_correct"] == 1), "transition"] = "wrong_to_right"
            merged.loc[(merged["base_correct"] == 1) & (merged["variant_correct"] == 0), "transition"] = "right_to_wrong"
            merged.loc[(merged["base_correct"] == 1) & (merged["variant_correct"] == 1), "transition"] = "same_right"
            merged.loc[(merged["base_correct"] == 0) & (merged["variant_correct"] == 0), "transition"] = "same_wrong"
            merged["baseline_variant"] = baseline_name
            merged["variant"] = variant
            for key, value in meta.items():
                merged[key] = value
            frames.append(merged)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def plot_pairwise(pairwise: pd.DataFrame, out_png: Path):
    if pairwise.empty:
        return
    plot_df = pairwise.copy()
    plot_df["comparison"] = (
        plot_df["experiment"].astype(str)
        + " | "
        + plot_df["model"].astype(str)
        + " | "
        + plot_df["variant"].astype(str)
    )
    # Keep the figure readable by showing the comparisons that have at least 3 subjects.
    counts = plot_df.groupby("comparison")["target_subject"].nunique()
    comparisons = counts[counts >= 3].index.tolist()
    plot_df = plot_df[plot_df["comparison"].isin(comparisons)]
    if plot_df.empty:
        return

    comparisons = sorted(plot_df["comparison"].unique())
    subjects = sorted(plot_df["target_subject"].unique())
    fig, axes = plt.subplots(len(comparisons), 1, figsize=(13, max(3.0, 2.4 * len(comparisons))), sharex=True)
    if len(comparisons) == 1:
        axes = [axes]
    fig.patch.set_facecolor("#F7F4EE")
    x = np.arange(len(subjects))
    width = 0.32
    for ax, comparison in zip(axes, comparisons):
        ax.set_facecolor("#FFFDF8")
        sub = plot_df[plot_df["comparison"] == comparison].set_index("target_subject")
        w2r = np.asarray([sub.loc[s, "wrong_to_right"] if s in sub.index else np.nan for s in subjects], dtype=float)
        r2w = np.asarray([sub.loc[s, "right_to_wrong"] if s in sub.index else np.nan for s in subjects], dtype=float)
        ax.bar(x - width / 2, w2r, width=width, color="#4C78A8", label="wrong->right")
        ax.bar(x + width / 2, -r2w, width=width, color="#E45756", label="right->wrong")
        ax.axhline(0, color="#333333", lw=1)
        ax.set_ylabel("trial count")
        ax.set_title(comparison)
        ax.grid(axis="y", alpha=0.25)
    axes[-1].set_xticks(x)
    axes[-1].set_xticklabels([f"S{s}" for s in subjects])
    axes[0].legend(ncol=2, frameon=False, loc="upper right")
    fig.suptitle("Trial transition diagnostics against the unfiltered/unweighted baseline", y=0.995)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(abs_df, pair_df, round_df, missing, paths, args):
    mean_abs = (
        abs_df.groupby(["experiment", "model", "variant"], sort=True)
        .agg(
            n_subjects=("target_subject", "nunique"),
            mean_accuracy=("accuracy", "mean"),
            mean_high_conf_error_rate=("high_conf_error_rate", "mean"),
            mean_nll=("nll", "mean"),
            mean_brier=("brier", "mean"),
            mean_ece=("ece", "mean"),
        )
        .reset_index()
    )
    mean_pair = (
        pair_df.groupby(["experiment", "model", "variant"], sort=True)
        .agg(
            n_subjects=("target_subject", "nunique"),
            mean_accuracy_delta=("accuracy_delta", "mean"),
            mean_net_gain=("net_gain", "mean"),
            total_wrong_to_right=("wrong_to_right", "sum"),
            total_right_to_wrong=("right_to_wrong", "sum"),
            mean_rescue_rate=("rescue_rate", "mean"),
            mean_harm_rate=("harm_rate", "mean"),
            mean_high_conf_error_delta=("high_conf_error_delta", "mean"),
            mean_nll_delta=("nll_delta", "mean"),
            mean_brier_delta=("brier_delta", "mean"),
        )
        .reset_index()
    )
    lines = [
        "# Trial-level Diagnostic Dashboard",
        "",
        "All primary metrics are computed on complete target-E test streams. No target trial is removed from evaluation.",
        "",
        f"- Seed: `{args.seed}`",
        f"- High-confidence error margin threshold: `{args.high_conf_margin}`",
        "",
        "## Absolute Metrics",
        "",
        mean_abs.to_string(index=False),
        "",
        "## Pairwise Metrics vs Baseline",
        "",
        mean_pair.to_string(index=False),
        "",
        "## Interpretation Guide",
        "",
        "- `wrong_to_right`: trials rescued by a variant relative to its unfiltered/unweighted baseline.",
        "- `right_to_wrong`: trials harmed by a variant relative to its baseline.",
        "- `net_gain`: `wrong_to_right - right_to_wrong`; equal to accuracy delta times trial count.",
        "- `harm_rate`: proportion of baseline-correct trials turned wrong.",
        "- `rescue_rate`: proportion of baseline-wrong trials turned correct.",
        "- `high_conf_error_rate`: wrong predictions with reconstructed confidence probability above the threshold.",
        "- `NLL/Brier/ECE`: reconstructed from predicted label plus confidence margin, so they are diagnostic approximations rather than exact probability logs.",
        "",
        "## Artifacts",
        "",
        f"- Normalized detail CSV: `{paths['detail_csv']}`",
        f"- Absolute metrics CSV: `{paths['absolute_csv']}`",
        f"- Pairwise metrics CSV: `{paths['pairwise_csv']}`",
        f"- Transition detail CSV: `{paths['transition_csv']}`",
        f"- Round metrics CSV: `{paths['round_csv']}`",
        f"- Transition plot: `{paths['transition_plot']}`",
    ]
    if missing:
        lines.extend(["", "## Missing Inputs", ""])
        lines.extend(f"- `{path}`" for path in missing)
    paths["report_md"].write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Build a trial-level diagnostic dashboard from existing LOSO result CSVs.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--subjects", type=int, nargs="+", default=list(range(1, 10)))
    parser.add_argument("--high_conf_margin", type=float, default=0.6)
    parser.add_argument(
        "--self_paced_root",
        type=str,
        default=str(ONLINE_DIR / "self_paced_source_weighting_seed42_s1_s5_s9"),
    )
    parser.add_argument(
        "--output_root",
        type=str,
        default=str(ONLINE_DIR / "trial_level_diagnostics_seed42"),
    )
    parser.add_argument("--output_tag", type=str, default=None)
    return parser.parse_args()


def main():
    args = parse_args()
    if args.output_tag is None:
        args.output_tag = f"seed{args.seed}"
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    frames = []
    missing = []

    classic_frames, classic_missing = load_classic_probe_loso(args.seed, args.subjects)
    missing.extend(classic_missing)
    for df in classic_frames:
        frames.append(normalize_long_detail(df, "classic_probe_loso", default_model="unknown", high_conf_margin=args.high_conf_margin))

    protected_frames, protected_missing = load_protected_keep1(args.seed, args.subjects)
    missing.extend(protected_missing)
    for df in protected_frames:
        frames.append(normalize_long_detail(df, "protected_keep1", default_model="conformer_b2", high_conf_margin=args.high_conf_margin))

    self_paced_frames, self_paced_missing = load_self_paced(args.seed, args.subjects, Path(args.self_paced_root))
    # Self-paced was intentionally only run for a subset in the current pilot; missing files are useful but not fatal.
    missing.extend(self_paced_missing)
    for df in self_paced_frames:
        frames.append(normalize_long_detail(df, "self_paced", default_model="conformer_b2", high_conf_margin=args.high_conf_margin))

    if not frames:
        raise RuntimeError("No trial detail CSVs found.")

    detail = pd.concat(frames, ignore_index=True)
    abs_df = absolute_metrics(detail)
    pair_df = pairwise_metrics(detail)
    round_df = round_metrics(detail)
    trans_df = transition_detail(detail)

    paths = {
        "detail_csv": output_root / f"trial_level_normalized_detail_{args.output_tag}.csv",
        "absolute_csv": output_root / f"trial_level_absolute_metrics_{args.output_tag}.csv",
        "pairwise_csv": output_root / f"trial_level_pairwise_metrics_{args.output_tag}.csv",
        "transition_csv": output_root / f"trial_level_transition_detail_{args.output_tag}.csv",
        "round_csv": output_root / f"trial_level_round_metrics_{args.output_tag}.csv",
        "transition_plot": FIG_DIR / f"trial_level_transition_diagnostics_{args.output_tag}.png",
        "report_md": OUT_DIR / f"Trial_Level_Diagnostic_Dashboard_{args.output_tag}.md",
    }
    detail.to_csv(paths["detail_csv"], index=False)
    abs_df.to_csv(paths["absolute_csv"], index=False)
    pair_df.to_csv(paths["pairwise_csv"], index=False)
    trans_df.to_csv(paths["transition_csv"], index=False)
    round_df.to_csv(paths["round_csv"], index=False)
    plot_pairwise(pair_df, paths["transition_plot"])
    write_report(abs_df, pair_df, round_df, missing, paths, args)

    print("=== Pairwise metrics ===")
    cols = [
        "experiment",
        "target_subject",
        "model",
        "variant",
        "accuracy_delta",
        "wrong_to_right",
        "right_to_wrong",
        "net_gain",
        "high_conf_error_delta",
        "nll_delta",
        "brier_delta",
    ]
    print(pair_df[cols].to_string(index=False))
    print(f"REPORT_MD: {paths['report_md']}")
    print(f"TRANSITION_PLOT: {paths['transition_plot']}")


if __name__ == "__main__":
    main()
