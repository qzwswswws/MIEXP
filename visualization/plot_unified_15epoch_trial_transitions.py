from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
INPUT_PIVOT = (
    ROOT
    / "online_simulation"
    / "unified_source_quality_controls_seed42_s1_s5_s9"
    / "unified_source_quality_trial_detail_pivot_seed42_s1_5_9.csv"
)
OUT_DIR = ROOT / "online_simulation" / "unified_source_quality_controls_seed42_s1_s5_s9"
FIG_DIR = ROOT / "visualization"
REPORT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"

OUT_METRICS = OUT_DIR / "unified_15epoch_trial_transition_metrics_seed42_s1_5_9.csv"
OUT_LONG = OUT_DIR / "unified_15epoch_trial_transition_long_seed42_s1_5_9.csv"
OUT_FIG = FIG_DIR / "unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png"
OUT_REPORT = REPORT_DIR / "Unified_15epoch_Trial_Level_Transition_Dashboard_seed42_s1_5_9.md"


VARIANTS = [
    "classic_weighted",
    "random_weighted",
    "pattern_helpful",
    "loss_drop_protected",
]

VARIANT_LABELS = {
    "classic_weighted": "classic weighted",
    "random_weighted": "random weighted",
    "pattern_helpful": "pattern helpful",
    "loss_drop_protected": "loss-drop protected",
}

TRANSITION_ORDER = ["same_wrong", "wrong_to_right", "same_right", "right_to_wrong"]
TRANSITION_CODE = {name: i for i, name in enumerate(TRANSITION_ORDER)}
TRANSITION_LABELS = {
    "same_wrong": "same wrong",
    "wrong_to_right": "wrong -> right",
    "same_right": "same right",
    "right_to_wrong": "right -> wrong",
}
TRANSITION_COLORS = {
    "same_wrong": "#D8D2C4",
    "wrong_to_right": "#3D73A8",
    "same_right": "#8DBE75",
    "right_to_wrong": "#D65F5F",
}


