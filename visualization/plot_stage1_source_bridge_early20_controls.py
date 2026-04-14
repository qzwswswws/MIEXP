from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
RUN_ROOT = ROOT / "online_simulation" / "stage1_source_weight_bridge_early20"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
FIG_DIR = ROOT / "visualization"

SEEDS = [42, 43, 44]
TARGETS = [1, 5, 9]
CONDITIONS = ["unweighted_source", "weighted_source", "random_source", "weight_decay_source"]
STRATEGIES = ["pretrained_no_update", "pretrained_upper_refit_no_ea"]
METRICS = ["mean_raw_acc", "meanacc_at_10", "aulc10", "aulc20", "ttt_0p8", "instability_6_20", "tailacc_last10"]

CONDITION_LABELS = {
    "unweighted_source": "Unweighted",
    "weighted_source": "Classic weighted",
    "random_source": "Random weighted",
    "weight_decay_source": "Weight decay",
}

COLORS = {
    "unweighted_source": "#7F7F7F",
    "weighted_source": "#1B9E77",
    "random_source": "#7570B3",
    "weight_decay_source": "#B86B2B",
}


def read_runs() -> pd.DataFrame:
    frames = []
    for seed in SEEDS:
        path = RUN_ROOT / f"seed{seed}_s1_s5_s9_controls" / "stage1_source_weight_bridge_summary.csv"
        if not path.exists():
            raise FileNotFoundError(path)
        df = pd.read_csv(path)
        df["seed"] = seed
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    for col in METRICS:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def make_summary(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["strategy", "pretrain_condition"], as_index=False)
        .agg(
            n_pairs=("target_subject", "size"),
            mean_raw_acc=("mean_raw_acc", "mean"),
            meanacc_at_10=("meanacc_at_10", "mean"),
            aulc10=("aulc10", "mean"),
            aulc20=("aulc20", "mean"),
            ttt_0p8=("ttt_0p8", "mean"),
            instability_6_20=("instability_6_20", "mean"),
            tailacc_last10=("tailacc_last10", "mean"),
        )
    )


