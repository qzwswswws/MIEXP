# BCI2B 三被试 No-EA 在线基线 Sweep 分析

## 1. 文档目的

本文档用于记录 `2026-04-08` 晚间完成的 `BCI Competition IV 2b` 三被试 chronological online baseline sweep 结果。

这轮实验的定位非常明确：

- **不是**验证 `EA / re-centering`
- **不是**直接推出新方法结论
- 而是先补齐一个更扎实的 **no-EA multi-subject baseline**

这样后续无论进入：

- `EA only`
- `EA + light head update`
- `Riemannian re-centering`

我们都能拿到一个更可信的对照基线，而不是只依赖此前 `Sub9` 的单被试结果。

---

## 2. 实验入口与产物位置

本轮实验目录：

- [no_ea_subject_sweep_20260408_v2](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2)

入口脚本：

- [pretrain_loso_2b_generic.py](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pretrain_loso_2b_generic.py)
- [simulate_fewshot_2b_generic.py](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/simulate_fewshot_2b_generic.py)
- [run_overnight_baseline_sweep.py](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/run_overnight_baseline_sweep.py)

清单文件：

- [manifest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/manifest.csv)

每个被试目录下都包含：

- `LOSO` 预训练权重
- `pretrain.log`
- `simulate.log`
- `subX_rounds.csv`
- `subX_summary.csv`
- `subX_curve.png`

---

## 3. 实验设置

### 3.1 目标

考察在 **无对齐（No-EA）** 条件下，三种现有策略在 chronological online few-shot simulation 中的表现：

- `scratch`
- `pretrained_full`
- `pretrained_frozen_head`

### 3.2 被试选择

本轮不是全被试 sweep，而是先选了三个代表被试：

- `S1`：中等
- `S5`：偏弱
- `S9`：偏强

其目的不是给出总体终结性结论，而是先看：

> `pretrained_full` 的轻微优势是否只存在于 `Sub9`，还是在不同难度被试上也能重复出现。

### 3.3 在线仿真口径

- 数据集：`BCI Competition IV 2b`
- 通道：`C3/C4`
- 每轮新到数据：`10 trials`
- 最多轮次：`69`
- 每轮使用累计历史数据重训，再测试当前轮新到的 `10 trials`

因此，本轮 summary 中的关键指标包括：

- `mean_raw_acc`
- `early5_mean`
- `early10_mean`
- `early20_mean`
- `mean_abs_diff`
- `first_round_ge_0p8`
- `count_ge_0p8_early20`

---

## 4. 逐被试结果

### 4.1 Subject 1

结果文件：

- [sub1_summary.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub1/sub1_summary.csv)
- [sub1_rounds.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub1/sub1_rounds.csv)
- [sub1_curve.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub1/sub1_curve.png)

| Strategy | Mean Raw | Early10 | Early20 | Mean \|Δacc\| | First >=0.8 | Early20 count >=0.8 |
| --- | --- | --- | --- | --- | --- | --- |
| scratch | `0.728986` | `0.700000` | `0.725000` | `0.198529` | `2` | `8` |
| pretrained_full | `0.755072` | `0.800000` | `0.790000` | `0.173529` | `2` | `12` |
| pretrained_frozen_head | `0.697101` | `0.810000` | `0.705000` | `0.176471` | `2` | `9` |

观察：

- `pretrained_full` 在 `S1` 上整体最好
- `frozen_head` 前 `10` 轮不差，但到前 `20` 轮已经被 `pretrained_full` 拉开
- `scratch` 在 `S1` 上 raw 波动最大

### 4.2 Subject 5

结果文件：

- [sub5_summary.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub5/sub5_summary.csv)
- [sub5_rounds.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub5/sub5_rounds.csv)
- [sub5_curve.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub5/sub5_curve.png)

| Strategy | Mean Raw | Early10 | Early20 | Mean \|Δacc\| | First >=0.8 | Early20 count >=0.8 |
| --- | --- | --- | --- | --- | --- | --- |
| scratch | `0.744928` | `0.510000` | `0.560000` | `0.135294` | `3` | `3` |
| pretrained_full | `0.760870` | `0.620000` | `0.660000` | `0.139706` | `3` | `5` |
| pretrained_frozen_head | `0.705797` | `0.560000` | `0.610000` | `0.155882` | `5` | `4` |

观察：

