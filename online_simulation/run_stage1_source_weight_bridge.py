import argparse
import csv
import datetime
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PRETRAIN_SCRIPT = SCRIPT_DIR / "pretrain_loso_2b_source_weighted.py"
SIM_SCRIPT = SCRIPT_DIR / "simulate_stage1_2b_matrix.py"

from pilot_weighted_loso_from_classical_consensus import BASE_WEIGHT_MAP, build_weight_table, score_source_trials


def parse_args():
    parser = argparse.ArgumentParser(
        description="Bridge classical source-trial weighting into Conformer stage1 pseudo-online simulation."
    )
    parser.add_argument("--subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pretrain_epochs", type=int, default=15)
    parser.add_argument("--stage1_epochs", type=int, default=20)
    parser.add_argument("--init_trials", type=int, default=20)
    parser.add_argument("--batch_size_online", type=int, default=10)
    parser.add_argument("--max_rounds", type=int, default=70)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=["unweighted_source", "weighted_source"],
        choices=["unweighted_source", "weighted_source", "random_source", "weight_decay_source"],
        help=(
            "Source pretraining conditions. "
            "`random_source` matches weighted_source downweight counts/weights within source subject x label. "
            "`weight_decay_source` uses unweighted samples with Adam weight decay."
        ),
    )
    parser.add_argument("--random_base_seed", type=int, default=20260410)
    parser.add_argument("--pretrain_weight_decay", type=float, default=1e-3)
    parser.add_argument(
        "--strategies",
        nargs="+",
        default=["pretrained_no_update", "pretrained_upper_refit_no_ea"],
        help="Stage1 strategies passed to simulate_stage1_2b_matrix.py.",
    )
    parser.add_argument("--output_root", type=str, default="")
    parser.add_argument("--resume", action="store_true", help="Reuse completed checkpoints/stage1 outputs when present.")
    return parser.parse_args()


