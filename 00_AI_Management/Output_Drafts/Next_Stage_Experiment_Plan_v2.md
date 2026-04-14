# 下一阶段实验计划 v2

## 1. 当前问题定义

当前问题不是“找一个最强算法”，而是：

> 在低导联 MI EEG 场景下，面对训练阶段未知的未来在线目标被试，如何在严格因果、无泄漏的 pseudo-online 协议下，利用非目标被试离线数据建立通用基础，并在目标被试首批少量数据到达后，通过轻量对齐与受限个体化适配，使系统在前几批次内尽快达到可用准确率并保持稳定。

当前问题可拆成四个阶段：

1. `Phase A`：离线预训练，学习可迁移的通用基础表征
2. `Phase B`：首批目标数据到达后的轻量对齐，优先处理分布偏移
3. `Phase C`：首批或早期小样本下的受限参数适配，只开放有限高层参数
4. `Phase D`：长期连续适配与跨 session 累积更新，暂不进入近期主线

## 2. 现阶段判断

结合现有 no-EA 三被试结果、知识簇 1/2/3 文献阅读，以及讨论收束，当前较稳的判断是：

1. `pretrained_full` 在 no-EA 条件下有轻微但一致的整体优势，但不足以单独解决冷启动问题。
2. `frozen_head` 不是近期主线，只保留为历史参考，不再占据主资源。
3. 下一步最该验证的不是更重的方法，而是：
   - `alignment` 本身是否能改善前 `10/20` 轮
   - `alignment` 之后的受限参数适配是否还能继续增益
4. `meta-learning`、`PEFT`、重型黎曼对齐、复杂 continual/self-supervised 路线，暂不进入近期主线。
5. 预训练仍然重要，但它目前更像底座，而不是单独破局的方法。

## 3. 这版计划解决什么

这版计划只回答两个问题：

1. **在线链条是否成立**
   - `pretraining -> first-batch alignment -> limited adaptation`
   - 这条链能否比现有 no-EA 路线更快、更稳
2. **预训练是否值得进一步深挖**
   - 只有在线链条被证明有效，才进入“预训练该学什么”的第二阶段控制变量实验

## 4. 协议红线

下一阶段所有实验必须满足：

1. 目标被试完全退出预训练和调参流程
2. 目标域数据严格按时间顺序 replay
3. 每一批必须先预测，再允许更新
4. 所有对齐、统计量和归一化更新只能使用当前时刻之前已经到手的目标数据
5. 训练与测试边界不能共享重叠窗口或隐性相关样本
6. 主评价不再以长程平均准确率为唯一依据

## 5. 第一阶段目标

### 5.1 第一阶段研究问题

第一阶段不追求“最终最强方法”，只回答下面两个因果问题：

1. `EA / online EA` 是否能单独改善早期冷启动表现和稳定性
2. 在 `EA` 基础上，有限的上层参数更新是否还能继续改善

### 5.2 第一阶段最小实验矩阵

第一阶段采用 **5 臂矩阵**，而不是 4 臂。

#### 主矩阵

1. `scratch baseline`
2. `pretrained model without update`
3. `pretrained + online EA`
4. `pretrained + online EA + upper-blocks refit`
5. `pretrained + upper-blocks refit without EA`

#### 这 5 臂分别回答什么

1. `scratch baseline`
   - 目标被试不借助先验时，自身少样本累计学习能做到什么程度
2. `pretrained model without update`
   - 纯预训练本身到底提供了多少可迁移收益
3. `pretrained + online EA`
   - 如果先做轻量对齐，能否把预训练的轻微优势放大成更明显的早期收益
4. `pretrained + online EA + upper-blocks refit`
   - 在对齐之后，再做有限高层个体化，能否进一步提升冷启动
5. `pretrained + upper-blocks refit without EA`
   - 对齐是否真是必要前置条件，还是上层微调本身就足够

### 5.3 第一阶段暂不纳入的条件

第一轮暂不纳入：

- `pretrained_frozen_head`
- `full-model fine-tuning`
- `meta-learning`
- `PEFT`
- `RPA / TSA / rotation`

有条件时可作为次级补充：

- `head-only update`
- `BN / AdaBN` 无标签统计更新

但它们不进入第一主矩阵。

## 6. 第一阶段实验设置

### 6.1 被试

先继续使用代表性三被试：

- `S1`
- `S5`
- `S9`

原因：

- 已经有 no-EA 基线，方便直接对照
- 覆盖中等、偏弱、偏强三类典型情况
- 在实验量可控的前提下信息密度最高

