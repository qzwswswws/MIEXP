from pathlib import Path
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
ONLINE = ROOT / "online_simulation"
OUT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"
VIS_DIR = ROOT / "visualization"

SUBJECTS = [1, 5, 9]
STRATEGY_ORDER = [
    "pretrained_no_update",
    "pretrained_online_ea",
    "pretrained_online_ea_upper_refit",
    "pretrained_upper_refit_no_ea",
    "pretrained_online_ea_upper_refit_3factor",
    "pretrained_upper_refit_no_ea_3factor",
    "eegnet_pretrained_no_update",
]
STRATEGY_LABELS = {
    "pretrained_no_update": "Conf no-update",
    "pretrained_online_ea": "Conf EA-only",
    "pretrained_online_ea_upper_refit": "Conf EA+refit",
    "pretrained_upper_refit_no_ea": "Conf refit",
    "pretrained_online_ea_upper_refit_3factor": "Conf EA+refit+3f",
    "pretrained_upper_refit_no_ea_3factor": "Conf refit+3f",
    "eegnet_pretrained_no_update": "EEGNet no-update",
}


def load_subject_rounds(subject: int) -> pd.DataFrame:
    frames = []
    for rel in [
        f"stage1_alignment_seed42/sub{subject}/sub{subject}_stage1_rounds.csv",
        f"stage1_refit_seed42/sub{subject}/sub{subject}_stage1_rounds.csv",
        f"stage1_3factor_seed42/sub{subject}/sub{subject}_stage1_rounds.csv",
    ]:
        frames.append(pd.read_csv(ONLINE / rel))
    eeg = pd.read_csv(
        ONLINE / f"eegnet_stage1_seed42/sub{subject}/sub{subject}_eegnet_stage1_rounds.csv"
    )
    frames.append(eeg)

    df = pd.concat(frames, ignore_index=True)
    df = (
        df.sort_values(["strategy", "round"])
        .drop_duplicates(subset=["strategy", "round"], keep="last")
        .copy()
    )
    df = df[df["strategy"].isin(STRATEGY_ORDER)]
    return df


def build_matrix(subject: int) -> pd.DataFrame:
    df = load_subject_rounds(subject)
    mat = df.pivot(index="strategy", columns="round", values="test_acc")
    mat = mat.loc[STRATEGY_ORDER]
    return mat


def pairwise_corr_mean(mat: pd.DataFrame) -> float:
    vals = []
    for a, b in combinations(mat.index, 2):
        vals.append(float(mat.loc[a].corr(mat.loc[b])))
    return float(np.mean(vals))


def low_round_recurrence(mat: pd.DataFrame, k: int = 10, threshold_count: int = 4) -> int:
    counts = {}
    for strategy in mat.index:
        lows = set(mat.loc[strategy].nsmallest(k).index.tolist())
        for r in lows:
            counts[r] = counts.get(r, 0) + 1
    return int(sum(v >= threshold_count for v in counts.values()))