def run_and_stream(cmd, log_path: Path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(
            cmd,
            cwd=str(SCRIPT_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="")
            log_file.write(line)
        return proc.wait()


def stage1_is_complete(rounds_csv: Path, strategies: list[str], required_rounds: int) -> bool:
    if not rounds_csv.exists() or rounds_csv.stat().st_size == 0:
        return False
    try:
        rounds_df = pd.read_csv(rounds_csv)
    except Exception:
        return False
    if rounds_df.empty or "strategy" not in rounds_df.columns or "round" not in rounds_df.columns:
        return False

    for strategy in strategies:
        strat_df = rounds_df[rounds_df["strategy"] == strategy]
        if strat_df.empty:
            return False
        n_rounds = int(pd.to_numeric(strat_df["round"], errors="coerce").dropna().nunique())
        if n_rounds < required_rounds:
            return False
    return True


def ensure_source_weights(subject: int, out_dir: Path, downweight_frac: float):
    score_csv = out_dir / f"sub{subject}_source_trial_scores.csv"
    weight_csv = out_dir / f"sub{subject}_weighted_trial_scores.csv"
    group_csv = out_dir / f"sub{subject}_weight_group_summary.csv"

    if score_csv.exists() and weight_csv.exists() and group_csv.exists():
        return score_csv, weight_csv, group_csv

    print(f"\n--- Scoring source trials for target Sub{subject} ---")
    score_df, _ = score_source_trials(subject)
    weight_df = build_weight_table(score_df, downweight_frac)
    score_df.to_csv(score_csv, index=False)
    weight_df.to_csv(weight_csv, index=False)
    (
        weight_df.groupby(["scored_subject", "label"])
        .agg(
            n_trials=("sample_weight", "size"),
            downweighted_count=("sample_weight", lambda s: int((s < 1.0).sum())),
            mean_weight=("sample_weight", "mean"),
            min_weight=("sample_weight", "min"),
        )
        .reset_index()
        .to_csv(group_csv, index=False)
    )
    return score_csv, weight_csv, group_csv


def ensure_random_source_weights(subject: int, out_dir: Path, classic_weight_csv: Path, seed: int):
    random_csv = out_dir / f"sub{subject}_random_weighted_trial_scores.csv"
    group_csv = out_dir / f"sub{subject}_random_weight_group_summary.csv"
    if random_csv.exists() and group_csv.exists():
        return random_csv, group_csv

    df = pd.read_csv(classic_weight_csv).copy()
    rng = np.random.default_rng(seed)
    df["classic_sample_weight"] = df["sample_weight"].astype(float)
    df["random_is_bottom_frac"] = 0
    df["sample_weight"] = 1.0

    for (_, _), group in df.groupby(["scored_subject", "label"], sort=False):
        down_idx = group.loc[group["classic_sample_weight"] < 1.0].index.to_numpy()
        k = len(down_idx)
        if k == 0:
            continue
        candidate_idx = group.index.to_numpy()
        chosen_idx = rng.choice(candidate_idx, size=k, replace=False)
        weight_pool = group.loc[down_idx, "classic_sample_weight"].to_numpy(dtype=float).copy()
        rng.shuffle(weight_pool)
        df.loc[chosen_idx, "random_is_bottom_frac"] = 1
        df.loc[chosen_idx, "sample_weight"] = weight_pool

    df.to_csv(random_csv, index=False)
    (
        df.groupby(["scored_subject", "label"])
        .agg(
            n_trials=("sample_weight", "size"),
            downweighted_count=("sample_weight", lambda s: int((s < 1.0).sum())),
            mean_weight=("sample_weight", "mean"),
            min_weight=("sample_weight", "min"),
        )
        .reset_index()
        .to_csv(group_csv, index=False)
    )
    return random_csv, group_csv


def run_pretrain(subject: int, condition: str, subject_dir: Path, args, weight_csv: Path | None, weight_decay: float = 0.0):
    condition_dir = subject_dir / condition
    condition_dir.mkdir(parents=True, exist_ok=True)
    weights_path = condition_dir / f"loso_exclude_sub{subject}_{condition}.pt"
    metrics_csv = condition_dir / f"sub{subject}_{condition}_pretrain_metrics.csv"
    log_path = condition_dir / "pretrain.log"

    if args.resume and weights_path.exists() and metrics_csv.exists():
        print(f"Reuse pretrain: {weights_path}")
        return weights_path, metrics_csv, log_path

    cmd = [
        sys.executable,
        "-u",
        str(PRETRAIN_SCRIPT),
        "--exclude_subject",
        str(subject),
        "--save_path",
        str(weights_path),
        "--epochs",
        str(args.pretrain_epochs),
        "--seed",
        str(args.seed),
        "--metrics_csv",
        str(metrics_csv),
    ]
    if weight_csv is not None:
        cmd.extend(["--source_weight_csv", str(weight_csv)])
    if weight_decay:
        cmd.extend(["--weight_decay", str(weight_decay)])

    code = run_and_stream(cmd, log_path)
    if code != 0:
        raise RuntimeError(f"Pretraining failed for subject {subject}, condition={condition}. See {log_path}")
    return weights_path, metrics_csv, log_path


def run_stage1(subject: int, condition: str, weights_path: Path, subject_dir: Path, args):
    out_dir = subject_dir / condition / "stage1"
    summary_csv = out_dir / f"sub{subject}_stage1_summary.csv"
    rounds_csv = out_dir / f"sub{subject}_stage1_rounds.csv"
    log_path = subject_dir / condition / "stage1.log"

    if args.resume and summary_csv.exists() and stage1_is_complete(rounds_csv, args.strategies, args.max_rounds):
        print(f"Reuse stage1: {summary_csv}")
        return out_dir, summary_csv, rounds_csv, log_path

    cmd = [
        sys.executable,
        "-u",
        str(SIM_SCRIPT),
        "--target_subject",
        str(subject),
        "--pretrain_weights",
        str(weights_path),
        "--seed",
        str(args.seed),
        "--train_epochs",
        str(args.stage1_epochs),
        "--init_trials",
        str(args.init_trials),
        "--batch_size_online",
        str(args.batch_size_online),
        "--max_rounds",
        str(args.max_rounds),
        "--output_dir",
        str(out_dir),
        "--strategies",
        *args.strategies,
    ]
    if args.resume:
        cmd.append("--resume")
    code = run_and_stream(cmd, log_path)
    if code != 0:
        raise RuntimeError(f"Stage1 failed for subject {subject}, condition={condition}. See {log_path}")
    return out_dir, summary_csv, rounds_csv, log_path


def read_csv_if_exists(path: Path):
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def aggregate(run_dir: Path, subjects, conditions):
    summary_frames = []
    round_frames = []
    pretrain_frames = []
    for subject in subjects:
        for condition in conditions:
            condition_dir = run_dir / f"sub{subject}" / condition
            pretrain_csv = condition_dir / f"sub{subject}_{condition}_pretrain_metrics.csv"
            summary_csv = condition_dir / "stage1" / f"sub{subject}_stage1_summary.csv"
            rounds_csv = condition_dir / "stage1" / f"sub{subject}_stage1_rounds.csv"

            pretrain_df = read_csv_if_exists(pretrain_csv)
            if not pretrain_df.empty:
                pretrain_df.insert(0, "pretrain_condition", condition)
                pretrain_frames.append(pretrain_df)

            summary_df = read_csv_if_exists(summary_csv)
            if not summary_df.empty:
                summary_df.insert(0, "pretrain_condition", condition)
                summary_frames.append(summary_df)

            rounds_df = read_csv_if_exists(rounds_csv)
            if not rounds_df.empty:
                rounds_df.insert(0, "pretrain_condition", condition)
                round_frames.append(rounds_df)

    summary_all = pd.concat(summary_frames, ignore_index=True) if summary_frames else pd.DataFrame()
    rounds_all = pd.concat(round_frames, ignore_index=True) if round_frames else pd.DataFrame()
    pretrain_all = pd.concat(pretrain_frames, ignore_index=True) if pretrain_frames else pd.DataFrame()

    summary_path = run_dir / "stage1_source_weight_bridge_summary.csv"
    rounds_path = run_dir / "stage1_source_weight_bridge_rounds.csv"
    pretrain_path = run_dir / "stage1_source_weight_bridge_pretrain.csv"
    md_path = run_dir / "stage1_source_weight_bridge_summary.md"
    plot_path = run_dir / "stage1_source_weight_bridge_metrics.png"

    summary_all.to_csv(summary_path, index=False)
    rounds_all.to_csv(rounds_path, index=False)
    pretrain_all.to_csv(pretrain_path, index=False)

    write_report(summary_all, pretrain_all, md_path, summary_path, rounds_path, pretrain_path, plot_path)
    plot_metrics(summary_all, plot_path)
    return summary_path, rounds_path, pretrain_path, md_path, plot_path


def numeric_ttt(series: pd.Series):
    return pd.to_numeric(series.replace("", pd.NA), errors="coerce")


def simple_markdown_table(df: pd.DataFrame) -> str:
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


def write_report(summary_df, pretrain_df, md_path, summary_path, rounds_path, pretrain_path, plot_path):
    lines = [
        "# Stage1 Source-Weight Bridge",
        "",
        "Comparison: original source pretraining vs classical-probe weighted source pretraining, then the same stage1 pseudo-online protocol.",
        "",
    ]

    if not pretrain_df.empty:
        lines.extend([
            "## Source pretraining",
            "",
            simple_markdown_table(pretrain_df),
            "",
        ])

    if not summary_df.empty:
        display_cols = [
            "pretrain_condition",
            "target_subject",
            "seed",
            "strategy",
            "meanacc_at_10",
            "aulc10",
            "aulc20",
            "ttt_0p8",
            "instability_6_20",
            "tailacc_last10",
        ]
        available = [c for c in display_cols if c in summary_df.columns]
        lines.extend([
            "## Stage1 summary",
            "",
            simple_markdown_table(summary_df[available]),
            "",
        ])

        metric_cols = ["meanacc_at_10", "aulc10", "aulc20", "instability_6_20", "tailacc_last10"]
        df = summary_df.copy()
        for col in metric_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df["ttt_0p8_num"] = numeric_ttt(df["ttt_0p8"])
        grouped = (
            df.groupby(["strategy", "pretrain_condition"], as_index=False)
            .agg(
                meanacc_at_10=("meanacc_at_10", "mean"),
                aulc10=("aulc10", "mean"),
                aulc20=("aulc20", "mean"),
                ttt_0p8=("ttt_0p8_num", "mean"),
                instability_6_20=("instability_6_20", "mean"),
                tailacc_last10=("tailacc_last10", "mean"),
            )
        )
        lines.extend([
            "## Mean across subjects",
            "",
            simple_markdown_table(grouped),
            "",
        ])

        pivot_base = df.pivot_table(
            index=["target_subject", "strategy"],
            columns="pretrain_condition",
            values=["meanacc_at_10", "aulc10", "aulc20", "ttt_0p8_num", "instability_6_20"],
            aggfunc="mean",
        )
        condition_names = [c for c in df["pretrain_condition"].drop_duplicates().tolist() if c != "unweighted_source"]
        if ("aulc10", "unweighted_source") in pivot_base.columns and condition_names:
            delta_rows = []
            for condition in condition_names:
                for idx, row in pivot_base.iterrows():
                    target_subject, strategy = idx
                    delta_rows.append(
                        {
                            "target_subject": target_subject,
                            "strategy": strategy,
                            "condition": condition,
                            "delta_meanacc10": row.get(("meanacc_at_10", condition), float("nan")) - row.get(("meanacc_at_10", "unweighted_source"), float("nan")),
                            "delta_aulc10": row.get(("aulc10", condition), float("nan")) - row.get(("aulc10", "unweighted_source"), float("nan")),
                            "delta_aulc20": row.get(("aulc20", condition), float("nan")) - row.get(("aulc20", "unweighted_source"), float("nan")),
                            "delta_ttt_0p8": row.get(("ttt_0p8_num", condition), float("nan")) - row.get(("ttt_0p8_num", "unweighted_source"), float("nan")),
                            "delta_instability_6_20": row.get(("instability_6_20", condition), float("nan")) - row.get(("instability_6_20", "unweighted_source"), float("nan")),
                        }
                    )
            delta_df = pd.DataFrame(delta_rows)
            lines.extend([
                "## Condition minus unweighted",
                "",
                simple_markdown_table(delta_df),
                "",
            ])

    lines.extend([
        "## Artifacts",
        "",
        f"- Summary CSV: `{summary_path}`",
        f"- Rounds CSV: `{rounds_path}`",
        f"- Pretrain CSV: `{pretrain_path}`",
        f"- Plot: `{plot_path}`",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")


def plot_metrics(summary_df, plot_path):
    if summary_df.empty:
        return

    df = summary_df.copy()
    metrics = [
        ("meanacc_at_10", "Mean Acc@10"),
        ("aulc10", "AULC10"),
        ("aulc20", "AULC20"),
        ("instability_6_20", "Instability 6-20"),
    ]
    for col, _ in metrics:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    strategies = list(df["strategy"].drop_duplicates())
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    axes = axes.ravel()
    colors = {
        "unweighted_source": "#7f7f7f",
        "weighted_source": "#1b9e77",
        "random_source": "#7570b3",
        "weight_decay_source": "#b86b2b",
    }
    conditions = list(df["pretrain_condition"].drop_duplicates())
    width = min(0.8 / max(len(conditions), 1), 0.35)

    for ax, (metric, title) in zip(axes, metrics):
        grouped = (
            df.groupby(["strategy", "pretrain_condition"], as_index=False)[metric]
            .mean()
        )
        x = range(len(strategies))
        for offset_idx, condition in enumerate(conditions):
            vals = []
            for strategy in strategies:
                row = grouped[(grouped["strategy"] == strategy) & (grouped["pretrain_condition"] == condition)]
                vals.append(float(row[metric].iloc[0]) if not row.empty else float("nan"))
            offset = (offset_idx - (len(conditions) - 1) / 2) * width
            ax.bar([i + offset for i in x], vals, width=width, label=condition, color=colors.get(condition, "#999999"))
        ax.set_title(title)
        ax.set_xticks(list(x))
        ax.set_xticklabels(strategies, rotation=18, ha="right")
        ax.grid(axis="y", alpha=0.25)
        if metric != "instability_6_20":
            ax.set_ylim(0.3, 1.0)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False)
    fig.suptitle("Stage1 bridge: source pretraining weights -> pseudo-online behavior", y=1.02, fontsize=14)
    fig.tight_layout()
    plot_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(plot_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    args = parse_args()
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    if args.output_root:
        run_dir = Path(args.output_root).resolve()
    else:
        run_dir = (SCRIPT_DIR / "stage1_source_weight_bridge" / f"seed{args.seed}_{timestamp}").resolve()
    run_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = run_dir / "manifest.csv"
    conditions = args.conditions
    with manifest_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "subject",
            "condition",
            "weights_path",
            "pretrain_log",
            "pretrain_metrics_csv",
            "stage1_log",
            "stage1_summary_csv",
            "stage1_rounds_csv",
            "source_score_csv",
            "source_weight_csv",
        ])

        for subject in args.subjects:
            subject_dir = run_dir / f"sub{subject}"
            subject_dir.mkdir(parents=True, exist_ok=True)
            score_csv, weight_csv, _ = ensure_source_weights(subject, subject_dir, args.downweight_frac)
            random_weight_csv = None
            if "random_source" in conditions:
                random_seed = args.random_base_seed + args.seed * 1000 + subject
                random_weight_csv, _ = ensure_random_source_weights(subject, subject_dir, weight_csv, random_seed)

            for condition in conditions:
                condition_weight_csv = None
                condition_weight_decay = 0.0
                if condition == "weighted_source":
                    condition_weight_csv = weight_csv
                elif condition == "random_source":
                    condition_weight_csv = random_weight_csv
                elif condition == "weight_decay_source":
                    condition_weight_decay = args.pretrain_weight_decay

                weights_path, pretrain_metrics_csv, pretrain_log = run_pretrain(
                    subject,
                    condition,
                    subject_dir,
                    args,
                    condition_weight_csv,
                    weight_decay=condition_weight_decay,
                )
                _, stage1_summary_csv, stage1_rounds_csv, stage1_log = run_stage1(
                    subject,
                    condition,
                    weights_path,
                    subject_dir,
                    args,
                )
                writer.writerow([
                    subject,
                    condition,
                    weights_path,
                    pretrain_log,
                    pretrain_metrics_csv,
                    stage1_log,
                    stage1_summary_csv,
                    stage1_rounds_csv,
                    score_csv,
                    condition_weight_csv or "",
                ])
                f.flush()

    summary_path, rounds_path, pretrain_path, md_path, plot_path = aggregate(run_dir, args.subjects, conditions)
    note_path = run_dir / "RUN_NOTE.md"
    note_path.write_text(
        "\n".join(
            [
                "# Stage1 Source-Weight Bridge Run",
                "",
                f"- Subjects: `{args.subjects}`",
                f"- Seed: `{args.seed}`",
                f"- Pretrain epochs: `{args.pretrain_epochs}`",
                f"- Stage1 epochs: `{args.stage1_epochs}`",
                f"- Conditions: `{args.conditions}`",
                f"- Stage1 strategies: `{args.strategies}`",
                f"- Downweight fraction: `{args.downweight_frac}`",
                f"- Random base seed: `{args.random_base_seed}`",
                f"- Pretrain weight decay: `{args.pretrain_weight_decay}`",
                f"- Weight map: `{BASE_WEIGHT_MAP}`",
                f"- Manifest: `{manifest_path}`",
                f"- Summary: `{summary_path}`",
                f"- Report: `{md_path}`",
                f"- Plot: `{plot_path}`",
            ]
        ),
        encoding="utf-8",
    )
    print(f"\nRUN_DIR: {run_dir}")
    print(f"MANIFEST: {manifest_path}")
    print(f"SUMMARY_CSV: {summary_path}")
    print(f"ROUNDS_CSV: {rounds_path}")
    print(f"PRETRAIN_CSV: {pretrain_path}")
    print(f"SUMMARY_MD: {md_path}")
    print(f"PLOT_PNG: {plot_path}")


if __name__ == "__main__":
    main()
