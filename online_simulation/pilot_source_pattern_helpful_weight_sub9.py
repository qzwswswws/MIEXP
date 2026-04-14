import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pilot_filtered_loso_from_classical_consensus import (
    DATA_ROOT_2B,
    ConformerB2,
    evaluate_csp_lda,
    evaluate_diag_lda,
    evaluate_mdm,
    load_subject_files,
    set_seed,
)
from pilot_weighted_loso_from_classical_consensus import BASE_WEIGHT_MAP, train_and_predict_nn


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")


def rows_to_x4d_y(rows):
    x = np.stack([row["x4d"] for row in rows], axis=0)
    y = np.asarray([row["label"] for row in rows], dtype=np.int64)
    return x, y


def rows_to_x2d_y(rows):
    x = np.stack([row["x2d"] for row in rows], axis=0)
    y = np.asarray([row["label"] for row in rows], dtype=np.int64)
    return x, y


def evaluate_classical_probe(train_rows, eval_rows):
    x_train, y_train = rows_to_x2d_y(train_rows)
    x_eval, y_eval = rows_to_x2d_y(eval_rows)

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
        n_wrong = 3 - (correct_csp + correct_mdm + correct_diag)
        correct_rate = (correct_csp + correct_mdm + correct_diag) / 3.0
        mean_conf_rank = float(np.mean([conf_csp_rank[idx], conf_mdm_rank[idx], conf_diag_rank[idx]]))
        quality_score = 0.7 * correct_rate + 0.3 * mean_conf_rank
        rows.append(
            {
                "subject": int(row["subject"]),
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
                "probe_quality_score": float(quality_score),
            }
        )
    return pd.DataFrame(rows)


def build_weight_table_from_scores(score_df: pd.DataFrame, downweight_frac: float):
    df = score_df.copy()
    df["base_weight"] = df["probe_n_wrong_methods"].map(BASE_WEIGHT_MAP).astype(float)
    df["quality_rank_pct"] = (
        df.groupby(["subject", "label"])["probe_quality_score"]
        .rank(method="first", pct=True, ascending=True)
        .astype(float)
    )
    df["is_bottom_frac"] = (df["quality_rank_pct"] <= downweight_frac).astype(int)
    df["sample_weight"] = np.where(df["is_bottom_frac"] == 1, df["base_weight"], 1.0)
    df["classic_pattern"] = (df["probe_n_wrong_methods"] <= 1).astype(int)
    return df


def key_for_row(row):
    return (int(row["subject"]), row["file"], int(row["local_trial_idx"]))


def weight_array_for_rows(rows, weight_df: pd.DataFrame, weight_col: str):
    lookup = {
        (int(row["subject"]), row["file"], int(row["local_trial_idx"])): float(row[weight_col])
        for _, row in weight_df.iterrows()
    }
    return np.asarray([lookup.get(key_for_row(row), 1.0) for row in rows], dtype=np.float32)


