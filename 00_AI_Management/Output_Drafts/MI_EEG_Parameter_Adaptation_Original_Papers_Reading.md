# MI EEG 参数适配核心原文阅读笔记

## 说明

这份文档是在重新阅读知识簇 2 的核心原文之后写的，不再只是基于 Undermind 的二手总结。

本轮重点过了一遍以下 5 篇原文：

- [Wim23_Online_TTA_MI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Wim23_Online_TTA_MI.pdf)
- [Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf)
- [Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf)
- [Che25b_Rapid_Training_BCI_Decoders.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Che25b_Rapid_Training_BCI_Decoders.pdf)
- [Sha24_Evaluating_Fast_Adaptability_BCI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Sha24_Evaluating_Fast_Adaptability_BCI.pdf)

我的阅读重点放在四类信息：

- 它们到底在什么设定下得出结论
- 哪些结论是原文直接支持的
- 哪些结论只是看起来像支持我们，但其实边界不完全一样
- 这些原文对我们下一轮实验矩阵到底意味着什么

## 一页判断

如果只看原文，不看二手总结，我现在对知识簇 2 的判断会更收敛一些：

1. **最硬的原文证据支持的是“保守的上层个体化”，不是激进的全模型在线重写。**
2. **`head-only` 值得保留，但原文并不支持把它当成主答案。**
3. **`opening upper layers` 这条线比 `full-model fine-tuning` 更有原文根据。**
4. **`discriminative learning rates` 很合理，但目前更多还是工程性外推，不是这一批原文里已经被强验证的核心赢家。**
5. **`BN / normalization` 相关结论必须分开看：**
   - 作为无标签统计更新，它是值得保留的轻量路线
   - 但作为 few-shot supervised fast adaptation 时的归一化设计，`BatchNorm` 反而可能不如 `LayerNorm`
6. **`meta-learning` 继续不值得进近期主线。**

## 1. Wim23 原文读后判断

文件：
- [Wim23_Online_TTA_MI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Wim23_Online_TTA_MI.pdf)

### 原文到底在做什么

这篇原文的核心不是“有标签小样本微调”，而是：

- `calibration-free`
- `unsupervised`
- `online test-time adaptation`

它研究的是 EEG motor imagery 下，无标签部署阶段能不能靠在线测试时适配持续修正模型。原文明确探索了：

- alignment
- online AdaBN
- entropy minimization

并且跨了两个数据集、三种设定。

### 原文最硬的结论

- 原文明确支持：**无标签在线更新是可以有价值的**
- 它也支持：**只改统计量或非常轻量的无监督更新，可以在部署期起作用**
- 结论段明确写到，在两个数据集上做到了很强结果，并声称最高可比已有方法提升到约 `12%`

### 对我们最有用的地方

这篇给我们的主要不是“近期有标签主线方案”，而是：

- 无标签分支并不是空白
- `online alignment + AdaBN + 轻量无监督目标` 是一条现实存在的路线

如果后面我们想保留一个真正 `calibration-free` 的支线，这篇原文是强支撑。

### 不能过度解读的地方

- 这不是“首批有标签小样本微调”的主线证据
- 它更接近知识簇 1 和知识簇 2 的交界地带
- 另外，这篇里的最强结果常常来自多个 OTTA 组件叠加，不等于 `BN update only` 就已经被单独证明是最好

### 我的结论

`Wim23` 原文支持我们把 `BN / normalization statistics update` 留在无标签轻量分支里，但它不足以单独证明“BN update 就是我们有标签冷启动主线的第一选择”。 

## 2. Zha20b 原文读后判断

文件：
- [Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf)

### 原文到底在做什么

这篇是最贴近“预训练后怎么开哪些层”的原始深度适配文献之一。

它不是只试一个微调方案，而是明确定义了 5 种 adaptation scheme：

- `Scheme 1`: 只更新分类头 `θg`
- `Scheme 2`: 更新 `θg + θφ4`
- `Scheme 3`: 更新 `θg + θφ4 + θφ3`
- `Scheme 4`: 更新 `θg + θφ4 + θφ3 + θφ2`
- `Scheme 5`: 全开，包括第一卷积块

