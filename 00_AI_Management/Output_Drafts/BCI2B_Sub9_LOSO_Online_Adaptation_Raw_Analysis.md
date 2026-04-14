# BCI 2b Sub9 LOSO 时序自适应仿真原始波动分析

## 1. 目的

本文档用于回答一个比“图看起来顺不顺”更直接的问题：

> 在当前 `BCI Competition IV 2b / Sub9 / LOSO / 10 trials per round` 的单次离线时序仿真里，三种策略到底有没有真实优势，尤其是在**平滑前的原始准确率波动**层面？

本分析同时对最新 `walkthrough.md.resolved` 的若干叙述进行交叉核对。

对应配图已生成于：

- [bci2b_sub9_loso_raw_analysis.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/bci2b_sub9_loso_raw_analysis.png)
- 修订后的原文草稿：
  [BCI2B_Sub9_LOSO_Online_Adaptation_Walkthrough_Revised.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/BCI2B_Sub9_LOSO_Online_Adaptation_Walkthrough_Revised.md)

---

## 2. 分析对象与边界

### 2.1 对象

当前比较的三种策略为：

- `scratch`
- `pretrained_full`
- `pretrained_frozen_head`

统一设定来自：

- `BCI Competition IV 2b`
- 目标被试：`Sub9`
- 严格 `LOSO` 预训练底座：`Sub1~8 -> Sub9`
- 每轮测试集大小：`10 trials`
- 总轮数：`69` 个有效测试轮次

### 2.2 本文关注的不是平滑曲线，而是 raw accuracy

本分析优先使用每一轮打印出的原始 `Test Acc`。

关注指标包括：

- 原始平均准确率
- 原始标准差
- 相邻轮次平均跳变量 `mean(|Δacc|)`
- 单步最大跳变
- 高分轮次占比（`acc >= 0.8`）
- 低分轮次占比（`acc <= 0.6`）

### 2.3 当前分析的限制

必须先把证据边界写清楚：

1. 这仍然只是 **单被试 (`Sub9`)** 的一次离线时序仿真。
2. 当前脚本没有显式固定全局随机种子，因此这本身是一条**单次随机轨迹**，不应写成统计稳定结论。
3. `scratch` 的控制台抓取中丢失了 `1` 个原始轮次点，因此 `scratch` 的 raw 统计基于 `68/69` 个已捕获轮次；`pretrained_full` 与 `frozen_head` 为 `69/69`。
4. 因为 `scratch` 丢了 `1` 个点，所有涉及 `scratch` 的精确数值都应视为“近似但足够说明问题”的统计，而不是最终审计版结果。

---

## 3. 总体结论

如果先给一句不绕弯的判断，那么当前更接近事实的说法是：

> **这轮单次 `Sub9` 仿真并没有支持“`Frozen Head` 明显优于其他方法”的结论。**

更细一点地说：

- `pretrained_full` 是当前这轮实验里表现最好的方法，但优势并不大，更像是**轻微优势**，还远谈不上“已经证明”。
- `pretrained_frozen_head` 没有表现出预期中的 raw 稳定性优势；如果用相邻轮次跳变来衡量，它反而是三者里**最抖**的。
- 平滑图中“红线似乎更稳”的视觉印象，至少在当前 raw 数据层面，没有得到同等强度的支持。

---

## 4. Raw 统计总表

| 策略 | 捕获轮次 | Raw Mean Acc | Raw Std | Mean Abs Jump | Max Jump | `Acc >= 0.8` 占比 | `Acc <= 0.6` 占比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `scratch` | `68` | `0.7809` | `0.1565` | `0.1194` | `0.4000` | `57.35%` | `23.53%` |
| `pretrained_full` | `69` | `0.7913` | `0.1491` | `0.1191` | `0.5000` | `66.67%` | `18.84%` |
| `pretrained_frozen_head` | `69` | `0.7594` | `0.1428` | `0.1382` | `0.6000` | `55.07%` | `24.64%` |

### 4.1 怎么读这张表

- 如果只看 **平均准确率**，当前排序是：  
  `pretrained_full > scratch > frozen_head`
