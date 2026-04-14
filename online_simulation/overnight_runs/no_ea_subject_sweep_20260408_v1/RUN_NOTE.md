# Overnight Run Note

## 这轮夜跑在做什么

这是一次 **no-EA chronological online baseline sweep**，目标不是证明新方法，而是先把当前无对齐条件下的 early-round 基线补扎实。

选择的代表被试：

- `S1`：中等
- `S5`：偏弱
- `S9`：偏强

每个被试的流程：

1. 先做一次严格 `LOSO` 预训练，排除当前目标被试
2. 再做 chronological online few-shot simulation
3. 比较三种策略：
   - `scratch`
   - `pretrained_full`
   - `pretrained_frozen_head`

## 为什么今晚先跑这个

因为明天无论是进入：

- `EA only`
- `EA + light head update`
- `re-centering`

都需要一个更扎实的 **no-EA multi-subject baseline** 来做比较。当前我们只有 `Sub9` 的单被试结果，这还不够。

## 输出目录结构

每个被试目录下应包含：

- `pretrain.log`
- `simulate.log`
- `loso_exclude_subX.pt`
- `subX_rounds.csv`
- `subX_summary.csv`
- `subX_curve.png`

总清单：

- `manifest.csv`

## 明早优先看什么

1. `subX_summary.csv`
   看：
   - `early5_mean`
   - `early10_mean`
   - `early20_mean`
   - `mean_abs_diff`
   - `first_round_ge_0p8`

2. `subX_rounds.csv`
   看 raw per-round 轨迹，确认有没有极端跳动

3. `subX_curve.png`
   快速看整体趋势，但不要只看平滑线

## 当前最想回答的问题

> 在不引入任何 alignment 的情况下，`pretrained_full` 的轻微优势到底是不是只在 `Sub9` 上成立？

如果答案是否定的，那么明天进入 `EA / re-centering` 会更有方向感。
