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
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split

from pilot_filtered_loso_from_classical_consensus import (
    DATA_ROOT_2B,
    ConformerB2,
    load_subject_files,
    set_seed,
)
from pilot_weighted_loso_from_classical_consensus import (
    build_weight_table,
    score_source_trials,
)


ROOT = Path("/home/woqiu/下载/git/MI_Algorithm_Workbench")
VARIANT_ORDER = ["unweighted", "classic_weighted", "self_paced", "loss_drop_protected"]
VARIANT_LABELS = {
    "unweighted": "Unweighted",
    "classic_weighted": "Classic weighted",
    "self_paced": "Self-paced",
    "loss_drop_protected": "Loss-drop protected",
}
VARIANT_COLORS = {
    "unweighted": "#7F7F7F",
    "classic_weighted": "#1B9E77",
    "self_paced": "#D95F02",
    "loss_drop_protected": "#7570B3",
}


def rows_to_x4d_y(rows):
    x = np.stack([row["x4d"] for row in rows], axis=0)
    y = np.asarray([row["label"] for row in rows], dtype=np.int64)
    return x, y


def row_key(row):
    return (int(row["subject"]), row["file"], int(row["local_trial_idx"]))


def classic_weight_array_for_rows(rows, target_subject, downweight_frac):
    score_df, _ = score_source_trials(target_subject)
    weight_df = build_weight_table(score_df, downweight_frac)
    lookup = {
        (int(row["scored_subject"]), row["file"], int(row["local_trial_idx"])): float(row["sample_weight"])
        for _, row in weight_df.iterrows()
    }
    weights = np.asarray([lookup.get(row_key(row), 1.0) for row in rows], dtype=np.float32)
    return weights, score_df, weight_df


def rank_pct(values, ascending=True):
    values = np.asarray(values, dtype=float)
    order = np.argsort(values if ascending else -values, kind="mergesort")
    ranks = np.empty_like(order, dtype=float)
    ranks[order] = np.arange(1, len(values) + 1, dtype=float)
    return ranks / max(len(values), 1)


def groupwise_reliability_weights(
    reliability,
    subjects,
    labels,
    downweight_frac,
    min_weight,
    high_low_weight,
):
    weights = np.ones(len(reliability), dtype=np.float32)
    downweighted = np.zeros(len(reliability), dtype=np.int64)
    for subject in np.unique(subjects):
        for label in np.unique(labels):
            idx = np.where((subjects == subject) & (labels == label))[0]
            if len(idx) == 0:
                continue
            rel = reliability[idx]
            threshold = float(np.quantile(rel, downweight_frac))
            low_mask = rel <= threshold
            low_idx = idx[low_mask]
            if len(low_idx) == 0:
                continue
            low_rel = reliability[low_idx]
            lo = float(low_rel.min())
            hi = float(low_rel.max())
            if hi - lo < 1e-8:
                scaled = np.zeros(len(low_idx), dtype=np.float32)
            else:
                scaled = ((low_rel - lo) / (hi - lo)).astype(np.float32)
            weights[low_idx] = min_weight + scaled * (high_low_weight - min_weight)
            downweighted[low_idx] = 1
    return weights, downweighted


