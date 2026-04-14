from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
DEFAULT_RUN_ROOT = ROOT / "online_simulation" / "stage1_source_weight_bridge_full70"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
FIG_DIR = ROOT / "visualization"

DEFAULT_SEEDS = [42, 43, 44]
DEFAULT_SUBJECTS = [1, 5, 9]
DEFAULT_CONDITIONS = [
    "unweighted_source",
    "weighted_source",
    "random_source",
    "weight_decay_source",
]
DEFAULT_STRATEGIES = ["pretrained_upper_refit_no_ea"]
METRICS = [
    "mean_raw_acc",
    "meanacc_at_10",
    "aulc10",
    "aulc20",
    "ttt_0p8",
    "instability_6_20",
    "tailacc_last10",
    "instability",
]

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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aggregate and plot Stage1 source-bridge full70 controls."
    )
    parser.add_argument(
        "--run-root",
        type=Path,
        default=DEFAULT_RUN_ROOT,
        help="Root directory containing per-seed run folders.",
    )
    parser.add_argument("--seeds", type=int, nargs="+", default=DEFAULT_SEEDS)
    parser.add_argument("--subjects", type=int, nargs="+", default=DEFAULT_SUBJECTS)
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=DEFAULT_CONDITIONS,
    )
    parser.add_argument(
        "--strategies",
        nargs="+",
        default=DEFAULT_STRATEGIES,
    )
    parser.add_argument(
        "--subject-tag",
        type=str,
        default="",
        help="Folder/file tag for subject subset, e.g. `s1_s5_s9` or `all_subjects`.",
    )
    parser.add_argument(
        "--subject-label",
        type=str,
        default="",
        help="Human-readable label for report title, e.g. `S1, S5, S9` or `S1-S9`.",
    )
    parser.add_argument(
        "--output-label",
        type=str,
        default="",
        help="Output filename label, e.g. `seed42_43_44_s1_5_9`.",
    )
    return parser.parse_args()


def subject_tag_from_list(subjects: list[int]) -> str:
    ordered = sorted(dict.fromkeys(subjects))
    if ordered == list(range(1, 10)):
        return "all_subjects"
    return "_".join(f"s{sub}" for sub in ordered)


def output_subject_tag_from_list(subjects: list[int]) -> str:
    ordered = sorted(dict.fromkeys(subjects))
    if ordered == list(range(1, 10)):
        return "all_subjects"
    return "s" + "_".join(str(sub) for sub in ordered)


def subject_label_from_list(subjects: list[int]) -> str:
    ordered = sorted(dict.fromkeys(subjects))
    if ordered == list(range(1, 10)):
        return "S1-S9"
    return ", ".join(f"S{sub}" for sub in ordered)


def output_label_from_parts(seeds: list[int], output_subject_tag: str) -> str:
    seed_part = "_".join(str(seed) for seed in seeds)
    return f"seed{seed_part}_{output_subject_tag}"


