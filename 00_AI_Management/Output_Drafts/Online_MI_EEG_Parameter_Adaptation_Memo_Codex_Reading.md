# Online MI EEG 参数适配 Memo 阅读摘要

## 一句话判断

这份 memo 给出的近期方向比较清楚：在低导联在线 MI EEG 场景里，参数适配应被看成一种保守的个体化过程，而不是对整个模型做激进的在线重写。主线候选应当是：无标签分支优先看 `BN statistics update`，有标签分支优先看网络上层的浅层监督式适配。

## 最值得先抓住的点

### 1. 它并不是在主张一个“更新奇的方法”

这份报告的中心建议其实很朴素：

- 尽量保持预训练 backbone 的主体不动
- 第一批目标数据优先用于做便宜的分布修正
- 一旦标签到手，只调整最靠近目标被试差异的上层部分

这是一种很重要的框架收束。它意味着下一步收益更可能来自“把适配深度和更新幅度控制好”，而不是去追一个更复杂的训练体系。

### 2. 对无标签的前几批数据，它最看好 `BN statistics update`

报告把 `normalization-statistics update only` 放在无标签路线的最前面。它的逻辑是：

- 成本低
- 不需要标签
- 对极少量目标数据也能开始工作
- 不会破坏预训练得到的共性 backbone

所以如果部署时的模型确实带有 BN 层，这会是一个很值得优先纳入的近期开销极低基线。

但需要明确一点：这类方法本质上是在做 `distribution correction`，不是完整的个体化。它擅长处理 nuisance shift，却不直接解决更高层的类别结构差异。

### 3. 对有标签的前几批数据，它最推上层浅适配

报告对有标签场景的首选是：

- `head + last block update with discriminative learning rates`

它把这一设置看成下面几个目标之间最平衡的折中：

- 保护可迁移的共性基础
- 尽快做个体化
- 保持工程成本适中

然后它把 `final-stage partial unfreezing only` 放成一个更干净、更简单的兄弟条件。这个设计是有价值的，因为它能帮助我们拆开看：

- “把上层打开”本身值不值
- “分层学习率”额外带来多少收益

### 4. `head-only update` 要保留，但更适合作为 control

这份 memo 并没有把 `head-only update` 当成主答案。它的立场更谨慎：

- 成本很低
- 稳定性不错
- 很适合做对照
- 但如果预训练特征空间本身对新被试仍有偏差，它的调整空间会很快用尽

这个判断我觉得很有用，因为它能防止我们把 head-only 的偶然成功误读成“说明 backbone 已经完全对了”。

### 5. `PEFT` 没有被否定，但也不是近期主线

这份 memo 对 `PEFT` 的态度是务实的：

- 在 EEG 里有潜力
- 但证据还偏早
- 更适合更大的 transformer-like backbone
- 对于紧凑、低导联 CNN 管线，不应当成为第一优先级

这和我们当前条件是对齐的。如果近期仍停留在 EEGNet 风格或其他 compact CNN 范围里，普通的 partial unfreezing 大概率是更经济的第一步。

### 6. `meta-learning` 继续留在文献观察位

这份 memo 在这里态度很明确：

- 元学习听起来很诱人
- 但现有证据还不支持把它作为近期冷启动工程主线
- 在真正关心的前几步适配里，简单 transfer learning 可能反而更快

我基本认同这个排序。以我们现在的阶段，元学习更像中长期研究方向，而不是下一轮最值得先做的工程实验。

## 我最认同的地方

### “保守个体化”是对的问题表述

这是这份 memo 最有价值的一点。它把问题从：

- “在线时怎么把整个模型都调起来？”

转成了：

- “如何尽量保住共性基础，只打开最少但最关键的个体化自由度？”

这个转向非常契合低导联在线 MI EEG 的现实约束。

### 有标签和无标签两条分支必须分开

这份报告清楚地区分了：

- 前几批目标数据无标签
- 前几批目标数据有标签

这点非常重要，因为这不只是两个评估设定，而是两套真正不同的方法空间，理论上限和工程策略都不一样。

### 它正确地把 full-model fine-tuning 放回了“参考组”位置

这也是一个很好的纪律提醒。全模型微调当然仍有比较价值，但在少样本冷启动阶段，不应把它当作默认可信的主线方法。

## 我觉得需要降温的地方

### 1. `discriminative learning rates` 的证据更多是合理推断，而不是直接强证据

这份 memo 自己其实也承认了这一点。`layer-wise / discriminative LR` 的逻辑是合理的，但直接来自 MI EEG 的硬证据，并没有对下面这些方向那样扎实：

- 简单的冻结/解冻对比
- BN 更新
- 一般性的 selective fine-tuning

