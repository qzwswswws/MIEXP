import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
PLOT_DIR = ROOT / "visualization"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"


def read_single_row_csv(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return next(reader)


def get_csp_subject_acc(subject: int) -> float:
    path = ROOT / "online_simulation" / f"subject_te_csp_lda_sub{subject}_seed42" / f"sub{subject}_csp_lda_subject_te_eval.csv"
    row = read_single_row_csv(path)
    return float(row["test_acc"])


def parse_args():
    parser = argparse.ArgumentParser(description="Plot 9-subject comparison with filtered/weighted variants.")
    parser.add_argument("--weighted_dir_pattern", type=str, default="pilot_weighted_loso_sub{subject}_seed42")
    parser.add_argument("--raw_patch_dir_pattern", type=str, default="pilot_weighted_raw_patch_sub{subject}_seed42")
    parser.add_argument("--output_tag", type=str, default="seed42")
    parser.add_argument("--title_suffix", type=str, default="")
    return parser.parse_args()


def get_weighted_compare_acc(subject: int, model: str, setting: str, weighted_dir_pattern: str) -> float:
    path = ROOT / "online_simulation" / weighted_dir_pattern.format(subject=subject) / f"sub{subject}_weighted_loso_compare.csv"
    df = pd.read_csv(path)
    row = df[(df["model"] == model) & (df["setting"] == setting)].iloc[0]
    return float(row["test_acc"])


def get_raw_patch_acc(subject: int, setting: str, raw_patch_dir_pattern: str) -> float:
    path = ROOT / "online_simulation" / raw_patch_dir_pattern.format(subject=subject) / f"sub{subject}_raw_patch_transformer_compare.csv"
    df = pd.read_csv(path)
    row = df[(df["model"] == "raw_patch_transformer") & (df["setting"] == setting)].iloc[0]
    return float(row["test_acc"])


def add_value_labels(ax, bars, fontsize=7):
    for bar in bars:
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.006,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontsize=fontsize,
            rotation=90,
        )


