import argparse
import csv
import glob
import os
import random
import sys
import time
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.io
import torch
import torch.nn as nn
from scipy.linalg import eigh
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import train_test_split

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2
from eegnet_baseline import EEGNet


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
DATA_ROOT_2B = ROOT / "datasets" / "standard_2b_strict_TE"


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)


def load_mat_xy(mat_path: str):
    mat = scipy.io.loadmat(mat_path)
    data = np.asarray(mat["data"], dtype=np.float32)
    label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
    x_2d = np.transpose(data[:, [0, 2], :], (2, 1, 0))
    x_4d = x_2d[:, None, :, :]
    return x_2d, x_4d, label


def load_subject_files(subject_id: int, data_root: Path):
    t_rows, e_rows = [], []
    for mat_path in sorted(glob.glob(str(data_root / f"B0{subject_id}0*.mat"))):
        filename = os.path.basename(mat_path)
        session_tag = filename[-5]
        x_2d, x_4d, y = load_mat_xy(mat_path)
        rows = []
        for idx in range(len(y)):
            rows.append(
                {
                    "subject": subject_id,
                    "file": filename,
                    "session_tag": session_tag,
                    "local_trial_idx": idx,
                    "label": int(y[idx]),
                    "x2d": x_2d[idx],
                    "x4d": x_4d[idx],
                }
            )
        if filename.endswith("T.mat"):
            t_rows.extend(rows)
        elif filename.endswith("E.mat"):
            e_rows.extend(rows)
    return t_rows, e_rows


