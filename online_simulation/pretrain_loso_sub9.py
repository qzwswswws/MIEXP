import os
import sys
import glob
import time
import numpy as np
import scipy.io
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split

sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2

DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"
SAVE_PATH = "/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/conformer_b2_c3c4_loso_sub9.pt"

def load_strictly_loso(exclude_subject=9):
    """
    加载数据，但严格排除 exclude_subject (默认是第 9 位被试)
    """
    train_x, train_y = [], []
    test_x, test_y = [], []
    
    print(f"Loading 2b dataset excluding B0{exclude_subject}...")
    for mat_path in sorted(glob.glob(os.path.join(DATA_ROOT_2B, "B0*.mat"))):
        filename = os.path.basename(mat_path)
        # e.g. B0101T.mat -> 提取被试ID
        sub_id = int(filename[1:3])
        if sub_id == exclude_subject:
            continue
            
        mat = scipy.io.loadmat(mat_path)
        data = np.asarray(mat["data"], dtype=np.float32)
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        
        # 只保留 C3(0) 和 C4(2)
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]
        
        if filename.endswith("T.mat"):
            train_x.append(x)
            train_y.append(label)
        else:
            test_x.append(x)
            test_y.append(label)
            
    X_tr = np.concatenate(train_x, axis=0)
    Y_tr = np.concatenate(train_y, axis=0)
    X_te = np.concatenate(test_x, axis=0)
    Y_te = np.concatenate(test_y, axis=0)
    return X_tr, Y_tr, X_te, Y_te

def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    
    total_loss, total_correct = 0.0, 0
    batch_size = 128
    criterion = nn.CrossEntropyLoss()
    
    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start+batch_size]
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

def main():
    X_train_raw, Y_train_raw, X_test_raw, Y_test_raw = load_strictly_loso(exclude_subject=9)
    print(f"Pre-training Data: Train={X_train_raw.shape}, Test={X_test_raw.shape}")
    
    # 归一化
    mean = float(X_train_raw.mean())
    std = float(X_train_raw.std())
    if std < 1e-6: std = 1.0
    
    # 分割一点给 Validation
    X_tr, X_va, Y_tr, Y_va = train_test_split(
        X_train_raw, Y_train_raw, test_size=0.1, random_state=42, stratify=Y_train_raw
    )
    
    V_tr = torch.from_numpy(((X_tr - mean) / std).astype(np.float32))
    L_tr = torch.from_numpy(Y_tr).long()
    V_va = torch.from_numpy(((X_va - mean) / std).astype(np.float32))
    L_va = torch.from_numpy(Y_va).long()
    V_te = torch.from_numpy(((X_test_raw - mean) / std).astype(np.float32))
    L_te = torch.from_numpy(Y_test_raw).long()
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    V_tr, L_tr = V_tr.to(device), L_tr.to(device)
    V_va, L_va = V_va.to(device), L_va.to(device)
    V_te, L_te = V_te.to(device), L_te.to(device)
    
    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-4) # Base learning rate
    
    epochs = 15
    best_val_acc = -1.0
    best_state = None
    
    print("\n--- Starting LOSO Pre-training (Excluding Sub 9) ---")
    start = time.time()
    for ep in range(1, epochs + 1):
        tr_loss, tr_acc = run_epoch(model, V_tr, L_tr, optimizer=optimizer, device=device)
        model.eval()
        with torch.no_grad():
            va_loss, va_acc = run_epoch(model, V_va, L_va, device=device)
            
        print(f"Epoch {ep:2d} | Tr Acc: {tr_acc:.4f} | Val Acc: {va_acc:.4f}")
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}
            
    print(f"Done Pre-training. Best Val Acc: {best_val_acc:.4f} (Took {time.time()-start:.1f}s)")
    if best_state is not None:
        model.load_state_dict(best_state)
        
    model.eval()
    with torch.no_grad():
        _, te_acc = run_epoch(model, V_te, L_te, device=device)
    print(f"Test Set (Excluding Sub9) Accuracy: {te_acc:.4f}")
    
    torch.save(best_state, SAVE_PATH)
    print(f"Saved pristine LOSO weights to -> {SAVE_PATH}")

if __name__ == "__main__":
    main()
