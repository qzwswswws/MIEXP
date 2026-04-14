import argparse
import csv
import gc
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split

from pilot_filtered_loso_from_classical_consensus import (
    DATA_ROOT_2B,
    ConformerB2,
    EEGNet,
    evaluate_csp_lda,
    evaluate_diag_lda,
    evaluate_mdm,
    load_subject_files,
    set_seed,
)


BASE_WEIGHT_MAP = {0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}


def run_epoch_logits_weighted(model, x, y, optimizer=None, sample_weights=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    criterion = nn.CrossEntropyLoss(reduction="none")
    total_correct = 0
    total_loss = 0.0
    batch_size = 128

    if sample_weights is not None and not torch.is_tensor(sample_weights):
        sample_weights = torch.as_tensor(sample_weights, dtype=torch.float32, device=device)
    elif torch.is_tensor(sample_weights):
        sample_weights = sample_weights.to(device=device, dtype=torch.float32)

    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        losses = criterion(logits, yb)
        if train_mode and sample_weights is not None:
            wb = sample_weights[idx]
            loss = (losses * wb).sum() / torch.clamp(wb.sum(), min=1e-8)
        else:
            loss = losses.mean()

        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        total_loss += loss.item() * yb.size(0)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


def train_and_eval_eegnet_weighted(x_train_4d, y_train, sample_weights, x_test_4d, y_test, seed: int, epochs: int):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train_4d[tr_idx], x_train_4d[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    w_tr = np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)
    w_tr_t = torch.from_numpy(w_tr).float().to(device)

    model = EEGNet(n_classes=2, n_channels=2, n_samples=1000).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits_weighted(model, v_tr, l_tr, optimizer=optimizer, sample_weights=w_tr_t, device=device)
        with torch.no_grad():
            _, va_acc = run_epoch_logits_weighted(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    with torch.no_grad():
        _, te_acc = run_epoch_logits_weighted(model, v_te, l_te, device=device)
    return float(te_acc), float(best_val_acc)


def train_and_eval_conformer_weighted(x_train_4d, y_train, sample_weights, x_test_4d, y_test, seed: int, epochs: int):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train_4d[tr_idx], x_train_4d[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    w_tr = np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)
    w_tr_t = torch.from_numpy(w_tr).float().to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits_weighted(model, v_tr, l_tr, optimizer=optimizer, sample_weights=w_tr_t, device=device)
        with torch.no_grad():
            _, va_acc = run_epoch_logits_weighted(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is not None:
        model.load_state_dict(best_state)
    with torch.no_grad():
        _, te_acc = run_epoch_logits_weighted(model, v_te, l_te, device=device)
    return float(te_acc), float(best_val_acc)


def train_and_predict_nn(model_ctor, lr: float, x_train_4d, y_train, x_test_4d, y_test, seed: int, epochs: int, sample_weights=None):
    mean = float(x_train_4d.mean())
    std = float(x_train_4d.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train_4d[tr_idx], x_train_4d[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    w_tr = None if sample_weights is None else np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test_4d - mean) / std).astype(np.float32)).to(device)
    w_tr_t = None if w_tr is None else torch.from_numpy(w_tr).float().to(device)

    model = model_ctor().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    best_val_acc = -1.0
    best_state = None
    for _ in range(epochs):
        run_epoch_logits_weighted(model, v_tr, l_tr, optimizer=optimizer, sample_weights=w_tr_t, device=device)
        with torch.no_grad():
            _, va_acc = run_epoch_logits_weighted(model, v_va, l_va, device=device)
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    model.eval()
    with torch.no_grad():
        outputs = model(v_te)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        prob = torch.softmax(logits, dim=1).cpu().numpy()
        pred = prob.argmax(axis=1).astype(np.int64)
        conf = np.abs(prob[:, 1] - prob[:, 0]).astype(float)
    te_acc = float((pred == y_test).mean())
    result = (te_acc, float(best_val_acc), pred, conf)

    # Source-CV repeatedly trains many short-lived networks. Explicit cleanup
    # avoids CUDA allocator fragmentation between consecutive held-out subjects.
    del model, optimizer, v_tr, l_tr, v_va, l_va, v_te, w_tr_t
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()

    return result


def score_source_trials(target_subject: int):
    subject_cache = {}
    for subject in range(1, 10):
        subject_cache[subject] = load_subject_files(subject, DATA_ROOT_2B)

    source_subjects = [s for s in range(1, 10) if s != target_subject]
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
            score_rows.append(
                {
                    "outer_target_subject": target_subject,
                    "scored_subject": eval_subject,
                    "file": row["file"],
                    "local_trial_idx": row["local_trial_idx"],
                    "label": row["label"],
                    "n_wrong_methods": n_wrong,
                    "quality_score": quality_score,
                }
            )
    return pd.DataFrame(score_rows), subject_cache


def build_weight_table(score_df: pd.DataFrame, downweight_frac: float):
    df = score_df.copy()
    df["base_weight"] = df["n_wrong_methods"].map(BASE_WEIGHT_MAP).astype(float)
    df["quality_rank_pct"] = (
        df.groupby(["scored_subject", "label"])["quality_score"]
        .rank(method="first", pct=True, ascending=True)
        .astype(float)
    )
    df["is_bottom_frac"] = (df["quality_rank_pct"] <= downweight_frac).astype(int)
    df["sample_weight"] = np.where(df["is_bottom_frac"] == 1, df["base_weight"], 1.0)
    return df


def build_random_weight_table(weight_df: pd.DataFrame, seed: int):
    rng = np.random.default_rng(seed)
    df = weight_df.copy()
    df["random_is_bottom_frac"] = 0
    df["random_sample_weight"] = 1.0

    for (_, _), group in df.groupby(["scored_subject", "label"], sort=False):
        target_idx = group.loc[group["is_bottom_frac"] == 1].index.to_numpy()
        k = len(target_idx)
        if k == 0:
            continue
        candidate_idx = group.index.to_numpy()
        chosen_idx = rng.choice(candidate_idx, size=k, replace=False)
        weight_pool = group.loc[target_idx, "sample_weight"].to_numpy(dtype=float).copy()
        rng.shuffle(weight_pool)
        df.loc[chosen_idx, "random_is_bottom_frac"] = 1
        df.loc[chosen_idx, "random_sample_weight"] = weight_pool
    return df


def parse_args():
    parser = argparse.ArgumentParser(description="Weighted v2 pilot: classical consensus -> unfiltered/filtered/weighted LOSO.")
    parser.add_argument("--target_subject", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bad_threshold", type=int, default=2)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--eegnet_epochs", type=int, default=4)
    parser.add_argument("--conformer_epochs", type=int, default=4)
    parser.add_argument(
        "--models",
        type=str,
        default="eegnet,conformer_b2",
        help="Comma-separated subset of models to run: eegnet, conformer_b2",
    )
    parser.add_argument(
        "--include_random_weighted",
        action="store_true",
        help="Add a random-weighted control with matched downweight count and matched weight multiset per subject×class.",
    )
    parser.add_argument("--output_dir", type=str, required=True)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    requested_models = [m.strip() for m in args.models.split(",") if m.strip()]
    allowed_models = {"eegnet", "conformer_b2"}
    invalid = sorted(set(requested_models) - allowed_models)
    if invalid:
        raise ValueError(f"Unsupported models: {invalid}. Allowed: {sorted(allowed_models)}")
    if not requested_models:
        raise ValueError("At least one model must be specified via --models")

    score_df, subject_cache = score_source_trials(args.target_subject)
    weight_df = build_weight_table(score_df, args.downweight_frac)
    random_weight_df = build_random_weight_table(weight_df, args.seed) if args.include_random_weighted else None

    source_subjects = [s for s in range(1, 10) if s != args.target_subject]
    source_train_rows = []
    for src_subject in source_subjects:
        source_train_rows.extend(subject_cache[src_subject][0])
    target_eval_rows = subject_cache[args.target_subject][1]

    score_csv = output_dir / f"sub{args.target_subject}_source_trial_scores.csv"
    weight_csv = output_dir / f"sub{args.target_subject}_weighted_trial_scores.csv"
    score_df.to_csv(score_csv, index=False)
    weight_df.to_csv(weight_csv, index=False)
    random_weight_csv = None
    if random_weight_df is not None:
        random_weight_csv = output_dir / f"sub{args.target_subject}_random_weighted_trial_scores.csv"
        random_weight_df.to_csv(random_weight_csv, index=False)

    weight_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): float(row["sample_weight"])
        for _, row in weight_df.iterrows()
    }
    filtered_key = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): int(row["n_wrong_methods"] >= args.bad_threshold)
        for _, row in weight_df.iterrows()
    }

    filtered_rows = [
        row for row in source_train_rows
        if filtered_key.get((row["subject"], row["file"], row["local_trial_idx"]), 0) == 0
    ]
    weighted_rows = list(source_train_rows)
    weighted_weights = np.asarray(
        [weight_key.get((row["subject"], row["file"], row["local_trial_idx"]), 1.0) for row in weighted_rows],
        dtype=np.float32,
    )
    random_weight_key = (
        {
            (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): float(row["random_sample_weight"])
            for _, row in random_weight_df.iterrows()
        }
        if random_weight_df is not None
        else {}
    )
    random_weighted_weights = (
        np.asarray(
            [random_weight_key.get((row["subject"], row["file"], row["local_trial_idx"]), 1.0) for row in weighted_rows],
            dtype=np.float32,
        )
        if random_weight_df is not None
        else None
    )

    x_test_4d = np.stack([row["x4d"] for row in target_eval_rows], axis=0)
    y_test = np.asarray([row["label"] for row in target_eval_rows], dtype=np.int64)

    x_train_unf = np.stack([row["x4d"] for row in source_train_rows], axis=0)
    y_train_unf = np.asarray([row["label"] for row in source_train_rows], dtype=np.int64)
    x_train_flt = np.stack([row["x4d"] for row in filtered_rows], axis=0)
    y_train_flt = np.asarray([row["label"] for row in filtered_rows], dtype=np.int64)
    x_train_wgt = np.stack([row["x4d"] for row in weighted_rows], axis=0)
    y_train_wgt = np.asarray([row["label"] for row in weighted_rows], dtype=np.int64)

    result_rows = []
    detail_rows = []
    for model_name in requested_models:
        if model_name == "eegnet":
            te, va, pred, conf = train_and_predict_nn(
                lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
                1e-3,
                x_train_unf,
                y_train_unf,
                x_test_4d,
                y_test,
                args.seed,
                args.eegnet_epochs,
            )
            result_rows.append({"model": model_name, "setting": "unfiltered", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_unf), "effective_weight_sum": float(len(y_train_unf))})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "unfiltered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            te, va, pred, conf = train_and_predict_nn(
                lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
                1e-3,
                x_train_flt,
                y_train_flt,
                x_test_4d,
                y_test,
                args.seed,
                args.eegnet_epochs,
            )
            result_rows.append({"model": model_name, "setting": "filtered", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_flt), "effective_weight_sum": float(len(y_train_flt))})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "filtered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            te, va, pred, conf = train_and_predict_nn(
                lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
                1e-3,
                x_train_wgt,
                y_train_wgt,
                x_test_4d,
                y_test,
                args.seed,
                args.eegnet_epochs,
                sample_weights=weighted_weights,
            )
            result_rows.append({"model": model_name, "setting": "weighted", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_wgt), "effective_weight_sum": float(weighted_weights.sum())})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "weighted", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            if random_weighted_weights is not None:
                te, va, pred, conf = train_and_predict_nn(
                    lambda: EEGNet(n_classes=2, n_channels=2, n_samples=1000),
                    1e-3,
                    x_train_wgt,
                    y_train_wgt,
                    x_test_4d,
                    y_test,
                    args.seed,
                    args.eegnet_epochs,
                    sample_weights=random_weighted_weights,
                )
                result_rows.append({"model": model_name, "setting": "random_weighted", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_wgt), "effective_weight_sum": float(random_weighted_weights.sum())})
                for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                    detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "random_weighted", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
        else:
            te, va, pred, conf = train_and_predict_nn(
                lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
                2e-4,
                x_train_unf,
                y_train_unf,
                x_test_4d,
                y_test,
                args.seed,
                args.conformer_epochs,
            )
            result_rows.append({"model": model_name, "setting": "unfiltered", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_unf), "effective_weight_sum": float(len(y_train_unf))})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "unfiltered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            te, va, pred, conf = train_and_predict_nn(
                lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
                2e-4,
                x_train_flt,
                y_train_flt,
                x_test_4d,
                y_test,
                args.seed,
                args.conformer_epochs,
            )
            result_rows.append({"model": model_name, "setting": "filtered", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_flt), "effective_weight_sum": float(len(y_train_flt))})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "filtered", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            te, va, pred, conf = train_and_predict_nn(
                lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
                2e-4,
                x_train_wgt,
                y_train_wgt,
                x_test_4d,
                y_test,
                args.seed,
                args.conformer_epochs,
                sample_weights=weighted_weights,
            )
            result_rows.append({"model": model_name, "setting": "weighted", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_wgt), "effective_weight_sum": float(weighted_weights.sum())})
            for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "weighted", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})
            if random_weighted_weights is not None:
                te, va, pred, conf = train_and_predict_nn(
                    lambda: ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True),
                    2e-4,
                    x_train_wgt,
                    y_train_wgt,
                    x_test_4d,
                    y_test,
                    args.seed,
                    args.conformer_epochs,
                    sample_weights=random_weighted_weights,
                )
                result_rows.append({"model": model_name, "setting": "random_weighted", "target_subject": args.target_subject, "test_acc": te, "best_val_acc": va, "train_trials": len(y_train_wgt), "effective_weight_sum": float(random_weighted_weights.sum())})
                for idx, (row, y_hat, c) in enumerate(zip(target_eval_rows, pred, conf), start=1):
                    detail_rows.append({"target_subject": args.target_subject, "seed": args.seed, "model": model_name, "setting": "random_weighted", "trial_idx": idx, "file": row["file"], "local_trial_idx": row["local_trial_idx"], "label": int(row["label"]), "pred": int(y_hat), "correct": int(y_hat == row["label"]), "confidence": float(c)})

    result_df = pd.DataFrame(result_rows)
    result_csv = output_dir / f"sub{args.target_subject}_weighted_loso_compare.csv"
    result_df.to_csv(result_csv, index=False)
    detail_df = pd.DataFrame(detail_rows)
    detail_csv = output_dir / f"sub{args.target_subject}_weighted_loso_trial_detail.csv"
    detail_df.to_csv(detail_csv, index=False)

    group_summary = (
        weight_df.groupby(["scored_subject", "label"])
        .agg(
            n_trials=("sample_weight", "size"),
            hard_bad_count=("n_wrong_methods", lambda s: int((s >= args.bad_threshold).sum())),
            downweighted_count=("sample_weight", lambda s: int((s < 1.0).sum())),
            min_weight=("sample_weight", "min"),
            mean_weight=("sample_weight", "mean"),
        )
        .reset_index()
    )
    group_summary_csv = output_dir / f"sub{args.target_subject}_weight_group_summary.csv"
    group_summary.to_csv(group_summary_csv, index=False)

    plt.figure(figsize=(11, 5))
    models = requested_models
    settings = ["unfiltered", "filtered", "weighted"] + (["random_weighted"] if random_weighted_weights is not None else [])
    colors = {"unfiltered": "#7f7f7f", "filtered": "#d95f02", "weighted": "#1b9e77", "random_weighted": "#7570b3"}
    x = np.arange(len(models))
    width = 0.18 if len(settings) == 4 else 0.22
    offsets = {
        setting: (idx - (len(settings) - 1) / 2) * width
        for idx, setting in enumerate(settings)
    }
    for setting in settings:
        vals = [
            float(result_df[(result_df.model == model) & (result_df.setting == setting)]["test_acc"].iloc[0])
            for model in models
        ]
        plt.bar(x + offsets[setting], vals, width=width, label=setting, color=colors[setting])
    model_tick_labels = {"eegnet": "EEGNet", "conformer_b2": "ConformerB2"}
    plt.xticks(x, [model_tick_labels[m] for m in models])
    plt.ylabel("Target E accuracy")
    plt.ylim(0.2, 1.0)
    plt.title(
        f"Sub{args.target_subject} LOSO compare: unfiltered vs filtered vs weighted\n"
        f"classical-consensus score, downweight bottom {args.downweight_frac:.0%} per subject×class"
    )
    plt.grid(axis="y", alpha=0.2)
    plt.legend(frameon=False)
    plot_path = output_dir / f"sub{args.target_subject}_weighted_loso_compare.png"
    plt.tight_layout()
    plt.savefig(plot_path, dpi=180, bbox_inches="tight")
    plt.close()

    md_path = output_dir / f"sub{args.target_subject}_weighted_loso_compare.md"
    removed = len(source_train_rows) - len(filtered_rows)
    downweighted = int((weighted_weights < 1.0).sum())
    lines = [
        f"# Weighted LOSO Pilot on Sub{args.target_subject}",
        "",
        f"- Source T trials total: `{len(source_train_rows)}`",
        f"- Hard-filter removed: `{removed}` ({removed / max(len(source_train_rows),1):.2%})",
        f"- Weighted-downweighted trials: `{downweighted}` ({downweighted / max(len(source_train_rows),1):.2%})",
        f"- Weighted effective sample sum: `{weighted_weights.sum():.1f}`",
        f"- Weighted rule: bottom `{args.downweight_frac:.0%}` within each subject×class get weights by wrong-count map `{BASE_WEIGHT_MAP}`",
        f"- Random-weighted control: `{'enabled' if random_weighted_weights is not None else 'disabled'}`",
        "",
        "## Model comparison",
        "",
        result_df.to_markdown(index=False),
        "",
        "## Group summary",
        "",
        group_summary.to_markdown(index=False),
        "",
        f"- Raw score CSV: `{score_csv}`",
        f"- Weighted score CSV: `{weight_csv}`",
        f"- Random weighted score CSV: `{random_weight_csv}`" if random_weight_csv is not None else "- Random weighted score CSV: `None`",
        f"- Result CSV: `{result_csv}`",
        f"- Trial detail CSV: `{detail_csv}`",
        f"- Plot: `{plot_path}`",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"SCORE_CSV: {score_csv}")
    print(f"WEIGHT_CSV: {weight_csv}")
    if random_weight_csv is not None:
        print(f"RANDOM_WEIGHT_CSV: {random_weight_csv}")
    print(f"RESULT_CSV: {result_csv}")
    print(f"DETAIL_CSV: {detail_csv}")
    print(f"GROUP_SUMMARY_CSV: {group_summary_csv}")
    print(f"PLOT_PNG: {plot_path}")
    print(f"SUMMARY_MD: {md_path}")


if __name__ == "__main__":
    main()
