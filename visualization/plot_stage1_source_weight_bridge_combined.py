from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
RUN_DIR = ROOT / "online_simulation" / "stage1_source_weight_bridge" / "seed42_s1_s5_s9_main"
ROUNDS_CSV = RUN_DIR / "stage1_source_weight_bridge_rounds.csv"
SUMMARY_CSV = RUN_DIR / "stage1_source_weight_bridge_summary.csv"
OUT_PNG = ROOT / "visualization" / "stage1_source_weight_bridge_s1_s5_s9_seed42_combined.png"


CONDITION_LABELS = {
    "unweighted_source": "Original source pretraining",
    "weighted_source": "Classic-probe weighted source pretraining",
}

STRATEGY_LABELS = {
    "pretrained_no_update": "Pretrained no-update",
    "pretrained_upper_refit_no_ea": "Pretrained + upper-refit",
}

STRATEGY_COLORS = {
    "pretrained_no_update": "#2775B6",
    "pretrained_upper_refit_no_ea": "#D95F02",
}

STRATEGY_MARKERS = {
    "pretrained_no_update": "o",
    "pretrained_upper_refit_no_ea": "^",
}


def rolling_avg(values, window=7):
    arr = np.asarray(values, dtype=float)
    if len(arr) == 0:
        return arr
    if len(arr) < window:
        return np.asarray([arr[: i + 1].mean() for i in range(len(arr))], dtype=float)
    cumsum = np.cumsum(arr, dtype=float)
    cumsum[window:] = cumsum[window:] - cumsum[:-window]
    smooth = cumsum[window - 1 :] / window
    prefix = [arr[: i + 1].mean() for i in range(window - 1)]
    return np.concatenate([prefix, smooth])


def metric_text(summary_df, subject, condition, strategy):
    row = summary_df[
        (summary_df["target_subject"] == subject)
        & (summary_df["pretrain_condition"] == condition)
        & (summary_df["strategy"] == strategy)
    ]
    if row.empty:
        return ""
    row = row.iloc[0]
    return (
        f"A10 {row['aulc10']:.3f} | "
        f"A20 {row['aulc20']:.3f} | "
        f"TTT {row['ttt_0p8']} | "
        f"Inst {row['instability_6_20']:.3f}"
    )


def main():
    rounds_df = pd.read_csv(ROUNDS_CSV)
    summary_df = pd.read_csv(SUMMARY_CSV)
    subjects = [1, 5, 9]
    conditions = ["unweighted_source", "weighted_source"]

    fig, axes = plt.subplots(
        len(subjects),
        len(conditions),
        figsize=(15, 10),
        sharex=True,
        sharey=True,
    )
    fig.patch.set_facecolor("#F7F4EE")

    for row_idx, subject in enumerate(subjects):
        for col_idx, condition in enumerate(conditions):
            ax = axes[row_idx, col_idx]
            ax.set_facecolor("#FFFDF8")
            panel = rounds_df[
                (rounds_df["target_subject"] == subject)
                & (rounds_df["pretrain_condition"] == condition)
            ]

            for strategy in ["pretrained_no_update", "pretrained_upper_refit_no_ea"]:
                sub = panel[panel["strategy"] == strategy].sort_values("round")
                if sub.empty:
                    continue
                rounds = sub["round"].to_numpy()
                acc = sub["test_acc"].to_numpy(dtype=float)
                smooth = rolling_avg(acc, window=7)
                color = STRATEGY_COLORS[strategy]
                marker = STRATEGY_MARKERS[strategy]
                label = STRATEGY_LABELS[strategy]

                ax.plot(rounds, acc, color=color, alpha=0.16, lw=1.0, marker=marker, markersize=2.4)
                ax.plot(rounds, smooth, color=color, lw=2.4, label=label)

            ax.axhline(0.5, color="#777777", ls=":", lw=1.0, alpha=0.7)
            ax.set_xlim(1, 70)
            ax.set_ylim(0.2, 1.02)
            ax.grid(True, axis="y", color="#DDD8CE", alpha=0.8, lw=0.8)
            ax.grid(True, axis="x", color="#E9E3D7", alpha=0.35, lw=0.6)

            if row_idx == 0:
                ax.set_title(CONDITION_LABELS[condition], fontsize=12, fontweight="bold", pad=10)
            if col_idx == 0:
                ax.set_ylabel(f"Sub{subject}\nAccuracy", fontsize=11, fontweight="bold")
            if row_idx == len(subjects) - 1:
                ax.set_xlabel("Pseudo-online round", fontsize=10)

            upper_text = metric_text(summary_df, subject, condition, "pretrained_upper_refit_no_ea")
            ax.text(
                0.02,
                0.04,
                f"Upper-refit: {upper_text}",
                transform=ax.transAxes,
                fontsize=8.6,
                color="#4A4036",
                bbox=dict(facecolor="#FFF7E7", edgecolor="#E0D0B5", alpha=0.92, boxstyle="round,pad=0.28"),
            )

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.012))
    fig.suptitle(
        "Stage1 Pseudo-online: Before vs After Source-trial Weighting",
        fontsize=16,
        fontweight="bold",
        y=1.055,
    )
    fig.text(
        0.5,
        1.018,
        "Each panel shows raw per-round accuracy faintly and 7-round rolling average boldly. Metrics shown for the upper-refit line.",
        ha="center",
        fontsize=10,
        color="#5F574E",
    )
    fig.tight_layout(rect=(0.02, 0.02, 0.98, 0.98))
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=240, bbox_inches="tight")
    plt.close(fig)
    print(f"OUT_PNG: {OUT_PNG}")


if __name__ == "__main__":
    main()
