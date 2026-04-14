from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
STAGE1_REFIT = ROOT / "online_simulation" / "stage1_refit_seed42"
STAGE1_3FACTOR = ROOT / "online_simulation" / "stage1_3factor_seed42"
EEGNET_STAGE1 = ROOT / "online_simulation" / "eegnet_stage1_seed42"
OUT_PNG = (
    ROOT
    / "visualization"
    / "stage1_3factor_noea_vs_unweighted_with_eegnet_seed42.png"
)


def load_subject_rounds(subject: int) -> pd.DataFrame:
    unweighted = pd.read_csv(
        STAGE1_REFIT / f"sub{subject}" / f"sub{subject}_stage1_rounds.csv"
    )
    unweighted = unweighted[
        unweighted["strategy"] == "pretrained_upper_refit_no_ea"
    ][["round", "test_acc"]].rename(columns={"test_acc": "unweighted"})

    weighted = pd.read_csv(
        STAGE1_3FACTOR / f"sub{subject}" / f"sub{subject}_stage1_rounds.csv"
    )
    weighted = weighted[
        weighted["strategy"] == "pretrained_upper_refit_no_ea_3factor"
    ][["round", "test_acc"]].rename(columns={"test_acc": "three_factor"})

    eegnet = pd.read_csv(
        EEGNET_STAGE1 / f"sub{subject}" / f"sub{subject}_eegnet_stage1_rounds.csv"
    )[["round", "test_acc"]].rename(columns={"test_acc": "eegnet_no_update"})

    return unweighted.merge(weighted, on="round").merge(eegnet, on="round")


def load_subject_metrics(subject: int) -> dict:
    unweighted = pd.read_csv(
        STAGE1_REFIT / f"sub{subject}" / f"sub{subject}_stage1_summary.csv"
    )
    unweighted = unweighted[
        unweighted["strategy"] == "pretrained_upper_refit_no_ea"
    ].iloc[0]

    weighted = pd.read_csv(
        STAGE1_3FACTOR / f"sub{subject}" / f"sub{subject}_stage1_summary.csv"
    )
    weighted = weighted[
        weighted["strategy"] == "pretrained_upper_refit_no_ea_3factor"
    ].iloc[0]

    eegnet = pd.read_csv(
        EEGNET_STAGE1 / f"sub{subject}" / f"sub{subject}_eegnet_stage1_summary.csv"
    ).iloc[0]

    return {
        "unweighted": unweighted,
        "three_factor": weighted,
        "eegnet_no_update": eegnet,
    }


def main() -> None:
    subjects = [1, 5, 9]
    colors = {
        "unweighted": "#a24ac3",
        "three_factor": "#22aa77",
        "eegnet_no_update": "#ff8c1a",
    }
    labels = {
        "unweighted": "Unweighted upper refit",
        "three_factor": "3-factor upper refit",
        "eegnet_no_update": "EEGNet no-update",
    }

    fig, axes = plt.subplots(2, 3, figsize=(18, 9))

    for idx, subject in enumerate(subjects):
        rounds = load_subject_rounds(subject)
        ax = axes[0, idx]
        for key in ["unweighted", "three_factor", "eegnet_no_update"]:
            ax.plot(
                rounds["round"],
                rounds[key].rolling(5, min_periods=1).mean(),
                color=colors[key],
                linewidth=2,
                label=labels[key],
            )
            ax.plot(
                rounds["round"],
                rounds[key],
                color=colors[key],
                linewidth=1.5,
                alpha=0.35,
                linestyle="--",
            )
        ax.set_title(f"S{subject}")
        ax.set_ylabel("Round acc")
        ax.set_ylim(0.2, 1.02)
        ax.grid(alpha=0.2)
        if idx == 2:
            ax.legend(frameon=False, loc="lower left")

    metric_specs = [
        ("aulc20", "AULC20"),
        ("mean_raw_acc", "Mean Raw"),
        ("instability_6_20", "Instability 6-20"),
    ]
    x = range(len(subjects))
    width = 0.24

    for idx, (metric_key, title) in enumerate(metric_specs):
        ax = axes[1, idx]
        metrics_by_sub = {subject: load_subject_metrics(subject) for subject in subjects}
        for offset, key in zip(
            [-width, 0.0, width],
            ["unweighted", "three_factor", "eegnet_no_update"],
        ):
            vals = [metrics_by_sub[sub][key][metric_key] for sub in subjects]
            ax.bar(
                [i + offset for i in x],
                vals,
                width=width,
                color=colors[key],
                alpha=0.9,
                label=labels[key],
            )
        ax.set_title(title)
        ax.set_xticks(list(x))
        ax.set_xticklabels([f"S{sub}" for sub in subjects])
        ax.grid(axis="y", alpha=0.2)
        if idx == 0:
            ax.legend(frameon=False)

    fig.suptitle(
        "Stage-1 Interim: Unweighted Upper Refit vs 3-Factor Upper Refit (No EA) + EEGNet No-Update",
        fontsize=18,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT_PNG, dpi=160)
    print(f"Wrote: {OUT_PNG}")


if __name__ == "__main__":
    main()
