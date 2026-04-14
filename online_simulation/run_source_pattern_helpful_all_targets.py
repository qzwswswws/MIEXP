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
    plot_final_summary,
    source_internal_conformer_effects,
    train_final_variants,
    write_report,
)


VARIANT_ORDER = ["unweighted", "classic_weighted", "pattern_helpful"]
VARIANT_LABELS = {
    "unweighted": "Unweighted",
    "classic_weighted": "Classic weighted",
    "pattern_helpful": "Protected helpful",
}
VARIANT_COLORS = {
    "unweighted": "#7F7F7F",
    "classic_weighted": "#1B9E77",
    "pattern_helpful": "#D95F02",
}


def helpful_tag(value: float) -> str:
    text = f"{value:g}".replace(".", "p")
    return f"helpful{text}"


def summarize_transitions(pivot_df: pd.DataFrame, target_subject: int, seed: int):
    rows = []
    for variant in ["classic_weighted", "pattern_helpful"]:
        col = f"transition_{variant}_vs_unweighted"
        counts = pivot_df[col].value_counts().to_dict()
        rows.append(
            {
                "target_subject": target_subject,
                "seed": seed,
                "variant": variant,
                "wrong_to_right": int(counts.get("wrong_to_right", 0)),
                "right_to_wrong": int(counts.get("right_to_wrong", 0)),
                "same_right": int(counts.get("same_right", 0)),
                "same_wrong": int(counts.get("same_wrong", 0)),
            }
        )
    return rows