def main():
    args = parse_args()
    subjects = list(range(1, 10))
    rows = []
    for subject in subjects:
        rows.append(
            {
                "subject": subject,
                "CSP+LDA (T->E)": get_csp_subject_acc(subject),
                "EEGNet unfiltered": get_weighted_compare_acc(subject, "eegnet", "unfiltered", args.weighted_dir_pattern),
                "EEGNet filtered": get_weighted_compare_acc(subject, "eegnet", "filtered", args.weighted_dir_pattern),
                "EEGNet weighted": get_weighted_compare_acc(subject, "eegnet", "weighted", args.weighted_dir_pattern),
                "Conformer unfiltered": get_weighted_compare_acc(subject, "conformer_b2", "unfiltered", args.weighted_dir_pattern),
                "Conformer filtered": get_weighted_compare_acc(subject, "conformer_b2", "filtered", args.weighted_dir_pattern),
                "Conformer weighted": get_weighted_compare_acc(subject, "conformer_b2", "weighted", args.weighted_dir_pattern),
                "RawPatch unfiltered": get_raw_patch_acc(subject, "unfiltered", args.raw_patch_dir_pattern),
                "RawPatch filtered": get_raw_patch_acc(subject, "filtered", args.raw_patch_dir_pattern),
                "RawPatch weighted": get_raw_patch_acc(subject, "weighted", args.raw_patch_dir_pattern),
            }
        )

    df = pd.DataFrame(rows)
    out_csv = OUT_DIR / f"Subject9_Method_Bar_WithFiltering_SourceData_{args.output_tag}.csv"
    df.to_csv(out_csv, index=False)

    labels = [f"S{s}" for s in subjects]
    x = np.arange(len(subjects))

    fig, axes = plt.subplots(2, 2, figsize=(18, 10), sharey=True)
    ax_csp, ax_eeg, ax_conf, ax_raw = axes.flatten()

    # CSP
    bars = ax_csp.bar(x, df["CSP+LDA (T->E)"].to_numpy(), width=0.65, color="#4C78A8", edgecolor="white", linewidth=0.6)
    add_value_labels(ax_csp, bars, fontsize=7)
    ax_csp.set_title("CSP+LDA (same-subject T->E)")
    ax_csp.set_xticks(x)
    ax_csp.set_xticklabels(labels)
    ax_csp.grid(axis="y", alpha=0.25)

    # EEGNet
    width = 0.24
    eeg_cols = ["EEGNet unfiltered", "EEGNet filtered", "EEGNet weighted"]
    eeg_colors = ["#4C78A8", "#E45756", "#54A24B"]
    for idx, (col, color) in enumerate(zip(eeg_cols, eeg_colors)):
        xpos = x + (idx - 1) * width
        bars = ax_eeg.bar(xpos, df[col].to_numpy(), width=width, color=color, edgecolor="white", linewidth=0.6, label=col.split()[-1])
        add_value_labels(ax_eeg, bars, fontsize=6)
    ax_eeg.set_title("EEGNet (LOSO)")
    ax_eeg.set_xticks(x)
    ax_eeg.set_xticklabels(labels)
    ax_eeg.grid(axis="y", alpha=0.25)
    ax_eeg.legend(frameon=False, fontsize=8)

    # Conformer
    conf_cols = ["Conformer unfiltered", "Conformer filtered", "Conformer weighted"]
    conf_colors = ["#4C78A8", "#E45756", "#54A24B"]
    for idx, (col, color) in enumerate(zip(conf_cols, conf_colors)):
        xpos = x + (idx - 1) * width
        bars = ax_conf.bar(xpos, df[col].to_numpy(), width=width, color=color, edgecolor="white", linewidth=0.6, label=col.split()[-1])
        add_value_labels(ax_conf, bars, fontsize=6)
    ax_conf.set_title("ConformerB2 (LOSO)")
    ax_conf.set_xticks(x)
    ax_conf.set_xticklabels(labels)
    ax_conf.grid(axis="y", alpha=0.25)
    ax_conf.legend(frameon=False, fontsize=8)

    # Raw patch
    raw_cols = ["RawPatch unfiltered", "RawPatch filtered", "RawPatch weighted"]
    raw_colors = ["#4C78A8", "#E45756", "#54A24B"]
    for idx, (col, color) in enumerate(zip(raw_cols, raw_colors)):
        xpos = x + (idx - 1) * width
        bars = ax_raw.bar(xpos, df[col].to_numpy(), width=width, color=color, edgecolor="white", linewidth=0.6, label=col.split()[-1])
        add_value_labels(ax_raw, bars, fontsize=6)
    ax_raw.set_title("Raw-Patch Transformer (LOSO)")
    ax_raw.set_xticks(x)
    ax_raw.set_xticklabels(labels)
    ax_raw.grid(axis="y", alpha=0.25)
    ax_raw.legend(frameon=False, fontsize=8)

    for ax in axes[:, 0]:
        ax.set_ylabel("Test Accuracy")
    for ax in axes.flatten():
        ax.set_ylim(0.35, 1.0)

    title = "9-Subject Comparison with Filtered / Weighted Variants"
    if args.title_suffix:
        title = f"{title} {args.title_suffix}"
    fig.suptitle(title, fontsize=14, y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.97])

    out_png = PLOT_DIR / f"subject9_method_bar_with_filtering_{args.output_tag}.png"
    plt.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "CSP+LDA (T->E)": float(df["CSP+LDA (T->E)"].mean()),
        "EEGNet unfiltered": float(df["EEGNet unfiltered"].mean()),
        "EEGNet filtered": float(df["EEGNet filtered"].mean()),
        "EEGNet weighted": float(df["EEGNet weighted"].mean()),
        "Conformer unfiltered": float(df["Conformer unfiltered"].mean()),
        "Conformer filtered": float(df["Conformer filtered"].mean()),
        "Conformer weighted": float(df["Conformer weighted"].mean()),
        "RawPatch unfiltered": float(df["RawPatch unfiltered"].mean()),
        "RawPatch filtered": float(df["RawPatch filtered"].mean()),
        "RawPatch weighted": float(df["RawPatch weighted"].mean()),
    }

    out_md = OUT_DIR / f"Subject9_Method_Bar_WithFiltering_{args.output_tag}.md"
    with out_md.open("w", encoding="utf-8") as f:
        f.write("# 9被试柱形图（含 filtered / weighted）\n\n")
        f.write("- 传统方法：`CSP+LDA`，协议为同被试 `T -> E`，不做留一。\n")
        f.write("- `EEGNet / ConformerB2 / Raw-Patch Transformer`：使用 `LOSO`，并展示 `unfiltered / filtered / weighted`。\n\n")
        f.write("## 平均准确率\n\n")
        for key, value in summary.items():
            f.write(f"- `{key}`: `{value:.4f}`\n")
        f.write("\n## 文件\n\n")
        f.write(f"- 图：`{out_png}`\n")
        f.write(f"- 数据：`{out_csv}`\n")

    print(f"PLOT={out_png}")
    print(f"CSV={out_csv}")
    print(f"MD={out_md}")


if __name__ == "__main__":
    main()
