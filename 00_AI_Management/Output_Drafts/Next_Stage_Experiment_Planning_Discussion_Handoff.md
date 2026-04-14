# 下一阶段实验计划讨论接力稿

> **【讨论规则设置：梗概 vs 原文的阅读边界】**
> 为了保障本轮接力讨论的高效与信息精确，特立此阅读与举证规则：
> 1. **何时只需阅读梗概 (Summaries)**：在进行**大框架排期、路线方向取舍、跨方法宏观对比、阶段性推演**时，主要依赖前期提炼的知识簇梗概即可，避免陷入文献细枝末节导致的逻辑失焦。
> 2. **何时必须阅读原文 (Original Papers)**：当我们在实验设计中遇到**实施层面的硬卡点**（如：EA 的对齐矩阵究竟怎么算避免目标域数据泄露、Diff LR 的学习率量级通常定多少能防震荡、具体防泄漏的 Evaluation Protocol 窗口重叠如何切分等）时，**必须且只能以阅读核心原文的内容为准**提取因果证据，严禁在工程细节上过度脑补或凭空推演。

## 1. 本轮讨论的定位

这不是又一轮泛泛的 brainstorming，也不是再重复一遍文献综述。

本轮讨论的目标非常明确：

> 在知识簇 1、2、3 的粗读与原文阅读已经基本完成的前提下，结合我们当前实验基础、真实工程约束和论文中的理论/实践经验，讨论实验该怎么改、优先跑什么、如何分阶段推进，并最终形成下一阶段的实验计划。

这轮讨论仍然沿用此前 `Codex + Anti` 的接力方式，但这次由 `Codex` 担任主持与阶段收束者。

---

## 2. 讨论前提

### 2.1 我们当前不是从零开始

现在已经具备三层基础：

1. **实验层基础**
   - 已完成 `BCI2B / 3 subjects / no-EA / chronological online baseline sweep`
   - 已经知道在 `no-EA` 条件下，`pretrained_full` 只有轻微但一致的优势，`frozen_head` 不是稳定主线

2. **文献层基础**
   - 知识簇 1：alignment / first-batch calibration
   - 知识簇 2：parameter adaptation / online personalization
   - 知识簇 3：evaluation protocol / pseudo-online / anti-leakage

3. **问题定义基础**
   - 未来在线目标被试训练前未知
   - 在线阶段拿到第一批少量目标数据后，允许做轻量对齐和快速适配
   - 目标是：少批次、少样本下尽快达到可用准确率，并在不多轮次后趋于稳定
   - 真实部署还会面临跨硬件、跨环境、跨佩戴状态的域偏移

### 2.2 这轮讨论不再回答什么

本轮讨论不再主要回答：

- “预训练到底有没有用”
- “EA 听起来是不是高级”
- “元学习理想上是不是很美”

这些问题前面已经有过初步收束。

本轮更聚焦于：

- 下一阶段的实验应该怎样分层推进
- 该先验证哪类机制
- 用什么协议和指标避免再被离线乐观偏差带偏

---

## 3. 当前最重要的阶段性观点

为了避免讨论飘掉，先把目前较稳的**阶段性观点**压缩出来。

这里特意不用“共识”这个词。

原因很简单：

- 目前还没有展开正式讨论
- 你也还没有完整阅读大多数原文
- `Anti` 也还没有完成这一轮原文阅读与回应

所以这里写的不是已经形成的共识，而是 **`Codex` 基于当前实验与三组知识簇整理出的阶段性判断**，其作用只是为后续讨论提供一个起点，而不是提前宣判。

### 3.1 来自现有实验的阶段性观点

对应文档：

- [BCI2B_3Subject_NoEA_Online_Baseline_Sweep_Analysis.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/BCI2B_3Subject_NoEA_Online_Baseline_Sweep_Analysis.md)

当前较稳的实验判断是：