def source_internal_conformer_effects(subject_cache, source_subjects, downweight_frac, seed, cv_epochs):
    effect_frames = []

    for eval_subject in source_subjects:
        eval_rows = subject_cache[eval_subject][0]
        train_subjects = [s for s in source_subjects if s != eval_subject]
        train_rows = []
        for subject in train_subjects:
            train_rows.extend(subject_cache[subject][0])

        eval_probe = evaluate_classical_probe(train_rows, eval_rows)
        eval_probe = build_weight_table_from_scores(eval_probe, downweight_frac)

        # Score training rows without using the held-out eval_subject.
        train_score_frames = []
        for score_subject in train_subjects:
            score_rows = subject_cache[score_subject][0]
            probe_train_rows = []
            for subject in train_subjects:
                if subject != score_subject:
                    probe_train_rows.extend(subject_cache[subject][0])
            train_score_frames.append(evaluate_classical_probe(probe_train_rows, score_rows))
        train_weight_df = build_weight_table_from_scores(pd.concat(train_score_frames, ignore_index=True), downweight_frac)

        x_train, y_train = rows_to_x4d_y(train_rows)
        x_eval, y_eval = rows_to_x4d_y(eval_rows)
        train_weights = weight_array_for_rows(train_rows, train_weight_df, "sample_weight")

        print(f"Source-CV eval Sub{eval_subject}: train={len(y_train)}, eval={len(y_eval)}")
        acc_unw, val_unw, pred_unw, conf_unw = train_and_predict_nn(
            lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
            2e-4,
            x_train,
            y_train,
            x_eval,
            y_eval,
            seed,
            cv_epochs,
        )
        acc_w, val_w, pred_w, conf_w = train_and_predict_nn(
            lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
            2e-4,
            x_train,
            y_train,
            x_eval,
            y_eval,
            seed,
            cv_epochs,
            sample_weights=train_weights,
        )
        print(f"  unweighted_acc={acc_unw:.4f}, classic_weighted_acc={acc_w:.4f}")

        correct_unw = (pred_unw == y_eval).astype(int)
        correct_w = (pred_w == y_eval).astype(int)
        effect = eval_probe.copy()
        effect["source_cv_eval_subject"] = eval_subject
        effect["conformer_unweighted_pred"] = pred_unw.astype(int)
        effect["conformer_classic_weighted_pred"] = pred_w.astype(int)
        effect["conformer_unweighted_correct"] = correct_unw.astype(int)
        effect["conformer_classic_weighted_correct"] = correct_w.astype(int)
        effect["conformer_unweighted_confidence"] = conf_unw.astype(float)
        effect["conformer_classic_weighted_confidence"] = conf_w.astype(float)
        effect["deep_transition"] = "same"
        effect.loc[(correct_unw == 0) & (correct_w == 1), "deep_transition"] = "wrong_to_right"
        effect.loc[(correct_unw == 1) & (correct_w == 0), "deep_transition"] = "right_to_wrong"
        effect.loc[(correct_unw == 1) & (correct_w == 1), "deep_transition"] = "same_right"
        effect.loc[(correct_unw == 0) & (correct_w == 0), "deep_transition"] = "same_wrong"
        effect["candidate_helpful_pattern"] = (
            (effect["classic_pattern"] == 1) & (effect["deep_transition"] == "wrong_to_right")
        ).astype(int)
        effect["candidate_risky_nonpattern"] = (
            (effect["classic_pattern"] == 0) & (effect["deep_transition"] == "right_to_wrong")
        ).astype(int)
        effect_frames.append(effect)

    return pd.concat(effect_frames, ignore_index=True)


def build_final_classical_scores(subject_cache, source_subjects, downweight_frac):
    score_frames = []
    for score_subject in source_subjects:
        score_rows = subject_cache[score_subject][0]
        train_rows = []
        for subject in source_subjects:
            if subject != score_subject:
                train_rows.extend(subject_cache[subject][0])
        score_frames.append(evaluate_classical_probe(train_rows, score_rows))
    return build_weight_table_from_scores(pd.concat(score_frames, ignore_index=True), downweight_frac)


def build_final_weights(final_score_df: pd.DataFrame, effect_df: pd.DataFrame, helpful_weight: float):
    final_df = final_score_df.copy()
    effect_lookup = {
        (int(row["subject"]), row["file"], int(row["local_trial_idx"])): row
        for _, row in effect_df.iterrows()
    }

    candidate_helpful = []
    candidate_risky = []
    deep_transition = []
    for _, row in final_df.iterrows():
        e = effect_lookup.get((int(row["subject"]), row["file"], int(row["local_trial_idx"])))
        if e is None:
            candidate_helpful.append(0)
            candidate_risky.append(0)
            deep_transition.append("")
        else:
            candidate_helpful.append(int(e["candidate_helpful_pattern"]))
            candidate_risky.append(int(e["candidate_risky_nonpattern"]))
            deep_transition.append(str(e["deep_transition"]))

    final_df["source_cv_deep_transition"] = deep_transition
    final_df["candidate_helpful_pattern"] = candidate_helpful
    final_df["candidate_risky_nonpattern"] = candidate_risky
    final_df["weight_unweighted"] = 1.0
    final_df["weight_classic_weighted"] = final_df["sample_weight"].astype(float)
    final_df["weight_pattern_helpful"] = final_df["weight_classic_weighted"].astype(float)
    final_df.loc[final_df["candidate_helpful_pattern"] == 1, "weight_pattern_helpful"] = helpful_weight
    return final_df


