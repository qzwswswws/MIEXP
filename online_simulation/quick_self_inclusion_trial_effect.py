import argparse
import csv
import glob
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import scipy.io
import torch
import torch.nn as nn
from scipy.linalg import eigh
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import train_test_split

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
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


def load_subject_split(subject_id: int, data_root: Path):
    t_2d, t_4d, t_y = [], [], []
    e_2d, e_4d, e_y = [], [], []
    for mat_path in sorted(glob.glob(str(data_root / f"B0{subject_id}0*.mat"))):
        x_2d, x_4d, y = load_mat_xy(mat_path)
        if mat_path.endswith("T.mat"):
            t_2d.append(x_2d)
            t_4d.append(x_4d)
            t_y.append(y)
        elif mat_path.endswith("E.mat"):
            e_2d.append(x_2d)
            e_4d.append(x_4d)
            e_y.append(y)
    return (
        np.concatenate(t_2d, axis=0),
        np.concatenate(t_4d, axis=0),
        np.concatenate(t_y, axis=0),
        np.concatenate(e_2d, axis=0),
        np.concatenate(e_4d, axis=0),
        np.concatenate(e_y, axis=0),
    )


def load_training_pool(target_subject: int, data_root: Path, include_self: bool):
    x2_list, x4_list, y_list = [], [], []
    for mat_path in sorted(glob.glob(str(data_root / "B0*.mat"))):
        filename = os.path.basename(mat_path)
        sub_id = int(filename[1:3])
        if not filename.endswith("T.mat"):
            continue
        if (sub_id == target_subject) and (not include_self):
            continue
        x_2d, x_4d, y = load_mat_xy(mat_path)
        x2_list.append(x_2d)
        x4_list.append(x_4d)
        y_list.append(y)
    return np.concatenate(x2_list, axis=0), np.concatenate(x4_list, axis=0), np.concatenate(y_list, axis=0)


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


def evaluate_csp_lda(x_train_2d, y_train, x_eval_2d, y_eval):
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
    return pred.astype(np.int64), conf, float((pred == y_eval).mean())


def evaluate_mdm(x_train_2d, y_train, x_eval_2d, y_eval):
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
    pred = np.asarray(preds, dtype=np.int64)
    conf = np.asarray(conf, dtype=float)
    return pred, conf, float((pred == y_eval).mean())


def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    total_correct = 0
    criterion = nn.CrossEntropyLoss()
    batch_size = 128
    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        logits = model(xb)
        loss = criterion(logits, yb)
        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())
    return total_correct / max(x.size(0), 1)