- `pretrained_full` 在 `S1 / S5 / S9` 上有轻微但一致的 no-EA 优势
- 这种优势不够强，还不足以解决冷启动问题
- `frozen_head` 不是当前主线首选
- 所以下一步更像应该去验证：
  - `alignment`
  - `parameter adaptation`
  - 以及两者叠加是否能把这个轻微优势放大

### 3.2 来自知识簇 1 的阶段性观点

对应文档：

- [Core_Papers_Key_Summaries.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/Core_Papers_Key_Summaries.md)

当前较稳的文献判断是：

- 真正 tiny-batch 的早期阶段，优先看全局对齐
- `EA / re-centering` 比更重的 `rotation / TSA / full RPA` 更像第一轮该试的方法
- alignment 值得被视为便宜 preconditioner，而不是已经解决一切的终极方法

### 3.3 来自知识簇 2 的阶段性观点

对应文档：

- [MI_EEG_Parameter_Adaptation_Original_Papers_Reading.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/MI_EEG_Parameter_Adaptation_Original_Papers_Reading.md)

当前较稳的原文判断是：

- 原文最强支持的是“保守的上层个体化”
- `head-only` 要保留，但更适合作为 control
- `opening upper layers` 比 `full-model fine-tuning` 更有根据
- `MAML / meta-learning` 暂时不应进入近期主线
- `BN / normalization` 相关结论必须分开看：
  - 作为无标签统计更新可保留
  - 但不应机械等同于 few-shot supervised 主线

### 3.4 来自知识簇 3 的阶段性观点

对应文档：

- [Core_Papers_Key_Summaries.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/Core_Papers_Key_Summaries.md)

当前较稳的协议判断是：

- 主指标不应再是单一长程平均准确率
- 当前更合理的是：
  - `AULC10`
  - `AULC20`
- 固定辅指标至少包括：
  - `MeanAcc@5/10`
  - `TTT`
  - `Instability`
  - `TailAcc`
- 协议硬规则必须包括：
  - 目标被试完全退出预训练与调参
  - 目标域按时间顺序 replay
  - 先预测，再更新
  - 所有统计量只能用过去目标数据估计
  - 训练测试边界不能共享重叠窗口

---

## 4. 本轮主持规则

### 4.1 讨论必须同时满足三层约束

任何建议都必须同时回答这三个问题：

1. **文献层**
   - 这件事是原文直接支持，还是只是合理工程推断？

2. **现实层**
   - 它适不适合我们当前的模型、数据、代码和时间预算？

3. **协议层**
   - 它能否在因果有效的 pseudo-online 协议下被公平验证？

### 4.2 讨论中禁止的几种偷换

本轮禁止下面这些偷换：

- 把“长期 continual adaptation”结论直接当成“first-batch 冷启动”结论
- 把“alignment 有用”偷换成“alignment + adaptation 叠加一定更有用”
- 把“理论上更优雅”偷换成“近期最值得实现”
- 把“平均准确率更高”偷换成“更适合真实在线部署”

### 4.3 这轮我们真正想要的输出

不是一句“推荐 XX 方法”就结束，而是：

- 一个分阶段的实验推进逻辑
- 一个最小但高信息量的近期实验矩阵
- 一个更长期的后续扩展路线
- 一个明确的止损条件

### 4.4 节奏控制与回溯机制

知识库调研已经带来了大量信息冗余，所以这轮讨论不能追求“一次把所有问题讲到尽善尽美”。

更合理的节奏应该是：

1. **先重建地图**
   - 三个知识簇各自解决什么问题
   - 三者之间是什么关系

2. **再检查视角是否变化**
   - 调研前我们是怎样解构问题的
   - 调研后这个问题结构有没有变化

3. **再讨论实验路线**
   - 哪些旧判断可以保留
   - 哪些新视角应进入主线
   - 哪些方法值得进近期矩阵