def train_final_variants(source_rows, target_rows, final_weight_df, seed, final_epochs, target_subject):
    x_train, y_train = rows_to_x4d_y(source_rows)
    x_test, y_test = rows_to_x4d_y(target_rows)
    variants = [
        ("unweighted", "weight_unweighted"),
        ("classic_weighted", "weight_classic_weighted"),
        ("pattern_helpful", "weight_pattern_helpful"),
    ]

    summary_rows = []
    detail_rows = []
    pred_by_variant = {}
    for variant, weight_col in variants:
        weights = weight_array_for_rows(source_rows, final_weight_df, weight_col)
        acc, val_acc, pred, conf = train_and_predict_nn(
            lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
            2e-4,
            x_train,
            y_train,
            x_test,
            y_test,
            seed,
            final_epochs,
            sample_weights=weights if variant != "unweighted" else None,
        )
        pred_by_variant[variant] = pred
        summary_rows.append(
            {
                "variant": variant,
                "seed": seed,
                "train_trials": len(y_train),
                "effective_weight_sum": float(weights.sum()),
                "downweighted_trials": int((weights < 1.0).sum()),
                "upweighted_trials": int((weights > 1.0).sum()),
                "best_val_acc": float(val_acc),
                "target_E_acc": float(acc),
            }
        )

        for idx, row in enumerate(target_rows, start=1):
            detail_rows.append(
                {
                    "variant": variant,
                    "seed": seed,
                    "target_subject": int(target_subject),
                    "trial_idx": idx,
                    "round": (idx - 1) // 10 + 1,
                    "position_in_round": (idx - 1) % 10 + 1,
                    "file": row["file"],
                    "local_trial_idx": int(row["local_trial_idx"]),
                    "label": int(row["label"]),
                    "pred": int(pred[idx - 1]),
                    "correct": int(pred[idx - 1] == row["label"]),
                    "confidence": float(conf[idx - 1]),
                }
            )
        print(f"Final {variant}: acc={acc:.4f}, val={val_acc:.4f}")

    detail_df = pd.DataFrame(detail_rows)
    pivot = detail_df.pivot_table(
        index=["target_subject", "trial_idx", "round", "position_in_round", "file", "local_trial_idx", "label"],
        columns="variant",
        values=["pred", "correct", "confidence"],
        aggfunc="first",
    )
    pivot.columns = [f"{a}_{b}" for a, b in pivot.columns]
    pivot = pivot.reset_index()
    for variant in ["classic_weighted", "pattern_helpful"]:
        pivot[f"transition_{variant}_vs_unweighted"] = "same"
        pivot.loc[
            (pivot["correct_unweighted"] == 0) & (pivot[f"correct_{variant}"] == 1),
            f"transition_{variant}_vs_unweighted",
        ] = "wrong_to_right"
        pivot.loc[
            (pivot["correct_unweighted"] == 1) & (pivot[f"correct_{variant}"] == 0),
            f"transition_{variant}_vs_unweighted",
        ] = "right_to_wrong"
        pivot.loc[
            (pivot["correct_unweighted"] == 1) & (pivot[f"correct_{variant}"] == 1),
            f"transition_{variant}_vs_unweighted",
        ] = "same_right"
        pivot.loc[
            (pivot["correct_unweighted"] == 0) & (pivot[f"correct_{variant}"] == 0),
            f"transition_{variant}_vs_unweighted",
        ] = "same_wrong"
    return pd.DataFrame(summary_rows), detail_df, pivot


