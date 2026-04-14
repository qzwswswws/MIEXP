from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
ONLINE_DIR = ROOT / "online_simulation"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
FIG_DIR = ROOT / "visualization"

SUBJECTS = [1, 5, 9]
MODELS = ["eegnet", "conformer_b2", "raw_patch_transformer"]
MODEL_LABELS = {
    "eegnet": "EEGNet",
    "conformer_b2": "EEG-Conformer B2",
    "raw_patch_transformer": "Raw-Patch Transformer",
}
SETTINGS = ["unfiltered", "filtered", "weighted"]
SETTING_LABELS = {
    "unfiltered": "Unfiltered",
    "filtered": "Hard Filtered",
    "weighted": "Soft Weighted",
}
SETTING_COLORS = {
    "unfiltered": "#4C78A8",
    "filtered": "#E45756",
    "weighted": "#59A14F",
}


def csv_path(model: str, subject: int) -> Path:
    if model == "raw_patch_transformer":
        return (
            ONLINE_DIR
            / f"pilot_weighted_raw_patch_sub{subject}_seed42"
            / f"sub{subject}_raw_patch_transformer_compare.csv"
        )
    return (
        ONLINE_DIR
        / f"pilot_weighted_loso_sub{subject}_seed42"
        / f"sub{subject}_weighted_loso_compare.csv"
    )


def load_rows():
    rows = []
    for model in MODELS:
        for subject in SUBJECTS:
            with csv_path(model, subject).open() as f:
                rows.extend(list(csv.DictReader(f)))
    return rows


def acc(rows, model: str, subject: int, setting: str) -> float:
    return next(
        float(r["test_acc"])
        for r in rows
        if r["model"] == model
        and int(r["target_subject"]) == subject
        and r["setting"] == setting
    )


def build_outputs(rows):
    summary_rows = []
    for model in MODELS:
        for setting in SETTINGS:
            vals = [acc(rows, model, subject, setting) for subject in SUBJECTS]
            summary_rows.append(
                {
                    "model": model,
                    "setting": setting,
                    "mean_test_acc": sum(vals) / len(vals),
                    "subject_values": "/".join(
                        f"S{SUBJECTS[i]}={vals[i]:.4f}" for i in range(len(SUBJECTS))
                    ),
                }
            )
    summary_csv = OUT_DIR / "Attention_Backbone_Filter_Compare_S1_S5_S9_seed42.csv"
    with summary_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    md_lines = [
        "# Attention Backbone Filter Compare on S1/S5/S9",
        "",
        "## Mean test accuracy",
        "",
        "| model | setting | mean_test_acc | subject_values |",
        "|:--|:--|--:|:--|",
    ]
    for row in summary_rows:
        md_lines.append(
            f"| {row['model']} | {row['setting']} | {row['mean_test_acc']:.6f} | {row['subject_values']} |"
        )

    md_lines += [
        "",
        "## Weighted minus unfiltered delta",
        "",
        "| model | S1 | S5 | S9 | mean_delta |",
        "|:--|--:|--:|--:|--:|",
    ]
    for model in MODELS:
        deltas = []
        for subject in SUBJECTS:
            deltas.append(
                acc(rows, model, subject, "weighted") - acc(rows, model, subject, "unfiltered")
            )
        md_lines.append(
            f"| {model} | {deltas[0]:.6f} | {deltas[1]:.6f} | {deltas[2]:.6f} | {sum(deltas)/len(deltas):.6f} |"
        )

    md_path = OUT_DIR / "Attention_Backbone_Filter_Compare_S1_S5_S9_seed42.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return summary_csv, md_path


def plot_summary(rows):
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 12,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
        }
    )

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.8), sharey=True)
    width = 0.24
    x = np.arange(len(SUBJECTS))

    for ax, model in zip(axes, MODELS):
        vals = np.array(
            [
                [acc(rows, model, subject, setting) for setting in SETTINGS]
                for subject in SUBJECTS
            ]
        )
        for j, setting in enumerate(SETTINGS):
            offset = (j - 1) * width
            bars = ax.bar(
                x + offset,
                vals[:, j],
                width=width,
                color=SETTING_COLORS[setting],
                edgecolor="black",
                linewidth=0.6,
                label=SETTING_LABELS[setting] if ax is axes[0] else None,
            )
            for bar, value in zip(bars, vals[:, j]):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    value + 0.01,
                    f"{value:.3f}",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    rotation=90,
                )
        ax.set_title(MODEL_LABELS[model])
        ax.set_xticks(x, [f"S{subject}" for subject in SUBJECTS])
        ax.set_ylim(0.5, 0.95)
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)

    axes[0].set_ylabel("Held-out LOSO test accuracy")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False)
    fig.suptitle("Filtering / weighting response across attention backbones (seed42)")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig_path = FIG_DIR / "attention_backbone_filter_compare_s1_s5_s9_seed42.png"
    fig.savefig(fig_path, dpi=180, bbox_inches="tight")
    return fig_path


def main():
    rows = load_rows()
    summary_csv, md_path = build_outputs(rows)
    fig_path = plot_summary(rows)
    print(summary_csv)
    print(md_path)
    print(fig_path)


if __name__ == "__main__":
    main()
