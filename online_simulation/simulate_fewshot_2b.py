import os
import sys
import glob
import time
import numpy as np
import scipy.io
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt

# 动态加载 Conformer 模型架构
sys.path.append("/home/woqiu/下载/git/MI_Algorithm_Workbench/baselines")
from conformer_lowchannel_b2_diff import ConformerB2

DATA_ROOT_2B = "/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets/standard_2b_strict_TE"
PRETRAIN_WEIGHTS = "/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/conformer_b2_c3c4_loso_sub9.pt"

# 我们挑选 Subject 9 作为未知在线新用户 (Target Domain)
TARGET_SUBJECT = 9
BATCH_SIZE_ONLINE = 10  # 每一轮模拟在线收集多少个Trial (典型的一轮跑几分钟)

def load_subject_data(subject_id):
    """
    加载指定被试的 2b 数据，只要 C3/C4 两个通道 (排除参考电极)
    返回按时间顺序排列的 X 数组和 Y 数组
    """
    files = sorted(glob.glob(os.path.join(DATA_ROOT_2B, f"B0{subject_id}0*.mat")))
    all_x, all_y = [], []
    for f in files:
        mat = scipy.io.loadmat(f)
        data = np.asarray(mat["data"], dtype=np.float32)  # [1000, 3, n]
        label = np.asarray(mat["label"]).reshape(-1).astype(np.int64) - 1
        
        # C3 是索引0, C4 是索引2
        x = np.transpose(data[:, [0, 2], :], (2, 1, 0))[:, None, :, :]  # [n, 1, 2, 1000]
        
        all_x.append(x)
        all_y.append(label)
        
    X = np.concatenate(all_x, axis=0)
    Y = np.concatenate(all_y, axis=0)
    
    # 过滤只要左右手类 (0 和 1, 如果有的话) -> BCI 2b 本来就只有2类
    return X, Y

def normalize_data(x_train, x_test=None):
    mean = float(x_train.mean())
    std = float(x_train.std())
    if std < 1e-6: std = 1.0
    x_tr_norm = ((x_train - mean) / std).astype(np.float32)
    if x_test is not None:
        x_te_norm = ((x_test - mean) / std).astype(np.float32)
        return x_tr_norm, x_te_norm, mean, std
    return x_tr_norm, mean, std

def run_epoch(model, x, y, optimizer=None, device=torch.device("cpu")):
    train_mode = optimizer is not None
    model.train(mode=train_mode)
    perm = torch.randperm(x.size(0), device=device) if train_mode else torch.arange(x.size(0), device=device)
    
    total_loss, total_correct = 0.0, 0
    batch_size = 16
    
    for start in range(0, x.size(0), batch_size):
        idx = perm[start:start+batch_size]
        xb, yb = x[idx], y[idx]
        _, logits = model(xb)
        loss = nn.CrossEntropyLoss()(logits, yb)
        
        if optimizer is not None:
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
        total_loss += loss.item() * yb.size(0)
        total_correct += int((logits.argmax(dim=1) == yb).sum().item())
        
    n = max(x.size(0), 1)
    return total_loss / n, total_correct / n

def train_sim_model(strategy, tr_x, tr_y, device, epochs=15):
    """
    根据不同策略训练模型
    """
    model = ConformerB2(n_channels=2, n_classes=2, use_diff_branch=True).to(device)
    
    # 初始化载入预设
    if strategy in ["pretrained_full", "pretrained_frozen_head"]:
        try:
            state = torch.load(PRETRAIN_WEIGHTS, map_location=device)
            # 处理外层嵌套
            if "state_dict" in state: state = state["state_dict"]
            model.load_state_dict(state, strict=False)
        except Exception as e:
            print(f"载入预训练权重异常: {e}")
            pass
            
    # 设置冻结机制
    if strategy == "pretrained_frozen_head":
        # 冻结底座，仅仅允许 head (分类头) 产生梯度
        for name, param in model.named_parameters():
            if "head" not in name:
                param.requires_grad = False
        lr = 1e-3  # 仅更新顶层，可使用大一点的 lr 迅速收敛
        optimizer = torch.optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=lr)
    else:
        # Full finetune / Scratch
        lr = 2e-4 if strategy == "scratch" else 1e-4
        optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        
    # 转换为 Tensor
    tx = torch.from_numpy(tr_x).float().to(device)
    ty = torch.from_numpy(tr_y).long().to(device)
    
    # 为了避免在这区区几十个trial上过早过拟合，切分一小块做 validation
    tx_sub, vx_sub, ty_sub, vy_sub = train_test_split(tx.cpu().numpy(), ty.cpu().numpy(), test_size=0.2, random_state=42, stratify=ty.cpu().numpy())
    tx_sub = torch.from_numpy(tx_sub).to(device)
    ty_sub = torch.from_numpy(ty_sub).to(device)
    vx_sub = torch.from_numpy(vx_sub).to(device)
    vy_sub = torch.from_numpy(vy_sub).to(device)
    
    best_state = None
    best_va = -1.0
    
    for ep in range(epochs):
        run_epoch(model, tx_sub, ty_sub, optimizer=optimizer, device=device)
        model.eval()
        with torch.no_grad():
            _, va_acc = run_epoch(model, vx_sub, vy_sub, optimizer=None, device=device)
            
        if va_acc >= best_va:
            best_va = va_acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}
            
    if best_state:
        model.load_state_dict(best_state)
    return model

