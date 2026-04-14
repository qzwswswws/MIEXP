import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
sys.path.append(str(SCRIPT_DIR))

from pilot_filtered_loso_from_classical_consensus import (  # noqa: E402
    DATA_ROOT_2B,
    evaluate_csp_lda,
    evaluate_diag_lda,
    evaluate_mdm,
    load_subject_files,
)
from pilot_weighted_loso_from_classical_consensus import BASE_WEIGHT_MAP  # noqa: E402


DEFAULT_RUN_DIR = ROOT / "online_simulation" / "stage1_source_weight_bridge" / "seed42_s1_s5_s9_main"
DEFAULT_DETAIL_CSV = DEFAULT_RUN_DIR / "source_weight_static_loso_targetE_trial_detail.csv"
DEFAULT_OUT_PREFIX = "source_weight_static_loso_targetE_change_vs_probe_flags"


def score_target_eval_trials(target_subject: int, downweight_frac: float, bad_threshold: int):
    subject_cache = {subject: load_subject_files(subject, DATA_ROOT_2B) for subject in range(1, 10)}
    source_subjects = [s for s in range(1, 10) if s != target_subject]
    train_rows = []
    for src_subject in source_subjects:
        train_rows.extend(subject_cache[src_subject][0])

    eval_rows = subject_cache[target_subject][1]
    x_train = np.stack([row["x2d"] for row in train_rows], axis=0)
    y_train = np.asarray([row["label"] for row in train_rows], dtype=np.int64)
    x_eval = np.stack([row["x2d"] for row in eval_rows], axis=0)
    y_eval = np.asarray([row["label"] for row in eval_rows], dtype=np.int64)

    pred_csp, conf_csp = evaluate_csp_lda(x_train, y_train, x_eval)
    pred_mdm, conf_mdm = evaluate_mdm(x_train, y_train, x_eval)
    pred_diag, conf_diag = evaluate_diag_lda(x_train, y_train, x_eval)

    conf_csp_rank = pd.Series(conf_csp).rank(pct=True).to_numpy()
    conf_mdm_rank = pd.Series(conf_mdm).rank(pct=True).to_numpy()
    conf_diag_rank = pd.Series(conf_diag).rank(pct=True).to_numpy()

    rows = []
    for idx, row in enumerate(eval_rows):
        correct_csp = int(pred_csp[idx] == y_eval[idx])
        correct_mdm = int(pred_mdm[idx] == y_eval[idx])
        correct_diag = int(pred_diag[idx] == y_eval[idx])
        correct_rate = (correct_csp + correct_mdm + correct_diag) / 3.0
        mean_conf_rank = float(np.mean([conf_csp_rank[idx], conf_mdm_rank[idx], conf_diag_rank[idx]]))
        quality_score = 0.7 * correct_rate + 0.3 * mean_conf_rank
        n_wrong = 3 - (correct_csp + correct_mdm + correct_diag)
        trial_idx = idx + 1
        rows.append(
            {
                "target_subject": target_subject,
                "trial_idx": trial_idx,
                "round": (trial_idx - 1) // 10 + 1,
                "position_in_round": (trial_idx - 1) % 10 + 1,
                "file": row["file"],
                "local_trial_idx": int(row["local_trial_idx"]),
                "label": int(row["label"]),
                "probe_pred_csp": int(pred_csp[idx]),
                "probe_pred_mdm": int(pred_mdm[idx]),
                "probe_pred_diag": int(pred_diag[idx]),
                "probe_correct_csp": correct_csp,
                "probe_correct_mdm": correct_mdm,
                "probe_correct_diag": correct_diag,
                "probe_n_wrong_methods": int(n_wrong),
                "probe_quality_score": quality_score,
                "probe_filter_bad": int(n_wrong >= bad_threshold),
            }
        )

    probe_df = pd.DataFrame(rows)
    probe_df["probe_base_weight"] = probe_df["probe_n_wrong_methods"].map(BASE_WEIGHT_MAP).astype(float)
    probe_df["probe_quality_rank_pct"] = (
        probe_df.groupby(["target_subject", "label"])["probe_quality_score"]
        .rank(method="first", pct=True, ascending=True)
        .astype(float)
    )
    probe_df["probe_bottom_frac"] = (probe_df["probe_quality_rank_pct"] <= downweight_frac).astype(int)
    probe_df["probe_sample_weight"] = np.where(
        probe_df["probe_bottom_frac"] == 1,
        probe_df["probe_base_weight"],
        1.0,
    )
    probe_df["probe_weighted_down"] = (probe_df["probe_sample_weight"] < 1.0).astype(int)
    return probe_df