- 如果只看 **全局标准差**，`frozen_head` 略低，但这并不代表它“更好”，因为它的整体均值也更低。
- 如果看更贴近“轮次抖动”的指标 `mean(|Δacc|)`，排序变成：  
  `pretrained_full ≈ scratch < frozen_head`
- 如果看 **高分轮次占比**，`pretrained_full` 也明显最好。

这意味着：

> `Frozen Head` 的“看起来更稳”更多像是平滑后的视觉效果，而不是 raw 层面更低的轮次跳动。

---

## 5. 分段分析

## 5.1 前 10 轮

| 策略 | Mean | Std |
| --- | ---: | ---: |
| `scratch` | `0.6500` | `0.1025` |
| `pretrained_full` | `0.6600` | `0.1020` |
| `frozen_head` | `0.6300` | `0.1187` |

判断：

- `pretrained_full` 只比 `scratch` 高 `0.01`
- `frozen_head` 反而低于 `scratch`
- 因而“前 10 轮两组预训练显著优于 scratch”这个说法，**不被 raw 数据支持**

## 5.2 第 11~20 轮

| 策略 | Mean | Std |
| --- | ---: | ---: |
| `scratch` | `0.6100` | `0.1221` |
| `pretrained_full` | `0.6700` | `0.1676` |
| `frozen_head` | `0.6600` | `0.1685` |

判断：

- 在这 10 轮里，两种预训练方法都高于 `scratch`
- 但 `pretrained_full` 与 `frozen_head` 之间几乎没有显著差距
- 因而“`10~20` 轮红线略优于绿线”的说法，也**没有被 raw 结果明确支持**

## 5.3 第 21~30 轮

| 策略 | Mean | Std |
| --- | ---: | ---: |
| `scratch` | `0.7400` | `0.1428` |
| `pretrained_full` | `0.7500` | `0.0806` |
| `frozen_head` | `0.7400` | `0.1281` |

判断：

- 这一段 `pretrained_full` 最好，但优势依然很小
- `frozen_head` 没有表现出超出 `scratch` 的明确优势

## 5.4 第 31~40 轮

| 策略 | Mean | Std |
| --- | ---: | ---: |
| `scratch` | `0.8700` | `0.0900` |
| `pretrained_full` | `0.8400` | `0.1428` |
| `frozen_head` | `0.8400` | `0.0917` |

判断：

- 这段里 `scratch` 反而略高
- 所以如果把整段解读成“预训练方法逐渐建立领先”，那也不稳

## 5.5 第 41~50 轮

| 策略 | Mean | Std |
| --- | ---: | ---: |
| `scratch` | `0.9100` | `0.0700` |
| `pretrained_full` | `0.9100` | `0.1044` |
| `frozen_head` | `0.8300` | `0.0900` |

判断：

- `pretrained_full` 与 `scratch` 基本打平
- `frozen_head` 明显掉队

## 5.6 后期（`pretrained_full` vs `frozen_head`）

由于 `pretrained_full` 与 `frozen_head` 的 `69/69` 轮数据完整，这里直接比较它们的后期整体：

| 区间 | `pretrained_full` Mean | `frozen_head` Mean | Delta |
| --- | ---: | ---: | ---: |
| `1~20` 轮 | `0.6650` | `0.6450` | `+0.0200` |
| `21~69` 轮 | `0.8429` | `0.8061` | `+0.0367` |
| `31~69` 轮 | `0.8667` | `0.8231` | `+0.0436` |
| `41~69` 轮 | `0.8759` | `0.8172` | `+0.0586` |

判断：

- 如果只看完整可比的绿线 vs 红线，后期并不是“二者趋同到几乎无差”
- 相反，`pretrained_full` 在后期反而**逐步拉开**了对 `frozen_head` 的优势

---

## 6. 对“是否有优势”的直接回答

## 6.1 `Frozen Head` 是否有优势

当前证据下，答案是：

> **没有看到足够证据证明 `Frozen Head` 在这轮实验中有明确优势。**

原因有三条：

1. 它的 raw 平均准确率最低（`0.7594`）
2. 它的高分轮次占比也最低于 `pretrained_full`
3. 如果用相邻轮次跳变衡量“抖不抖”，它反而是三者里最差的