def main():
    print(f"Loading data for Subject {TARGET_SUBJECT}...")
    X, Y = load_subject_data(TARGET_SUBJECT)
    print(f"Total Trials: {len(X)}")
    
    # 模拟真实在线，切分成按时间顺序的小 Batch (Session)
    n_batches = len(X) // BATCH_SIZE_ONLINE
    n_batches = min(n_batches, 70)  # 为了看长期趋于稳定，跑到 70 轮 (700 trials)
    
    strategies = ["scratch", "pretrained_full", "pretrained_frozen_head"]
    results_acc = {s: [] for s in strategies}
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Running chronological online simulation using {device}...")
    
    # Batch 0 用来初始化基准不测试，从 Batch 1 开始，用前面的累计数据训练，测试当前 Batch
    for s in strategies:
        print(f"\n--- Strategy: {s} ---")
        
        cumulative_x = []
        cumulative_y = []
        
        for k in range(n_batches):
            start_idx = k * BATCH_SIZE_ONLINE
            end_idx = start_idx + BATCH_SIZE_ONLINE
            
            cur_x = X[start_idx:end_idx]
            cur_y = Y[start_idx:end_idx]
            
            if k == 0:
                cumulative_x.append(cur_x)
                cumulative_y.append(cur_y)
                # 刚开始只有第一块，没法“历史测试当前”，跳过
                results_acc[s].append(0.5) # 占位
                continue
            
            # --- 阶段 A：用累积历史数据进行极速微调 ---
            hist_X = np.concatenate(cumulative_x, axis=0)
            hist_Y = np.concatenate(cumulative_y, axis=0)
            
            # 由于是在线场景，归一化只能依赖历史均值和标准差！绝对不能偷看未来 cur_x 里的总体分布
            tr_x_norm, te_x_norm, mean, std_val = normalize_data(hist_X, cur_x)
            
            model = train_sim_model(s, tr_x_norm, hist_Y, device=device, epochs=20)
            
            # --- 阶段 B：测试本轮未知的新数据预测能力 ---
            model.eval()
            te_x_t = torch.from_numpy(te_x_norm).float().to(device)
            te_y_t = torch.from_numpy(cur_y).long().to(device)
            with torch.no_grad():
                _, acc = run_epoch(model, te_x_t, te_y_t, device=device)
                
            print(f"Round {k} | HisTrials: {len(hist_X)} -> CurTrials: {len(cur_x)} | Test Acc: {acc:.4f}")
            results_acc[s].append(acc)
            
            # 测试完后，当前数据将变为已知的历史库，为下一轮准备
            cumulative_x.append(cur_x)
            cumulative_y.append(cur_y)
            
            del model
            del te_x_t
            del te_y_t
            torch.cuda.empty_cache()
            
    # ====== 绘制折线图 ======
    def rolling_avg(arr, window_size=5):
        arr = np.array(arr)
        ret = np.cumsum(arr, dtype=float)
        ret[window_size:] = ret[window_size:] - ret[:-window_size]
        avg = ret[window_size - 1:] / window_size
        # 补齐开头
        prefix = [np.mean(arr[:i+1]) for i in range(window_size-1)]
        return np.concatenate((prefix, avg))

    plt.figure(figsize=(12, 6))
    rounds = np.arange(1, n_batches)
    linewidth = 2.5
    
    # 忽略第0轮（占位符），并添加移动平均来消除极小Test Set带来的剧烈抖动
    for s_name, s_label, s_color, s_marker in [
        ("scratch", "Scratch (Random Init)", "#BDBDBD", "o"),
        ("pretrained_full", "Pretrained + Full Finetune", "#2E7D32", "s"),
        ("pretrained_frozen_head", "Pretrained + Frozen Head (Linear Probing)", "#D32F2F", "^")
    ]:
        raw_acc = results_acc[s_name][1:]
        smooth_acc = rolling_avg(raw_acc, window_size=7)
        
        # 绘制半透明的原始噪点线
        plt.plot(rounds, raw_acc, marker=s_marker, ls='--', color=s_color, alpha=0.2, lw=1)
        # 绘制平滑稳定的趋势线
        plt.plot(rounds, smooth_acc, ls='-', color=s_color, lw=linewidth, label=s_label + " (Smoothed)")

    plt.axhline(y=0.5, color='gray', linestyle=':', alpha=0.7)
    
    plt.title(f"Online Few-Shot Rapid Adaptation Simulation (BCI 2b Sub{TARGET_SUBJECT})\nChronological Window Extended Horizon (700 Trials)", fontsize=14, pad=15)
    plt.xlabel(f"Online Session Rounds (+{BATCH_SIZE_ONLINE} trials/round accumulating)", fontsize=12)
    plt.ylabel("Test Accuracy on Incoming Round (10 Trials)", fontsize=12)
    plt.ylim(0.3, 1.0)
    plt.grid(True, color='white', linewidth=1.5, alpha=0.7)
    plt.gca().set_facecolor('#F5F5F5')
    plt.legend(facecolor='white', framealpha=0.9, loc='lower right')
    
    save_path = "/tmp/online_fewshot_adaptation_curve.png"
    plt.savefig(save_path, dpi=200, bbox_inches='tight')
    print(f"\nVisualization saved at: {save_path}")

if __name__ == "__main__":
    main()