- `pretrained_full` 在 `S5` 上再次是三者中最优
- `S5` 的前 `10/20` 轮差距比 `S1` 更明显，`scratch` 冷启动偏弱
- `frozen_head` 没有站成有效折中方案，整体仍不如 `pretrained_full`

### 4.3 Subject 9

结果文件：

- [sub9_summary.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub9/sub9_summary.csv)
- [sub9_rounds.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub9/sub9_rounds.csv)
- [sub9_curve.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub9/sub9_curve.png)

| Strategy | Mean Raw | Early10 | Early20 | Mean \|Δacc\| | First >=0.8 | Early20 count >=0.8 |
| --- | --- | --- | --- | --- | --- | --- |
| scratch | `0.753623` | `0.490000` | `0.550000` | `0.114706` | `16` | `1` |
| pretrained_full | `0.773913` | `0.620000` | `0.635000` | `0.135294` | `9` | `4` |
| pretrained_frozen_head | `0.750725` | `0.640000` | `0.650000` | `0.136765` | `1` | `5` |

观察：

- `pretrained_full` 在整体均值上仍然最好
- 但 `frozen_head` 在 `S9` 的冷启动最强：
  - 第一轮达到 `0.8` 的时间最早
  - 前 `20` 轮也略高于 `pretrained_full`
- 这说明 `frozen_head` 不是完全没价值，但它的优势更像是**强被试上的冷启动特例**，而不是跨被试稳定规律

---

## 5. 三被试平均趋势

按三位代表被试简单平均后：

| Strategy | Mean Raw | Early10 | Early20 | Mean \|Δacc\| |
| --- | --- | --- | --- | --- |
| scratch | `0.742512` | `0.566667` | `0.611667` | `0.149510` |
| pretrained_full | `0.763285` | `0.680000` | `0.695000` | `0.149510` |
| pretrained_frozen_head | `0.717874` | `0.670000` | `0.655000` | `0.156373` |

这组汇总最重要的信号是：

1. `pretrained_full` 在三被试平均上拥有最稳定的轻微优势  
2. `frozen_head` 的冷启动均值并不差，但整体均值和波动都不占优  
3. `scratch` 在整体上并不弱，说明它仍然是很强的基线，不能被轻视

---

## 6. 阶段性结论

### 6.1 本轮实验支持什么

本轮结果支持以下更稳妥的判断：

- `pretrained_full` 的轻微优势 **不是只存在于 `Sub9`**
- 在 `S1 / S5 / S9` 这三个代表被试上，它都取得了最高的 `mean_raw_acc`
- 同时它在平均 `early10 / early20` 指标上也最好

### 6.2 本轮实验不支持什么

本轮结果仍然**不支持**把 `frozen_head` 写成当前主线首选：

- 它没有形成跨被试的一致优势
- 在 `S1 / S5` 上都不如 `pretrained_full`
- 平均 `mean_abs_diff` 也最高

### 6.3 需要保留的细节

尽管如此，`frozen_head` 在 `S9` 上的冷启动表现不能被忽略：

- `first_round_ge_0p8 = 1`
- `early20_mean = 0.650`，略高于 `pretrained_full = 0.635`

这更像是在提示我们：

> `frozen_head` 可能在某些更“容易吸收源域表示”的被试上具有冷启动爆发点，但目前还不能被写成普适优选策略。

---

## 7. 对后续方法选择的意义

这轮 no-EA sweep 对后续最大的价值，不是证明现有方法已经足够，而是进一步明确了下面这件事：

> **在没有 alignment 的情况下，`pretrained_full` 只能提供轻微优势，仍然没有形成“少批次内显著拉开”的强结论。**

因此，后续回到“知识簇 2”是合理的，尤其是：

- `EA / Online EA`
- `Riemannian re-centering`
- `alignment + light head update`

因为当前最像样的下一步问题已经变成了：

> 在 no-EA 基线已经补齐之后，全局对齐是否能让这些轻微优势被进一步放大，尤其是在前 `5/10/20` 轮里更快拉开？

---

## 8. 当前最简一句话总结

这轮三被试 no-EA night run 的结论可以压成一句话：

> `pretrained_full` 在 `S1 / S5 / S9` 三个代表被试上都显示出轻微但一致的整体优势；`frozen_head` 仍未形成跨被试稳定优选，但在强被试 `S9` 上保留了值得继续复核的冷启动潜力。因此，下一步最合理的方向不是继续纠缠 no-EA 变体，而是进入 alignment / light adaptation 的第一轮验证。 