def read_runs(run_root: Path, seeds: list[int], subject_tag: str) -> pd.DataFrame:
    frames = []
    for seed in seeds:
        path = run_root / f"seed{seed}_{subject_tag}_controls" / "stage1_source_weight_bridge_summary.csv"
        if not path.exists():
            raise FileNotFoundError(path)
        df = pd.read_csv(path)
        df["seed"] = seed
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    for col in METRICS:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def make_summary(df: pd.DataFrame) -> pd.DataFrame:
    aggs = {
        "n_pairs": ("target_subject", "size"),
        "mean_raw_acc": ("mean_raw_acc", "mean"),
        "meanacc_at_10": ("meanacc_at_10", "mean"),
        "aulc10": ("aulc10", "mean"),
        "aulc20": ("aulc20", "mean"),
        "ttt_0p8": ("ttt_0p8", "mean"),
        "tailacc_last10": ("tailacc_last10", "mean"),
    }
    if "instability_6_20" in df.columns:
        aggs["instability_6_20"] = ("instability_6_20", "mean")
    if "instability" in df.columns:
        aggs["instability"] = ("instability", "mean")

    return df.groupby(["strategy", "pretrain_condition"], as_index=False).agg(**aggs)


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
                if metric in row.index:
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
            if col in group.columns:
                row[f"mean_{col}"] = group[col].mean()
                row[f"wins_{metric}"] = int((group[col] > 0).sum())
                row[f"ties_{metric}"] = int((group[col] == 0).sum())
                row[f"losses_{metric}"] = int((group[col] < 0).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def md_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_Empty table_"
    safe = df.copy()
    for col in safe.columns:
        safe[col] = safe[col].map(lambda v: "" if pd.isna(v) else str(v))
    headers = [str(c) for c in safe.columns]
    rows = safe.values.tolist()
    widths = []
    for idx, header in enumerate(headers):
        max_cell = max([len(str(row[idx])) for row in rows], default=0)
        widths.append(max(len(header), max_cell))

    def fmt_row(values):
        return "| " + " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(values)) + " |"

    lines = [
        fmt_row(headers),
        "| " + " | ".join("-" * w for w in widths) + " |",
    ]
    lines.extend(fmt_row(row) for row in rows)
    return "\n".join(lines)


def plot(summary_df: pd.DataFrame,
         conditions: list[str],
         strategies: list[str],
         title_label: str,
         out_png: Path) -> None:
    avail_metrics = [
        m for m in [
            "meanacc_at_10",
            "aulc10",
            "aulc20",
            "instability",
            "instability_6_20",
            "tailacc_last10",
            "ttt_0p8",
            "mean_raw_acc",
        ] if m in summary_df.columns
    ]

    metrics: list[tuple[str, str, str]] = []
    if "meanacc_at_10" in avail_metrics:
        metrics.append(("meanacc_at_10", "Mean Acc@10", "higher"))
    if "aulc20" in avail_metrics:
        metrics.append(("aulc20", "AULC20", "higher"))

    inst_metric = "instability" if "instability" in avail_metrics else "instability_6_20"
    if inst_metric in avail_metrics:
        metrics.append((inst_metric, "Instability", "lower"))

    if "tailacc_last10" in avail_metrics:
        metrics.append(("tailacc_last10", "Tail Acc", "higher"))
    else:
        metrics.append(("mean_raw_acc", "Mean Raw Acc", "higher"))

    metrics = metrics[:4]
    fig, axes = plt.subplots(2, 2, figsize=(15, 9.2))
    axes = axes.ravel()
    width = 0.18
    x = list(range(len(strategies)))

    for ax, (metric, title, direction) in zip(axes, metrics):
        for idx, condition in enumerate(conditions):
            vals = []
            for strategy in strategies:
                row = summary_df[
                    (summary_df["strategy"] == strategy)
                    & (summary_df["pretrain_condition"] == condition)
                ]
                vals.append(float(row[metric].iloc[0]) if not row.empty else float("nan"))
            offset = (idx - (len(conditions) - 1) / 2) * width
            ax.bar(
                [i + offset for i in x],
                vals,
                width=width,
                label=CONDITION_LABELS.get(condition, condition),
                color=COLORS.get(condition, "#999999"),
            )
        ax.set_title(f"{title} ({direction} is better)")
        ax.set_xticks(x)
        ax.set_xticklabels(strategies, rotation=0)
        ax.grid(axis="y", alpha=0.25)
        if "instability" not in metric:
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
    fig.suptitle(f"Stage1 Source Bridge Full70 Controls, seeds 42/43/44, {title_label}",
                 y=0.995, fontsize=15)
    fig.tight_layout(rect=[0.02, 0.02, 0.98, 0.86])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(summary_df: pd.DataFrame,
                 delta_summary: pd.DataFrame,
                 seeds: list[int],
                 subject_label: str,
                 conditions: list[str],
                 out_md: Path,
                 out_png: Path,
                 summary_path: Path,
                 delta_path: Path,
                 delta_summary_path: Path) -> None:
    main_cols = [
        "strategy",
        "pretrain_condition",
        "n_pairs",
        "mean_raw_acc",
        "meanacc_at_10",
        "aulc10",
        "aulc20",
        "ttt_0p8",
        "tailacc_last10",
    ]
    if "instability" in summary_df.columns:
        main_cols.append("instability")
    elif "instability_6_20" in summary_df.columns:
        main_cols.append("instability_6_20")
    main_cols = [c for c in main_cols if c in summary_df.columns]

    delta_cols = [
        "strategy",
        "condition",
        "n_pairs",
        "mean_delta_mean_raw_acc",
        "mean_delta_meanacc_at_10",
        "mean_delta_aulc10",
        "mean_delta_aulc20",
        "mean_delta_ttt_0p8",
        "mean_delta_tailacc_last10",
        "wins_aulc20",
        "ties_aulc20",
        "losses_aulc20",
    ]
    if "mean_delta_instability" in delta_summary.columns:
        delta_cols.append("mean_delta_instability")
        delta_cols.extend(["wins_instability", "ties_instability", "losses_instability"])
    elif "mean_delta_instability_6_20" in delta_summary.columns:
        delta_cols.append("mean_delta_instability_6_20")
        delta_cols.extend(["wins_instability_6_20", "ties_instability_6_20", "losses_instability_6_20"])
    delta_cols = [c for c in delta_cols if c in delta_summary.columns]

    lines = [
        "# Stage1 Source Bridge Full70 Controls",
        "",
        f"- Seeds: `{', '.join(map(str, seeds))}`",
        f"- Target subjects: `{subject_label}`",
        "- Source pretrain epochs: `15`",
        "- Stage1 train epochs: `20`",
        "- Max rounds: `70`",
        "- Strategies: `pretrained_upper_refit_no_ea`",
        f"- Conditions: `{', '.join(conditions)}`",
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
        "This report aims to answer whether `weighted_source` combined with `upper_refit_no_ea` maintains its positive early traits through the full 70 pseudo-online rounds without sacrificing the latter stages compared to `unweighted_source` and random/regularization controls.",
        "",
        "## Artifacts",
        "",
        f"- Plot: `{out_png}`",
        f"- Combined summary CSV: `{summary_path}`",
        f"- Delta CSV: `{delta_path}`",
        f"- Delta summary CSV: `{delta_summary_path}`",
    ]
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    seeds = list(args.seeds)
    subjects = list(args.subjects)
    subject_tag = args.subject_tag or subject_tag_from_list(subjects)
    subject_label = args.subject_label or subject_label_from_list(subjects)
    output_subject_tag = output_subject_tag_from_list(subjects)
    output_label = args.output_label or output_label_from_parts(seeds, output_subject_tag)

    df = read_runs(args.run_root, seeds, subject_tag)
    summary_df = make_summary(df)
    delta_df = make_delta(df)
    delta_summary = make_delta_summary(delta_df)

    args.run_root.mkdir(parents=True, exist_ok=True)
    summary_path = args.run_root / f"stage1_source_bridge_full70_combined_summary_{output_label}.csv"
    delta_path = args.run_root / f"stage1_source_bridge_full70_delta_vs_unweighted_{output_label}.csv"
    delta_summary_path = args.run_root / f"stage1_source_bridge_full70_delta_summary_{output_label}.csv"
    report_path = OUT_DIR / f"Stage1_Source_Bridge_Full70_Controls_{output_label}.md"
    plot_path = FIG_DIR / f"stage1_source_bridge_full70_controls_{output_label}.png"

    df.to_csv(summary_path, index=False)
    delta_df.to_csv(delta_path, index=False)
    delta_summary.to_csv(delta_summary_path, index=False)
    plot(summary_df, args.conditions, args.strategies, subject_label, plot_path)
    write_report(
        summary_df=summary_df,
        delta_summary=delta_summary,
        seeds=seeds,
        subject_label=subject_label,
        conditions=args.conditions,
        out_md=report_path,
        out_png=plot_path,
        summary_path=summary_path,
        delta_path=delta_path,
        delta_summary_path=delta_summary_path,
    )

    print(f"REPORT: {report_path}")
    print(f"PLOT: {plot_path}")
    print(summary_df.round(4).to_string(index=False))
    print(delta_summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