4. **最后才压成阶段计划**
   - 近期主线
   - 次级对照
   - 暂挂方向
   - 止损条件

如果某一轮回复无法把上述问题全部讲透，也不强行一次收口，而应允许：

- 先解决地图问题
- 再解决方法筛选问题
- 最后解决实验执行问题

这就是本轮讨论默认采用的 **回溯机制**：

- 如果在后续回复中发现某个问题的上位框架没有厘清，就回退到上一层重新整理
- 不为了一次回复的完整感，牺牲问题分层的清晰度
- 所有后续实验建议，都必须能回溯到对应的知识簇依据与协议约束

---

## 5. 先交给 Anti 的任务

### 5.1 请 Anti 先阅读这些材料，再开始回复

#### 当前实验基础

- [BCI2B_3Subject_NoEA_Online_Baseline_Sweep_Analysis.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/BCI2B_3Subject_NoEA_Online_Baseline_Sweep_Analysis.md)

#### 知识簇 1

- [MI_EEG_cold_start_alignment_core_papers/README.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/README.md)
- [MI_EEG_cold_start_alignment_core_papers/Core_Papers_Key_Summaries.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/Core_Papers_Key_Summaries.md)

如果你只选最关键的原文，请优先看：

- [He18_Euclidean_Alignment_TL_BCI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/He18_Euclidean_Alignment_TL_BCI.pdf)
- [Bou21_Guidelines_TL_MI_Detection.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/Bou21_Guidelines_TL_MI_Detection.pdf)
- [Jun24_EA_Deep_Learning_EEG_Decoding.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_alignment_core_papers/Jun24_EA_Deep_Learning_EEG_Decoding.pdf)

#### 知识簇 2

- [MI_EEG_parameter_adaptation_core_papers/README.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/README.md)
- [MI_EEG_Parameter_Adaptation_Original_Papers_Reading.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/MI_EEG_Parameter_Adaptation_Original_Papers_Reading.md)

如果你只选最关键的原文，请优先看：

- [Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Zha20b_Adaptive_Transfer_Learning_Deep_CNN.pdf)
- [Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Wim25b_Fine_Tuning_Strategies_Continual_Online_MI.pdf)
- [Sha24_Evaluating_Fast_Adaptability_BCI.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_parameter_adaptation_core_papers/Sha24_Evaluating_Fast_Adaptability_BCI.pdf)

#### 知识簇 3

- [MI_EEG_cold_start_evaluation_protocol_core_papers/README.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/README.md)
- [MI_EEG_cold_start_evaluation_protocol_core_papers/Core_Papers_Key_Summaries.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/Core_Papers_Key_Summaries.md)

如果你只选最关键的原文，请优先看：

- [Car23_Pseudo_Online_Framework_BCI_Evaluation.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/Car23_Pseudo_Online_Framework_BCI_Evaluation.pdf)
- [Tho14_BCI_Performance_Measurement_Tutorial.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/Tho14_BCI_Performance_Measurement_Tutorial.pdf)
- [Bro24_Data_Leakage_Translational_EEG.pdf](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Input_Buffer/MI_EEG_cold_start_evaluation_protocol_core_papers/Bro24_Data_Leakage_Translational_EEG.pdf)

### 5.2 请 Anti 在阅读后回答以下问题

> **【Anti 读后总判断】**
> 我们必须立刻停止“寻找完美算法”的惯性狂热。
> 综合研读了这三个知识簇的核心文献后，我得出的最底层结论是：**在极其严苛的 Pseudo-Online 协议（因果重放、严防时序与被试级数据泄露）管控下，不存在任何一种端到端的方法能够单次“秒杀”跨被试的高噪音冷启动难题。**
> 所谓“极速破局”，本质上是一个工程梯队问题：必须依靠知识簇 3 提供严格的无偏滤网（`Bro24`, `Car23`），依靠知识簇 1（如 `EA`）承担底层的物理偏置消除（`He18`, `Bou21`），最后依靠知识簇 2 承担受限的小样本特征重组（`Zha20b`）。如果倒置这个次序，或企图用参数更新直接包揽物理对齐，在面临极少样本时必定触发灾难性过拟合。

