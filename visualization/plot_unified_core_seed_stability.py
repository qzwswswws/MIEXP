from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
OUT_ROOT = ROOT / "online_simulation" / "unified_source_quality_core_seed42_43_44_s1_s5_s9"
FIG_DIR = ROOT / "visualization"
REPORT_DIR = ROOT / "00_AI_Management" / "Output_Drafts"

INPUTS = [
    {
        "summary": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed42_s1_s5_s9"
        / "unified_source_quality_summary_seed42_s1_5_9.csv",
        "transition": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed42_s1_s5_s9"
        / "unified_source_quality_transition_counts_seed42_s1_5_9.csv",
        "hce": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed42_s1_s5_s9"
        / "unified_source_quality_hce_seed42_s1_5_9.csv",
    },
    {
        "summary": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed43_44_s1_s5_s9_core"
        / "unified_source_quality_summary_seed43_44_s1_5_9.csv",
        "transition": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed43_44_s1_s5_s9_core"
        / "unified_source_quality_transition_counts_seed43_44_s1_5_9.csv",
        "hce": ROOT
        / "online_simulation"
        / "unified_source_quality_controls_seed43_44_s1_s5_s9_core"
        / "unified_source_quality_hce_seed43_44_s1_5_9.csv",
    },
]

VARIANTS = ["unweighted", "classic_weighted", "random_weighted", "loss_drop_protected"]
LABELS = {
    "unweighted": "unweighted",
    "classic_weighted": "classic weighted",
    "random_weighted": "random weighted",
    "loss_drop_protected": "loss-drop protected",
}
COLORS = {
    "unweighted": "#7F7F7F",
    "classic_weighted": "#1B9E77",
    "random_weighted": "#7570B3",
    "loss_drop_protected": "#E7298A",
}

OUT_SUMMARY = OUT_ROOT / "unified_core_summary_seed42_43_44_s1_5_9.csv"
OUT_PIVOT = OUT_ROOT / "unified_core_accuracy_pivot_seed42_43_44_s1_5_9.csv"
OUT_DELTA = OUT_ROOT / "unified_core_delta_vs_unweighted_seed42_43_44_s1_5_9.csv"
OUT_TRANSITION = OUT_ROOT / "unified_core_transition_counts_seed42_43_44_s1_5_9.csv"
OUT_HCE = OUT_ROOT / "unified_core_hce_seed42_43_44_s1_5_9.csv"
OUT_PLOT = FIG_DIR / "unified_core_seed_stability_seed42_43_44_s1_5_9.png"
OUT_REPORT = REPORT_DIR / "Unified_Core_Seed_Stability_seed42_43_44_s1_5_9.md"


def load_all(key: str) -> pd.DataFrame:
    frames = []
    for item in INPUTS:
        df = pd.read_csv(item[key])
        frames.append(df[df["variant"].isin(VARIANTS)].copy())
    return pd.concat(frames, ignore_index=True)


def write_report(summary: pd.DataFrame, pivot: pd.DataFrame, delta: pd.DataFrame, transition: pd.DataFrame, hce: pd.DataFrame):
    mean_acc = (
        pivot[VARIANTS]
        .agg(["mean", "std", "min", "max"])
        .T.reset_index()
        .rename(columns={"index": "variant"})
    )
    mean_delta = (
        delta[VARIANTS]
        .agg(["mean", "std", "min", "max"])
        .T.reset_index()
        .rename(columns={"index": "variant"})
    )
    win_rows = []
    for variant in VARIANTS:
        if variant == "unweighted":
            continue
        win_rows.append(
            {
                "variant": variant,
                "win_vs_unweighted": int((delta[variant] > 0).sum()),
                "tie_vs_unweighted": int((delta[variant] == 0).sum()),
                "loss_vs_unweighted": int((delta[variant] < 0).sum()),
            }
        )
    win_df = pd.DataFrame(win_rows)
    trans_agg = (
        transition.groupby("variant", sort=False)
        .agg(
            n_pairs=("target_subject", "size"),
            total_wrong_to_right=("wrong_to_right", "sum"),
            total_right_to_wrong=("right_to_wrong", "sum"),
            total_net_gain=("net_gain", "sum"),
        )
        .reset_index()
    )
    hce_pivot = hce.pivot_table(index=["seed", "target_subject"], columns="variant", values="high_conf_error_rate", aggfunc="first")
    hce_delta = hce_pivot.sub(hce_pivot["unweighted"], axis=0)
    hce_mean = (
        hce_pivot[VARIANTS]
        .agg(["mean", "std"])
        .T.reset_index()
        .rename(columns={"index": "variant", "mean": "mean_hce", "std": "std_hce"})
    )
    hce_mean["mean_hce_delta_vs_unweighted"] = [float(hce_delta[v].mean()) for v in hce_mean["variant"]]

    lines = [
        "# Unified Core Seed Stability",
        "",
        "This report combines the common four variants across seed42, seed43, and seed44.",
        "",
        "- Targets: `S1,S5,S9`",
        "- Seeds: `42,43,44`",
        "- Protocol: `ConformerB2`, LOSO source training, full target-E evaluation, 15 epochs",
        "- Included variants: `unweighted`, `classic_weighted`, `random_weighted`, `loss_drop_protected`",
        "- Note: `pattern_helpful` is excluded here because seed43/44 source-CV triggered CUDA CUBLAS failures; it should be rerun separately if needed.",
        "",
        "## Mean Accuracy",
        "",
        mean_acc.to_string(index=False),
        "",
        "## Mean Delta vs Unweighted",
        "",
        mean_delta.to_string(index=False),
        "",
        "## Win Counts vs Unweighted",
        "",
        win_df.to_string(index=False),
        "",
        "## Per Seed x Target Accuracy",
        "",
        pivot.reset_index().to_string(index=False),
        "",
        "## Per Seed x Target Delta",
        "",
        delta.reset_index().to_string(index=False),
        "",
        "## Transition Counts vs Unweighted",
        "",
        trans_agg.to_string(index=False),
        "",
        "## High-confidence Error",
        "",
        hce_mean.to_string(index=False),
        "",
        "## Preliminary Interpretation",
        "",
        "- `random_weighted` is the most stable positive control in this run: it beats `unweighted` in 8 of 9 seed-target pairs and has mean delta around +1.0 percentage point.",
        "- `classic_weighted` is not stable: it wins in 4 pairs and loses in 5, with mean delta around -1.5 percentage points.",
        "- `loss_drop_protected` is safer than `classic_weighted` in some targets but remains near neutral overall.",
        "- The next decisive check is multiple random resampling under the same downweight ratio, because the current `random_weighted` still uses one random draw per seed.",
        "",
        "## Artifacts",
        "",
        f"- Summary CSV: `{OUT_SUMMARY}`",
        f"- Accuracy pivot CSV: `{OUT_PIVOT}`",
        f"- Delta CSV: `{OUT_DELTA}`",
        f"- Transition CSV: `{OUT_TRANSITION}`",
        f"- HCE CSV: `{OUT_HCE}`",
        f"- Plot: `{OUT_PLOT}`",
    ]
    OUT_REPORT.write_text("\n".join(lines), encoding="utf-8")


