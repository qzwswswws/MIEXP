from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
ONLINE = ROOT / "online_simulation"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
VIS_DIR = ROOT / "visualization"


def collect_stage1_conformer() -> pd.DataFrame:
    subject_tables = []
    for sub in [1, 5, 9]:
        parts = []
        for rel in [
            f"stage1_alignment_seed42/sub{sub}/sub{sub}_stage1_summary.csv",
            f"stage1_refit_seed42/sub{sub}/sub{sub}_stage1_summary.csv",
            f"stage1_3factor_seed42/sub{sub}/sub{sub}_stage1_summary.csv",
        ]:
            parts.append(pd.read_csv(ONLINE / rel))
        df = pd.concat(parts, ignore_index=True)
        df = df.drop_duplicates(subset=["strategy"], keep="last").copy()
        df["subject"] = sub
        subject_tables.append(df)
    all_df = pd.concat(subject_tables, ignore_index=True)
    return all_df


def collect_eegnet() -> pd.DataFrame:
    rows = []
    for sub in [1, 5, 9]:
        p = (
            ONLINE
            / f"eegnet_stage1_seed42/sub{sub}/sub{sub}_eegnet_stage1_summary.csv"
        )
        df = pd.read_csv(p).copy()
        df["subject"] = sub
        rows.append(df)
    return pd.concat(rows, ignore_index=True)