所以更稳妥的理解应该是：

- 这是一个很值得试的强假设
- 但还不是已经在我们问题上被反复证明的赢家

### 2. `BN-statistics update` 的前提是 backbone 本身要支持它

这是一个很现实的工程前提。如果在线模型关键位置没有 BN，这份 memo 在无标签分支上的第一推荐就会显著失效。即便有 BN，第一小批目标数据的统计量也可能比较噪。

所以正确理解不是“BN update 普适最优”，而是：

- 如果模型是 BN-based，它是最便宜、最值得优先验证的无标签分支
- 如果不是，它的重要性会明显下降

### 3. 这份 memo 是“参数适配”视角，不是“替代对齐路线”

这是最重要的边界提醒。

它自己明确说了 alignment 不是这份 memo 的焦点，同时也承认 alignment 会改变后面参数适配还剩多少价值。所以不能把这份 memo 读成“已经替代之前那份 alignment memo 了”。更合理的读法是：

- alignment 负责先便宜地消掉一部分分布错位
- parameter adaptation 负责处理剩下的个体化问题

所以这份 memo 应该和之前的 alignment 结论结合使用，而不是相互替代。

### 4. 一部分证据在成熟度上仍然不均衡

它引用的材料里有不少是：

- 近期会议论文
- arXiv 预印本
- 较新的工程型研究

这不意味着它们不可信，但意味着证据权重要分层。当前最稳的实践信号，仍然来自那个更简单、被多次重复支持的模式：

- 保守适配
- 上层浅个体化
- 在简单方法没有明确失败前，不要急着上重型在线机制

## 这会怎样影响下一步实验

### 它支持什么

它支持我们从单纯的 `scratch vs pretrained_full vs frozen_head` 比较里继续往前走。它真正推动的问题是：

- 已经有一个 pretrained backbone 之后，什么样的轻量在线个体化，能在前几批次内带来收益，而且不把模型搞得不稳？

这个问题比继续只在 no-update 预训练变体里打转更有价值。

### 它本身不能解决什么

它并不能单独回答下面这个交互问题：

- alignment 和 parameter adaptation 怎么组合才最好？

这一点仍然需要靠后续显式实验来判断。

## 结合现有结果后的阶段性理解

把这份 memo 和我们最近的 no-EA 三被试 sweep 放在一起看，现在比较合理的阶段性结论是：

1. `pretrained_full` 在 no-EA 条件下，确实比 `scratch` 和 `frozen_head` 更像一个轻微但一致的优势基线
2. 但这个优势本身还不足以解决冷启动问题
3. 下一步最可能出收益的地方，是轻量在线适配
4. 而这种适配应当是保守的、偏上层的，并且要把“有标签分支”和“无标签分支”分开看

## 建议的分阶段实验路径

### Stage A：先单独验证参数适配本身有没有价值

在同一个 pretrained backbone 之上比较：

- no online parameter update
- BN-statistics update only，如果模型里有 BN
- head-only update
- head + last block update
- head + last block update with discriminative learning rates
- final-stage partial unfreezing only
- full-model fine-tuning 作为参考

这一阶段要回答的是：

- 轻量在线个体化，相比当前 pretrained baseline，到底有没有明确增益？
- `discriminative LR` 值不值得那一点额外复杂度？
- `head-only` 会不会已经够了？

### Stage B：再去测它和 alignment 的交互

当 Stage A 找到表现最好的参数适配路线之后，再把它和最强的 alignment 候选组合：

- no alignment
- EA
- re-centering，如果协方差空间分支可用

这一阶段要回答的是：

- alignment 会不会减少我们对更深参数适配的需求？
- 最实用的组合是不是 `alignment + very light adaptation`，而不是 `no alignment + heavier adaptation`？

## 当前建议

如果现在要做一个纪律清楚的近期主线，我会优先这样定：

- `pretrained backbone + head and last block update`
- `discriminative learning rates` 作为主变体
- `final-stage partial unfreezing only` 作为干净的 ablation

如果 backbone 里确实有 BN，再并行加上：

- `pretrained backbone + BN-statistics update only`

这些条件应当保留在矩阵里作为 control：

- no online update
- head-only update
- full-model fine-tuning

这些暂时不建议进近期主线：

- 紧凑 CNN 上的 PEFT
- meta-learning
- 更重的 self-supervised online adaptation stack

## Bottom line

这份 memo 的价值，不是证明某个参数适配方法已经赢了，而是把搜索空间进一步压缩了。它给出的方向是：下一轮实验应重点围绕 `便宜的 normalization 处理` 和 `上层浅个体化` 展开，而不是一开始就走向重型在线全模型改写，也不是优先去碰 meta-learning。
