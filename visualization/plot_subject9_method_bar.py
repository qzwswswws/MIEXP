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


def get_weighted_compare_acc(subject: int, model: str) -> float:
    path = ROOT / "online_simulation" / f"pilot_weighted_loso_sub{subject}_seed42" / f"sub{subject}_weighted_loso_compare.csv"
    df = pd.read_csv(path)
    row = df[(df["model"] == model) & (df["setting"] == "unfiltered")].iloc[0]
    return float(row["test_acc"])


def get_raw_patch_acc(subject: int) -> float:
    path = ROOT / "online_simulation" / f"pilot_weighted_raw_patch_sub{subject}_seed42" / f"sub{subject}_raw_patch_transformer_compare.csv"
    df = pd.read_csv(path)
    row = df[(df["model"] == "raw_patch_transformer") & (df["setting"] == "unfiltered")].iloc[0]
    return float(row["test_acc"])


def main():
    subjects = list(range(1, 10))
    rows = []
    for subject in subjects:
        rows.append(
            {
                "subject": subject,
                "CSP+LDA (T->E)": get_csp_subject_acc(subject),
                "EEGNet (LOSO)": get_weighted_compare_acc(subject, "eegnet"),
                "Conformer (LOSO)": get_weighted_compare_acc(subject, "conformer_b2"),
                "Raw-Patch Transformer (LOSO)": get_raw_patch_acc(subject),
            }
        )

    df = pd.DataFrame(rows)
    out_csv = OUT_DIR / "Subject9_Method_Bar_SourceData_seed42.csv"
    df.to_csv(out_csv, index=False)

    labels = [f"S{s}" for s in subjects]
    method_cols = [
        "CSP+LDA (T->E)",
        "EEGNet (LOSO)",
        "Conformer (LOSO)",
        "Raw-Patch Transformer (LOSO)",
    ]
    colors = ["#4C78A8", "#F58518", "#54A24B", "#B279A2"]

    x = np.arange(len(subjects))
    width = 0.2

    fig, ax = plt.subplots(figsize=(15, 6.5))
    for idx, (col, color) in enumerate(zip(method_cols, colors)):
        xpos = x + (idx - 1.5) * width
        vals = df[col].to_numpy(dtype=float)
        bars = ax.bar(xpos, vals, width=width, label=col, color=color, edgecolor="white", linewidth=0.6)
        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + 0.008,
                f"{v:.2f}",
                ha="center",
                va="bottom",
                fontsize=8,
                rotation=90,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0.35, 1.0)
    ax.set_ylabel("Test Accuracy")
    ax.set_title("9-Subject Accuracy Comparison: Classical T->E vs LOSO Neural Models")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(ncol=2, fontsize=9, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12))

    plt.tight_layout()
    out_png = PLOT_DIR / "subject9_method_bar_seed42.png"
    plt.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)

    out_md = OUT_DIR / "Subject9_Method_Bar_seed42.md"
    mean_row = df[method_cols].mean().to_dict()
    with out_md.open("w", encoding="utf-8") as f:
        f.write("# 9被试柱形图数据说明\n\n")
        f.write("- 传统方法：`CSP+LDA`，协议为同被试 `T -> E`，不做留一。\n")
        f.write("- `EEGNet / Conformer / Raw-Patch Transformer`：使用 `LOSO unfiltered` 的 held-out `E.mat` test accuracy。\n\n")
        f.write("## 平均准确率\n\n")
        for col in method_cols:
            f.write(f"- `{col}`: `{mean_row[col]:.4f}`\n")
        f.write("\n## 文件\n\n")
        f.write(f"- 图：`{out_png}`\n")
        f.write(f"- 数据：`{out_csv}`\n")

    print(f"PLOT={out_png}")
    print(f"CSV={out_csv}")
    print(f"MD={out_md}")


if __name__ == "__main__":
    main()