def variance_decomposition(mat: pd.DataFrame) -> tuple[float, float, float]:
    arr = mat.values.astype(float)
    grand = arr.mean()
    row_means = arr.mean(axis=1, keepdims=True)
    col_means = arr.mean(axis=0, keepdims=True)

    ss_total = ((arr - grand) ** 2).sum()
    ss_strategy = arr.shape[1] * ((row_means - grand) ** 2).sum()
    ss_round = arr.shape[0] * ((col_means - grand) ** 2).sum()
    ss_resid = ss_total - ss_strategy - ss_round
    return (
        float(ss_round / ss_total),
        float(ss_strategy / ss_total),
        float(ss_resid / ss_total),
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    VIS_DIR.mkdir(parents=True, exist_ok=True)

    metrics_rows = []
    fig, axes = plt.subplots(2, 3, figsize=(18, 10), sharex="col")

    for col_idx, subject in enumerate(SUBJECTS):
        mat = build_matrix(subject)
        round_mean = mat.mean(axis=0)
        round_std = mat.std(axis=0, ddof=0)
        n_low = (mat <= 0.5).sum(axis=0)
        n_high = (mat >= 0.8).sum(axis=0)
        consensus_low = n_low >= 4
        consensus_high = n_high >= 4

        mean_corr = pairwise_corr_mean(mat)
        round_eta2, strategy_eta2, residual_eta2 = variance_decomposition(mat)
        metrics_rows.append(
            {
                "subject": subject,
                "n_strategies": len(mat.index),
                "avg_pairwise_round_corr": round(mean_corr, 4),
                "round_effect_eta2": round(round_eta2, 4),
                "strategy_effect_eta2": round(strategy_eta2, 4),
                "residual_eta2": round(residual_eta2, 4),
                "mean_between_strategy_std": round(float(round_std.mean()), 4),
                "median_between_strategy_std": round(float(round_std.median()), 4),
                "consensus_low_rounds_ge4_count": int(consensus_low.sum()),
                "consensus_high_rounds_ge4_count": int(consensus_high.sum()),
                "top10_low_recurrence_ge4_count": low_round_recurrence(mat, k=10, threshold_count=4),
            }
        )

        heat_ax = axes[0, col_idx]
        im = heat_ax.imshow(
            mat.values,
            aspect="auto",
            cmap="viridis",
            vmin=0.2,
            vmax=1.0,
            interpolation="nearest",
        )
        heat_ax.set_title(
            f"S{subject} | avg corr={mean_corr:.3f} | round eta²={round_eta2:.3f}"
        )
        heat_ax.set_yticks(np.arange(len(STRATEGY_ORDER)))
        heat_ax.set_yticklabels([STRATEGY_LABELS[s] for s in STRATEGY_ORDER], fontsize=9)
        round_ticks = np.arange(0, 69, 5)
        heat_ax.set_xticks(round_ticks)
        heat_ax.set_xticklabels(round_ticks + 1)
        for round_idx in np.where(consensus_low.values)[0]:
            heat_ax.axvspan(round_idx - 0.5, round_idx + 0.5, color="red", alpha=0.10)
        for round_idx in np.where(consensus_high.values)[0]:
            heat_ax.axvspan(round_idx - 0.5, round_idx + 0.5, color="lime", alpha=0.07)

        line_ax = axes[1, col_idx]
        xs = round_mean.index.values
        line_ax.plot(xs, round_mean.values, color="black", linewidth=2, label="Mean across strategies")
        line_ax.fill_between(
            xs,
            (round_mean - round_std).values,
            (round_mean + round_std).values,
            color="gray",
            alpha=0.2,
            label="±1 std across strategies",
        )
        line_ax.scatter(
            xs[consensus_low.values],
            [0.24] * int(consensus_low.sum()),
            color="red",
            s=24,
            label="Consensus low (>=4 strategies <=0.5)",
            zorder=3,
        )
        line_ax.scatter(
            xs[consensus_high.values],
            [0.28] * int(consensus_high.sum()),
            color="green",
            s=24,
            label="Consensus high (>=4 strategies >=0.8)",
            zorder=3,
        )
        line_ax.set_ylim(0.2, 1.02)
        line_ax.set_title(
            f"S{subject} | mean std={round_std.mean():.3f} | low consensus={int(consensus_low.sum())}"
        )
        line_ax.set_xlabel("Round")
        line_ax.set_ylabel("Accuracy")
        line_ax.grid(alpha=0.2)
        if col_idx == 2:
            line_ax.legend(frameon=False, fontsize=8, loc="lower right")

    cbar = fig.colorbar(im, ax=axes[0, :], fraction=0.025, pad=0.02)
    cbar.set_label("Round accuracy")
    fig.suptitle(
        "Stage1 Round/Trial Dependency Analysis (Seed42): vertical stripes imply round-driven difficulty",
        fontsize=16,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])

    plot_path = VIS_DIR / "stage1_round_dependency_seed42.png"
    fig.savefig(plot_path, dpi=160)
    plt.close(fig)

    metrics = pd.DataFrame(metrics_rows)
    csv_path = OUT_DIR / "Stage1_Round_Dependency_Indicators_seed42.csv"
    metrics.to_csv(csv_path, index=False)

    md_lines = [
        "# Stage1 Round Dependency Indicators (Seed42)",
        "",
        "建议用于指示“准确率是否强依赖具体时间/试次轮次”的几个量化指标：",
        "- `avg_pairwise_round_corr`：不同策略逐轮准确率序列的平均相关性。越高，说明同一轮次高低更同步。",
        "- `round_effect_eta2`：轮次主效应解释的总方差比例。越高，说明“哪一轮”本身比“哪种方法”更决定结果。",
        "- `mean_between_strategy_std`：同一轮跨策略标准差的平均值。越低，说明方法间差异小、轮次共同起伏更强。",
        "- `consensus_low_rounds_ge4_count`：至少 4 条策略同时 <=0.5 的轮次数。越多，说明存在共同低谷。",
        "- `top10_low_recurrence_ge4_count`：出现在至少 4 条策略前 10 个最低轮次中的轮次数。越多，说明“难轮次”在不同方法间可重现。",
        "",
        metrics.to_markdown(index=False),
    ]
    md_path = OUT_DIR / "Stage1_Round_Dependency_Indicators_seed42.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print("Wrote:", plot_path)
    print("Wrote:", csv_path)
    print("Wrote:", md_path)


if __name__ == "__main__":
    main()
