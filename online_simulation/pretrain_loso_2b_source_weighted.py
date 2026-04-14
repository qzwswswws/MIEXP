import argparse
import csv
import glob
import os
import random
import sys
import time

import numpy as np
import pandas as pd
import scipy.io
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2


DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)


def load_loso_rows(exclude_subject: int, data_root: str):
    train_rows = []
    eval_x, eval_y = [], []

    print(f"Loading 2b dataset excluding B0{exclude_subject}...")
    for mat_path in sorted(glob.glob(os.path.join(data_root, "B0*.mat"))):
        filename = os.path.basename(mat_path)
        sub_id = int(filename[1:3])
        if sub_id == exclude_subject:
            continue

        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]

        if filename.endswith("T.mat"):
            for idx in range(len(label)):
                train_rows.append(
                    {
                        "subject": sub_id,
                        "file": filename,
                        "local_trial_idx": idx,
                        "label": int(label[idx]),
                        "x4d": x[idx],
                    }
                )
        else:
            eval_x.append(x)
            eval_y.append(label)

    x_eval = np.concatenate(eval_x, axis=0)
    y_eval = np.concatenate(eval_y, axis=0)
    return train_rows, x_eval, y_eval


def load_source_weight_map(source_weight_csv: str):
    if not source_weight_csv:
        return {}
    df = pd.read_csv(source_weight_csv)
    required = {"scored_subject", "file", "local_trial_idx", "sample_weight"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Weight CSV missing columns: {sorted(missing)}")
    return {
        (int(row["scored_subject"]), str(row["file"]), int(row["local_trial_idx"])): float(row["sample_weight"])
        for _, row in df.iterrows()
    }


def rows_to_arrays(train_rows, source_weight_map):
    x = np.stack([row["x4d"] for row in train_rows], axis=0)
    y = np.asarray([row["label"] for row in train_rows], dtype=np.int64)
    weights = np.asarray(
        [
            source_weight_map.get((row["subject"], row["file"], row["local_trial_idx"]), 1.0)
            for row in train_rows
        ],
        dtype=np.float32,
    )
    return x, y, weights


def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu"), sample_weights=None):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)

    total_loss, total_correct = 0.0, 0
    total_weight = 0.0
    batch_size = 128
    criterion = nn.CrossEntropyLoss(reduction="none")

    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        wb = sample_weights[idx] if sample_weights is not None else None
        _, logits = model(xb)
        loss_vec = criterion(logits, yb)
        if wb is not None:
            denom = wb.sum().clamp_min(1e-8)
            loss = (loss_vec * wb).sum() / denom
            total_loss += float((loss_vec.detach() * wb.detach()).sum().item())
            total_weight += float(denom.item())
        else:
            loss = loss_vec.mean()
            total_loss += float(loss.item() * yb.size(0))
            total_weight += float(yb.size(0))

        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / max(total_weight, 1e-8), total_correct / n


def parse_args():
    parser = argparse.ArgumentParser(description="LOSO ConformerB2 source pretraining with optional source-trial weights.")
    parser.add_argument("--exclude_subject", type=int, required=True)
    parser.add_argument("--data_root", type=str, default=DATA_ROOT_2B)
    parser.add_argument("--save_path", type=str, required=True)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--source_weight_csv",
        type=str,
        default="",
        help="Optional weighted_trial_scores.csv from classical source-trial probe.",
    )
    parser.add_argument(
        "--weight_decay",
        type=float,
        default=0.0,
        help="Adam weight decay for source pretraining regularization controls.",
    )
    parser.add_argument("--metrics_csv", type=str, default="")
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)

    train_rows, x_test_raw, y_test_raw = load_loso_rows(
        exclude_subject=args.exclude_subject,
        data_root=args.data_root,
    )
    source_weight_map = load_source_weight_map(args.source_weight_csv)
    x_train_raw, y_train_raw, sample_weights = rows_to_arrays(train_rows, source_weight_map)

    weighted_enabled = bool(args.source_weight_csv)
    print(f"Pre-training Data: Train={x_train_raw.shape}, Test={x_test_raw.shape}")
    print(
        "Source weights: "
        f"enabled={weighted_enabled}, "
        f"downweighted={(sample_weights < 1.0).sum()}, "
        f"effective_sum={sample_weights.sum():.1f}"
    )

    mean = float(x_train_raw.mean())
    std = float(x_train_raw.std())
    if std < 1e-6:
        std = 1.0

    idx_all = np.arange(len(y_train_raw))
    tr_idx, va_idx = train_test_split(
        idx_all,
        test_size=0.1,
        random_state=args.seed,
        stratify=y_train_raw,
    )

    x_tr, x_va = x_train_raw[tr_idx], x_train_raw[va_idx]
    y_tr, y_va = y_train_raw[tr_idx], y_train_raw[va_idx]
    w_tr = sample_weights[tr_idx]

    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32))
    l_tr = torch.from_numpy(y_tr).long()
    w_tr_t = torch.from_numpy(w_tr).float()
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32))
    l_va = torch.from_numpy(y_va).long()
    v_te = torch.from_numpy(((x_test_raw - mean) / std).astype(np.float32))
    l_te = torch.from_numpy(y_test_raw).long()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr, l_tr, w_tr_t = v_tr.to(device), l_tr.to(device), w_tr_t.to(device)
    v_va, l_va = v_va.to(device), l_va.to(device)
    v_te, l_te = v_te.to(device), l_te.to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4, weight_decay=args.weight_decay)

    best_val_acc = -1.0
    best_state = None
    print(f"\n--- Starting LOSO Pre-training (Excluding Sub {args.exclude_subject}) ---")
    start = time.time()
    for ep in range(1, args.epochs + 1):
        _, tr_acc = run_epoch(
            model,
            v_tr,
            l_tr,
            optimizer=optimizer,
            device=device,
            sample_weights=w_tr_t if weighted_enabled else None,
        )
        model.eval()
        with torch.no_grad():
            _, va_acc = run_epoch(model, v_va, l_va, device=device)

        print(f"Epoch {ep:2d} | Tr Acc: {tr_acc:.4f} | Val Acc: {va_acc:.4f}")
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

    elapsed = time.time() - start
    print(f"Done Pre-training. Best Val Acc: {best_val_acc:.4f} (Took {elapsed:.1f}s)")
    if best_state is not None:
        model.load_state_dict(best_state)

    model.eval()
    with torch.no_grad():
        _, te_acc = run_epoch(model, v_te, l_te, device=device)
    print(f"Source E Set (Excluding Sub{args.exclude_subject}) Accuracy: {te_acc:.4f}")

    os.makedirs(os.path.dirname(args.save_path), exist_ok=True)
    torch.save(best_state, args.save_path)
    print(f"SAVED_WEIGHT: {args.save_path}")
    print(
        "RESULT_PRETRAIN: "
        f"exclude_subject={args.exclude_subject},"
        f"seed={args.seed},"
        f"weighted={int(weighted_enabled)},"
        f"best_val_acc={best_val_acc:.6f},"
        f"test_acc={te_acc:.6f},"
        f"effective_weight_sum={sample_weights.sum():.6f},"
        f"weight_decay={args.weight_decay:.6g}"
    )

    if args.metrics_csv:
        os.makedirs(os.path.dirname(args.metrics_csv), exist_ok=True)
        with open(args.metrics_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "exclude_subject",
                "seed",
                "weighted",
                "train_trials",
                "downweighted_trials",
                "effective_weight_sum",
                "best_val_acc",
                "source_e_acc",
                "elapsed_sec",
                "weight_decay",
                "weights_path",
                "source_weight_csv",
            ])
            writer.writerow([
                args.exclude_subject,
                args.seed,
                int(weighted_enabled),
                len(y_train_raw),
                int((sample_weights < 1.0).sum()),
                f"{sample_weights.sum():.6f}",
                f"{best_val_acc:.6f}",
                f"{te_acc:.6f}",
                f"{elapsed:.3f}",
                f"{args.weight_decay:.6g}",
                args.save_path,
                args.source_weight_csv,
            ])


if __name__ == "__main__":
    main()
