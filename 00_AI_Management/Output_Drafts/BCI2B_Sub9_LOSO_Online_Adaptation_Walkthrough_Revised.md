# BCI 2b 单被试 (Sub9) 少样本时序自适应仿真结果阶段记录

## 1. 实验验证边界说明

在解读以下图表与结果前，必须先明确当前证据边界：

- **数据来源**：公开数据集 `BCI Competition IV 2b`，双导联 `C3/C4`。
- **实验性质**：**离线时序仿真**，不是实时联机在线实验。
- **被试范围**：
  - 源域预训练：严格 `LOSO`，使用 `Sub1~8`
  - 目标测试域：仅对 **`Sub9` 单一被试** 做时序推演
- **训练测试逻辑**：每轮测试 `10` 个新 `Trials`，测试后再并入历史库，继续下一轮
- **总测试长度**：最高推至 `69` 个有效测试轮次（约 `690` 个后续试次）
- **平滑处理**：图中的粗线使用了 `window=7` 的移动平均；因此图像适合看趋势，但不等于 raw 轮次本身就同样平稳

这意味着当前结果最多支持：

- 对 `Sub9` 这一单被试的单次轨迹做趋势性判断
- 为下一轮多被试、多随机种子验证提供方向

而不支持：

- 直接写成“该机制已稳定适用于所有用户”
- 直接外推成“真实在线联机条件下已经成立”

---

## 2. 关键图示

- 平滑趋势图：
  [loso_online_fewshot_adaptation_curve.png](/home/woqiu/.gemini/antigravity/brain/64a3118a-d868-4136-8e7b-cdd02239636f/artifacts/loso_online_fewshot_adaptation_curve.png)
- 基于 raw 结果的补充分析图：
  [bci2b_sub9_loso_raw_analysis.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/bci2b_sub9_loso_raw_analysis.png)
- 对应原始波动分析：
  [BCI2B_Sub9_LOSO_Online_Adaptation_Raw_Analysis.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/BCI2B_Sub9_LOSO_Online_Adaptation_Raw_Analysis.md)

---

## 3. 实验数据解读

以下判断优先以 raw 轮次结果为依据，再结合平滑图观察长期趋势。

### 3.1 观察到的事实

1. **三种策略在前中期都存在明显波动。**
   由于每轮测试只有 `10` 个 trials，raw 准确率天然呈现 `0.1` 为步长的离散跳动；因此平滑线比原始点列看起来稳定得多。

2. **前 10 轮中，`pretrained_full` 仅略高于 `scratch`，而 `frozen_head` 并未显示出明确早期优势。**
   从 raw 均值看：
   - `scratch = 0.65`
   - `pretrained_full = 0.66`
   - `frozen_head = 0.63`

3. **第 11~20 轮中，两种预训练方法都高于 `scratch`，但 `frozen_head` 并未形成对 `pretrained_full` 的清晰反超。**
   该阶段 raw 均值约为：
   - `scratch = 0.61`
   - `pretrained_full = 0.67`
   - `frozen_head = 0.66`

4. **中后段（约第 21 轮之后），`scratch` 本身也能逐步进入高位区间。**
   这说明滚雪球累积训练在当前单被试任务中本身就有较强作用，预训练方法不是压倒性领先。

5. **在完整可比的 `pretrained_full` vs `frozen_head` 比较中，后期更像是绿线略优于红线，而不是红线建立明显优势。**
   例如：
   - `21~69` 轮：`pretrained_full = 0.8429`，`frozen_head = 0.8061`
   - `41~69` 轮：`pretrained_full = 0.8759`，`frozen_head = 0.8172`

6. **如果用 raw 波动指标 `mean(|Δacc|)` 衡量轮次抖动，`frozen_head` 并没有更稳。**
   当前估计为：
   - `scratch ≈ 0.119`
   - `pretrained_full ≈ 0.119`
   - `frozen_head ≈ 0.138`

### 3.2 更稳妥的解释

- **关于前期波动**：这更可能来自“小测试窗口 + 单被试时序波动”的共同作用，而不是某一种策略单独决定。
- **关于 `pretrained_full` 的轻微优势**：在当前这次单轨迹里，预训练全参微调确实显示出一些帮助，但优势幅度不大。
- **关于 `frozen_head`**：当前结果没有支持“它在 raw 层面更稳”这一判断。它仍然是候选方案之一，但不能写成首优。
- **关于 `scratch` 的后期追上**：这提示当前任务中，历史数据持续累积本身就非常重要，甚至可能比“冻结还是全参”更关键。

---

## 4. 当前不能下的判断

基于这张图和这次单次仿真，当前仍然**不能**得出以下结论：

- 不能说明 `Frozen Head` 已经是最佳在线适配策略
- 不能说明预训练机制已经稳定优于 `Scratch`
- 不能说明该结论能直接迁移到真实在线联机实验
- 不能说明该现象适用于所有被试

---

## 5. 基于本实验的更合理结论

当前更稳妥的结论应当写成：

> 在 `Sub9` 的单次 `LOSO` 离线时序仿真中，`pretrained_full` 显示出相对于 `scratch` 的轻微优势信号；而 `frozen_head` 未表现出明确的 raw 稳定性或精度优势。因此，现阶段不宜将 `Frozen Head` 写成首优策略，更合理的定位是：它仍属于值得继续复核的候选方案之一。

---

## 6. 后续实施建议

1. **先把 raw 结果持久化到 CSV**
   让每轮输出直接落盘，而不是依赖控制台抓取。

2. **先做多随机种子**
   当前脚本没有显式固定全局随机种子，下一步至少先补 `3~5` 个 seeds。

3. **再做多被试 sweep**
   建议不要继续只盯 `Sub9`，而是至少补一组 `强 / 中 / 弱` 被试对比。

4. **在 `full` vs `frozen` 尚未站稳前，不要过早引入更多工程变量**
   例如 `Sliding Window`、`EMA` 等，更适合放在下一阶段。

---

## 7. 一句话总结

压缩成一句话就是：

> 当前这轮 `Sub9` raw 数据不支持把 `Frozen Head` 写成明显优势方法；如果要保留一个更值得继续追踪的候选，现阶段更像是 `pretrained_full`。 