## 6.2 `pretrained_full` 是否有优势

当前证据下，答案是：

> **有一点，但只是轻微优势信号，不是强结论。**

表现为：

- raw mean 略高于 `scratch`
- `>=0.8` 的轮次占比最高
- `<=0.6` 的轮次占比最低
- 与 `frozen_head` 的完整比较中，后期优势更明显

但必须强调：

- 这只是 `Sub9`
- 这只是一次随机轨迹
- 尚未形成多 seed 或多被试支持

所以它目前最多只能写成：

> `pretrained_full` 在当前单次 `Sub9` 仿真中显示出轻微优势，值得继续验证。

而不能写成：

> `pretrained_full` 已经稳定优于其他方法。

## 6.3 `scratch` 的位置

当前更合理的判断是：

- `scratch` 并不弱
- 它在中后段自己就能爬到很高的平台
- 所以预训练方法即便有帮助，也不是“压倒性碾压”式帮助

这说明当前任务的真正关键，可能不是“有没有预训练”这么简单，而是：

- 数据分段本身的时序结构
- 滚雪球累积训练的机制
- 单轮仅 `10 trials` 带来的离散性

---

## 7. 对最新 Walkthrough 的评价

相比之前的版本，最新 `walkthrough.md.resolved` 有明显进步：

- 明确写了离线仿真边界
- 明确写了单被试限制
- 明确说明了平滑窗口

这部分是对的。

但它在“阶段性叙事”上仍然有几处过度解释：

### 7.1 “前 10 轮两组预训练显著优于 scratch”

不成立。

raw 数据显示：

- `pretrained_full = 0.66`
- `scratch = 0.65`
- `frozen_head = 0.63`

这最多只能说：

> `pretrained_full` 早期略高于 `scratch`，而 `frozen_head` 并未显示出明确早期优势。

### 7.2 “10~20 轮 frozen 略优于 full”

不成立。

raw 数据显示：

- `pretrained_full = 0.67`
- `frozen_head = 0.66`

这更像：

> 两者在该阶段基本接近，`frozen_head` 并未形成清晰反超。

### 7.3 “后期红绿趋同”

这句话如果是指“平滑图视觉上都在高位”，可以勉强理解；
但如果是指 raw 或分段均值层面的真实接近，则并不准确。

因为完整分段比较显示：

- `21~69`：绿高 `+0.0367`
- `31~69`：绿高 `+0.0436`
- `41~69`：绿高 `+0.0586`

也就是说，**后期更像是绿线优于红线，而不是红绿无差。**

---

## 8. 我建议现在怎么写结论

如果要写一句当前最稳的结论，我建议是：

> 在当前 `Sub9` 的单次 `LOSO` 离线时序仿真中，`pretrained_full` 显示出相对于 `scratch` 的轻微优势信号，而 `Frozen Head` 未表现出明确的 raw 稳定性或精度优势。因此，现阶段不宜将 `Frozen Head` 写成首优策略，更合理的表述是：其仍属于待进一步复核的候选方案之一。

---

## 9. 下一步建议

如果要把这条支线真正做实，我建议按下面顺序推进：

1. **先补 raw 结果持久化**
   - 让脚本每轮把 `strategy, round, hist_trials, test_acc` 保存为 `CSV`
   - 不要再依赖控制台抓取

2. **先做多 seed，再做故事**
   - 当前脚本没有全局 seed 固定
   - 至少对 `Sub9` 先补 `3~5` 个随机种子

3. **先做 3 被试 sweep，再谈机制优越性**
   - 建议选 `强 / 中 / 弱` 三档被试
   - 不要再让单个 `Sub9` 决定整体叙事

4. **在策略站稳前，不要急着转到滑动窗口**
   - 如果连 `full` vs `frozen` 本身都还不稳
   - 太早切到 `Sliding Window / EMA`，会把变量越引越多

---

## 10. 一句话判断

压缩成一句话就是：

> 当前这轮 raw 数据不支持把 `Frozen Head` 写成明显优势方法；如果一定要保留一个更值得继续追的候选，现阶段更像是 `pretrained_full`。 