def build_transition_long(pivot: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in pivot.iterrows():
        for variant in VARIANTS:
            transition = row[f"transition_{variant}_vs_unweighted"]
            rows.append(
                {
                    "target_subject": int(row["target_subject"]),
                    "trial_idx": int(row["trial_idx"]),
                    "round": int(row["round"]),
                    "position_in_round": int(row["position_in_round"]),
                    "file": row["file"],
                    "local_trial_idx": int(row["local_trial_idx"]),
                    "label": int(row["label"]),
                    "variant": variant,
                    "transition": transition,
                    "base_correct": int(row["correct_unweighted"]),
                    "variant_correct": int(row[f"correct_{variant}"]),
                    "base_confidence": float(row["confidence_unweighted"]),
                    "variant_confidence": float(row[f"confidence_{variant}"]),
                    "base_pred": int(row["pred_unweighted"]),
                    "variant_pred": int(row[f"pred_{variant}"]),
                }
            )
    return pd.DataFrame(rows)


def build_metrics(long_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (target_subject, variant), group in long_df.groupby(["target_subject", "variant"], sort=True):
        counts = group["transition"].value_counts()
        w2r = int(counts.get("wrong_to_right", 0))
        r2w = int(counts.get("right_to_wrong", 0))
        same_right = int(counts.get("same_right", 0))
        same_wrong = int(counts.get("same_wrong", 0))
        base_correct = group["base_correct"].astype(int)
        variant_correct = group["variant_correct"].astype(int)
        base_wrong = int((base_correct == 0).sum())
        base_right = int((base_correct == 1).sum())
        rows.append(
            {
                "target_subject": int(target_subject),
                "variant": variant,
                "n_trials": int(len(group)),
                "base_accuracy": float(base_correct.mean()),
                "variant_accuracy": float(variant_correct.mean()),
                "accuracy_delta": float(variant_correct.mean() - base_correct.mean()),
                "wrong_to_right": w2r,
                "right_to_wrong": r2w,
                "same_right": same_right,
                "same_wrong": same_wrong,
                "net_gain": w2r - r2w,
                "rescue_rate": w2r / max(base_wrong, 1),
                "harm_rate": r2w / max(base_right, 1),
                "mean_base_confidence": float(group["base_confidence"].mean()),
                "mean_variant_confidence": float(group["variant_confidence"].mean()),
            }
        )
    return pd.DataFrame(rows)


def plot_diagnostics(long_df: pd.DataFrame, metrics: pd.DataFrame) -> None:
    subjects = sorted(long_df["target_subject"].unique())
    cmap = ListedColormap([TRANSITION_COLORS[name] for name in TRANSITION_ORDER])

    fig = plt.figure(figsize=(16, 12), constrained_layout=False)
    fig.patch.set_facecolor("#F7F4EE")
    gs = fig.add_gridspec(2, 1, height_ratios=[1.1, 2.2], hspace=0.25)

    bar_gs = gs[0].subgridspec(1, len(subjects), wspace=0.18)
    heat_gs = gs[1].subgridspec(len(subjects), 1, hspace=0.34)

    for i, subject in enumerate(subjects):
        ax = fig.add_subplot(bar_gs[0, i])
        ax.set_facecolor("#FFFDF8")
        sub = metrics[metrics["target_subject"] == subject].set_index("variant").loc[VARIANTS]
        x = np.arange(len(VARIANTS))
        ax.bar(x - 0.18, sub["wrong_to_right"], width=0.34, color=TRANSITION_COLORS["wrong_to_right"], label="W->R")
        ax.bar(x + 0.18, -sub["right_to_wrong"], width=0.34, color=TRANSITION_COLORS["right_to_wrong"], label="R->W")
        for j, variant in enumerate(VARIANTS):
            net = int(sub.loc[variant, "net_gain"])
            ax.text(j, net + (2 if net >= 0 else -2), f"{net:+d}", ha="center", va="bottom" if net >= 0 else "top", fontsize=9)
        ax.axhline(0, color="#2F2F2F", lw=1)
        ax.set_title(f"S{subject}: transition counts vs unweighted", fontsize=11)
        ax.set_xticks(x)
        ax.set_xticklabels([VARIANT_LABELS[v] for v in VARIANTS], rotation=22, ha="right", fontsize=9)
        ax.grid(axis="y", alpha=0.22)
        if i == 0:
            ax.set_ylabel("trial count\nW->R positive, R->W negative")
            ax.legend(frameon=False, loc="upper left", fontsize=9)

    for row_i, subject in enumerate(subjects):
        ax = fig.add_subplot(heat_gs[row_i, 0])
        ax.set_facecolor("#FFFDF8")
        sub = long_df[long_df["target_subject"] == subject]
        trials = sorted(sub["trial_idx"].unique())
        matrix = np.full((len(VARIANTS), len(trials)), np.nan)
        for v_i, variant in enumerate(VARIANTS):
            vsub = sub[sub["variant"] == variant].set_index("trial_idx")
            for t_i, trial_idx in enumerate(trials):
                matrix[v_i, t_i] = TRANSITION_CODE[vsub.loc[trial_idx, "transition"]]
        ax.imshow(matrix, aspect="auto", interpolation="nearest", cmap=cmap, vmin=-0.5, vmax=len(TRANSITION_ORDER) - 0.5)
        ax.set_yticks(np.arange(len(VARIANTS)))
        ax.set_yticklabels([VARIANT_LABELS[v] for v in VARIANTS], fontsize=9)
        round_ticks = [t for t in trials if (t - 1) % 10 == 0]
        for t in round_ticks:
            ax.axvline(t - 1.5, color="#4C4C4C", lw=0.3, alpha=0.18)
        major_ticks = [1, 50, 100, 150, 200, 250, 300]
        major_ticks = [t for t in major_ticks if t <= max(trials)]
        ax.set_xticks([trials.index(t) for t in major_ticks])
        ax.set_xticklabels([str(t) for t in major_ticks], fontsize=9)
        ax.set_ylabel(f"S{subject}", rotation=0, labelpad=28, fontsize=11, weight="bold")
        ax.set_title(f"S{subject}: per-trial transitions, each column is one target-E trial", loc="left", fontsize=10)
        if row_i == len(subjects) - 1:
            ax.set_xlabel("target trial index")
        else:
            ax.set_xlabel("")

    legend_handles = [Patch(facecolor=TRANSITION_COLORS[name], label=TRANSITION_LABELS[name]) for name in TRANSITION_ORDER]
    fig.legend(legend_handles, [h.get_label() for h in legend_handles], loc="lower center", ncol=4, frameon=False)
    fig.suptitle(
        "Unified 15-epoch trial-level transition diagnostics (ConformerB2, full target-E evaluation)",
        fontsize=15,
        weight="bold",
        y=0.985,
    )
    fig.text(
        0.5,
        0.948,
        "Baseline is the same-protocol unweighted model. No target test trial is removed.",
        ha="center",
        fontsize=10,
        color="#555555",
    )
    fig.tight_layout(rect=[0.03, 0.05, 0.995, 0.94])
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(metrics: pd.DataFrame) -> None:
    mean_metrics = (
        metrics.groupby("variant", sort=False)
        .agg(
            n_subjects=("target_subject", "nunique"),
            mean_accuracy_delta=("accuracy_delta", "mean"),
            total_wrong_to_right=("wrong_to_right", "sum"),
            total_right_to_wrong=("right_to_wrong", "sum"),
            total_net_gain=("net_gain", "sum"),
            mean_rescue_rate=("rescue_rate", "mean"),
            mean_harm_rate=("harm_rate", "mean"),
        )
        .reindex(VARIANTS)
        .reset_index()
    )
    per_target = metrics.copy()
    per_target["variant"] = pd.Categorical(per_target["variant"], categories=VARIANTS, ordered=True)
    per_target = per_target.sort_values(["target_subject", "variant"])
    lines = [
        "# Unified 15-epoch Trial-level Transition Dashboard",
        "",
        "All metrics use the unified 15-epoch ConformerB2 protocol and complete target-E evaluation.",
        "",
        "- Seed: `42`",
        "- Target subjects: `1,5,9`",
        "- Baseline: `unweighted`",
        "- Variants: `classic_weighted`, `random_weighted`, `pattern_helpful`, `loss_drop_protected`",
        "",
        "## Mean Pairwise Metrics vs Unweighted",
        "",
        mean_metrics.to_string(index=False),
        "",
        "## Per-target Metrics",
        "",
        per_target[
            [
                "target_subject",
                "variant",
                "base_accuracy",
                "variant_accuracy",
                "accuracy_delta",
                "wrong_to_right",
                "right_to_wrong",
                "net_gain",
                "rescue_rate",
                "harm_rate",
            ]
        ].to_string(index=False),
        "",
        "## Interpretation",
        "",
        "- `wrong_to_right`: the variant rescues a trial that `unweighted` misclassified.",
        "- `right_to_wrong`: the variant harms a trial that `unweighted` classified correctly.",
        "- The heatmap in the figure shows every target-E trial; each column is one target trial.",
        "- No target test trial is filtered, so this is an analysis figure rather than a selective evaluation.",
        "",
        "## Artifacts",
        "",
        f"- Metrics CSV: `{OUT_METRICS}`",
        f"- Long transition CSV: `{OUT_LONG}`",
        f"- Figure: `{OUT_FIG}`",
    ]
    OUT_REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    pivot = pd.read_csv(INPUT_PIVOT)
    long_df = build_transition_long(pivot)
    metrics = build_metrics(long_df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    long_df.to_csv(OUT_LONG, index=False)
    metrics.to_csv(OUT_METRICS, index=False)
    plot_diagnostics(long_df, metrics)
    write_report(metrics)

    print(metrics.to_string(index=False))
    print(f"FIG: {OUT_FIG}")
    print(f"REPORT: {OUT_REPORT}")


if __name__ == "__main__":
    main()