def aggregate(all_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for strategy, sdf in all_df.groupby("strategy"):
        row = {"strategy": strategy}
        for metric in [
            "mean_raw_acc",
            "meanacc_at_10",
            "meanacc_at_20",
            "aulc10",
            "aulc20",
            "instability_6_20",
            "tailacc_last10",
            "ttt_0p8",
        ]:
            row[f"avg_{metric}"] = sdf[metric].mean()
        for sub in [1, 5, 9]:
            ss = sdf[sdf["subject"] == sub].iloc[0]
            for metric in [
                "mean_raw_acc",
                "meanacc_at_10",
                "meanacc_at_20",
                "aulc10",
                "aulc20",
                "instability_6_20",
                "tailacc_last10",
                "ttt_0p8",
            ]:
                row[f"sub{sub}_{metric}"] = ss[metric]
        rows.append(row)
    return pd.DataFrame(rows)


def strategy_label(strategy: str) -> str:
    mapping = {
        "pretrained_no_update": "Conformer\nno-update",
        "pretrained_online_ea": "Conformer\nEA-only",
        "pretrained_online_ea_upper_refit": "Conformer\nEA+upper-refit",
        "pretrained_upper_refit_no_ea": "Conformer\nupper-refit\nno-EA",
        "pretrained_upper_refit_no_ea_3factor": "Conformer\nupper-refit\nno-EA+3f",
        "pretrained_online_ea_upper_refit_3factor": "Conformer\nEA+upper-refit\n+3f",
        "eegnet_pretrained_no_update": "EEGNet\nno-update",
    }
    return mapping.get(strategy, strategy)


def strategy_color(strategy: str) -> str:
    if strategy == "eegnet_pretrained_no_update":
        return "#9467bd"
    if "3factor" in strategy:
        return "#8c564b"
    if "upper_refit" in strategy:
        return "#2ca02c"
    if "online_ea" in strategy:
        return "#ff7f0e"
    return "#1f77b4"


def main() -> None:
    conformer = collect_stage1_conformer()
    eegnet = collect_eegnet()
    all_df = pd.concat([conformer, eegnet], ignore_index=True)
    agg = aggregate(all_df)

    order = [
        "pretrained_no_update",
        "pretrained_online_ea",
        "pretrained_online_ea_upper_refit",
        "pretrained_upper_refit_no_ea",
        "pretrained_online_ea_upper_refit_3factor",
        "pretrained_upper_refit_no_ea_3factor",
        "eegnet_pretrained_no_update",
    ]
    agg["strategy"] = pd.Categorical(agg["strategy"], categories=order, ordered=True)
    agg = agg.sort_values("strategy").reset_index(drop=True)

    csv_path = OUT_DIR / "Stage1_Total_Comparison_seed42.csv"
    agg.to_csv(csv_path, index=False)

    md_path = OUT_DIR / "Stage1_Total_Comparison_seed42.md"
    lines = [
        "# Stage1 Total Comparison (Seed42)",
        "",
        "可无缝并入同一张主图的，是所有 `stage1` 家族且协议一致的结果：",
        "- `pretrained_no_update`",
        "- `pretrained_online_ea`",
        "- `pretrained_online_ea_upper_refit`",
        "- `pretrained_upper_refit_no_ea`",
        "- `pretrained_online_ea_upper_refit_3factor`",
        "- `pretrained_upper_refit_no_ea_3factor`",
        "",
        "此外，`eegnet_pretrained_no_update` 也采用相同的 `stage1` 协议，因此可以作为 backbone-level 背景基线一并展示；但它不是完整的 EEGNet EA/refit 家族实验。",
        "",
        agg[
            [
                "strategy",
                "avg_aulc20",
                "avg_meanacc_at_10",
                "avg_mean_raw_acc",
                "avg_instability_6_20",
                "avg_ttt_0p8",
            ]
        ].to_markdown(index=False),
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")

    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 1.1])
    axes = [fig.add_subplot(gs[0, i]) for i in range(3)]
    axes += [fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[1, 2])]

    display = agg.copy()
    x = np.arange(len(display))
    labels = [strategy_label(s) for s in display["strategy"]]
    colors = [strategy_color(s) for s in display["strategy"]]

    metric_panels = [
        ("avg_aulc20", "Avg AULC20", True),
        ("avg_meanacc_at_10", "Avg MeanAcc@10", True),
        ("avg_mean_raw_acc", "Avg Mean Raw", True),
        ("avg_instability_6_20", "Avg Instability@6:20", False),
    ]

    for ax, (col, title, higher_better) in zip(axes[:4], metric_panels):
        vals = display[col].values
        ax.bar(x, vals, color=colors, alpha=0.9)
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9)
        ax.grid(axis="y", alpha=0.2)
        bump = 0.005 if higher_better else 0.003
        for i, v in enumerate(vals):
            ax.text(i, v + bump, f"{v:.3f}", ha="center", va="bottom", fontsize=8)

    aulc_heat = np.array(
        [
            [display.iloc[i][f"sub{sub}_aulc20"] for sub in [1, 5, 9]]
            for i in range(len(display))
        ]
    )
    ax = axes[4]
    im = ax.imshow(aulc_heat, aspect="auto", cmap="YlGnBu", vmin=0.5, vmax=0.75)
    ax.set_title("Subject AULC20")
    ax.set_yticks(np.arange(len(display)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["S1", "S5", "S9"])
    for i in range(aulc_heat.shape[0]):
        for j in range(aulc_heat.shape[1]):
            ax.text(j, i, f"{aulc_heat[i, j]:.3f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ttt_heat = np.array(
        [
            [display.iloc[i][f"sub{sub}_ttt_0p8"] for sub in [1, 5, 9]]
            for i in range(len(display))
        ]
    )
    ax = axes[5]
    im = ax.imshow(ttt_heat, aspect="auto", cmap="OrRd_r", vmin=1, vmax=16)
    ax.set_title("Subject TTT@0.8")
    ax.set_yticks(np.arange(len(display)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(["S1", "S5", "S9"])
    for i in range(ttt_heat.shape[0]):
        for j in range(ttt_heat.shape[1]):
            ax.text(j, i, f"{int(ttt_heat[i, j])}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    fig.suptitle("Stage1 Total Comparison (Seed42)", fontsize=18)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    plot_path = VIS_DIR / "stage1_total_comparison_seed42.png"
    fig.savefig(plot_path, dpi=160)
    plt.close(fig)

    print("Wrote:", csv_path)
    print("Wrote:", md_path)
    print("Wrote:", plot_path)


if __name__ == "__main__":
    main()