def plot_all_targets(summary_df: pd.DataFrame, out_png: Path):
    acc_df = summary_df.pivot_table(
        index="target_subject",
        columns="variant",
        values="target_E_acc",
        aggfunc="first",
    ).reset_index()
    for variant in VARIANT_ORDER:
        if variant not in acc_df.columns:
            acc_df[variant] = np.nan

    targets = acc_df["target_subject"].to_numpy()
    x = np.arange(len(targets))
    width = 0.24

    fig, axes = plt.subplots(2, 1, figsize=(12.5, 8.2), gridspec_kw={"height_ratios": [2.2, 1.3]})
    fig.patch.set_facecolor("#F7F4EE")
    for ax in axes:
        ax.set_facecolor("#FFFDF8")

    for offset, variant in zip([-width, 0, width], VARIANT_ORDER):
        vals = acc_df[variant].to_numpy(dtype=float)
        axes[0].bar(
            x + offset,
            vals,
            width=width,
            label=VARIANT_LABELS[variant],
            color=VARIANT_COLORS[variant],
            alpha=0.92,
        )
    axes[0].axhline(0.5, color="#777777", lw=1, ls=":")
    axes[0].set_ylim(0.3, 1.0)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([f"S{s}" for s in targets])
    axes[0].set_ylabel("Static target-E accuracy")
    axes[0].set_title("Source-trial weighting/protection across LOSO target subjects")
    axes[0].legend(ncol=3, loc="upper left", frameon=False)
    axes[0].grid(axis="y", alpha=0.25)

    for variant in ["classic_weighted", "pattern_helpful"]:
        delta = acc_df[variant].to_numpy(dtype=float) - acc_df["unweighted"].to_numpy(dtype=float)
        axes[1].plot(
            x,
            delta,
            marker="o",
            lw=2,
            label=f"{VARIANT_LABELS[variant]} - Unweighted",
            color=VARIANT_COLORS[variant],
        )
        for xi, yi in zip(x, delta):
            axes[1].text(xi, yi + (0.006 if yi >= 0 else -0.012), f"{yi:+.3f}", ha="center", va="center", fontsize=8)
    axes[1].axhline(0.0, color="#333333", lw=1)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([f"S{s}" for s in targets])
    axes[1].set_ylabel("Accuracy delta")
    axes[1].set_xlabel("Held-out target subject")
    axes[1].legend(ncol=2, loc="lower left", frameon=False)
    axes[1].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_all_targets_report(summary_df, transition_df, source_count_df, paths, args):
    acc = summary_df.pivot_table(index="target_subject", columns="variant", values="target_E_acc", aggfunc="first")
    delta = pd.DataFrame(index=acc.index)
    for variant in ["classic_weighted", "pattern_helpful"]:
        delta[f"{variant}_delta"] = acc[variant] - acc["unweighted"]

    mean_rows = []
    for variant in VARIANT_ORDER:
        mean_rows.append(
            {
                "variant": variant,
                "mean_acc": float(acc[variant].mean()),
                "std_acc": float(acc[variant].std(ddof=0)),
            }
        )
    mean_df = pd.DataFrame(mean_rows)

    lines = [
        "# Source Pattern-helpful Weighting Across Targets",
        "",
        f"- Seed: `{args.seed}`",
        f"- Downweight frac: `{args.downweight_frac}`",
        f"- Helpful/protected weight: `{args.helpful_weight}`",
        f"- CV epochs: `{args.cv_epochs}`",
        f"- Final epochs: `{args.final_epochs}`",
        "",
        "## Mean Accuracy",
        "",
        mean_df.to_string(index=False),
        "",
        "## Per-target Accuracy",
        "",
        acc.reset_index().to_string(index=False),
        "",
        "## Delta vs Unweighted",
        "",
        delta.reset_index().to_string(index=False),
        "",
        "## Transition Counts vs Unweighted",
        "",
        transition_df.to_string(index=False),
        "",
        "## Source-side Counts",
        "",
        source_count_df.to_string(index=False),
        "",
        "## Artifacts",
        "",
        f"- Summary CSV: `{paths['summary_csv']}`",
        f"- Transition CSV: `{paths['transition_csv']}`",
        f"- Source count CSV: `{paths['source_count_csv']}`",
        f"- Plot: `{paths['plot_png']}`",
    ]
    paths["report_md"].write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Run source-pattern helpful/protected weighting across target subjects.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--target_subjects", type=int, nargs="+", default=list(range(1, 10)))
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--cv_epochs", type=int, default=4)
    parser.add_argument("--final_epochs", type=int, default=15)
    parser.add_argument("--helpful_weight", type=float, default=1.0)
    parser.add_argument(
        "--output_root",
        type=str,
        default=str(ROOT / "online_simulation" / "source_pattern_keep1_all_targets_seed42"),
    )
    parser.add_argument("--resume", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)

    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    subject_cache = {subject: load_subject_files(subject, DATA_ROOT_2B) for subject in range(1, 10)}

    summary_frames = []
    transition_rows = []
    source_count_rows = []
    tag = helpful_tag(args.helpful_weight)

    for target_subject in args.target_subjects:
        source_subjects = [s for s in range(1, 10) if s != target_subject]
        output_dir = output_root / f"target{target_subject}_seed{args.seed}_{tag}"
        output_dir.mkdir(parents=True, exist_ok=True)
        summary_csv = output_dir / f"target{target_subject}_static_loso_summary.csv"
        pivot_csv = output_dir / f"target{target_subject}_static_loso_trial_detail_pivot.csv"
        final_weight_csv = output_dir / "final_source_trial_weights.csv"

        if args.resume and summary_csv.exists() and pivot_csv.exists() and final_weight_csv.exists():
            print(f"Resuming target S{target_subject}: using existing CSVs")
            summary_df = pd.read_csv(summary_csv)
            detail_pivot_df = pd.read_csv(pivot_csv)
            final_weight_df = pd.read_csv(final_weight_csv)
        else:
            print(f"\n=== Target S{target_subject}; sources={source_subjects} ===")
            source_effect_df = source_internal_conformer_effects(
                subject_cache,
                source_subjects=source_subjects,
                downweight_frac=args.downweight_frac,
                seed=args.seed,
                cv_epochs=args.cv_epochs,
            )

            final_score_df = build_final_classical_scores(subject_cache, source_subjects, args.downweight_frac)
            final_weight_df = build_final_weights(final_score_df, source_effect_df, helpful_weight=args.helpful_weight)

            source_rows = []
            for subject in source_subjects:
                source_rows.extend(subject_cache[subject][0])
            target_rows = subject_cache[target_subject][1]

            summary_df, detail_long_df, detail_pivot_df = train_final_variants(
                source_rows,
                target_rows,
                final_weight_df,
                seed=args.seed,
                final_epochs=args.final_epochs,
                target_subject=target_subject,
            )

            source_effect_csv = output_dir / "source_cv_conformer_effects.csv"
            detail_long_csv = output_dir / f"target{target_subject}_static_loso_trial_detail_long.csv"
            plot_png = ROOT / "visualization" / f"source_pattern_{tag}_target{target_subject}_seed{args.seed}.png"
            paths = {
                "source_effect_csv": source_effect_csv,
                "final_weight_csv": final_weight_csv,
                "summary_csv": summary_csv,
                "detail_long_csv": detail_long_csv,
                "detail_pivot_csv": pivot_csv,
                "plot_png": plot_png,
                "report_md": output_dir / "source_pattern_helpful_weight_summary.md",
            }
            source_effect_df.to_csv(source_effect_csv, index=False)
            final_weight_df.to_csv(final_weight_csv, index=False)
            summary_df.to_csv(summary_csv, index=False)
            detail_long_df.to_csv(detail_long_csv, index=False)
            detail_pivot_df.to_csv(pivot_csv, index=False)
            plot_final_summary(summary_df, plot_png, target_subject=target_subject)

            single_args = argparse.Namespace(**vars(args))
            single_args.source_subjects = source_subjects
            single_args.target_subject = target_subject
            write_report(summary_df, final_weight_df, source_effect_df, detail_pivot_df, paths, single_args)

        summary_df = summary_df.copy()
        summary_df["target_subject"] = target_subject
        summary_frames.append(summary_df)
        transition_rows.extend(summarize_transitions(detail_pivot_df, target_subject, args.seed))
        source_count_rows.append(
            {
                "target_subject": target_subject,
                "seed": args.seed,
                "source_trials": int(len(final_weight_df)),
                "classic_pattern_trials": int(final_weight_df["classic_pattern"].sum()),
                "classic_weighted_down_trials": int((final_weight_df["weight_classic_weighted"] < 1.0).sum()),
                "candidate_helpful_pattern_trials": int(final_weight_df["candidate_helpful_pattern"].sum()),
                "candidate_risky_nonpattern_trials": int(final_weight_df["candidate_risky_nonpattern"].sum()),
            }
        )

    all_summary_df = pd.concat(summary_frames, ignore_index=True)
    transition_df = pd.DataFrame(transition_rows)
    source_count_df = pd.DataFrame(source_count_rows)

    paths = {
        "summary_csv": output_root / f"all_targets_static_loso_summary_seed{args.seed}_{tag}.csv",
        "transition_csv": output_root / f"all_targets_transition_counts_seed{args.seed}_{tag}.csv",
        "source_count_csv": output_root / f"all_targets_source_counts_seed{args.seed}_{tag}.csv",
        "plot_png": ROOT / "visualization" / f"source_pattern_{tag}_all_targets_seed{args.seed}.png",
        "report_md": output_root / f"all_targets_source_pattern_summary_seed{args.seed}_{tag}.md",
    }
    all_summary_df.to_csv(paths["summary_csv"], index=False)
    transition_df.to_csv(paths["transition_csv"], index=False)
    source_count_df.to_csv(paths["source_count_csv"], index=False)
    plot_all_targets(all_summary_df, paths["plot_png"])
    write_all_targets_report(all_summary_df, transition_df, source_count_df, paths, args)

    print("\n=== All-target summary ===")
    print(all_summary_df.pivot_table(index="target_subject", columns="variant", values="target_E_acc", aggfunc="first"))
    print(f"REPORT_MD: {paths['report_md']}")
    print(f"PLOT_PNG: {paths['plot_png']}")


if __name__ == "__main__":
    main()