def groupwise_loss_drop_protected_weights(
    loss_ema,
    loss_drop,
    conf_ema,
    correct_ema,
    subjects,
    labels,
    downweight_frac,
    min_weight,
    high_low_weight,
    protect_drop_quantile,
    protect_correct_min,
):
    weights = np.ones(len(loss_ema), dtype=np.float32)
    downweighted = np.zeros(len(loss_ema), dtype=np.int64)
    protected = np.zeros(len(loss_ema), dtype=np.int64)
    bad_score = np.zeros(len(loss_ema), dtype=np.float32)

    for subject in np.unique(subjects):
        for label in np.unique(labels):
            idx = np.where((subjects == subject) & (labels == label))[0]
            if len(idx) == 0:
                continue

            loss_rank = rank_pct(loss_ema[idx], ascending=True)
            drop_rank = rank_pct(loss_drop[idx], ascending=True)
            conf_rank = rank_pct(conf_ema[idx], ascending=True)
            correct_rank = np.clip(correct_ema[idx], 0.0, 1.0)

            group_bad_score = (
                0.55 * loss_rank
                + 0.25 * (1.0 - drop_rank)
                + 0.10 * (1.0 - conf_rank)
                + 0.10 * (1.0 - correct_rank)
            ).astype(np.float32)
            bad_score[idx] = group_bad_score

            # Difficult-but-learnable trials are protected: high loss is tolerated
            # if the model is actively reducing the loss or has become stable/correct.
            group_protected = (drop_rank >= protect_drop_quantile) | (correct_rank >= protect_correct_min)
            protected[idx[group_protected]] = 1

            candidate_idx = idx[~group_protected]
            if len(candidate_idx) == 0:
                continue
            candidate_bad = bad_score[candidate_idx]
            if len(candidate_idx) == 1:
                selected_idx = candidate_idx
            else:
                threshold = float(np.quantile(candidate_bad, 1.0 - downweight_frac))
                selected_idx = candidate_idx[candidate_bad >= threshold]
            if len(selected_idx) == 0:
                continue

            selected_bad = bad_score[selected_idx]
            lo = float(selected_bad.min())
            hi = float(selected_bad.max())
            if hi - lo < 1e-8:
                scaled = np.ones(len(selected_idx), dtype=np.float32)
            else:
                scaled = ((selected_bad - lo) / (hi - lo)).astype(np.float32)
            # Higher bad score receives lower weight.
            weights[selected_idx] = high_low_weight - scaled * (high_low_weight - min_weight)
            downweighted[selected_idx] = 1

    return weights, downweighted, protected, bad_score


def run_weighted_epoch(model, x, y, optimizer, sample_weights, device):
    model.train()
    criterion = nn.CrossEntropyLoss(reduction="none")
    perm = torch.randperm(x.size(0), device=device)
    batch_size = 64
    total_correct = 0
    total_loss = 0.0

    for start in range(0, x.size(0), batch_size):
        idx = perm[start : start + batch_size]
        xb, yb = x[idx].contiguous(), y[idx].contiguous()
        wb = sample_weights[idx]
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        losses = criterion(logits, yb)
        loss = (losses * wb).sum() / torch.clamp(wb.sum(), min=1e-8)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += float(loss.item()) * len(idx)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


@torch.no_grad()
def predict_with_metrics(model, x, y, device):
    model.eval()
    criterion = nn.CrossEntropyLoss(reduction="none")
    batch_size = 128
    losses, preds, confs = [], [], []
    total_correct = 0
    total_loss = 0.0
    for start in range(0, x.size(0), batch_size):
        xb = x[start : start + batch_size].contiguous()
        yb = y[start : start + batch_size].contiguous()
        outputs = model(xb)
        logits = outputs[1] if isinstance(outputs, tuple) else outputs
        loss_vec = criterion(logits, yb)
        prob = torch.softmax(logits, dim=1)
        pred = prob.argmax(dim=1)
        conf = torch.abs(prob[:, 1] - prob[:, 0])
        losses.append(loss_vec.detach().cpu().numpy())
        preds.append(pred.detach().cpu().numpy())
        confs.append(conf.detach().cpu().numpy())
        total_loss += float(loss_vec.sum().item())
        total_correct += int((pred == yb).sum().item())
    n = max(x.size(0), 1)
    return (
        total_loss / n,
        total_correct / n,
        np.concatenate(losses),
        np.concatenate(preds).astype(np.int64),
        np.concatenate(confs).astype(float),
    )