def plot_summary(pivot: pd.DataFrame, delta: pd.DataFrame):
    fig, axes = plt.subplots(2, 1, figsize=(12.5, 8.0), gridspec_kw={"height_ratios": [1.2, 1.0]})
    fig.patch.set_facecolor("#F7F4EE")
    for ax in axes:
        ax.set_facecolor("#FFFDF8")

    means = pivot[VARIANTS].mean(axis=0)
    stds = pivot[VARIANTS].std(axis=0)
    x = np.arange(len(VARIANTS))
    axes[0].bar(x, means, yerr=stds, capsize=4, color=[COLORS[v] for v in VARIANTS], alpha=0.9)
    for i, variant in enumerate(VARIANTS):
        vals = pivot[variant].to_numpy(dtype=float)
        jitter = np.linspace(-0.12, 0.12, len(vals))
        axes[0].scatter(np.full(len(vals), i) + jitter, vals, color="#222222", s=20, zorder=3, alpha=0.72)
        axes[0].text(i, means[variant] + 0.025, f"{means[variant]:.3f}", ha="center", fontsize=9)
    axes[0].axhline(0.5, color="#777777", ls=":", lw=1)
    axes[0].set_ylim(0.55, 0.88)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([LABELS[v] for v in VARIANTS], rotation=10, ha="right")
    axes[0].set_ylabel("full target-E accuracy")
    axes[0].set_title("Unified core controls across seed42/43/44 and S1/S5/S9")
    axes[0].grid(axis="y", alpha=0.25)

    delta_variants = [v for v in VARIANTS if v != "unweighted"]
    delta_means = delta[delta_variants].mean(axis=0)
    dx = np.arange(len(delta_variants))
    axes[1].bar(dx, delta_means, color=[COLORS[v] for v in delta_variants], alpha=0.88)
    for i, variant in enumerate(delta_variants):
        vals = delta[variant].to_numpy(dtype=float)
        jitter = np.linspace(-0.12, 0.12, len(vals))
        axes[1].scatter(np.full(len(vals), i) + jitter, vals, color="#222222", s=20, zorder=3, alpha=0.72)
        axes[1].text(i, delta_means[variant] + (0.004 if delta_means[variant] >= 0 else -0.006), f"{delta_means[variant]:+.3f}", ha="center", fontsize=9)
    axes[1].axhline(0, color="#333333", lw=1)
    axes[1].set_xticks(dx)
    axes[1].set_xticklabels([LABELS[v] for v in delta_variants], rotation=10, ha="right")
    axes[1].set_ylabel("delta vs unweighted")
    axes[1].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    OUT_PLOT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PLOT, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    summary = load_all("summary")
    transition = load_all("transition")
    hce = load_all("hce")

    pivot = summary.pivot_table(index=["seed", "target_subject"], columns="variant", values="test_acc", aggfunc="first")
    pivot = pivot.reindex(columns=VARIANTS)
    delta = pivot.sub(pivot["unweighted"], axis=0)

    summary.to_csv(OUT_SUMMARY, index=False)
    pivot.to_csv(OUT_PIVOT)
    delta.to_csv(OUT_DELTA)
    transition.to_csv(OUT_TRANSITION, index=False)
    hce.to_csv(OUT_HCE, index=False)
    plot_summary(pivot, delta)
    write_report(summary, pivot, delta, transition, hce)

    print(pivot.to_string())
    print("\nMean delta vs unweighted:")
    print(delta.agg(["mean", "std"]).T.to_string())
    print(f"REPORT: {OUT_REPORT}")
    print(f"PLOT: {OUT_PLOT}")


if __name__ == "__main__":
    main()