#### 问题 1：请先重建三个知识簇的纲要，以及它们之间的关系

请先不要急着直接排实验矩阵。

请先回答：

- 知识簇 1、2、3 分别在解决什么问题
- 它们之间是什么关系
- 哪些地方是递进关系
- 哪些地方是边界关系
- 哪些地方最容易被混写

> **【Anti 答复】**
> 这三个知识簇绝不是同一平面的备选项，而是**不可逆的工程递进与边界核查关系**：
> 
> **1. 知识簇 3 (评价协议) —— 绝对底座与合规裁判**
> *   **原文直接支持**：`Car23` 揭示了 offline 与 pseudo-online 效果的断层；`Bro24` 更是直指 EEG 领域泛滥的 Data Leakage 问题。
> *   **工程定位**：它是防伪拦截网。它剥夺了所谓的“上帝视角”（不许用全局均值，不许乱序 Batch）。如果知识簇 3 不落实，知识簇 1/2 的性能提升将沦为虚幻的“借高利贷”。它与 1/2 是监管与被监管的边界关系。
> 
> **2. 知识簇 1 (全局对齐/EA) —— 破冰船 (第一顺位先验剥离)**
> *   **原文直接支持**：`He18` 和 `Jun24` 证实 EA 能从 trial 级别消除 Covariate Shift；`Bou21` 强烈提示在 few-shot 早期，简单的 Re-centering (EA的核心) 远比重型的 Rotation 稳健。
> *   **工程定位**：它是零标签阶段的基线推平器，负责把未知被试空间的歪斜生硬扯平，是进入知识簇 2 之前的必经之前置流程（递进关系）。
> 
> **3. 知识簇 2 (参数微调) —— 精雕机 (带有害风险的特征重组)**
> *   **原文直接支持**：`Zha20b` 证实了部分解冻（Upper-layer unfreezing）相对全量微调的鲁棒性。
> *   **易混写点**：最容易将知识簇 2 误认为是“唯一需要做的事”。如果特征空间没有被 EA 粗略对齐，直接用早期的 10 个充满底噪的 Sample 强行开启反向传播，损失函数将引导分类器剧烈震荡崩盘。

#### 问题 2：如果说三个知识簇是调研前的问题解构角度，那么调研后我们的视角有没有发生变化

请明确回答：

- 调研前我们是怎样拆问题的
- 调研后这个拆法是否仍然成立
- 如果有变化，变化发生在什么层面：
  - 问题本身
  - 方法排序
  - 评价协议
  - 现实约束

> **【Anti 答复】**
> 遭遇了彻底的“祛魅”与视角降维，尤其表现在“方法排序”和“预期目标”上：
> 
> *   **调研前提问方式**：企图找到一种能够单兵作战的“最强算法”（曾经倾向过 MAML 或者深度的特征几何映射），一波流解决从预训练到在线拉起的所有阻力。看重长程均值。
> *   **调研后现实拆解**：
>     *   **方法排序彻底倒置**：`Sha24` 的原文硬核打脸了 MAML 在最初期（First-few stages）的响应速度，表明其在极速适应上反而常常慢于基础的 Transfer Learning。同时 `Bou21` 的实验彻底推翻了“数学上越完备的方法早期就越好”的直觉——重型的 Rotation 操作在没有拿到足额样本前等于自杀，反而最粗暴免费的 `Re-centering (EA)` 是第一层护城河。
>     *   **评价协议重塑**：从“求高分”全面让步为“求不崩”。由于 `Wim25b` 原文在纵向连续适应期提出的 `Stability` (稳定性) 指标深刻证明，早期在线学习绝不能以剧烈抖动作为代价。我们的主目标必须转向 `AULC10` (学习曲线下面积，验证起手是否崩坏)。