这一点很重要，因为它比很多泛泛而谈的 fine-tuning 论文更具体。

### 原文最硬的结论

原文里最值得记住的不是“adaptation 有用”，而是：

- **Scheme 4 反复表现最好**
- **第一卷积块不一定该开**
- **开到最前面反而可能过拟合**

原文讨论段写得很清楚：他们观察到第一层已经在 subject-independent 模型里训练得比较充分，而更深层对 inter-subject variability 更敏感。

### 对我们最有用的地方

这篇是目前最直接支持下面这个工程判断的原文：

- 不要把 `head-only` 当成唯一答案
- 也不要一上来就 `full-model fine-tuning`
- 更像是应该优先开“后面几层”

这和我们最近逐渐形成的直觉非常一致。

### 不能过度解读的地方

- 这篇最优结果对应的 adaptation data 并不 tiny，很多结果用了相当高比例的 adaptation 数据
- 原文最强配置经常在 `60%-100%` adaptation rate 里比较
- 所以它不能直接证明“前 1-2 批次小样本时 scheme 4 就一定最好”

### 我的结论

`Zha20b` 原文非常强地支持“上层 selective unfreezing”方向，也强烈提醒我们不要轻易动第一层。但它更像是在告诉我们“开哪些层更合理”，而不是已经回答了“极少量前几批次该怎么更新最优”。

## 3. Wim25b 原文读后判断

文件：
- [Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf)

### 原文到底在做什么

这篇的价值很高，因为它不是小样本单次对比，而是：

- `61` 个被试
- `7-11` 个 session
- longitudinal
- causal pseudo-online

它比较了四种 continual fine-tuning 设定：

- exemplar-free independent
- exemplar-free sequential
- joint independent
- joint sequential

并且还把 `online EA + online AdaBN` 的 OTTA 叠加进来。

### 原文最硬的结论

原文结论写得很明确：

- 利用以前已经获得的 subject-specific 信息，有助于提升 performance 和 stability
- `joint sequential fine-tuning` 是整体最强的策略
- `OTTA` 可以帮助做到 calibration-free operation

而且它专门强调了 `stability`，这一点非常重要。

### 对我们最有用的地方

这篇原文支持下面两个判断：

1. 如果后面系统进入连续多 session、持续使用阶段，`逐步累积 subject-specific history` 是值得的  
2. 在线适配不应只看均值，还要看稳定性

### 不能过度解读的地方

- 这篇最核心的设定其实是“同一个目标被试跨 session 持续适配”
- 它不等于“一个未来完全未知被试，在第一小批数据出现时如何快速冷启动”
- 所以它对我们当前 first-batch 冷启动问题是 **强参考**，但不是完全同构

### 我的结论

`Wim25b` 原文是我们后期长期在线策略的重要支撑，也很支持把 stability 纳入主评价，但它不能直接替代 first-batch 冷启动问题本身。

## 4. Che25b 原文读后判断

文件：
- [Che25b_Rapid_Training_BCI_Decoders.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Che25b_Rapid_Training_BCI_Decoders.pdf)

### 原文到底在做什么

这篇题目非常像我们的目标，但原文设定要看清：

- 用的是一个轻量两层 CNN
- 训练在多被试上做 baseline
- 然后在 holdout subject 上用少量数据做更新
- LOSO 框架
- 关键更新比例是 `10%` holdout data

更重要的是，它的任务不全是标准二类 MI：

- EO vs EC
- Idle vs FP
- 以及一个 ternary 组合任务

所以它是“快速个体化 EEG 解码器”的支持证据，但不是纯标准 MI benchmark 复现。

### 原文最硬的结论

- 用少量目标被试数据 fine-tune，性能可以明显提升
- `10%` 左右的数据已经够产生显著收益
- `5%` 也有明显改进
- 到 `10%-20%` 以后边际收益开始减弱

原文甚至把 `10%` 校准量换算成了约 `3.3` 分钟 EEG 记录，这个说法对“快速训练”叙事很有力。

### 对我们最有用的地方

这篇原文最支持的其实是：

- 少量目标数据更新确实可能很值
- 不需要一下子喂很多校准数据
- “rapid personalization” 不是空想