def train_and_predict_conformer_static(train_rows, target_rows, seed, epochs, sample_weights=None):
    set_seed(seed)
    x_train, y_train = rows_to_x4d_y(train_rows)
    x_test, y_test = rows_to_x4d_y(target_rows)
    mean = float(x_train.mean())
    std = float(x_train.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train[tr_idx], x_train[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    if sample_weights is None:
        w_tr = np.ones(len(tr_idx), dtype=np.float32)
    else:
        w_tr = np.asarray(sample_weights, dtype=np.float32)[tr_idx]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)
    best_val_acc = -1.0
    best_state = None
    weight_tensor = torch.from_numpy(w_tr).float().to(device)

    for _ in range(epochs):
        run_weighted_epoch(model, v_tr, l_tr, optimizer, weight_tensor, device)
        _, val_acc, _, _, _ = predict_with_metrics(model, v_va, l_va, device)
        if val_acc > best_val_acc:
            best_val_acc = float(val_acc)
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    _, test_acc, _, pred, conf = predict_with_metrics(model, v_te, l_te, device)
    return float(test_acc), float(best_val_acc), pred, conf


def train_and_predict_conformer_self_paced(
    train_rows,
    target_rows,
    seed,
    epochs,
    warmup_epochs,
    downweight_frac,
    min_weight,
    high_low_weight,
    ema_beta,
    strategy,
    protect_drop_quantile,
    protect_correct_min,
):
    set_seed(seed)
    x_train, y_train = rows_to_x4d_y(train_rows)
    x_test, y_test = rows_to_x4d_y(target_rows)
    mean = float(x_train.mean())
    std = float(x_train.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train))
    tr_idx, va_idx = train_test_split(idx_all, test_size=0.1, random_state=seed, stratify=y_train)
    x_tr, x_va = x_train[tr_idx], x_train[va_idx]
    y_tr, y_va = y_train[tr_idx], y_train[va_idx]
    tr_rows = [train_rows[i] for i in tr_idx]

    tr_subjects = np.asarray([int(row["subject"]) for row in tr_rows], dtype=np.int64)
    tr_labels = np.asarray([int(row["label"]) for row in tr_rows], dtype=np.int64)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32)).to(device)
    l_tr = torch.from_numpy(y_tr).long().to(device)
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32)).to(device)
    l_va = torch.from_numpy(y_va).long().to(device)
    v_te = torch.from_numpy(((x_test - mean) / std).astype(np.float32)).to(device)
    l_te = torch.from_numpy(y_test).long().to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)

    weights = np.ones(len(tr_idx), dtype=np.float32)
    downweighted = np.zeros(len(tr_idx), dtype=np.int64)
    protected = np.zeros(len(tr_idx), dtype=np.int64)
    bad_score = np.zeros(len(tr_idx), dtype=np.float32)
    loss_ema = None
    conf_ema = None
    correct_ema = None
    prev_loss_ema = None
    reliability = np.ones(len(tr_idx), dtype=np.float32)

    best_val_acc = -1.0
    best_state = None
    epoch_rows = []

    for epoch in range(1, epochs + 1):
        weight_tensor = torch.from_numpy(weights).float().to(device)
        train_loss, train_acc = run_weighted_epoch(model, v_tr, l_tr, optimizer, weight_tensor, device)
        val_loss, val_acc, _, _, _ = predict_with_metrics(model, v_va, l_va, device)

        train_eval_loss, train_eval_acc, loss_vec, pred_vec, conf_vec = predict_with_metrics(model, v_tr, l_tr, device)
        correct_vec = (pred_vec == y_tr).astype(np.float32)

        if loss_ema is None:
            loss_ema = loss_vec.astype(float)
            conf_ema = conf_vec.astype(float)
            correct_ema = correct_vec.astype(float)
            loss_drop = np.zeros_like(loss_ema)
        else:
            prev_loss_ema = loss_ema.copy()
            loss_ema = ema_beta * loss_ema + (1.0 - ema_beta) * loss_vec
            conf_ema = ema_beta * conf_ema + (1.0 - ema_beta) * conf_vec
            correct_ema = ema_beta * correct_ema + (1.0 - ema_beta) * correct_vec
            loss_drop = prev_loss_ema - loss_ema

        loss_good = 1.0 - rank_pct(loss_ema, ascending=True)
        conf_good = rank_pct(conf_ema, ascending=True)
        drop_good = rank_pct(loss_drop, ascending=True)
        reliability = (
            0.45 * loss_good
            + 0.25 * conf_good
            + 0.20 * correct_ema
            + 0.10 * drop_good
        ).astype(np.float32)

        if epoch >= warmup_epochs:
            if strategy == "self_paced":
                weights, downweighted = groupwise_reliability_weights(
                    reliability,
                    tr_subjects,
                    tr_labels,
                    downweight_frac=downweight_frac,
                    min_weight=min_weight,
                    high_low_weight=high_low_weight,
                )
                protected = np.zeros(len(tr_idx), dtype=np.int64)
                bad_score = (1.0 - reliability).astype(np.float32)
            elif strategy == "loss_drop_protected":
                weights, downweighted, protected, bad_score = groupwise_loss_drop_protected_weights(
                    loss_ema=loss_ema,
                    loss_drop=loss_drop,
                    conf_ema=conf_ema,
                    correct_ema=correct_ema,
                    subjects=tr_subjects,
                    labels=tr_labels,
                    downweight_frac=downweight_frac,
                    min_weight=min_weight,
                    high_low_weight=high_low_weight,
                    protect_drop_quantile=protect_drop_quantile,
                    protect_correct_min=protect_correct_min,
                )
            else:
                raise ValueError(f"Unsupported dynamic weighting strategy: {strategy}")
        else:
            weights = np.ones(len(tr_idx), dtype=np.float32)
            downweighted = np.zeros(len(tr_idx), dtype=np.int64)
            protected = np.zeros(len(tr_idx), dtype=np.int64)
            bad_score = np.zeros(len(tr_idx), dtype=np.float32)

        if val_acc > best_val_acc:
            best_val_acc = float(val_acc)
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

        epoch_rows.append(
            {
                "epoch": epoch,
                "train_loss_weighted": float(train_loss),
                "train_acc_weighted": float(train_acc),
                "train_loss_eval": float(train_eval_loss),
                "train_acc_eval": float(train_eval_acc),
                "val_loss": float(val_loss),
                "val_acc": float(val_acc),
                "best_val_acc_so_far": float(best_val_acc),
                "mean_weight_next": float(weights.mean()),
                "min_weight_next": float(weights.min()),
                "downweighted_count_next": int(downweighted.sum()),
                "protected_count_next": int(protected.sum()),
                "mean_reliability": float(reliability.mean()),
                "mean_bad_score": float(bad_score.mean()),
                "mean_loss_ema": float(loss_ema.mean()),
                "mean_conf_ema": float(conf_ema.mean()),
                "mean_correct_ema": float(correct_ema.mean()),
            }
        )

    if best_state is not None:
        model.load_state_dict(best_state)

    _, test_acc, _, pred, conf = predict_with_metrics(model, v_te, l_te, device)

    source_rows = []
    train_idx_to_local = {int(original_idx): local_idx for local_idx, original_idx in enumerate(tr_idx)}
    for original_idx, row in enumerate(train_rows):
        local_idx = train_idx_to_local.get(original_idx)
        record = {
            "subject": int(row["subject"]),
            "file": row["file"],
            "local_trial_idx": int(row["local_trial_idx"]),
            "label": int(row["label"]),
            "split": "train" if local_idx is not None else "val",
            "final_self_paced_weight": 1.0,
            "final_downweighted": 0,
            "final_reliability": np.nan,
            "final_bad_score": np.nan,
            "final_protected": 0,
            "loss_ema": np.nan,
            "confidence_ema": np.nan,
            "correct_ema": np.nan,
        }
        if local_idx is not None:
            record.update(
                {
                    "final_self_paced_weight": float(weights[local_idx]),
                    "final_downweighted": int(downweighted[local_idx]),
                    "final_reliability": float(reliability[local_idx]),
                    "final_bad_score": float(bad_score[local_idx]),
                    "final_protected": int(protected[local_idx]),
                    "loss_ema": float(loss_ema[local_idx]),
                    "confidence_ema": float(conf_ema[local_idx]),
                    "correct_ema": float(correct_ema[local_idx]),
                }
            )
        source_rows.append(record)

    return (
        float(test_acc),
        float(best_val_acc),
        pred,
        conf,
        pd.DataFrame(epoch_rows),
        pd.DataFrame(source_rows),
    )