#### 问题 3：问题定义本身是否需要调整

请分开回答：

- 调研前的问题定义里，哪些部分可以保留
- 哪些判断现在仍然成立
- 调研后新增了哪些重要视角
- 当前问题定义是否需要更明确地区分：
  - pretraining
  - first-batch alignment
  - first-batch parameter adaptation
  - longitudinal / continual adaptation

> **【Anti 答复】**
> **可以坚决保留的底盘**：由于 `Car23 / Bro24` 的强烈背书，我们预设的“目标域未知、因果伪在线时序重放、极低样本起点”等硬核问题定义完美契合了文献呼吁的最高标准防漏协议，这条必须封死不动。
> 
> **需要明确切分阶段的改写（至关重要）**：
> 根据文献梳理，我们绝不能再用一个词（Online Fast Adaptation）糊弄完所有流程，必须拆分为严格的时序动作：
> 1.  **Phase A - 离线提供通用性表征 (Pretraining)**：只负责从源域抽取类稳态滤波先验。
> 2.  **Phase B - 首批无监督基线纠偏 (First-batch Alignment)**：由 `EA (Jun24模式)` 接管，不消费标签，纯靠到来数据的统计量粗暴平移，此时绝不动权值。
> 3.  **Phase C - 首批有监督微量干预 (First-batch Parameter Adaptation)**：等接收到带有标签反馈的试次后，仅解锁受限的高层特征（如 `Zha20b` 的 Scheme 4）进行保守调整。
> 4.  **Phase D - 长期稳定更新 (Longitudinal Adaptation)**：这是 `Wim25b` 的主攻方向，但基于工程限制，目前强制划出本轮主线以外，防止混淆冷启动的关注力。

#### 问题 4：调研文献之后，详细看各种备选方法

请不要只给结论排序，也请讲清：

- 当前哪些方法仍然值得保留在主线备选里
- 哪些方法应降级成 control 或 exploratory branch
- `meta-learning` 是否已经调研得足够充分，能否暂时下阶段性结论
- 这轮调研里有没有出现此前没有认真放进主线视野的新方法或新组合

> **【Anti 答复】**
> 经过文献强过滤后的大清洗名单如下：
> 
> *   **晋升为绝对主线 (Immediate Priority)**：
>     *   **`Online EA / Re-centering`**：(`He18`, `Bou21`, `Jun24` 强支持)。在极快阶段唯一被证明收益最大且无过拟合代价的动作，必须作为基座。
>     *   **`Upper Blocks Selective Unfreezing`**：(`Zha20b` 强支持)。深度越深，越负责抽象与个体表达，越前侧则越贴近通用生理模式（不应被极少样本破坏）。
> *   **降级为基准陪跑 (Control Branch)**：
>     *   **`Frozen Head` & `Full Model Fine-tuning`**：它们只具有定标尺的作用（分别代表极度保守和极度激进失效）。不应当作优化核心。
>     *   **各种 `Normalization stats update` (`AdaBN`/`LayerNorm`)**：(`Sha24` 支持了 LayerNorm 对抗少样本抖动，但 `Bou21` 质疑各种变体的起效速度)。
> *   **彻底挂起并封杀近期进入 (Excluded)**：
>     *   **`Meta-learning (MAML)`**：(`Sha24` 反向支持) 在 BCI 的 fast adaptability 上它反而不及传统迁移微调迅速，并且计算二阶导数开销违背轻量化设计。
>     *   **`Full RPA / TSA / Riemannian Rotation`**：(`Rod19` 与 `Bou21` 交汇支持) 在早期标签匮乏且源/目标域聚类核心不明朗时，强制 Rotation 反而会撕破特征拓扑，必须积累数十乃至上百个样本后才能起效，不符合我们的起步条件。

#### 问题 5：在上述地图之上，再回答下一阶段实验的第一目标是什么