### 6.2 随机种子

建议每个条件先跑：

- `3` 个 seeds

这是第一轮验证中，成本和抗偶然性之间较平衡的点。

### 6.3 首批目标数据量

第一阶段先固定一个点：

- `B0 = 20 trials`

原因：

- 足够支撑 `EA` 的最小估计
- 也足够支撑有限高层更新
- 不会同时把 calibration-size 也变成主要变量

如果第一阶段成立，再扩展到：

- `10`
- `20`
- `40`

## 7. 第一阶段评价指标

### 7.1 主指标

- `AULC10`
- `AULC20`

### 7.2 固定辅指标

- `MeanAcc@5`
- `MeanAcc@10`
- `TTT`
- `Instability@6:20`
- `TailAcc`

### 7.3 决策口径

第一阶段的决策顺序是：

1. 先看 `pretrained + online EA` 是否稳定优于 `pretrained no-update`
2. 再看 `pretrained + online EA + upper-blocks refit` 是否进一步优于 `pretrained + online EA`
3. 同时利用 `pretrained + upper-blocks refit without EA` 判断：
   - `EA` 是否真是关键前置
   - 或者上层个体化本身已经足够

## 8. 第一阶段实施顺序

按下面顺序推进，不要并行扩变量：

1. 锁定 pseudo-online 协议与指标输出格式
2. 在当前 simulator 中插入 `online EA`
3. 实现 `upper-blocks refit` 的受限更新版本
4. 先完成 5 臂矩阵在 `S1/S5/S9 × 3 seeds` 上的首轮运行
5. 汇总 `AULC10/AULC20/Instability`，决定是否进入第二阶段

## 9. 第一阶段止损条件

### 9.1 对齐路线止损

如果同时出现：

- `pretrained + online EA` 的 `AULC10` 不优于 `pretrained no-update`
- 且 `Instability` 没有改善，甚至更差

则说明：

- 当前 `EA` 插入方式、使用位置或其与 backbone 的兼容性存在问题

处理方式：

- 不直接跳到更重的 `RPA / TSA`
- 先检查 `EA` 的实现和插入点
- 必要时回退到更轻的归一化/统计更新支线

### 9.2 参数适配路线止损

如果同时出现：

- `pretrained + online EA + upper-blocks refit` 不优于 `pretrained + online EA`
- 且早期波动明显增加

则说明：

- 当前极少样本下，上层参数更新尚不稳定

处理方式：

- 暂不增加更新层数
- 暂不引入更复杂学习率技巧
- 保留对齐路线，把参数适配降为次级分支

## 10. 第二阶段：预训练控制变量实验

### 10.1 启动条件

只有当第一阶段至少满足下面之一时，才进入第二阶段：

- `pretrained + online EA` 明显优于 `pretrained no-update`
- 或 `pretrained + online EA + upper-blocks refit` 明显优于 `pretrained + online EA`

也就是说：

> 先证明在线链条成立，再追问预训练该学什么。

### 10.2 第二阶段核心问题

第二阶段追问的是：

> 预训练是否应优先学习可迁移共性，而少学习源被试个体偏置？

这不是“越去个体化越好”，而是希望得到：

- 任务相关共性更强
- 源被试个体偏置更轻
- 后续 `alignment + limited adaptation` 更容易接住的基础表征

### 10.3 第二阶段控制变量矩阵

固定第一阶段里表现最好的在线方案，再比较：

1. `no pretraining`
2. `current supervised LOSO pretraining`
3. `stronger-regularized pretraining`
4. `subject-invariance-oriented pretraining`（若实现成本可控）

### 10.4 第二阶段诊断项

建议增加两个诊断：

1. 冻结特征上的类别可分性
2. 冻结特征上的源被试身份可预测性

目标不是追求绝对“被试不变”，而是判断：

- 任务信息是否保留
- 源被试个体偏置信息是否过强

## 11. 当前不做什么

这轮计划明确不做：

- 立即扩大到全方法空间
- 在未证明对齐价值前就跳到重型 adaptation
- 在未证明在线链条成立前就大幅重构预训练目标
- 把长程平均准确率重新当成唯一成败标准

## 12. 一句话版计划

先在严格 pseudo-online 协议下，用 `S1/S5/S9 × 3 seeds` 跑完 `5` 臂最小矩阵，先判断 `EA` 是否能把预训练的轻微优势变成真正的早期收益，再判断“对齐后的受限上层个体化”是否进一步有效；只有这条在线链条成立，才进入第二阶段去研究“预训练该学什么”。 
