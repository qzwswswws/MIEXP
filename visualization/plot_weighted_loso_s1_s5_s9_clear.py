from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
ONLINE_DIR = ROOT / "online_simulation"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
FIG_DIR = ROOT / "visualization"

SUBJECTS = [1, 5, 9]
MODELS = ["eegnet", "conformer_b2"]
MODEL_LABELS = {"eegnet": "EEGNet", "conformer_b2": "EEG-Conformer B2"}
SETTINGS = ["unfiltered", "filtered", "weighted"]
SETTING_LABELS = {
    "unfiltered": "Unfiltered",
    "filtered": "Hard Filtered",
    "weighted": "Soft Weighted",
}
COLORS = {
    "unfiltered": "#4C78A8",
    "filtered": "#E45756",
    "weighted": "#59A14F",
}


def load_rows():
    rows = []
    for subject in SUBJECTS:
        csv_path = (
            ONLINE_DIR
            / f"pilot_weighted_loso_sub{subject}_seed42"
            / f"sub{subject}_weighted_loso_compare.csv"
        )
        with csv_path.open() as f:
            rows.extend(list(csv.DictReader(f)))
    return rows


def acc(rows, model, setting, subject):
    return next(
        float(r["test_acc"])
        for r in rows
        if r["model"] == model
        and r["setting"] == setting
        and int(r["target_subject"]) == subject
    )


def main():
    rows = load_rows()

    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
            "legend.fontsize": 11,
        }
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    x = np.arange(len(SUBJECTS))
    width = 0.24

    for ax, model in zip(axes, MODELS):
        vals = np.array(
            [
                [acc(rows, model, setting, subject) for setting in SETTINGS]
                for subject in SUBJECTS
            ]
        )
        for j, setting in enumerate(SETTINGS):
            offset = (j - 1) * width
            bars = ax.bar(
                x + offset,
                vals[:, j],
                width=width,
                color=COLORS[setting],
                edgecolor="black",
                linewidth=0.6,
                label=f"{SETTING_LABELS[setting]} ({setting})" if ax is axes[0] else None,
            )
            for bar, value in zip(bars, vals[:, j]):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    value + 0.01,
                    f"{value:.3f}",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    rotation=90,
                )

        ax.set_title(MODEL_LABELS[model])
        ax.set_xticks(x, [f"S{subject}" for subject in SUBJECTS])
        ax.set_ylim(0.45, 0.92)
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)

        # Add short text legend inside each panel to avoid relying on the top legend alone.
        ax.text(
            0.02,
            0.98,
            "Blue = Unfiltered\nRed = Hard Filtered\nGreen = Soft Weighted",
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=10,
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "white", "alpha": 0.85, "edgecolor": "#cccccc"},
        )

    axes[0].set_ylabel("Test accuracy")
    fig.suptitle("Weighted LOSO pilot from classical consensus (seed42)", fontsize=14)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=[0, 0, 1, 0.92])

    fig_path = FIG_DIR / "weighted_loso_s1_s5_s9_seed42_clear.png"
    fig.savefig(fig_path, dpi=180, bbox_inches="tight")
    print(fig_path)


if __name__ == "__main__":
    main()