def target_detail_rows(variant, seed, target_subject, target_rows, pred, conf):
    rows = []
    for idx, (row, y_hat, c) in enumerate(zip(target_rows, pred, conf), start=1):
        rows.append(
            {
                "target_subject": target_subject,
                "seed": seed,
                "variant": variant,
                "trial_idx": idx,
                "round": (idx - 1) // 10 + 1,
                "position_in_round": (idx - 1) % 10 + 1,
                "file": row["file"],
                "local_trial_idx": int(row["local_trial_idx"]),
                "label": int(row["label"]),
                "pred": int(y_hat),
                "correct": int(y_hat == row["label"]),
                "confidence": float(c),
            }
        )
    return rows


def make_pivot(detail_df):
    pivot = detail_df.pivot_table(
        index=["target_subject", "trial_idx", "round", "position_in_round", "file", "local_trial_idx", "label"],
        columns="variant",
        values=["pred", "correct", "confidence"],
        aggfunc="first",
    )
    pivot.columns = [f"{a}_{b}" for a, b in pivot.columns]
    pivot = pivot.reset_index()
    variants = [col.replace("correct_", "") for col in pivot.columns if col.startswith("correct_")]
    for variant in sorted(v for v in variants if v != "unweighted"):
        col = f"transition_{variant}_vs_unweighted"
        pivot[col] = "same"
        pivot.loc[
            (pivot["correct_unweighted"] == 0) & (pivot[f"correct_{variant}"] == 1),
            col,
        ] = "wrong_to_right"
        pivot.loc[
            (pivot["correct_unweighted"] == 1) & (pivot[f"correct_{variant}"] == 0),
            col,
        ] = "right_to_wrong"
        pivot.loc[
            (pivot["correct_unweighted"] == 1) & (pivot[f"correct_{variant}"] == 1),
            col,
        ] = "same_right"
        pivot.loc[
            (pivot["correct_unweighted"] == 0) & (pivot[f"correct_{variant}"] == 0),
            col,
        ] = "same_wrong"
    return pivot