def make_delta(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (seed, target, strategy), group in df.groupby(["seed", "target_subject", "strategy"], sort=True):
        base = group[group["pretrain_condition"] == "unweighted_source"]
        if base.empty:
            continue
        base_row = base.iloc[0]
        for _, row in group.iterrows():
            condition = row["pretrain_condition"]
            if condition == "unweighted_source":
                continue
            item = {
                "seed": seed,
                "target_subject": target,
                "strategy": strategy,
                "condition": condition,
            }
            for metric in METRICS:
                item[f"delta_{metric}"] = row[metric] - base_row[metric]
            rows.append(item)
    return pd.DataFrame(rows)


def make_delta_summary(delta_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (strategy, condition), group in delta_df.groupby(["strategy", "condition"], sort=True):
        row = {
            "strategy": strategy,
            "condition": condition,
            "n_pairs": len(group),
        }
        for metric in METRICS:
            col = f"delta_{metric}"
            row[f"mean_{col}"] = group[col].mean()
            row[f"wins_{metric}"] = int((group[col] > 0).sum())
            row[f"ties_{metric}"] = int((group[col] == 0).sum())
            row[f"losses_{metric}"] = int((group[col] < 0).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def md_table(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False)


def plot(summary_df: pd.DataFrame, delta_summary: pd.DataFrame, out_png: Path) -> None:
    metrics = [
        ("meanacc_at_10", "Mean Acc@10", "higher"),
        ("aulc10", "AULC10", "higher"),
        ("aulc20", "AULC20", "higher"),
        ("instability_6_20", "Instability 6-20", "lower"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(15, 9.2))
    axes = axes.ravel()
    width = 0.18
    x = list(range(len(STRATEGIES)))

    for ax, (metric, title, direction) in zip(axes, metrics):
        for idx, condition in enumerate(CONDITIONS):
            vals = []
            for strategy in STRATEGIES:
                row = summary_df[
                    (summary_df["strategy"] == strategy)
                    & (summary_df["pretrain_condition"] == condition)
                ]
                vals.append(float(row[metric].iloc[0]) if not row.empty else float("nan"))
            offset = (idx - (len(CONDITIONS) - 1) / 2) * width
            ax.bar(
                [i + offset for i in x],
                vals,
                width=width,
                label=CONDITION_LABELS[condition],
                color=COLORS[condition],
            )
        ax.set_title(f"{title} ({direction} is better)")
        ax.set_xticks(x)
        ax.set_xticklabels(["no-update", "upper-refit no-EA"], rotation=0)
        ax.grid(axis="y", alpha=0.25)
        if metric != "instability_6_20":
            ax.set_ylim(0.45, 0.75)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.955),
        ncol=2,
        frameon=False,
        fontsize=11,
        columnspacing=1.8,
        handlelength=1.6,
    )
    fig.suptitle("Stage1 Source Bridge Early20 Controls, seeds 42/43/44, S1/S5/S9", y=0.995, fontsize=15)
    fig.tight_layout(rect=[0.02, 0.02, 0.98, 0.86])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(summary_df: pd.DataFrame, delta_summary: pd.DataFrame, out_md: Path, out_png: Path) -> None:
    main_cols = [
        "strategy",
        "pretrain_condition",
        "n_pairs",
        "mean_raw_acc",
        "meanacc_at_10",
        "aulc10",
        "aulc20",
        "ttt_0p8",
        "instability_6_20",
        "tailacc_last10",
    ]
    delta_cols = [
        "strategy",
        "condition",
        "n_pairs",
        "mean_delta_mean_raw_acc",
        "mean_delta_meanacc_at_10",
        "mean_delta_aulc10",
        "mean_delta_aulc20",
        "mean_delta_ttt_0p8",
        "mean_delta_instability_6_20",
        "wins_aulc20",
        "ties_aulc20",
        "losses_aulc20",
        "wins_instability_6_20",
        "ties_instability_6_20",
        "losses_instability_6_20",
    ]
    lines = [
        "# Stage1 Source Bridge Early20 Controls",
        "",
        "- Seeds: `42, 43, 44`",
        "- Target subjects: `S1, S5, S9`",
        "- Source pretrain epochs: `15`",
        "- Stage1 train epochs: `20`",
        "- Max rounds: `20`",
        "- Strategies: `pretrained_no_update`, `pretrained_upper_refit_no_ea`",
        "- Conditions: `unweighted_source`, `weighted_source`, `random_source`, `weight_decay_source`",
        "",
        "## Mean Metrics",
        "",
        md_table(summary_df[main_cols].round(4)),
        "",
        "## Mean Delta vs Unweighted Source",
        "",
        md_table(delta_summary[delta_cols].round(4)),
        "",
        "## Preliminary Reading",
        "",
        "- `weighted_source` is the most positive condition for `pretrained_upper_refit_no_ea` in this early20 run, especially on AULC10/AULC20 and instability.",
        "- The same `weighted_source` does not help `pretrained_no_update`; its effect appears coupled with online upper-block refit.",
        "- `random_source` and `weight_decay_source` are near-neutral controls. They do not reproduce the full weighted-source gain under `upper_refit_no_ea`, but the result is still only S1/S5/S9.",
        "- This supports running a full 70-round confirmation only for the promising branch rather than expanding every condition immediately.",
        "",
        "## Artifacts",
        "",
        f"- Plot: `{out_png}`",
        f"- Combined summary CSV: `{RUN_ROOT / 'stage1_source_bridge_early20_combined_summary_seed42_43_44_s1_5_9.csv'}`",
        f"- Delta CSV: `{RUN_ROOT / 'stage1_source_bridge_early20_delta_vs_unweighted_seed42_43_44_s1_5_9.csv'}`",
        f"- Delta summary CSV: `{RUN_ROOT / 'stage1_source_bridge_early20_delta_summary_seed42_43_44_s1_5_9.csv'}`",
    ]
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    df = read_runs()
    summary_df = make_summary(df)
    delta_df = make_delta(df)
    delta_summary = make_delta_summary(delta_df)

    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    summary_path = RUN_ROOT / "stage1_source_bridge_early20_combined_summary_seed42_43_44_s1_5_9.csv"
    delta_path = RUN_ROOT / "stage1_source_bridge_early20_delta_vs_unweighted_seed42_43_44_s1_5_9.csv"
    delta_summary_path = RUN_ROOT / "stage1_source_bridge_early20_delta_summary_seed42_43_44_s1_5_9.csv"
    report_path = OUT_DIR / "Stage1_Source_Bridge_Early20_Controls_seed42_43_44_s1_5_9.md"
    plot_path = FIG_DIR / "stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png"

    df.to_csv(summary_path, index=False)
    delta_df.to_csv(delta_path, index=False)
    delta_summary.to_csv(delta_summary_path, index=False)
    plot(summary_df, delta_summary, plot_path)
    write_report(summary_df, delta_summary, report_path, plot_path)

    print(f"REPORT: {report_path}")
    print(f"PLOT: {plot_path}")
    print(summary_df.round(4).to_string(index=False))
    print(delta_summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
