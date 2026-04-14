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

from pilot_filtered_loso_from_classical_consensus import DATA_ROOT_2B, load_subject_files, set_seed
from pilot_source_pattern_helpful_weight_sub9 import (
    ROOT,
    build_final_classical_scores,
    build_final_weights,
    source_internal_conformer_effects,
    weight_array_for_rows,
)
from run_self_paced_source_weighting import (
    make_pivot,
    target_detail_rows,
    train_and_predict_conformer_self_paced,
    train_and_predict_conformer_static,
)


VARIANT_ORDER = [
    "unweighted",
    "classic_weighted",
    "random_weighted",
    "pattern_helpful",
    "loss_drop_protected",
]

VARIANT_LABELS = {
    "unweighted": "Unweighted",
    "classic_weighted": "Classic weighted",
    "random_weighted": "Random weighted",
    "pattern_helpful": "Protected helpful",
    "loss_drop_protected": "Loss-drop protected",
}

VARIANT_COLORS = {
    "unweighted": "#7F7F7F",
    "classic_weighted": "#1B9E77",
    "random_weighted": "#7570B3",
    "pattern_helpful": "#D95F02",
    "loss_drop_protected": "#E7298A",
}


def build_random_weight_column(final_weight_df: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Match classic downweight count and weight multiset within each source subject x class."""
    rng = np.random.default_rng(seed)
    out = final_weight_df.copy()
    out["random_is_bottom_frac"] = 0
    out["weight_random_weighted"] = 1.0

    for (_, _), group in out.groupby(["subject", "label"], sort=False):
        down_idx = group.loc[group["weight_classic_weighted"].astype(float) < 1.0].index.to_numpy()
        k = len(down_idx)
        if k == 0:
            continue
        candidate_idx = group.index.to_numpy()
        chosen_idx = rng.choice(candidate_idx, size=k, replace=False)
        weight_pool = group.loc[down_idx, "weight_classic_weighted"].to_numpy(dtype=float).copy()
        rng.shuffle(weight_pool)
        out.loc[chosen_idx, "random_is_bottom_frac"] = 1
        out.loc[chosen_idx, "weight_random_weighted"] = weight_pool
    return out


def build_basic_weight_columns(final_score_df: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Build source weights that do not require deep source-CV effects."""
    out = final_score_df.copy()
    out["source_cv_deep_transition"] = ""
    out["candidate_helpful_pattern"] = 0
    out["candidate_risky_nonpattern"] = 0
    out["weight_unweighted"] = 1.0
    out["weight_classic_weighted"] = out["sample_weight"].astype(float)
    out["weight_pattern_helpful"] = out["weight_classic_weighted"].astype(float)
    return build_random_weight_column(out, seed=seed)


def active_variants(summary_df: pd.DataFrame) -> list[str]:
    present = set(summary_df["variant"].astype(str))
    return [variant for variant in VARIANT_ORDER if variant in present]


def summarize_transitions(pivot_df: pd.DataFrame, target_subject: int, seed: int) -> list[dict]:
    rows = []
    for variant in [v for v in VARIANT_ORDER if v != "unweighted"]:
        col = f"transition_{variant}_vs_unweighted"
        if col not in pivot_df.columns:
            continue
        counts = pivot_df[col].value_counts().to_dict()
        rows.append(
            {
                "target_subject": int(target_subject),
                "seed": int(seed),
                "variant": variant,
                "wrong_to_right": int(counts.get("wrong_to_right", 0)),
                "right_to_wrong": int(counts.get("right_to_wrong", 0)),
                "same_right": int(counts.get("same_right", 0)),
                "same_wrong": int(counts.get("same_wrong", 0)),
                "net_gain": int(counts.get("wrong_to_right", 0) - counts.get("right_to_wrong", 0)),
            }
        )
    return rows


def high_conf_error_rate(detail_df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    rows = []
    for keys, group in detail_df.groupby(["target_subject", "seed", "variant"], sort=True):
        target_subject, seed, variant = keys
        hce = ((group["correct"].astype(int) == 0) & (group["confidence"].astype(float) >= threshold)).mean()
        rows.append(
            {
                "target_subject": int(target_subject),
                "seed": int(seed),
                "variant": variant,
                "high_conf_error_rate": float(hce),
            }
        )
    return pd.DataFrame(rows)


def run_one(args, subject_cache: dict, seed: int, target_subject: int):
    set_seed(seed)
    source_subjects = [s for s in range(1, 10) if s != target_subject]
    out_dir = Path(args.output_root) / f"seed{seed}" / f"target{target_subject}"
    out_dir.mkdir(parents=True, exist_ok=True)

    summary_csv = out_dir / f"target{target_subject}_unified_source_quality_summary.csv"
    detail_csv = out_dir / f"target{target_subject}_unified_source_quality_trial_detail_long.csv"
    pivot_csv = out_dir / f"target{target_subject}_unified_source_quality_trial_detail_pivot.csv"
    final_weight_csv = out_dir / "final_source_trial_weights.csv"
    source_effect_csv = out_dir / "source_cv_conformer_effects.csv"
    epoch_csv = out_dir / "loss_drop_protected_epoch_summary.csv"
    dynamic_source_csv = out_dir / "loss_drop_protected_source_trial_weights.csv"

    if args.resume and summary_csv.exists() and detail_csv.exists() and pivot_csv.exists() and final_weight_csv.exists():
        print(f"Resume seed{seed} target S{target_subject}: using existing unified CSVs")
        if source_effect_csv.exists() and source_effect_csv.stat().st_size > 0:
            source_effect_df = pd.read_csv(source_effect_csv)
        else:
            source_effect_df = pd.DataFrame()
        return (
            pd.read_csv(summary_csv),
            pd.read_csv(detail_csv),
            pd.read_csv(pivot_csv),
            pd.read_csv(final_weight_csv),
            source_effect_df,
        )

    print(f"\n=== Unified controls: seed={seed}, target=S{target_subject}, sources={source_subjects} ===")

    source_rows = []
    for subject in source_subjects:
        source_rows.extend(subject_cache[subject][0])
    target_rows = subject_cache[target_subject][1]

    existing_pattern_dir = (
        ROOT
        / "online_simulation"
        / f"source_pattern_keep1_all_targets_seed{seed}"
        / f"target{target_subject}_seed{seed}_helpful1"
    )
    existing_weight_csv = existing_pattern_dir / "final_source_trial_weights.csv"
    existing_effect_csv = existing_pattern_dir / "source_cv_conformer_effects.csv"

    if args.skip_pattern_helpful:
        if args.resume and final_weight_csv.exists():
            final_weight_df = pd.read_csv(final_weight_csv)
        else:
            final_score_df = build_final_classical_scores(subject_cache, source_subjects, args.downweight_frac)
            final_weight_df = build_basic_weight_columns(final_score_df, seed=seed)
            final_weight_df.to_csv(final_weight_csv, index=False)
        source_effect_df = pd.DataFrame()
    elif args.resume and final_weight_csv.exists() and source_effect_csv.exists():
        final_weight_df = pd.read_csv(final_weight_csv)
        source_effect_df = pd.read_csv(source_effect_csv)
    elif args.reuse_existing_pattern_weights and existing_weight_csv.exists() and existing_effect_csv.exists():
        print(f"Reusing existing source-pattern weights: {existing_pattern_dir}")
        final_weight_df = pd.read_csv(existing_weight_csv)
        source_effect_df = pd.read_csv(existing_effect_csv)
        if "weight_random_weighted" not in final_weight_df.columns:
            final_weight_df = build_random_weight_column(final_weight_df, seed=seed)
        source_effect_df.to_csv(source_effect_csv, index=False)
        final_weight_df.to_csv(final_weight_csv, index=False)
    else:
        source_effect_df = source_internal_conformer_effects(
            subject_cache,
            source_subjects=source_subjects,
            downweight_frac=args.downweight_frac,
            seed=seed,
            cv_epochs=args.cv_epochs,
        )
        final_score_df = build_final_classical_scores(subject_cache, source_subjects, args.downweight_frac)
        final_weight_df = build_final_weights(final_score_df, source_effect_df, helpful_weight=args.helpful_weight)
        final_weight_df = build_random_weight_column(final_weight_df, seed=seed)
        source_effect_df.to_csv(source_effect_csv, index=False)
        final_weight_df.to_csv(final_weight_csv, index=False)

    summary_rows = []
    detail_rows = []

    static_variants = [
        ("unweighted", "weight_unweighted"),
        ("classic_weighted", "weight_classic_weighted"),
        ("random_weighted", "weight_random_weighted"),
    ]
    if not args.skip_pattern_helpful:
        static_variants.append(("pattern_helpful", "weight_pattern_helpful"))

    for variant, weight_col in static_variants:
        weights = weight_array_for_rows(source_rows, final_weight_df, weight_col)
        sample_weights = None if variant == "unweighted" else weights
        acc, val_acc, pred, conf = train_and_predict_conformer_static(
            source_rows,
            target_rows,
            seed=seed,
            epochs=args.epochs,
            sample_weights=sample_weights,
        )
        summary_rows.append(
            {
                "target_subject": int(target_subject),
                "seed": int(seed),
                "variant": variant,
                "kind": "static",
                "test_acc": float(acc),
                "best_val_acc": float(val_acc),
                "train_trials": int(len(source_rows)),
                "effective_weight_sum": float(weights.sum()),
                "downweighted_trials": int((weights < 1.0).sum()),
                "protected_trials": int((final_weight_df["candidate_helpful_pattern"] == 1).sum())
                if variant == "pattern_helpful"
                else 0,
            }
        )
        detail_rows.extend(target_detail_rows(variant, seed, target_subject, target_rows, pred, conf))
        print(f"Final {variant}: acc={acc:.4f}, val={val_acc:.4f}")

    acc, val_acc, pred, conf, epoch_df, dynamic_source_df = train_and_predict_conformer_self_paced(
        source_rows,
        target_rows,
        seed=seed,
        epochs=args.epochs,
        warmup_epochs=args.warmup_epochs,
        downweight_frac=args.downweight_frac,
        min_weight=args.min_weight,
        high_low_weight=args.high_low_weight,
        ema_beta=args.ema_beta,
        strategy="loss_drop_protected",
        protect_drop_quantile=args.protect_drop_quantile,
        protect_correct_min=args.protect_correct_min,
    )
    epoch_df["target_subject"] = int(target_subject)
    epoch_df["seed"] = int(seed)
    dynamic_source_df["target_subject"] = int(target_subject)
    dynamic_source_df["seed"] = int(seed)
    epoch_df.to_csv(epoch_csv, index=False)
    dynamic_source_df.to_csv(dynamic_source_csv, index=False)

    summary_rows.append(
        {
            "target_subject": int(target_subject),
            "seed": int(seed),
            "variant": "loss_drop_protected",
            "kind": "dynamic",
            "test_acc": float(acc),
            "best_val_acc": float(val_acc),
            "train_trials": int(len(source_rows)),
            "effective_weight_sum": float(dynamic_source_df["final_self_paced_weight"].sum()),
            "downweighted_trials": int(dynamic_source_df["final_downweighted"].sum()),
            "protected_trials": int(dynamic_source_df["final_protected"].sum()),
        }
    )
    detail_rows.extend(target_detail_rows("loss_drop_protected", seed, target_subject, target_rows, pred, conf))
    print(f"Final loss_drop_protected: acc={acc:.4f}, val={val_acc:.4f}")

    summary_df = pd.DataFrame(summary_rows)
    detail_df = pd.DataFrame(detail_rows)
    pivot_df = make_pivot(detail_df)
    summary_df.to_csv(summary_csv, index=False)
    detail_df.to_csv(detail_csv, index=False)
    pivot_df.to_csv(pivot_csv, index=False)
    return summary_df, detail_df, pivot_df, final_weight_df, source_effect_df


def plot_summary(summary_df: pd.DataFrame, out_png: Path):
    variants = active_variants(summary_df)
    mean_acc = summary_df.pivot_table(index=["seed", "target_subject"], columns="variant", values="test_acc", aggfunc="first")
    mean_acc = mean_acc.reindex(columns=variants)
    delta = mean_acc.sub(mean_acc["unweighted"], axis=0)

    fig, axes = plt.subplots(2, 1, figsize=(12.5, 8.4), gridspec_kw={"height_ratios": [2.0, 1.3]})
    fig.patch.set_facecolor("#F7F4EE")
    for ax in axes:
        ax.set_facecolor("#FFFDF8")

    means = mean_acc.mean(axis=0)
    stds = mean_acc.std(axis=0, ddof=0)
    x = np.arange(len(variants))
    bars = axes[0].bar(
        x,
        means.to_numpy(dtype=float),
        yerr=stds.to_numpy(dtype=float),
        capsize=4,
        color=[VARIANT_COLORS[v] for v in variants],
        alpha=0.92,
    )
    for bar, val in zip(bars, means):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 0.018, f"{val:.3f}", ha="center", fontsize=9)
    axes[0].axhline(0.5, color="#777777", ls=":", lw=1)
    axes[0].set_ylim(0.3, 1.0)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([VARIANT_LABELS[v] for v in variants], rotation=12, ha="right")
    axes[0].set_ylabel("Full target-E accuracy")
    axes[0].set_title("Unified source-quality controls: mean across seeds and target subjects")
    axes[0].grid(axis="y", alpha=0.25)

    delta_variants = [v for v in variants if v != "unweighted"]
    delta_means = delta[delta_variants].mean(axis=0)
    delta_stds = delta[delta_variants].std(axis=0, ddof=0)
    dx = np.arange(len(delta_means))
    axes[1].bar(
        dx,
        delta_means.to_numpy(dtype=float),
        yerr=delta_stds.to_numpy(dtype=float),
        capsize=4,
        color=[VARIANT_COLORS[v] for v in delta_means.index],
        alpha=0.92,
    )
    axes[1].axhline(0.0, color="#333333", lw=1)
    axes[1].set_xticks(dx)
    axes[1].set_xticklabels([VARIANT_LABELS[v] for v in delta_means.index], rotation=12, ha="right")
    axes[1].set_ylabel("Delta vs unweighted")
    axes[1].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(paths: dict, args, summary_df: pd.DataFrame, transition_df: pd.DataFrame, hce_df: pd.DataFrame):
    variants = active_variants(summary_df)
    acc = summary_df.pivot_table(index=["seed", "target_subject"], columns="variant", values="test_acc", aggfunc="first")
    acc = acc.reindex(columns=variants)
    delta = acc.sub(acc["unweighted"], axis=0)
    mean_rows = []
    for variant in variants:
        mean_rows.append(
            {
                "variant": variant,
                "mean_acc": float(acc[variant].mean()),
                "std_acc": float(acc[variant].std(ddof=0)),
                "mean_delta_vs_unweighted": float(delta[variant].mean()),
            }
        )
    mean_df = pd.DataFrame(mean_rows)

    trans_agg = (
        transition_df.groupby("variant", sort=False)
        .agg(
            n_pairs=("target_subject", "size"),
            total_wrong_to_right=("wrong_to_right", "sum"),
            total_right_to_wrong=("right_to_wrong", "sum"),
            total_net_gain=("net_gain", "sum"),
        )
        .reset_index()
    )

    hce_pivot = hce_df.pivot_table(index=["seed", "target_subject"], columns="variant", values="high_conf_error_rate", aggfunc="first")
    hce_delta = hce_pivot.sub(hce_pivot["unweighted"], axis=0)
    hce_mean = pd.DataFrame(
        [
            {
                "variant": variant,
                "mean_hce": float(hce_pivot[variant].mean()),
                "mean_hce_delta_vs_unweighted": float(hce_delta[variant].mean()),
            }
            for variant in variants
            if variant in hce_pivot.columns
        ]
    )

    lines = [
        "# Unified Source-quality Control Experiment",
        "",
        "All variants use the same ConformerB2 backbone, full target-E evaluation, LOSO source training, and 15-epoch protocol unless noted.",
        "",
        f"- Seeds: `{','.join(str(s) for s in args.seeds)}`",
        f"- Target subjects: `{','.join(str(s) for s in args.target_subjects)}`",
        f"- Epochs: `{args.epochs}`",
        f"- Source-CV epochs for protected helpful scoring: `{args.cv_epochs}`",
        f"- Downweight frac: `{args.downweight_frac}`",
        f"- HCE threshold: `{args.high_conf_margin}`",
        f"- Skip pattern-helpful source-CV: `{args.skip_pattern_helpful}`",
        "",
        "## Mean Accuracy",
        "",
        mean_df.to_string(index=False),
        "",
        "## Per Seed x Target Accuracy",
        "",
        acc.reset_index().to_string(index=False),
        "",
        "## Delta vs Unweighted",
        "",
        delta.reset_index().to_string(index=False),
        "",
        "## Trial Transition Counts vs Unweighted",
        "",
        trans_agg.to_string(index=False),
        "",
        "## High-confidence Error",
        "",
        hce_mean.to_string(index=False),
        "",
        "## Artifacts",
        "",
        f"- Summary CSV: `{paths['summary_csv']}`",
        f"- Trial detail CSV: `{paths['detail_csv']}`",
        f"- Pivot CSV: `{paths['pivot_csv']}`",
        f"- Transition CSV: `{paths['transition_csv']}`",
        f"- HCE CSV: `{paths['hce_csv']}`",
        f"- Plot: `{paths['plot_png']}`",
    ]
    Path(paths["report_md"]).write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Unified Conformer source-quality controls.")
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44])
    parser.add_argument("--target_subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--cv_epochs", type=int, default=4)
    parser.add_argument("--warmup_epochs", type=int, default=4)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--helpful_weight", type=float, default=1.0)
    parser.add_argument("--min_weight", type=float, default=0.2)
    parser.add_argument("--high_low_weight", type=float, default=0.7)
    parser.add_argument("--ema_beta", type=float, default=0.7)
    parser.add_argument("--protect_drop_quantile", type=float, default=0.65)
    parser.add_argument("--protect_correct_min", type=float, default=0.7)
    parser.add_argument("--high_conf_margin", type=float, default=0.6)
    parser.add_argument(
        "--reuse_existing_pattern_weights",
        action="store_true",
        help="Reuse compatible source-pattern CV weights when they already exist, then retrain final unified variants.",
    )
    parser.add_argument(
        "--skip_pattern_helpful",
        action="store_true",
        help="Skip the source-CV-dependent pattern_helpful variant; useful for core random-vs-classic controls.",
    )
    parser.add_argument(
        "--output_root",
        type=str,
        default=str(ROOT / "online_simulation" / "unified_source_quality_controls_s1_s5_s9_seed42_43_44"),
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
    transition_rows = []

    for seed in args.seeds:
        for target_subject in args.target_subjects:
            summary_df, detail_df, pivot_df, _, _ = run_one(args, subject_cache, seed, target_subject)
            summary_frames.append(summary_df)
            detail_frames.append(detail_df)
            pivot_frames.append(pivot_df)
            transition_rows.extend(summarize_transitions(pivot_df, target_subject, seed))

    all_summary = pd.concat(summary_frames, ignore_index=True)
    all_detail = pd.concat(detail_frames, ignore_index=True)
    all_pivot = pd.concat(pivot_frames, ignore_index=True)
    transition_df = pd.DataFrame(transition_rows)
    hce_df = high_conf_error_rate(all_detail, threshold=args.high_conf_margin)

    tag = "seed" + "_".join(str(s) for s in args.seeds) + "_s" + "_".join(str(s) for s in args.target_subjects)
    paths = {
        "summary_csv": output_root / f"unified_source_quality_summary_{tag}.csv",
        "detail_csv": output_root / f"unified_source_quality_trial_detail_long_{tag}.csv",
        "pivot_csv": output_root / f"unified_source_quality_trial_detail_pivot_{tag}.csv",
        "transition_csv": output_root / f"unified_source_quality_transition_counts_{tag}.csv",
        "hce_csv": output_root / f"unified_source_quality_hce_{tag}.csv",
        "plot_png": ROOT / "visualization" / f"unified_source_quality_controls_{tag}.png",
        "report_md": ROOT
        / "00_AI_Management"
        / "Output_Drafts"
        / f"Unified_Source_Quality_Controls_{tag}.md",
    }
    all_summary.to_csv(paths["summary_csv"], index=False)
    all_detail.to_csv(paths["detail_csv"], index=False)
    all_pivot.to_csv(paths["pivot_csv"], index=False)
    transition_df.to_csv(paths["transition_csv"], index=False)
    hce_df.to_csv(paths["hce_csv"], index=False)
    plot_summary(all_summary, paths["plot_png"])
    write_report(paths, args, all_summary, transition_df, hce_df)

    print("\n=== Unified summary ===")
    print(all_summary.pivot_table(index=["seed", "target_subject"], columns="variant", values="test_acc", aggfunc="first"))
    print("REPORT:", paths["report_md"])
    print("SUMMARY:", paths["summary_csv"])


if __name__ == "__main__":
    main()