def run_target(args, target_subject):
    subject_cache = {subject: load_subject_files(subject, DATA_ROOT_2B) for subject in range(1, 10)}
    source_subjects = [s for s in range(1, 10) if s != target_subject]
    source_rows = []
    for subject in source_subjects:
        source_rows.extend(subject_cache[subject][0])
    target_rows = subject_cache[target_subject][1]
    x_train, y_train = rows_to_x4d_y(source_rows)
    x_test, y_test = rows_to_x4d_y(target_rows)

    summary_rows = []
    detail_rows = []

    acc, val_acc, pred, conf = train_and_predict_conformer_static(
        source_rows,
        target_rows,
        seed=args.seed,
        epochs=args.epochs,
    )
    summary_rows.append(
        {
            "target_subject": target_subject,
            "seed": args.seed,
            "variant": "unweighted",
            "test_acc": float(acc),
            "best_val_acc": float(val_acc),
            "train_trials": len(y_train),
            "effective_weight_sum": float(len(y_train)),
            "downweighted_trials": 0,
            "protected_trials": 0,
        }
    )
    detail_rows.extend(target_detail_rows("unweighted", args.seed, target_subject, target_rows, pred, conf))

    classic_weights, score_df, weight_df = classic_weight_array_for_rows(
        source_rows, target_subject=target_subject, downweight_frac=args.downweight_frac
    )

    acc, val_acc, pred, conf = train_and_predict_conformer_static(
        source_rows,
        target_rows,
        seed=args.seed,
        epochs=args.epochs,
        sample_weights=classic_weights,
    )
    summary_rows.append(
        {
            "target_subject": target_subject,
            "seed": args.seed,
            "variant": "classic_weighted",
            "test_acc": float(acc),
            "best_val_acc": float(val_acc),
            "train_trials": len(y_train),
            "effective_weight_sum": float(classic_weights.sum()),
            "downweighted_trials": int((classic_weights < 1.0).sum()),
            "protected_trials": 0,
        }
    )
    detail_rows.extend(target_detail_rows("classic_weighted", args.seed, target_subject, target_rows, pred, conf))

    epoch_frames = []
    source_dynamic_frames = []
    for strategy in args.dynamic_strategies:
        acc, val_acc, pred, conf, epoch_df, source_dynamic_df = train_and_predict_conformer_self_paced(
            source_rows,
            target_rows,
            seed=args.seed,
            epochs=args.epochs,
            warmup_epochs=args.warmup_epochs,
            downweight_frac=args.downweight_frac,
            min_weight=args.min_weight,
            high_low_weight=args.high_low_weight,
            ema_beta=args.ema_beta,
            strategy=strategy,
            protect_drop_quantile=args.protect_drop_quantile,
            protect_correct_min=args.protect_correct_min,
        )
        epoch_df["variant"] = strategy
        source_dynamic_df["variant"] = strategy
        epoch_frames.append(epoch_df)
        source_dynamic_frames.append(source_dynamic_df)
        summary_rows.append(
            {
                "target_subject": target_subject,
                "seed": args.seed,
                "variant": strategy,
                "test_acc": float(acc),
                "best_val_acc": float(val_acc),
                "train_trials": len(y_train),
                "effective_weight_sum": float(source_dynamic_df["final_self_paced_weight"].sum()),
                "downweighted_trials": int(source_dynamic_df["final_downweighted"].sum()),
                "protected_trials": int(source_dynamic_df["final_protected"].sum()),
            }
        )
        detail_rows.extend(target_detail_rows(strategy, args.seed, target_subject, target_rows, pred, conf))

    return (
        pd.DataFrame(summary_rows),
        pd.DataFrame(detail_rows),
        make_pivot(pd.DataFrame(detail_rows)),
        score_df,
        weight_df,
        pd.concat(epoch_frames, ignore_index=True) if epoch_frames else pd.DataFrame(),
        pd.concat(source_dynamic_frames, ignore_index=True) if source_dynamic_frames else pd.DataFrame(),
    )


