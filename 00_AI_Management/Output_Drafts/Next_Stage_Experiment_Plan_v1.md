# 下一阶段实验计划 v1

## 1. 当前问题定义

当前问题不是“找一个最强算法”，而是：

> 在低导联 MI EEG 场景下，面对训练阶段未知的未来在线目标被试，如何在严格因果、无泄漏的 pseudo-online 协议下，利用非目标被试离线数据建立通用基础，并在目标被试首批少量数据到达后，通过轻量对齐与受限个体化适配，使系统在前几批次内尽快达到可用准确率并保持稳定。

这里需要明确分成四个阶段：

1. `Phase A`：离线预训练，只负责学习通用基础表征
2. `Phase B`：首批无监督对齐，只做分布纠偏，不动参数
3. `Phase C`：首批或早期小样本参数适配，只开放有限高层参数
4. `Phase D`：长期连续适配，暂不进入近期主线

## 2. 当前实验判断

结合现有 no-EA 三被试结果：

- `pretrained_full` 有轻微但一致的整体优势
- 这种优势还不够强，不能单独解决冷启动问题
- `frozen_head` 不是当前稳定主线

因此，下一阶段最合理的问题不是继续纠缠 no-EA 变体，而是：

1. 首批对齐能否独立改善前 `10/20` 轮
2. 在对齐之后，受限上层个体化能否继续带来增益
3. 预训练到底是“有效底座”，还是“可被替代的次要因素”

## 3. 总体推进原则

### 3.1 节奏原则

按以下顺序推进：

1. 先守住协议
2. 先验证对齐
3. 再验证对齐后的轻量参数适配
4. 最后再单独追问“预训练学什么更好”

### 3.2 方法原则

近期主线优先：

- `EA / online EA`
- `upper-block refit / selective unfreezing`

近期保留但不抢主线：

- `head-only update`
- `BN / AdaBN` 无标签统计更新
- `pretrained + upper-block refit without EA` 作为必要对照

近期挂起：

- `meta-learning`
- `PEFT` on compact CNN
- 更重的 continual self-supervised adaptation
- `RPA / TSA / rotation` 这类更吃样本的重型对齐

### 3.3 协议原则

必须满足：

- 目标被试完全退出预训练与调参
- 目标域按时间顺序 replay
- 先预测，再更新
- 所有对齐与统计量只能用已经到手的目标数据估计
- 训练测试边界不能共享重叠窗口

## 4. 第一阶段目标

### 4.1 第一阶段要回答的问题

第一阶段不追求“最终最好方法”，只回答两个因果问题：

1. `EA` 是否能在前 `10/20` 轮独立带来早期收益和稳定性改善
2. 在 `EA` 基础上，受限的上层参数更新是否还能进一步改善冷启动

### 4.2 第一阶段最小实验矩阵

近期主矩阵建议为 5 臂，而不是 4 臂。

#### 主条件

1. `scratch baseline`
2. `pretrained model without update`
3. `pretrained + online EA`
4. `pretrained + online EA + upper-blocks refit`

#### 必要对照

5. `pretrained + upper-blocks refit without EA`

加入第 5 臂的原因是：

- 用来判断 `EA` 是否真的是必要前置条件
- 防止把“对齐后有效”误读成“只有对齐才有效”

### 4.3 暂不纳入第一阶段的条件

第一轮不纳入：

- `frozen_head`
- `full-model fine-tuning`
- `meta-learning`
- `PEFT`
- `RPA / TSA / rotation`

其中：

- `head-only update` 可以视资源决定是否加成第 6 臂 control
- `BN / AdaBN` 暂放到无标签次级支线，不进入第一主矩阵

## 5. 第一阶段实验设置

### 5.1 被试选择

先延续代表性被试策略：

- `S1`
- `S5`
- `S9`

理由：

- 已经有 no-EA 基线
- 覆盖中等、偏弱、偏强三种典型难度
- 信息增益高于继续只做单被试

### 5.2 随机种子

建议：

- 每个条件先跑 `3` 个 seeds

原因：

- 少于 `3` 太容易被单次轨迹误导
- 多于 `3` 会显著增加第一轮验证成本

### 5.3 首批校准量