def build_overlay(static_detail_csv: Path, subjects, downweight_frac: float, bad_threshold: int):
    static_df = pd.read_csv(static_detail_csv)
    static_df = static_df[static_df["target_subject"].isin(subjects)].copy()
    probe_frames = [
        score_target_eval_trials(subject, downweight_frac=downweight_frac, bad_threshold=bad_threshold)
        for subject in subjects
    ]
    probe_df = pd.concat(probe_frames, ignore_index=True)
    key_cols = ["target_subject", "trial_idx", "file", "local_trial_idx", "label"]
    merged = static_df.merge(probe_df, on=key_cols, how="left", validate="one_to_one")
    return merged


def summarize(merged: pd.DataFrame):
    rows = []
    for subject, group in merged.groupby("target_subject", sort=True):
        changed = group[group["transition"].isin(["wrong_to_right", "right_to_wrong"])]
        w2r = group[group["transition"] == "wrong_to_right"]
        r2w = group[group["transition"] == "right_to_wrong"]
        rows.append(
            {
                "target_subject": subject,
                "n_trials": len(group),
                "unweighted_acc": float(group["unweighted_correct"].mean()),
                "weighted_acc": float(group["weighted_correct"].mean()),
                "delta_acc": float(group["weighted_correct"].mean() - group["unweighted_correct"].mean()),
                "probe_filter_bad": int(group["probe_filter_bad"].sum()),
                "probe_weighted_down": int(group["probe_weighted_down"].sum()),
                "wrong_to_right": len(w2r),
                "right_to_wrong": len(r2w),
                "changed_any": len(changed),
                "w2r_in_filter_bad": int(w2r["probe_filter_bad"].sum()),
                "r2w_in_filter_bad": int(r2w["probe_filter_bad"].sum()),
                "w2r_in_weighted_down": int(w2r["probe_weighted_down"].sum()),
                "r2w_in_weighted_down": int(r2w["probe_weighted_down"].sum()),
                "changed_in_filter_bad": int(changed["probe_filter_bad"].sum()),
                "changed_in_weighted_down": int(changed["probe_weighted_down"].sum()),
            }
        )
    summary = pd.DataFrame(rows)
    for col in ["w2r", "r2w", "changed"]:
        pass
    summary["w2r_filter_recall"] = summary["w2r_in_filter_bad"] / summary["wrong_to_right"].replace(0, np.nan)
    summary["r2w_filter_recall"] = summary["r2w_in_filter_bad"] / summary["right_to_wrong"].replace(0, np.nan)
    summary["w2r_weighted_recall"] = summary["w2r_in_weighted_down"] / summary["wrong_to_right"].replace(0, np.nan)
    summary["r2w_weighted_recall"] = summary["r2w_in_weighted_down"] / summary["right_to_wrong"].replace(0, np.nan)
    return summary