def plot_summary(all_summary_df, out_png):
    acc_df = all_summary_df.pivot_table(index="target_subject", columns="variant", values="test_acc", aggfunc="first")
    present_variants = [variant for variant in VARIANT_ORDER if variant in acc_df.columns]
    acc_df = acc_df.reindex(columns=present_variants)
    targets = acc_df.index.to_numpy()
    x = np.arange(len(targets))
    width = min(0.22, 0.78 / max(len(present_variants), 1))

    fig, axes = plt.subplots(2, 1, figsize=(12.5, 8.3), gridspec_kw={"height_ratios": [2.2, 1.3]})
    fig.patch.set_facecolor("#F7F4EE")
    for ax in axes:
        ax.set_facecolor("#FFFDF8")
    offsets = (np.arange(len(present_variants)) - (len(present_variants) - 1) / 2.0) * width
    for offset, variant in zip(offsets, present_variants):
        vals = acc_df[variant].to_numpy(dtype=float)
        axes[0].bar(
            x + offset,
            vals,
            width=width,
            color=VARIANT_COLORS[variant],
            label=VARIANT_LABELS[variant],
            alpha=0.92,
        )
    axes[0].axhline(0.5, color="#777777", ls=":", lw=1)
    axes[0].set_ylim(0.3, 1.0)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([f"S{s}" for s in targets])
    axes[0].set_ylabel("Static target-E accuracy")
    axes[0].set_title("Self-paced source-trial weighting pilot")
    axes[0].legend(ncol=3, frameon=False, loc="upper left")
    axes[0].grid(axis="y", alpha=0.25)

    for variant in [v for v in present_variants if v != "unweighted"]:
        delta = acc_df[variant].to_numpy(dtype=float) - acc_df["unweighted"].to_numpy(dtype=float)
        axes[1].plot(
            x,
            delta,
            marker="o",
            lw=2,
            color=VARIANT_COLORS[variant],
            label=f"{VARIANT_LABELS[variant]} - Unweighted",
        )
        for xi, yi in zip(x, delta):
            axes[1].text(xi, yi + (0.006 if yi >= 0 else -0.012), f"{yi:+.3f}", ha="center", va="center", fontsize=8)
    axes[1].axhline(0.0, color="#333333", lw=1)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([f"S{s}" for s in targets])
    axes[1].set_ylabel("Accuracy delta")
    axes[1].set_xlabel("Held-out target subject")
    axes[1].legend(ncol=2, frameon=False, loc="lower left")
    axes[1].grid(axis="y", alpha=0.25)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_report(all_summary_df, paths, args):
    acc = all_summary_df.pivot_table(index="target_subject", columns="variant", values="test_acc", aggfunc="first")
    present_variants = [variant for variant in VARIANT_ORDER if variant in acc.columns]
    acc = acc.reindex(columns=present_variants)
    delta = pd.DataFrame(index=acc.index)
    for variant in [v for v in present_variants if v != "unweighted"]:
        delta[f"{variant}_delta"] = acc[variant] - acc["unweighted"]
        if "classic_weighted" in acc.columns and variant != "classic_weighted":
            delta[f"{variant}_vs_classic"] = acc[variant] - acc["classic_weighted"]
    mean_df = pd.DataFrame(
        [
            {"variant": variant, "mean_acc": float(acc[variant].mean()), "std_acc": float(acc[variant].std(ddof=0))}
            for variant in present_variants
        ]
    )
    lines = [
        "# Self-paced Source-trial Weighting Pilot",
        "",
        f"- Seed: `{args.seed}`",
        f"- Epochs: `{args.epochs}`",
        f"- Warmup epochs: `{args.warmup_epochs}`",
        f"- Dynamic strategies: `{','.join(args.dynamic_strategies)}`",
        f"- Downweight frac: `{args.downweight_frac}`",
        f"- Weight range for low-reliability trials: `{args.min_weight}` to `{args.high_low_weight}`",
        f"- EMA beta: `{args.ema_beta}`",
        f"- Loss-drop protection quantile: `{args.protect_drop_quantile}`",
        f"- Correct-EMA protection minimum: `{args.protect_correct_min}`",
        "",
        "## Mean Accuracy",
        "",
        mean_df.to_string(index=False),
        "",
        "## Per-target Accuracy",
        "",
        acc.reset_index().to_string(index=False),
        "",
        "## Delta vs Unweighted",
        "",
        delta.reset_index().to_string(index=False),
        "",
        "## Artifacts",
        "",
        f"- Summary CSV: `{paths['summary_csv']}`",
        f"- Detail long CSV: `{paths['detail_long_csv']}`",
        f"- Detail pivot CSV: `{paths['detail_pivot_csv']}`",
        f"- Plot: `{paths['plot_png']}`",
    ]
    paths["report_md"].write_text("\n".join(lines), encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser(description="Self-paced source-trial weighting for Conformer LOSO target-E testing.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--target_subjects", type=int, nargs="+", default=[1, 5, 9])
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--warmup_epochs", type=int, default=4)
    parser.add_argument("--downweight_frac", type=float, default=0.2)
    parser.add_argument("--min_weight", type=float, default=0.2)
    parser.add_argument("--high_low_weight", type=float, default=0.7)
    parser.add_argument("--ema_beta", type=float, default=0.7)
    parser.add_argument(
        "--dynamic_strategies",
        type=str,
        nargs="+",
        default=["self_paced", "loss_drop_protected"],
        choices=["self_paced", "loss_drop_protected"],
        help="Internal source-trial weighting strategies to run after unweighted/classic baselines.",
    )
    parser.add_argument(
        "--protect_drop_quantile",
        type=float,
        default=0.65,
        help="Within subject×class, trials above this loss-drop percentile are protected from dynamic downweighting.",
    )
    parser.add_argument(
        "--protect_correct_min",
        type=float,
        default=0.7,
        help="Trials with correctness EMA above this value are protected from dynamic downweighting.",
    )
    parser.add_argument(
        "--output_root",
        type=str,
        default=str(ROOT / "online_simulation" / "self_paced_source_weighting_seed42_s1_s5_s9"),
    )
    return parser.parse_args()


def main():
    args = parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    all_summary = []
    all_detail = []
    all_pivot = []
    for target_subject in args.target_subjects:
        print(f"\n=== Self-paced target S{target_subject} ===")
        out_dir = output_root / f"target{target_subject}_seed{args.seed}"
        out_dir.mkdir(parents=True, exist_ok=True)
        summary_df, detail_df, pivot_df, score_df, classic_weight_df, epoch_df, source_dynamic_df = run_target(args, target_subject)

        summary_df.to_csv(out_dir / f"target{target_subject}_self_paced_summary.csv", index=False)
        detail_df.to_csv(out_dir / f"target{target_subject}_self_paced_trial_detail_long.csv", index=False)
        pivot_df.to_csv(out_dir / f"target{target_subject}_self_paced_trial_detail_pivot.csv", index=False)
        score_df.to_csv(out_dir / f"target{target_subject}_classic_probe_scores.csv", index=False)
        classic_weight_df.to_csv(out_dir / f"target{target_subject}_classic_weights.csv", index=False)
        epoch_df.to_csv(out_dir / f"target{target_subject}_self_paced_epoch_summary.csv", index=False)
        source_dynamic_df.to_csv(out_dir / f"target{target_subject}_self_paced_source_trial_weights.csv", index=False)

        all_summary.append(summary_df)
        all_detail.append(detail_df)
        all_pivot.append(pivot_df)
        print(summary_df.to_string(index=False))

    all_summary_df = pd.concat(all_summary, ignore_index=True)
    all_detail_df = pd.concat(all_detail, ignore_index=True)
    all_pivot_df = pd.concat(all_pivot, ignore_index=True)

    tag = "s" + "_".join(str(s) for s in args.target_subjects)
    paths = {
        "summary_csv": output_root / f"self_paced_summary_seed{args.seed}_{tag}.csv",
        "detail_long_csv": output_root / f"self_paced_trial_detail_long_seed{args.seed}_{tag}.csv",
        "detail_pivot_csv": output_root / f"self_paced_trial_detail_pivot_seed{args.seed}_{tag}.csv",
        "plot_png": ROOT / "visualization" / f"self_paced_source_weighting_seed{args.seed}_{tag}.png",
        "report_md": output_root / f"self_paced_source_weighting_summary_seed{args.seed}_{tag}.md",
    }
    all_summary_df.to_csv(paths["summary_csv"], index=False)
    all_detail_df.to_csv(paths["detail_long_csv"], index=False)
    all_pivot_df.to_csv(paths["detail_pivot_csv"], index=False)
    plot_summary(all_summary_df, paths["plot_png"])
    write_report(all_summary_df, paths, args)

    print("\n=== Self-paced all-target summary ===")
    print(all_summary_df.pivot_table(index="target_subject", columns="variant", values="test_acc", aggfunc="first"))
    print(f"REPORT_MD: {paths['report_md']}")
    print(f"PLOT_PNG: {paths['plot_png']}")


if __name__ == "__main__":
    main()