在现阶段，近期实验第一目标更该是：

- 先验证 `alignment` 是否能独立带来早期收益
- 先验证 `parameter adaptation` 是否能放大当前 `pretrained_full` 的轻微优势
- 还是直接验证一个 `alignment + adaptation` 的组合 recipe

请给出排序，并说明理由。

> **【Anti 答复】**
> 实验的第一目标应当指向**严格的因果变量解耦**，而不能混编测试。排期优先级为：
> 
> 1.  **(优先级 1) 先孤立验证 `Alignment` 带来的防跌生存力**。
>     *   **合理推断**：我们之前的 `Baseline sweep` 在遇到极差的 `S5` 无预兆崩塌时，可能完全是因为测试当天电极接触阻抗产生了巨大的空间平移变换。此时直接把纯净的预训练底座拉入对抗。验证这层，是为了确保底盘不被物理干扰撕裂。
> 2.  **(优先级 2) 验证基于对齐的受控参数叠层 (`alignment + adaptation`)**。
>     *   **合理推断与衍生**：等 `Alignment` 将脑信号强行置中后，这时候才是微调的绝佳时机。此时开启 `Zha20b` 原理里的 Upper Blocks 去吃反馈标签，看这招是不是比不更新能走上更高的上升通道。
> 3.  **(永远且必须拒绝的伪动作) 绝不单独验证未对齐前的小样本重适配**。
>     *   如果不填坑直接开反向传播，那模型学习到的“规律”全都是对特定帽位偏置过拟合，这违背了时序上的逻辑一致性。

#### 问题 6：如果只允许做一个“最小但高信息量”的近期实验矩阵，你会怎么排

请明确到组合级别，而不是只说方法名。

至少回答：

- 哪几个主条件必须进
- 哪几个 control 必须保留
- 哪些先不要进
- 先做几位被试、几种 seed、几个 calibration size 就够

> **【Anti 答复】**
> 以最少算力探出最高信息量因果关系的列阵组合，必须紧盯前沿的极少轮次。我们将目标选在极具异构代表性的 `S1` (顶尖), `S5` (崩塌低限), `S9` (漂移者) 上，执行三均分种子校验。
> 
> 核心观测矩阵应被锁定在这四项：
> 1.  **`(Control 0) Scratch Baseline`**：裸网络直接滑窗上线（验证纯原位数据的低效挣扎底线）。
> 2.  **`(Control 1) Pretrained Model (No Update)`**：拿着源域模型进异构场硬抗（验证我们的“伪完美知识”摔得多惨），以此确立基准 0 轴。
> 3.  **`(Arm 1) Pretrained + Online EA (无参数更新)`**：仅在输入端使用 `He18/Jun24` 论证过的 `EA` 铺平协方差基准，其余全冻住。（验证首批对齐动作是否能根除崩塌段位，降低起步失效率）。
> 4.  **`(Arm 2) Pretrained + Online EA + Upper Blocks Refit`**：基于已在数学空间置中的信号源上，释放受控深层权值响应新监督样本。（回答终极命题：对齐扫清物理障碍后，能否平滑撬动知识簇 2 的个性化特征补偿）。
> 
> 只看 `AULC10 / AULC20` 面积和首批次达标轮次（`TTT`）。不准再以 `Round 60` 之后的 Acc 混淆视听。

#### 问题 7：知识簇 1 和 2 应怎样衔接，而不是互相覆盖

请明确说明：

- `alignment` 在这条主线里应扮演什么角色
- `parameter adaptation` 在这条主线里应扮演什么角色
- 两者谁应该先独立验证
- 什么情况下再值得做叠加

