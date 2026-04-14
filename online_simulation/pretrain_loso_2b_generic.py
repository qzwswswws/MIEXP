import argparse
import glob
import os
import random
import sys
import time

import numpy as np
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


def load_strictly_loso(exclude_subject: int, data_root: str):
    train_x, train_y = [], []
    test_x, test_y = [], []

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
            train_x.append(x)
            train_y.append(label)
        else:
            test_x.append(x)
            test_y.append(label)

    x_tr = np.concatenate(train_x, axis=0)
    y_tr = np.concatenate(train_y, axis=0)
    x_te = np.concatenate(test_x, axis=0)
    y_te = np.concatenate(test_y, axis=0)
    return x_tr, y_tr, x_te, y_te


def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)

    total_loss, total_correct = 0.0, 0
    batch_size = 128
    criterion = nn.CrossEntropyLoss()

    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start + batch_size]
        xb, yb = x[idx], y[idx]
        _, logits = model(xb)
        loss = criterion(logits, yb)

        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        total_loss += loss.item() * yb.size(0)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())

    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n


def parse_args():
    parser = argparse.ArgumentParser(description="Generic LOSO pretraining for BCI IV 2b C3/C4.")
    parser.add_argument("--exclude_subject", type=int, required=True, help="Target subject to exclude from LOSO pretraining.")
    parser.add_argument("--data_root", type=str, default=DATA_ROOT_2B)
    parser.add_argument("--save_path", type=str, required=True)
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)

    x_train_raw, y_train_raw, x_test_raw, y_test_raw = load_strictly_loso(
        exclude_subject=args.exclude_subject,
        data_root=args.data_root,
    )
    print(f"Pre-training Data: Train={x_train_raw.shape}, Test={x_test_raw.shape}")

    mean = float(x_train_raw.mean())
    std = float(x_train_raw.std())
    if std < 1e-6:
        std = 1.0

    x_tr, x_va, y_tr, y_va = train_test_split(
        x_train_raw,
        y_train_raw,
        test_size=0.1,
        random_state=args.seed,
        stratify=y_train_raw,
    )

    v_tr = torch.from_numpy(((x_tr - mean) / std).astype(np.float32))
    l_tr = torch.from_numpy(y_tr).long()
    v_va = torch.from_numpy(((x_va - mean) / std).astype(np.float32))
    l_va = torch.from_numpy(y_va).long()
    v_te = torch.from_numpy(((x_test_raw - mean) / std).astype(np.float32))
    l_te = torch.from_numpy(y_test_raw).long()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v_tr, l_tr = v_tr.to(device), l_tr.to(device)
    v_va, l_va = v_va.to(device), l_va.to(device)
    v_te, l_te = v_te.to(device), l_te.to(device)

    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4)

    best_val_acc = -1.0
    best_state = None

    print(f"\n--- Starting LOSO Pre-training (Excluding Sub {args.exclude_subject}) ---")
    start = time.time()
    for ep in range(1, args.epochs + 1):
        _, tr_acc = run_epoch(model, v_tr, l_tr, optimizer=optimizer, device=device)
        model.eval()
        with torch.no_grad():
            _, va_acc = run_epoch(model, v_va, l_va, device=device)

        print(f"Epoch {ep:2d} | Tr Acc: {tr_acc:.4f} | Val Acc: {va_acc:.4f}")
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    print(f"Done Pre-training. Best Val Acc: {best_val_acc:.4f} (Took {time.time() - start:.1f}s)")
    if best_state is not None:
        model.load_state_dict(best_state)

    model.eval()
    with torch.no_grad():
        _, te_acc = run_epoch(model, v_te, l_te, device=device)
    print(f"Test Set (Excluding Sub{args.exclude_subject}) Accuracy: {te_acc:.4f}")

    os.makedirs(os.path.dirname(args.save_path), exist_ok=True)
    torch.save(best_state, args.save_path)
    print(f"SAVED_WEIGHT: {args.save_path}")
    print(f"RESULT_PRETRAIN: exclude_subject={args.exclude_subject},seed={args.seed},best_val_acc={best_val_acc:.6f},test_acc={te_acc:.6f}")


if __name__ == "__main__":
    main()