def plot_overlay(merged: pd.DataFrame, summary: pd.DataFrame, out_png: Path):
    subjects = sorted(merged["target_subject"].unique())
    fig, axes = plt.subplots(len(subjects), 1, figsize=(15, 7.8), sharex=True)
    if len(subjects) == 1:
        axes = [axes]
    fig.patch.set_facecolor("#F7F4EE")

    y_levels = {
        "filter_bad": 0.15,
        "weighted_down": 0.35,
        "wrong_to_right": 0.70,
        "right_to_wrong": 0.92,
    }
    y_labels = ["filter bad", "weighted down", "wrong -> right", "right -> wrong"]
    y_ticks = [y_levels[k] for k in ["filter_bad", "weighted_down", "wrong_to_right", "right_to_wrong"]]

    for ax, subject in zip(axes, subjects):
        ax.set_facecolor("#FFFDF8")
        group = merged[merged["target_subject"] == subject].sort_values("trial_idx")
        sum_row = summary[summary["target_subject"] == subject].iloc[0]

        filter_idx = group.loc[group["probe_filter_bad"] == 1, "trial_idx"].to_numpy()
        weighted_idx = group.loc[group["probe_weighted_down"] == 1, "trial_idx"].to_numpy()
        w2r = group[group["transition"] == "wrong_to_right"]
        r2w = group[group["transition"] == "right_to_wrong"]

        ax.scatter(filter_idx, np.full(len(filter_idx), y_levels["filter_bad"]), marker="|", s=95, color="#B07D2C", alpha=0.45, label="probe filter bad")
        ax.scatter(weighted_idx, np.full(len(weighted_idx), y_levels["weighted_down"]), marker="|", s=95, color="#1B9E77", alpha=0.78, label="probe weighted-down")
        ax.scatter(w2r["trial_idx"], np.full(len(w2r), y_levels["wrong_to_right"]), marker="^", s=72, color="#2E7D32", edgecolor="white", linewidth=0.6, label="wrong -> right")
        ax.scatter(r2w["trial_idx"], np.full(len(r2w), y_levels["right_to_wrong"]), marker="v", s=72, color="#C62828", edgecolor="white", linewidth=0.6, label="right -> wrong")

        for x in range(10, int(group["trial_idx"].max()) + 1, 10):
            ax.axvline(x + 0.5, color="#E7DFD1", lw=0.45, alpha=0.5)

        ax.set_yticks(y_ticks)
        ax.set_yticklabels(y_labels)
        ax.set_ylim(0.02, 1.05)
        ax.set_xlim(1, int(group["trial_idx"].max()))
        ax.grid(axis="x", alpha=0.08)
        ax.grid(axis="y", alpha=0.18)
        ax.set_ylabel(f"Sub{subject}", fontsize=11, fontweight="bold")
        ax.set_title(
            f"Sub{subject}: acc {sum_row['unweighted_acc']:.3f} -> {sum_row['weighted_acc']:.3f} "
            f"({sum_row['delta_acc']:+.3f}); "
            f"W->R {int(sum_row['wrong_to_right'])}, R->W {int(sum_row['right_to_wrong'])}; "
            f"filter overlaps {int(sum_row['changed_in_filter_bad'])}/{int(sum_row['changed_any'])}, "
            f"weighted-down overlaps {int(sum_row['changed_in_weighted_down'])}/{int(sum_row['changed_any'])}",
            fontsize=10.2,
            loc="left",
        )

    axes[-1].set_xlabel("Target E trial index")
    handles, labels = axes[0].get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    fig.legend(by_label.values(), by_label.keys(), loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.035))
    fig.suptitle(
        "Static LOSO changed trials vs analysis-only classical probe flags",
        fontsize=15,
        fontweight="bold",
        y=1.08,
    )
    fig.text(
        0.5,
        1.045,
        "Probe flags on target E are for post-hoc interpretation only; they must not be used to train/filter target test data.",
        ha="center",
        fontsize=10,
        color="#5F574E",
    )
    fig.tight_layout(rect=(0.02, 0.02, 0.98, 0.98))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=240, bbox_inches="tight")
    plt.close(fig)


def write_report(summary: pd.DataFrame, merged_csv: Path, summary_csv: Path, out_png: Path, md_path: Path):
    lines = [
        "# Static LOSO Changed Trials vs Classical Probe Flags",
        "",
        "This is a post-hoc diagnostic plot. The filter/weighting flags are computed on target E with labels only to inspect whether changed predictions coincide with trial-level difficulty markers. It is not a valid training-time filtering rule for target test data.",
        "",
        "## Summary",
        "",
        summary.to_string(index=False),
        "",
        "## Artifacts",
        "",
        f"- Merged detail CSV: `{merged_csv}`",
        f"- Overlap summary CSV: `{summary_csv}`",
        f"- Overlay plot: `{out_png}`",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Overlay static LOSO prediction changes with classical-probe filter/weight flags.")
    parser.add_argument("--static_detail_csv", type=str, default=str(DEFAULT_DETAIL_CSV))
    parser.add_argument("--run_dir", type=str, default=str(DEFAULT_RUN_DIR))
    parser.add_argument("--subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--bad_threshold", type=int, default=2)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--output_prefix", type=str, default=DEFAULT_OUT_PREFIX)
    return parser.parse_args()


def main():
    args = parse_args()
    run_dir = Path(args.run_dir)
    merged = build_overlay(
        Path(args.static_detail_csv),
        subjects=args.subjects,
        downweight_frac=args.downweight_frac,
        bad_threshold=args.bad_threshold,
    )
    summary = summarize(merged)

    merged_csv = run_dir / f"{args.output_prefix}_merged_detail.csv"
    summary_csv = run_dir / f"{args.output_prefix}_overlap_summary.csv"
    out_png = ROOT / "visualization" / f"{args.output_prefix}_s1_s5_s9_seed42.png"
    md_path = run_dir / f"{args.output_prefix}_summary.md"

    merged.to_csv(merged_csv, index=False)
    summary.to_csv(summary_csv, index=False)
    plot_overlay(merged, summary, out_png)
    write_report(summary, merged_csv, summary_csv, out_png, md_path)

    print(summary.to_string(index=False))
    print(f"MERGED_CSV: {merged_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"PLOT_PNG: {out_png}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