> **【Anti 答复】**
> 知识簇 1 与知识簇 2 的关系犹如“除雪车”与“竞速跑车”。
> 
> *   **Alignment 的角色定位 (`He18` 基石)**：扫荡协方差偏移（Covariate Shift）。它不管具体识别左手还是右手，它只确保这个当前用户的脑波协方差重心回到欧式坐标系中心。
> *   **Adaptation 的角色定位 (`Zha20b` 赋能)**：它接管被对齐好、干净居中的信号源，负责去微雕深层抽象层，分辨这个人意图时的特定几何波形变化。
> *   **独立验证与叠加门槛**：必须先独立让 `Arm 1` (纯 EA) 证明了自己不会污染 Conformer 的提取机制。必须要求 `Arm 1` 的防抖能力 `Instability` 显著优于 `Control 1` 且起手平稳。只要 EA 没有引入额外震荡破坏特征流形，就可以无缝拼接允许启动 `Arm 2` 的监督微调，以提取标签红利。

#### 问题 8：结合知识簇 3，你认为近期实验最应守住的协议红线是什么

请不要泛泛重述，而是直接告诉我们：

- 哪些错误最容易在我们当前代码和数据口径里发生
- 哪几条规则必须写进实验计划，作为不可违反项

> **【Anti 答复】**
> 知识簇 3 的文献（`Car23`, `Bro24`, `Kam21`）联合签发了最为骇人的通牒。近期的 Dataloader 与实验计划必须写死以下钢铁红线，任何逾越都被视为论文造假级别漏水：
> 
> 1.  **全局前向因果不可逆 (Strict Chronological Forwarding)**：测试靶场必须像真实时间流逝一样运作。禁止洗牌 (Shuffle) Target trial 批次；计算 `EA` 哪怕使用指数滑动平均协方差矩阵 (EMA)，也**只能根据到来这一刻和之前收聚的 Trial 计算**，严禁使用“Target Session 内部均值化”（绝不能使用未来的数据调平当前的均值）。
> 2.  **隔绝被试超界透视 (Absolute Target Isolation)**：离线预训练 (`Kam21`) 与各种特征层归一化超参数设计时，绝不能允许让含有测试目标被试一星半点标识的验证集去协助 `Early Stopping`。目标黑盒状态必须在 `Trial=0` 的一瞬间是不可知的黑暗状态。
> 3.  **窗口滑行清洗 (Overlapping Nullification)**：`Per18b` 明确指引，如果数据流做了时窗重叠采样 (Sliding windows with overlapping)，当进行反向传播更新后测试下一组窗时，必须保证测试窗的任何起止采样点没有落入历史微调库中，这就要求更新必须严格沿 Trial 尾部分割，不然模型仅仅是靠重叠的毫秒波长去猜答案。
> 4.  **考核点向左移 (Shift Metrics to the Left)**：舍弃全盘 MeanAcc 计算，`AULC10 / AULC20` 的包络面积成为了唯一的判官。

#### 问题 9：请给出一个“阶段推进图”

请把下一阶段实验拆成：

- Stage 1：近期必须先做什么
- Stage 2：只有在什么结果成立时才进入什么
- Stage 3：哪些方向先挂起，不要抢近期资源

> **【Anti 答复】**
> 基于工程约束的无情推进逻辑图：
> 
> *   **Stage 1：协议重铸地平线 (当前紧急主线)**
>     *   动作：核查在线仿真器代码，死守因果 `Bro24` 时序重放；搭建基于 EA 增量计算逻辑的数据处理管道，抛弃使用 sklearn 全局缩放的传统恶习。
>     *   输出：生成能计算 `AULC10`, `AULC20`, `TTT`, `Instability` 四大核心量化指标的回控组件。
> 
> *   **Stage 2：最小因果实验压测试飞 (本周中期实拉)**
>     *   动作：载入 `Control 0 / Control 1 / Arm 1 / Arm 2` 到已重构的在线框架。收集 `S1/S5/S9` 典型被试数据跑完全测试链。
>     *   输出：用四组纵向对齐的学习包络曲线以及 AULC 面积柱状图回答两句因果判断：“EA 防了没有”，“参数开了吃饱了没有”。
> 
> *   **Stage 3：复杂延续策略与跨设备远征 (严格挂起禁令)**
>     *   如果没能踩过 Stage 2 的前十轮，则无论是 `Wim25b` 的多进程在线适配，还是跑往自研 2/4 导联耳侧硬件的真机实装，一律锁闭不予拨款算力。