### 不能过度解读的地方

- 样本规模不大
- 任务组成和我们当前低导联二类 MI 冷启动不完全一样
- 论文自己也承认是受控 cue-based 条件，不等于真实在线噪声环境

### 我的结论

`Che25b` 原文强烈支持“少量目标数据就值得更新”的方向，但它更像一个鼓励我们去做轻量个体化的正面案例，而不是能直接给出我们当前主线最优 recipe 的定论。

## 5. Sha24 原文读后判断

文件：
- [Sha24_Evaluating_Fast_Adaptability_BCI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Sha24_Evaluating_Fast_Adaptability_BCI.pdf)

### 原文到底在做什么

这篇非常值得看，因为它真的在问：

- 谁在 very few-step adaptation 里更快

它比较了：

- `BatchNorm` vs `LayerNorm`
- `MAML` vs 普通 transfer learning

而且明确把适配限制在很少的更新步数里。

### 原文最硬的结论

这篇原文的结论是很鲜明的：

- `LayerNorm` 比 `BatchNorm` 更适合 few-shot 快速适配
- 普通 `transfer learning` 在前几步适配上明显快于 `MAML`
- 在 EEG fast adaptability 这个问题上，`MAML` 并没有兑现“天然更快适配”的承诺

### 对我们最有用的地方

这篇对我们最重要的不是方法，而是两个提醒：

1. **不要天然迷信 meta-learning**
2. **归一化层的选择本身就会影响 few-shot 适配速度**

### 不能过度解读的地方

- 它的模型和数据设定不等于我们当前 backbone
- `LayerNorm` 的优势不能机械搬到所有 EEG 模型上
- 但作为“Normalization choice matters”这个提醒，它很有价值

### 我的结论

`Sha24` 原文比任何二手总结都更直接地支持：近期主线不该优先去碰 `MAML`，而应先把普通 transfer learning 路线和归一化选择摸清楚。

## 跨原文综合后的判断

### 哪些是原文直接支持的

- 上层 selective adaptation 值得优先于全模型粗暴微调
- 第一层或最前层不一定应该开
- 少量目标数据更新通常是有价值的
- 无标签分支可以保留 `alignment / AdaBN / OTTA`
- `meta-learning` 暂时不值得压过普通 transfer learning
- 稳定性是长期在线适配里必须看的量

### 哪些目前还是偏工程推断

- `discriminative learning rates` 是近期主变体  
  这一点目前更像合理工程推断，不是这 5 篇原文里已经被直接、系统地强证明。

- `BN statistics update only` 一定是无标签分支第一选择  
  这要看 backbone 是否真是 BN-based，而且还要区分“统计更新”与“few-shot 归一化架构选择”。

- `head + last block` 一定优于 `upper 2-3 blocks update`  
  原文没有直接回答这个精确层位问题，我们仍需要自己跑对照。

## 对我们下一轮实验最实际的影响

如果只按原文保守落地，我会把近期实验矩阵优先级改成这样：

### 有标签主线

1. `pretrained backbone + no online update`
2. `pretrained backbone + head-only update`
3. `pretrained backbone + head + last block update`
4. `pretrained backbone + upper blocks selective unfreezing`
5. `pretrained backbone + full-model fine-tuning`

这里面：

- `3` 和 `4` 应该成为主线比较对象
- `2` 和 `5` 更像控制组

### 无标签分支

1. `alignment only`
2. `BN / normalization statistics update only`
3. `alignment + BN / AdaBN`
4. 更重的无监督 OTTA 作为远一点的参考

### 暂时不进主线

- `MAML`
- `PEFT` on compact CNN
- 更重的 continual self-supervised adaptation stack

## 一个这轮最值得记住的小结

如果只用一句话概括“读完第二批知识簇原文后，我的看法有没有变化”，那就是：

> 原文比二手总结更明确地支持“上层保守个体化”和“先别碰 MAML”，但并没有把 `discriminative LR` 或某个精确解冻层位直接证明成赢家，所以我们接下来最该做的仍然是一个克制的、分层位的轻量适配实验矩阵。
