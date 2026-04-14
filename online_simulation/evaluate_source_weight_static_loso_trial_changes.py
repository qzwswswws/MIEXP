import argparse
import glob
import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.io
import torch

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
DATA_ROOT_2B = ROOT / "datasets" / "standard_2b_strict_TE"
DEFAULT_RUN_DIR = ROOT / "online_simulation" / "stage1_source_weight_bridge" / "seed42_s1_s5_s9_main"


def load_subject_rows(subject_id: int, data_root: Path, eval_split: str):
    rows = []
    global_idx = 0
    for mat_path in sorted(glob.glob(str(data_root / f"B0{subject_id}0*.mat"))):
        filename = os.path.basename(mat_path)
        if eval_split == "E" and not filename.endswith("E.mat"):
            continue
        if eval_split == "T" and not filename.endswith("T.mat"):
            continue

        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        labels = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]
        for local_idx in range(len(labels)):
            global_idx += 1
            rows.append(
                {
                    "target_subject": subject_id,
                    "eval_split": eval_split,
                    "trial_idx": global_idx,
                    "round": (global_idx - 1) // 10 + 1,
                    "position_in_round": (global_idx - 1) % 10 + 1,
                    "file": filename,
                    "local_trial_idx": local_idx,
                    "label": int(labels[local_idx]),
                    "x4d": x[local_idx],
                }
            )
    return rows


def load_source_stats(exclude_subject: int, data_root: Path):
    train_x = []
    for mat_path in sorted(glob.glob(str(data_root / "B0*.mat"))):
        filename = os.path.basename(mat_path)
        sub_id = int(filename[1:3])
        if sub_id == exclude_subject or not filename.endswith("T.mat"):
            continue
        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]
        train_x.append(x)
    x_train = np.concatenate(train_x, axis=0)
    mean = float(x_train.mean())
    std = float(x_train.std())
    return mean, std if std >= 1e-6 else 1.0


def load_model(checkpoint_path: Path, device):
    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    state = torch.load(checkpoint_path, map_location=device)
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    model.load_state_dict(state, strict=False)
    model.eval()
    return model


def predict_checkpoint(checkpoint_path: Path, x: np.ndarray, source_mean: float, source_std: float, device):
    model = load_model(checkpoint_path, device)
    x_norm = ((x - source_mean) / source_std).astype(np.float32)
    tx = torch.from_numpy(x_norm).float().to(device)
    preds, probs, margins = [], [], []
    with torch.no_grad():
        for start in range(0, tx.size(0), 128):
            xb = tx[start : start + 128]
            _, logits = model(xb)
            prob = torch.softmax(logits, dim=1).detach().cpu().numpy()
            preds.extend(prob.argmax(axis=1).astype(int).tolist())
            probs.extend(prob[:, 1].astype(float).tolist())
            margins.extend(np.abs(prob[:, 1] - prob[:, 0]).astype(float).tolist())
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return np.asarray(preds, dtype=np.int64), np.asarray(probs, dtype=float), np.asarray(margins, dtype=float)


def transition_name(unweighted_correct: int, weighted_correct: int):
    if unweighted_correct == 0 and weighted_correct == 1:
        return "wrong_to_right"
    if unweighted_correct == 1 and weighted_correct == 0:
        return "right_to_wrong"
    if unweighted_correct == 1 and weighted_correct == 1:
        return "same_right"
    return "same_wrong"


def evaluate_subject(subject: int, run_dir: Path, data_root: Path, eval_split: str, device):
    rows = load_subject_rows(subject, data_root, eval_split)
    if not rows:
        raise ValueError(f"No rows found for subject={subject}, split={eval_split}")

    x = np.stack([row["x4d"] for row in rows], axis=0)
    y = np.asarray([row["label"] for row in rows], dtype=np.int64)
    source_mean, source_std = load_source_stats(subject, data_root)

    ckpt_unweighted = run_dir / f"sub{subject}" / "unweighted_source" / f"loso_exclude_sub{subject}_unweighted_source.pt"
    ckpt_weighted = run_dir / f"sub{subject}" / "weighted_source" / f"loso_exclude_sub{subject}_weighted_source.pt"
    if not ckpt_unweighted.exists():
        raise FileNotFoundError(ckpt_unweighted)
    if not ckpt_weighted.exists():
        raise FileNotFoundError(ckpt_weighted)

    pred_unw, prob1_unw, margin_unw = predict_checkpoint(ckpt_unweighted, x, source_mean, source_std, device)
    pred_w, prob1_w, margin_w = predict_checkpoint(ckpt_weighted, x, source_mean, source_std, device)
    correct_unw = (pred_unw == y).astype(int)
    correct_w = (pred_w == y).astype(int)

    detail_rows = []
    for idx, row in enumerate(rows):
        detail_rows.append(
            {
                "target_subject": subject,
                "eval_split": eval_split,
                "trial_idx": row["trial_idx"],
                "round": row["round"],
                "position_in_round": row["position_in_round"],
                "file": row["file"],
                "local_trial_idx": row["local_trial_idx"],
                "label": int(y[idx]),
                "unweighted_pred": int(pred_unw[idx]),
                "weighted_pred": int(pred_w[idx]),
                "unweighted_correct": int(correct_unw[idx]),
                "weighted_correct": int(correct_w[idx]),
                "transition": transition_name(int(correct_unw[idx]), int(correct_w[idx])),
                "unweighted_prob_class1": float(prob1_unw[idx]),
                "weighted_prob_class1": float(prob1_w[idx]),
                "delta_prob_class1": float(prob1_w[idx] - prob1_unw[idx]),
                "unweighted_margin": float(margin_unw[idx]),
                "weighted_margin": float(margin_w[idx]),
                "delta_margin": float(margin_w[idx] - margin_unw[idx]),
            }
        )

    detail_df = pd.DataFrame(detail_rows)
    summary = {
        "target_subject": subject,
        "eval_split": eval_split,
        "n_trials": len(detail_df),
        "unweighted_acc": float(detail_df["unweighted_correct"].mean()),
        "weighted_acc": float(detail_df["weighted_correct"].mean()),
        "delta_acc": float(detail_df["weighted_correct"].mean() - detail_df["unweighted_correct"].mean()),
        "wrong_to_right": int((detail_df["transition"] == "wrong_to_right").sum()),
        "right_to_wrong": int((detail_df["transition"] == "right_to_wrong").sum()),
        "same_right": int((detail_df["transition"] == "same_right").sum()),
        "same_wrong": int((detail_df["transition"] == "same_wrong").sum()),
    }
    return detail_df, summary