def evaluate_eegnet(x_train_4d, y_train, x_eval_4d, y_eval, seed: int, epochs: int):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    x_tr, x_va, y_tr, y_va = train_test_split(
        x_train_4d,
        y_train,
        test_size=0.1,
        random_state=seed,
        stratify=y_train,
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_ev = torch.from_numpy(((x_eval_4d - mean) / std).astype(np.float32)).to(device)

    model = EEGNet(n_classes=2, n_channels=2, n_samples=1000).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch(model, v_tr, l_tr, optimizer=optimizer, device=device)
        with torch.no_grad():
            va_acc = run_epoch(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        logits = model(v_ev)
        prob = torch.softmax(logits, dim=1).cpu().numpy()
        pred = prob.argmax(axis=1).astype(np.int64)
        conf = np.abs(prob[:, 1] - prob[:, 0]).astype(float)
    return pred, conf, float((pred == y_eval).mean())


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    union = a | b
    if not union:
        return 1.0
    return len(a & b) / len(union)


def overlap_at_k(conf_a: np.ndarray, conf_b: np.ndarray, k: int = 20) -> float:
    idx_a = set(np.argsort(conf_a)[:k].tolist())
    idx_b = set(np.argsort(conf_b)[:k].tolist())
    return len(idx_a & idx_b) / max(k, 1)


def parse_args():
    parser = argparse.ArgumentParser(description="Quick include-self vs exclude-self trial effect check on subject E trials.")
    parser.add_argument("--target_subject", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--eegnet_epochs", type=int, default=10)
    parser.add_argument("--hard_k", type=int, default=20)
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    _, _, _, x_eval_2d, x_eval_4d, y_eval = load_subject_split(args.target_subject, DATA_ROOT_2B)
    x_ex_2d, x_ex_4d, y_ex = load_training_pool(args.target_subject, DATA_ROOT_2B, include_self=False)
    x_in_2d, x_in_4d, y_in = load_training_pool(args.target_subject, DATA_ROOT_2B, include_self=True)

    results = []

    for setting, (x2, x4, ytr) in {
        "exclude_self": (x_ex_2d, x_ex_4d, y_ex),
        "include_self": (x_in_2d, x_in_4d, y_in),
    }.items():
        pred, conf, acc = evaluate_csp_lda(x2, ytr, x_eval_2d, y_eval)
        for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
            results.append([args.target_subject, trial_idx, int(y_true), "csp_lda", setting, int(y_hat), int(y_hat == y_true), float(c)])

        pred, conf, acc = evaluate_mdm(x2, ytr, x_eval_2d, y_eval)
        for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
            results.append([args.target_subject, trial_idx, int(y_true), "mdm", setting, int(y_hat), int(y_hat == y_true), float(c)])

        pred, conf, acc = evaluate_eegnet(x4, ytr, x_eval_4d, y_eval, seed=args.seed, epochs=args.eegnet_epochs)
        for trial_idx, (y_true, y_hat, c) in enumerate(zip(y_eval, pred, conf), start=1):
            results.append([args.target_subject, trial_idx, int(y_true), "eegnet", setting, int(y_hat), int(y_hat == y_true), float(c)])

    detail_csv = output_dir / f"sub{args.target_subject}_self_inclusion_trial_detail.csv"
    with open(detail_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["target_subject", "trial_idx", "label", "method", "setting", "pred", "correct", "confidence"])
        writer.writerows(results)

    import pandas as pd

    df = pd.DataFrame(
        results,
        columns=["target_subject", "trial_idx", "label", "method", "setting", "pred", "correct", "confidence"],
    )

    summary_rows = []
    consensus = {}
    for method in ["csp_lda", "mdm", "eegnet"]:
        sub = df[df["method"] == method]
        ex = sub[sub["setting"] == "exclude_self"].sort_values("trial_idx")
        inc = sub[sub["setting"] == "include_self"].sort_values("trial_idx")
        ex_wrong = set(ex.loc[ex["correct"] == 0, "trial_idx"].tolist())
        inc_wrong = set(inc.loc[inc["correct"] == 0, "trial_idx"].tolist())
        consensus[method] = {
            "exclude_wrong": ex_wrong,
            "include_wrong": inc_wrong,
        }
        summary_rows.append(
            {
                "target_subject": args.target_subject,
                "method": method,
                "exclude_acc": round(float(ex["correct"].mean()), 4),
                "include_acc": round(float(inc["correct"].mean()), 4),
                "delta_acc": round(float(inc["correct"].mean() - ex["correct"].mean()), 4),
                "prediction_agreement": round(float((ex["pred"].values == inc["pred"].values).mean()), 4),
                "wrong_jaccard": round(jaccard(ex_wrong, inc_wrong), 4),
                "hard_overlap_at_k": round(overlap_at_k(ex["confidence"].values, inc["confidence"].values, args.hard_k), 4),
                "exclude_wrong_count": len(ex_wrong),
                "include_wrong_count": len(inc_wrong),
            }
        )

    summary_df = pd.DataFrame(summary_rows)
    summary_csv = output_dir / f"sub{args.target_subject}_self_inclusion_summary.csv"
    summary_df.to_csv(summary_csv, index=False)

    ex_consensus = [sum(trial in consensus[m]["exclude_wrong"] for m in consensus) for trial in range(1, len(y_eval) + 1)]
    inc_consensus = [sum(trial in consensus[m]["include_wrong"] for m in consensus) for trial in range(1, len(y_eval) + 1)]
    consensus_df = pd.DataFrame(
        {
            "trial_idx": np.arange(1, len(y_eval) + 1),
            "label": y_eval,
            "exclude_wrong_methods": ex_consensus,
            "include_wrong_methods": inc_consensus,
        }
    )
    consensus_csv = output_dir / f"sub{args.target_subject}_self_inclusion_consensus.csv"
    consensus_df.to_csv(consensus_csv, index=False)

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    x = np.arange(1, len(y_eval) + 1)
    axes[0].plot(x, ex_consensus, label="Exclude-self wrong count", color="#1b9e77", linewidth=1.8)
    axes[0].plot(x, inc_consensus, label="Include-self wrong count", color="#d95f02", linewidth=1.5, alpha=0.85)
    axes[0].set_ylabel("# wrong methods")
    axes[0].set_title(f"Sub{args.target_subject} E-trial difficulty profile: include-self vs exclude-self")
    axes[0].grid(alpha=0.2)
    axes[0].legend(frameon=False)

    for method, color in [("csp_lda", "#7f3c8d"), ("mdm", "#e66101"), ("eegnet", "#1E88E5")]:
        sub = df[(df["method"] == method) & (df["setting"] == "exclude_self")].sort_values("trial_idx")
        axes[1].plot(x, sub["correct"].rolling(10, min_periods=1).mean(), label=f"{method} excl", linewidth=1.7, alpha=0.9, color=color)
    axes[1].set_xlabel("E-trial index")
    axes[1].set_ylabel("Rolling acc@10")
    axes[1].grid(alpha=0.2)
    axes[1].legend(frameon=False, ncol=3, fontsize=9)
    plot_path = output_dir / f"sub{args.target_subject}_self_inclusion_overview.png"
    fig.tight_layout()
    fig.savefig(plot_path, dpi=180, bbox_inches="tight")
    plt.close(fig)

    md_path = output_dir / f"sub{args.target_subject}_self_inclusion_summary.md"
    lines = [
        f"# Sub{args.target_subject} Self-Inclusion Quick Check",
        "",
        "这次快测固定用目标被试的 `E.mat` 试次做未见评估，只改变训练池是否包含目标被试自己的 `T.mat`。",
        "",
        summary_df.to_markdown(index=False),
        "",
        f"- 输出细节: `{detail_csv}`",
        f"- 输出汇总: `{summary_csv}`",
        f"- 共识坏 trial: `{consensus_csv}`",
        f"- 可视化: `{plot_path}`",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"DETAIL_CSV: {detail_csv}")
    print(f"SUMMARY_CSV: {summary_csv}")
    print(f"CONSENSUS_CSV: {consensus_csv}")
    print(f"PLOT_PNG: {plot_path}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