#### 问题 10：请明确给出止损条件

这很重要。

请回答：

- 如果哪些现象没有出现，我们就应当暂时降低哪条路线优先级
- 什么结果会让你建议“不要继续往更重的 adaptation / 更复杂的方法上加码”

> **【Anti 答复】**
> 这绝对不是为了迎合趋势而堆砌方法的实验。我们必须设立最冷酷的熔断降级程序：
> 
> 1.  **Alignment 的熔断降级线**：如果 Stage 2 实测产出后，`Arm 1 (EA 单载)` 的早期 `Instability` 不降反升，且 `AULC10` 即便不坠也未优于保守的 `Control 1 (白板)`。**结论即：EA 对抗了当前骨干网络前侧卷积对于原始时空阵列的空间拓扑敏感性，导致预训练特征溃不成军。指令：立刻拔除矩阵特征映射的重量级 EA，直接向更轻量的逐通道动态 Input Normalization Retreat (降级撤退)。**
> 
> 2.  **Adaptation 的坠机腰斩线**：如果 `Arm 2 (EA+上层微调)` 在承接良好对齐的情况下，于前 5-10 批次未能呈现相较于 `Arm 1` 的收敛加速斜坡，反倒产生极烈的巨幅上下翻转（即吃了几条反馈标签直接破坏拟合边界崩塌）。**结论即：我们在极少样本尺度下完全无力控制网络梯度发散。指令：停止继续探索更深的或者学习率更多变的机制调优（不再向复刻代价极高的机制加码）；全面宣布前期微调破产，在极早期我们无解也无权去动任何反向梯度传播。**

---

## 6. Anti 回复格式要求

为了后续便于我主持收束，请 Anti 的回复尽量按以下结构来写：

1. **读后总判断**
2. **三个知识簇的纲要与联系**
3. **调研后视角是否变化**
4. **问题定义哪些保留，哪些需要调整**
5. **备选方法地图与排序**
6. **近期最小实验矩阵建议**
7. **阶段推进图**
8. **止损条件**

请尽量区分：

- 原文直接支持
- 合理工程推断

不要把两者混写。

---

## 7. Codex 的主持承诺

等 Anti 回复之后，我这一轮不会直接跳到“推荐某个方法”，而会按下面的顺序主持收束：

1. **先重建三个知识簇的纲要与彼此联系**
2. **判断调研后我们的视角是否发生变化**
3. **复核问题定义是否需要调整**
4. **重新整理各种备选方法的地图**
5. **专门检查 `meta-learning` 是否已经调研充分**
6. **区分哪些旧判断可以保留，哪些新视角必须加入**
7. **最后才压成阶段性实验计划稿**

如果上述问题在单次收束中做不到足够清楚，我会优先保证：

- 问题结构是清楚的
- 节奏推进是合理的
- 每一步建议都能回溯到知识簇依据

而不是强行一次把所有问题压平。

换句话说，这一轮主持的重点不仅是“给结论”，也是：

- **针对知识库，面向实验需求，设计提出问题和解决问题的流程**
- **控制讨论节奏**
- **在必要时触发回溯，而不是在模糊前提上继续前冲**

---

## 8. 一句话交接

交给 Anti 的一句话版本是：

> 我们现在不再缺方法名，而是缺一个在当前条件下真正可执行、协议上站得住、并且能最快产生信息增益的下一阶段实验计划；请你先阅读关键原文，再基于现有实验基础与三组知识簇，给出分阶段、可止损的实验推进方案。

---