def trial_covariance(trial_2d: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    cov = trial_2d @ trial_2d.T
    cov = cov / max(np.trace(cov), eps)
    cov = cov + eps * np.eye(cov.shape[0], dtype=np.float64)
    return cov.astype(np.float64)


def fit_csp(x_train: np.ndarray, y_train: np.ndarray) -> np.ndarray:
    cov0 = np.mean([trial_covariance(x_train[i]) for i in range(len(x_train)) if y_train[i] == 0], axis=0)
    cov1 = np.mean([trial_covariance(x_train[i]) for i in range(len(x_train)) if y_train[i] == 1], axis=0)
    composite = cov0 + cov1
    eigvals, eigvecs = eigh(cov0, composite)
    order = np.argsort(eigvals)[::-1]
    return eigvecs[:, order].T.astype(np.float64)


def csp_features(x: np.ndarray, filters: np.ndarray) -> np.ndarray:
    feats = []
    for trial in x:
        projected = filters @ trial
        var = np.var(projected, axis=1)
        var = var / np.maximum(var.sum(), 1e-8)
        feats.append(np.log(np.maximum(var, 1e-8)))
    return np.asarray(feats, dtype=np.float64)


def sym_eig(mat: np.ndarray):
    vals, vecs = eigh(mat)
    vals = np.clip(vals, 1e-10, None)
    return vals, vecs


def mat_log_spd(mat: np.ndarray) -> np.ndarray:
    vals, vecs = sym_eig(mat)
    return (vecs * np.log(vals)) @ vecs.T


def mat_exp_sym(mat: np.ndarray) -> np.ndarray:
    vals, vecs = eigh(mat)
    return (vecs * np.exp(vals)) @ vecs.T


def mat_inv_sqrt_spd(mat: np.ndarray) -> np.ndarray:
    vals, vecs = sym_eig(mat)
    return (vecs * (1.0 / np.sqrt(vals))) @ vecs.T


def logeuclid_mean(covs: np.ndarray) -> np.ndarray:
    logs = np.stack([mat_log_spd(c) for c in covs], axis=0)
    return mat_exp_sym(logs.mean(axis=0))


def riemann_distance(a: np.ndarray, b: np.ndarray) -> float:
    a_inv_sqrt = mat_inv_sqrt_spd(a)
    middle = a_inv_sqrt @ b @ a_inv_sqrt
    vals, _ = sym_eig(middle)
    return float(np.sqrt(np.sum(np.log(vals) ** 2)))


def evaluate_csp_lda(x_train_2d, y_train, x_eval_2d):
    filters = fit_csp(x_train_2d, y_train)
    feats_train = csp_features(x_train_2d, filters)
    feats_eval = csp_features(x_eval_2d, filters)
    clf = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    clf.fit(feats_train, y_train)
    pred = clf.predict(feats_eval)
    if hasattr(clf, "decision_function"):
        conf = np.abs(clf.decision_function(feats_eval)).astype(float)
    else:
        proba = clf.predict_proba(feats_eval)
        conf = np.abs(proba[:, 1] - proba[:, 0]).astype(float)
    return pred.astype(np.int64), conf


def diaglogvar_features(x: np.ndarray) -> np.ndarray:
    feats = []
    for trial in x:
        var = np.var(trial, axis=1)
        feats.append(np.log(np.maximum(var, 1e-8)))
    return np.asarray(feats, dtype=np.float64)


def evaluate_diag_lda(x_train_2d, y_train, x_eval_2d):
    feats_train = diaglogvar_features(x_train_2d)
    feats_eval = diaglogvar_features(x_eval_2d)
    clf = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    clf.fit(feats_train, y_train)
    pred = clf.predict(feats_eval)
    if hasattr(clf, "decision_function"):
        conf = np.abs(clf.decision_function(feats_eval)).astype(float)
    else:
        proba = clf.predict_proba(feats_eval)
        conf = np.abs(proba[:, 1] - proba[:, 0]).astype(float)
    return pred.astype(np.int64), conf


def evaluate_mdm(x_train_2d, y_train, x_eval_2d):
    covs_train = np.stack([trial_covariance(trial) for trial in x_train_2d], axis=0)
    covmean0 = logeuclid_mean(covs_train[y_train == 0])
    covmean1 = logeuclid_mean(covs_train[y_train == 1])
    preds, conf = [], []
    for trial in x_eval_2d:
        cov = trial_covariance(trial)
        d0 = riemann_distance(cov, covmean0)
        d1 = riemann_distance(cov, covmean1)
        preds.append(0 if d0 <= d1 else 1)
        conf.append(abs(d1 - d0))
    return np.asarray(preds, dtype=np.int64), np.asarray(conf, dtype=float)


def run_epoch_logits(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    total_correct = 0
    total_loss = 0.0
    criterion = nn.CrossEntropyLoss()
    batch_size = 128
    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        loss = criterion(logits, yb)
        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        total_loss += loss.item() * yb.size(0)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())
    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


def train_and_eval_eegnet(x_train_4d, y_train, x_test_4d, y_test, seed: int, epochs: int):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0
    x_tr, x_va, y_tr, y_va = train_test_split(
        x_train_4d, y_train, test_size=0.1, random_state=seed, stratify=y_train
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)

    model = EEGNet(n_classes=2, n_channels=2, n_samples=1000).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits(model, v_tr, l_tr, optimizer=optimizer, device=device)
        with torch.no_grad():
            _, va_acc = run_epoch_logits(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    with torch.no_grad():
        _, te_acc = run_epoch_logits(model, v_te, l_te, device=device)
    return float(te_acc), float(best_val_acc)


def train_and_eval_conformer(x_train_4d, y_train, x_test_4d, y_test, seed: int, epochs: int):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0
    x_tr, x_va, y_tr, y_va = train_test_split(
        x_train_4d, y_train, test_size=0.1, random_state=seed, stratify=y_train
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits(model, v_tr, l_tr, optimizer=optimizer, device=device)
        with torch.no_grad():
            _, va_acc = run_epoch_logits(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    with torch.no_grad():
        _, te_acc = run_epoch_logits(model, v_te, l_te, device=device)
    return float(te_acc), float(best_val_acc)


def parse_args():
    parser = argparse.ArgumentParser(description="Pilot filtered LOSO from classical consensus bad-trial scoring.")
    parser.add_argument("--target_subject", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bad_threshold", type=int, default=2, help="Drop source T trials if >= this many classical methods predict them wrong.")
    parser.add_argument("--eegnet_epochs", type=int, default=10)
    parser.add_argument("--conformer_epochs", type=int, default=10)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    subject_cache = {}
    for subject in range(1, 10):
        subject_cache[subject] = load_subject_files(subject, DATA_ROOT_2B)

    source_subjects = [s for s in range(1, 10) if s != args.target_subject]

    score_rows = []
    for eval_subject in source_subjects:
        eval_rows = subject_cache[eval_subject][0]
        train_rows = []
        for src_subject in source_subjects:
            if src_subject == eval_subject:
                continue
            train_rows.extend(subject_cache[src_subject][0])

        x_train_2d = np.stack([row["x2d"] for row in train_rows], axis=0)
        y_train = np.asarray([row["label"] for row in train_rows], dtype=np.int64)
        x_eval_2d = np.stack([row["x2d"] for row in eval_rows], axis=0)
        y_eval = np.asarray([row["label"] for row in eval_rows], dtype=np.int64)

        pred_csp, conf_csp = evaluate_csp_lda(x_train_2d, y_train, x_eval_2d)
        pred_mdm, conf_mdm = evaluate_mdm(x_train_2d, y_train, x_eval_2d)
        pred_diag, conf_diag = evaluate_diag_lda(x_train_2d, y_train, x_eval_2d)

        conf_csp_rank = pd.Series(conf_csp).rank(pct=True).to_numpy()
        conf_mdm_rank = pd.Series(conf_mdm).rank(pct=True).to_numpy()
        conf_diag_rank = pd.Series(conf_diag).rank(pct=True).to_numpy()

        for idx, row in enumerate(eval_rows):
            correct_csp = int(pred_csp[idx] == y_eval[idx])
            correct_mdm = int(pred_mdm[idx] == y_eval[idx])
            correct_diag = int(pred_diag[idx] == y_eval[idx])
            correct_rate = (correct_csp + correct_mdm + correct_diag) / 3.0
            mean_conf_rank = float(np.mean([conf_csp_rank[idx], conf_mdm_rank[idx], conf_diag_rank[idx]]))
            quality_score = 0.7 * correct_rate + 0.3 * mean_conf_rank
            n_wrong = 3 - (correct_csp + correct_mdm + correct_diag)
            is_bad = int(n_wrong >= args.bad_threshold)
            score_rows.append(
                {
                    "outer_target_subject": args.target_subject,
                    "scored_subject": eval_subject,
                    "file": row["file"],
                    "local_trial_idx": row["local_trial_idx"],
                    "label": row["label"],
                    "csp_correct": correct_csp,
                    "mdm_correct": correct_mdm,
                    "diaglda_correct": correct_diag,
                    "csp_conf_rank": conf_csp_rank[idx],
                    "mdm_conf_rank": conf_mdm_rank[idx],
                    "diaglda_conf_rank": conf_diag_rank[idx],
                    "n_wrong_methods": n_wrong,
                    "quality_score": quality_score,
                    "is_bad_trial": is_bad,
                }
            )

    score_df = pd.DataFrame(score_rows)
    score_csv = output_dir / f"sub{args.target_subject}_source_trial_scores.csv"
    score_df.to_csv(score_csv, index=False)

    source_train_rows = []
    for src_subject in source_subjects:
        source_train_rows.extend(subject_cache[src_subject][0])

    score_key = {
        (row["scored_subject"], row["file"], row["local_trial_idx"]): row["is_bad_trial"]
        for _, row in score_df.iterrows()
    }
    filtered_rows = [
        row for row in source_train_rows
        if score_key.get((row["subject"], row["file"], row["local_trial_idx"]), 0) == 0
    ]

    target_eval_rows = subject_cache[args.target_subject][1]
    x_test_4d = np.stack([row["x4d"] for row in target_eval_rows], axis=0)
    y_test = np.asarray([row["label"] for row in target_eval_rows], dtype=np.int64)

    x_train_unf = np.stack([row["x4d"] for row in source_train_rows], axis=0)
    y_train_unf = np.asarray([row["label"] for row in source_train_rows], dtype=np.int64)
    x_train_flt = np.stack([row["x4d"] for row in filtered_rows], axis=0)
    y_train_flt = np.asarray([row["label"] for row in filtered_rows], dtype=np.int64)

    result_rows = []
    eeg_te, eeg_va = train_and_eval_eegnet(x_train_unf, y_train_unf, x_test_4d, y_test, args.seed, args.eegnet_epochs)
    result_rows.append({"model": "eegnet", "setting": "unfiltered", "target_subject": args.target_subject, "test_acc": eeg_te, "best_val_acc": eeg_va, "train_trials": len(y_train_unf)})
    eeg_te, eeg_va = train_and_eval_eegnet(x_train_flt, y_train_flt, x_test_4d, y_test, args.seed, args.eegnet_epochs)
    result_rows.append({"model": "eegnet", "setting": "filtered", "target_subject": args.target_subject, "test_acc": eeg_te, "best_val_acc": eeg_va, "train_trials": len(y_train_flt)})

    conf_te, conf_va = train_and_eval_conformer(x_train_unf, y_train_unf, x_test_4d, y_test, args.seed, args.conformer_epochs)
    result_rows.append({"model": "conformer_b2", "setting": "unfiltered", "target_subject": args.target_subject, "test_acc": conf_te, "best_val_acc": conf_va, "train_trials": len(y_train_unf)})
    conf_te, conf_va = train_and_eval_conformer(x_train_flt, y_train_flt, x_test_4d, y_test, args.seed, args.conformer_epochs)
    result_rows.append({"model": "conformer_b2", "setting": "filtered", "target_subject": args.target_subject, "test_acc": conf_te, "best_val_acc": conf_va, "train_trials": len(y_train_flt)})

    result_df = pd.DataFrame(result_rows)
    result_csv = output_dir / f"sub{args.target_subject}_filtered_loso_compare.csv"
    result_df.to_csv(result_csv, index=False)

    subject_summary = (
        score_df.groupby(["scored_subject", "label"])
        .agg(
            n_trials=("is_bad_trial", "size"),
            n_bad=("is_bad_trial", "sum"),
            bad_rate=("is_bad_trial", "mean"),
            mean_quality=("quality_score", "mean"),
        )
        .reset_index()
    )
    subject_summary_csv = output_dir / f"sub{args.target_subject}_score_subject_summary.csv"
    subject_summary.to_csv(subject_summary_csv, index=False)

    plt.figure(figsize=(10, 4.8))
    order = ["eegnet", "conformer_b2"]
    x = np.arange(len(order))
    unfiltered = [float(result_df[(result_df.model == m) & (result_df.setting == "unfiltered")]["test_acc"].iloc[0]) for m in order]
    filtered = [float(result_df[(result_df.model == m) & (result_df.setting == "filtered")]["test_acc"].iloc[0]) for m in order]
    width = 0.35
    plt.bar(x - width / 2, unfiltered, width=width, label="Unfiltered", color="#7f7f7f")
    plt.bar(x + width / 2, filtered, width=width, label="Filtered by classical consensus", color="#1b9e77")
    plt.xticks(x, ["EEGNet", "ConformerB2"])
    plt.ylabel("Target E accuracy")
    plt.ylim(0.2, 1.0)
    plt.title(f"Pilot filtered LOSO on Sub{args.target_subject} (bad threshold >= {args.bad_threshold})")
    plt.grid(axis="y", alpha=0.2)
    plt.legend(frameon=False)
    plot_path = output_dir / f"sub{args.target_subject}_filtered_loso_compare.png"
    plt.tight_layout()
    plt.savefig(plot_path, dpi=180, bbox_inches="tight")
    plt.close()

    md_path = output_dir / f"sub{args.target_subject}_filtered_loso_compare.md"
    removed = len(source_train_rows) - len(filtered_rows)
    lines = [
        f"# Pilot Filtered LOSO on Sub{args.target_subject}",
        "",
        f"- Source T trials before filtering: `{len(source_train_rows)}`",
        f"- Source T trials after filtering: `{len(filtered_rows)}`",
        f"- Removed trials: `{removed}` ({removed / max(len(source_train_rows),1):.2%})",
        f"- Bad-trial rule: classical consensus wrong count `>= {args.bad_threshold}`",
        "",
        "## Model comparison",
        "",
        result_df.to_markdown(index=False),
        "",
        "## Source trial score summary",
        "",
        subject_summary.to_markdown(index=False),
        "",
        f"- Trial scores: `{score_csv}`",
        f"- Model results: `{result_csv}`",
        f"- Plot: `{plot_path}`",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"SCORE_CSV: {score_csv}")
    print(f"RESULT_CSV: {result_csv}")
    print(f"SUBJECT_SUMMARY_CSV: {subject_summary_csv}")
    print(f"PLOT_PNG: {plot_path}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