def plot_summary(summary_df: pd.DataFrame, out_png: Path):
    subjects = summary_df["target_subject"].tolist()
    x = np.arange(len(subjects))
    width = 0.34

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    fig.patch.set_facecolor("#F7F4EE")

    ax = axes[0]
    ax.set_facecolor("#FFFDF8")
    ax.bar(x - width / 2, summary_df["unweighted_acc"], width, label="unweighted source", color="#7F7F7F")
    ax.bar(x + width / 2, summary_df["weighted_acc"], width, label="weighted source", color="#1B9E77")
    ax.set_xticks(x)
    ax.set_xticklabels([f"Sub{s}" for s in subjects])
    ax.set_ylim(0.3, 1.0)
    ax.set_ylabel("Static LOSO target-E accuracy")
    ax.set_title("Accuracy before vs after source-trial weighting")
    ax.axhline(0.5, color="#777777", ls=":", lw=1)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)

    ax = axes[1]
    ax.set_facecolor("#FFFDF8")
    ax.bar(x - width / 2, summary_df["wrong_to_right"], width, label="wrong -> right", color="#2E7D32")
    ax.bar(x + width / 2, summary_df["right_to_wrong"], width, label="right -> wrong", color="#C62828")
    ax.set_xticks(x)
    ax.set_xticklabels([f"Sub{s}" for s in subjects])
    ax.set_ylabel("Changed trials")
    ax.set_title("Per-trial prediction transitions")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)

    fig.suptitle("Static LOSO per-trial effect of source-trial weighting", fontsize=14, fontweight="bold")
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(summary_df: pd.DataFrame, detail_csv: Path, w2r_csv: Path, r2w_csv: Path, out_png: Path, md_path: Path):
    lines = [
        "# Static LOSO Trial Changes After Source-trial Weighting",
        "",
        "Evaluation uses the source-pretrained Conformer checkpoints directly on held-out target E trials, without online accumulation, EA, or upper-block refit.",
        "",
        "## Summary",
        "",
        summary_df.to_string(index=False),
        "",
        "## Artifacts",
        "",
        f"- Per-trial detail CSV: `{detail_csv}`",
        f"- Wrong-to-right CSV: `{w2r_csv}`",
        f"- Right-to-wrong CSV: `{r2w_csv}`",
        f"- Plot: `{out_png}`",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Static LOSO per-trial comparison: unweighted vs source-trial weighted checkpoints.")
    parser.add_argument("--run_dir", type=str, default=str(DEFAULT_RUN_DIR))
    parser.add_argument("--subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--data_root", type=str, default=str(DATA_ROOT_2B))
    parser.add_argument("--eval_split", choices=["E", "T", "all"], default="E")
    parser.add_argument("--output_prefix", type=str, default="source_weight_static_loso_targetE")
    return parser.parse_args()


def main():
    args = parse_args()
    run_dir = Path(args.run_dir)
    data_root = Path(args.data_root)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    all_details = []
    summaries = []
    for subject in args.subjects:
        detail_df, summary = evaluate_subject(subject, run_dir, data_root, args.eval_split, device)
        all_details.append(detail_df)
        summaries.append(summary)
        print(
            f"Sub{subject}: unweighted={summary['unweighted_acc']:.4f}, "
            f"weighted={summary['weighted_acc']:.4f}, "
            f"delta={summary['delta_acc']:+.4f}, "
            f"W->R={summary['wrong_to_right']}, R->W={summary['right_to_wrong']}"
        )

    detail_all = pd.concat(all_details, ignore_index=True)
    summary_df = pd.DataFrame(summaries)

    detail_csv = run_dir / f"{args.output_prefix}_trial_detail.csv"
    summary_csv = run_dir / f"{args.output_prefix}_summary.csv"
    w2r_csv = run_dir / f"{args.output_prefix}_wrong_to_right.csv"
    r2w_csv = run_dir / f"{args.output_prefix}_right_to_wrong.csv"
    out_png = ROOT / "visualization" / f"{args.output_prefix}_s1_s5_s9_seed42.png"
    md_path = run_dir / f"{args.output_prefix}_summary.md"

    detail_all.to_csv(detail_csv, index=False)
    summary_df.to_csv(summary_csv, index=False)
    detail_all[detail_all["transition"] == "wrong_to_right"].to_csv(w2r_csv, index=False)
    detail_all[detail_all["transition"] == "right_to_wrong"].to_csv(r2w_csv, index=False)
    plot_summary(summary_df, out_png)
    write_report(summary_df, detail_csv, w2r_csv, r2w_csv, out_png, md_path)

    print(f"DETAIL_CSV: {detail_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"WRONG_TO_RIGHT_CSV: {w2r_csv}")
    print(f"RIGHT_TO_WRONG_CSV: {r2w_csv}")
    print(f"PLOT_PNG: {out_png}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