def plot_final_summary(summary_df, out_png, target_subject):
    order = ["unweighted", "classic_weighted", "pattern_helpful"]
    colors = {"unweighted": "#7F7F7F", "classic_weighted": "#1B9E77", "pattern_helpful": "#D95F02"}
    summary_df = summary_df.set_index("variant").loc[order].reset_index()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    fig.patch.set_facecolor("#F7F4EE")
    ax.set_facecolor("#FFFDF8")
    bars = ax.bar(summary_df["variant"], summary_df["target_E_acc"], color=[colors[v] for v in summary_df["variant"]])
    for bar, val in zip(bars, summary_df["target_E_acc"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.012, f"{val:.3f}", ha="center", va="bottom", fontsize=10)
    ax.axhline(0.5, color="#777777", ls=":", lw=1)
    ax.set_ylim(0.3, 1.0)
    ax.set_ylabel(f"Static LOSO target{target_subject}-E accuracy")
    ax.set_title(f"Source weighting variants -> S{target_subject} per-trial static test")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(summary_df, final_weight_df, source_effect_df, pivot_detail, paths, args):
    source_label = ",".join(str(s) for s in args.source_subjects)
    lines = [
        f"# Source Pattern-helpful Weighting Pilot: S{source_label} -> S{args.target_subject}",
        "",
        f"No target-{args.target_subject} labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.",
        "",
        f"## Final S{args.target_subject} Static LOSO",
        "",
        summary_df.to_string(index=False),
        "",
        "## Source-side selected samples",
        "",
        f"- Source trials: `{len(final_weight_df)}`",
        f"- Classic-pattern trials (`n_wrong<=1`): `{int(final_weight_df['classic_pattern'].sum())}`",
        f"- Classic weighted-down trials: `{int((final_weight_df['weight_classic_weighted'] < 1.0).sum())}`",
        f"- Candidate helpful pattern trials: `{int(final_weight_df['candidate_helpful_pattern'].sum())}`",
        f"- Candidate risky non-pattern trials: `{int(final_weight_df['candidate_risky_nonpattern'].sum())}`",
        f"- Helpful upweight value: `{args.helpful_weight}`",
        "",
        f"## Target{args.target_subject} transition counts vs unweighted",
        "",
    ]
    for variant in ["classic_weighted", "pattern_helpful"]:
        col = f"transition_{variant}_vs_unweighted"
        counts = pivot_detail[col].value_counts().to_dict()
        lines.append(
            f"- `{variant}`: wrong->right `{counts.get('wrong_to_right', 0)}`, "
            f"right->wrong `{counts.get('right_to_wrong', 0)}`, "
            f"same_right `{counts.get('same_right', 0)}`, same_wrong `{counts.get('same_wrong', 0)}`"
        )
    lines.extend([
        "",
        "## Artifacts",
        "",
        f"- Source CV effect CSV: `{paths['source_effect_csv']}`",
        f"- Final source weights CSV: `{paths['final_weight_csv']}`",
        f"- Final summary CSV: `{paths['summary_csv']}`",
        f"- Final long detail CSV: `{paths['detail_long_csv']}`",
        f"- Final pivot detail CSV: `{paths['detail_pivot_csv']}`",
        f"- Plot: `{paths['plot_png']}`",
    ])
    paths["report_md"].write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Source-only pattern/helpful weighting pilot for static per-trial target-E tests.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--source_subjects", type=int, nargs="+", default=None)
    parser.add_argument("--target_subject", type=int, default=9)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--cv_epochs", type=int, default=4)
    parser.add_argument("--final_epochs", type=int, default=15)
    parser.add_argument("--helpful_weight", type=float, default=1.5)
    parser.add_argument(
        "--output_dir",
        type=str,
        default=str(ROOT / "online_simulation" / "source_pattern_helpful_weight_s1_s8_to_s9_seed42"),
    )
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    if args.source_subjects is None:
        args.source_subjects = [s for s in range(1, 10) if s != args.target_subject]
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    subject_cache = {subject: load_subject_files(subject, DATA_ROOT_2B) for subject in range(1, 10)}

    print("Building source-internal Conformer effects...")
    source_effect_df = source_internal_conformer_effects(
        subject_cache,
        source_subjects=args.source_subjects,
        downweight_frac=args.downweight_frac,
        seed=args.seed,
        cv_epochs=args.cv_epochs,
    )

    print("Building final source weights...")
    final_score_df = build_final_classical_scores(subject_cache, args.source_subjects, args.downweight_frac)
    final_weight_df = build_final_weights(final_score_df, source_effect_df, helpful_weight=args.helpful_weight)

    source_rows = []
    for subject in args.source_subjects:
        source_rows.extend(subject_cache[subject][0])
    target_rows = subject_cache[args.target_subject][1]

    print("Training final variants and testing target E per trial...")
    summary_df, detail_long_df, detail_pivot_df = train_final_variants(
        source_rows,
        target_rows,
        final_weight_df,
        seed=args.seed,
        final_epochs=args.final_epochs,
        target_subject=args.target_subject,
    )

    source_tag = "_".join(str(s) for s in args.source_subjects)
    run_tag = f"s{source_tag}_to_s{args.target_subject}_seed{args.seed}"
    paths = {
        "source_effect_csv": output_dir / "source_cv_conformer_effects.csv",
        "final_weight_csv": output_dir / "final_source_trial_weights.csv",
        "summary_csv": output_dir / f"target{args.target_subject}_static_loso_summary.csv",
        "detail_long_csv": output_dir / f"target{args.target_subject}_static_loso_trial_detail_long.csv",
        "detail_pivot_csv": output_dir / f"target{args.target_subject}_static_loso_trial_detail_pivot.csv",
        "plot_png": ROOT / "visualization" / f"source_pattern_helpful_weight_{run_tag}.png",
        "report_md": output_dir / "source_pattern_helpful_weight_summary.md",
    }
    source_effect_df.to_csv(paths["source_effect_csv"], index=False)
    final_weight_df.to_csv(paths["final_weight_csv"], index=False)
    summary_df.to_csv(paths["summary_csv"], index=False)
    detail_long_df.to_csv(paths["detail_long_csv"], index=False)
    detail_pivot_df.to_csv(paths["detail_pivot_csv"], index=False)
    plot_final_summary(summary_df, paths["plot_png"], target_subject=args.target_subject)
    write_report(summary_df, final_weight_df, source_effect_df, detail_pivot_df, paths, args)

    print(summary_df.to_string(index=False))
    for name, path in paths.items():
        print(f"{name.upper()}: {path}")


if __name__ == "__main__":
    main()