第一阶段只取一个最小但现实的点，避免变量过多。

建议：

- 固定 `B0 = 20 trials`

理由：

- 当前仿真本身每轮是 `10 trials`
- `20 trials` 对应“首批少量目标数据但不至于完全不可估计”
- 对 `EA` 和受限高层适配都更现实

如果第一轮结果有价值，再在第二轮扩展为：

- `10`
- `20`
- `40`

## 6. 第一阶段评价指标

### 6.1 主指标

- `AULC10`
- `AULC20`

### 6.2 固定辅指标

- `MeanAcc@5`
- `MeanAcc@10`
- `TTT`
- `Instability@6:20`
- `TailAcc`

### 6.3 第一阶段决策逻辑

第一阶段主要看：

1. `pretrained + EA` 相比 `pretrained no-update` 是否在 `AULC10/AULC20` 上稳定改善
2. `pretrained + EA + upper-block refit` 相比 `pretrained + EA` 是否进一步改善
3. 第 5 臂 `pretrained + upper-block refit without EA` 的存在，用来回答：
   - 微调收益是否依赖先对齐
   - 还是微调本身就足够

## 7. 第一阶段止损条件

### 7.1 对齐路线止损

如果出现下面情况：

- `pretrained + EA` 的 `AULC10` 不优于 `pretrained no-update`
- 同时 `Instability` 没有改善，甚至更差

则结论为：

- 当前 `EA` 插入方式或其与 backbone 的兼容性存在问题
- 第一优先级不再继续加重对齐复杂度

处理方式：

- 暂不进入更重的 `RPA / TSA`
- 回退到检查 `EA` 实现与插入位置
- 或转向更轻的输入/归一化方案

### 7.2 参数适配路线止损

如果出现下面情况：

- `pretrained + EA + upper-block refit` 不优于 `pretrained + EA`
- 且早期波动明显增加

则结论为：

- 当前极少样本条件下，上层参数更新尚不稳定

处理方式：

- 暂不继续加深参数更新范围
- 暂不进入更复杂学习率技巧
- 优先保留对齐路线，推迟参数适配强化

## 8. 第二阶段目标

### 8.1 第二阶段启动条件

只有当第一阶段至少满足下面之一时，才进入第二阶段：

- `pretrained + EA` 明显优于 `pretrained no-update`
- 或 `pretrained + EA + upper-block refit` 明显优于 `pretrained + EA`

换句话说，先证明“在线链条成立”，再追问“预训练该学什么”。

### 8.2 第二阶段核心问题

第二阶段的核心不是再扩方法，而是：

> 预训练是否应优先学习可迁移共性，而少学习源被试个体特征？

### 8.3 第二阶段控制变量实验

固定第一阶段里表现最好的在线方案，再比较：

1. `no pretraining`
2. `current supervised LOSO pretraining`
3. `stronger-regularized pretraining`
4. `subject-invariance-oriented pretraining`（若实现成本可控）

### 8.4 第二阶段诊断项

建议增加两个诊断：

1. 冻结特征上的类别可分性
2. 冻结特征上的源被试身份可预测性

目标不是追求绝对“被试不变”，而是观察：

- 任务信息是否保留
- 个体偏置信息是否过强

## 9. 实施顺序

### Step 1

整理并锁死第一阶段协议：

- replay 顺序
- `B0` 切分
- `EA` 统计量只用过去数据
- 评价指标统一输出

### Step 2

先实现并验证：

- `pretrained + online EA`

### Step 3

再实现：

- `pretrained + upper-block refit without EA`
- `pretrained + online EA + upper-block refit`

### Step 4

在 `S1 / S5 / S9 × 3 seeds` 上完成第一阶段矩阵

### Step 5

根据第一阶段结果，决定是否进入第二阶段预训练控制变量实验

## 10. 当前一句话计划

当前最合理的实验计划不是同时追所有方法，而是：

> 先在严格 pseudo-online 协议下，用一个 5 臂最小矩阵把 `pretraining`、`first-batch alignment` 和 `受限上层参数适配` 三者的因果关系拆清楚；只有当这条在线链条被证明有效后，才进入第二阶段，单独追问“预训练应该更关注共性特征还是源被试个体特征”。
