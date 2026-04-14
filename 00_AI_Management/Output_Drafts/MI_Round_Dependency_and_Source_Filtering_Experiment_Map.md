# MI EEG 轮次依赖与源数据筛选实验台账

更新日期：2026-04-10

本文档用于梳理 `MI_Algorithm_Workbench` 中围绕两个问题已经开展的实验：

- `stage1` 伪在线实验中，是否存在“某些 round / trial 天然更难或更易”的时间局部效应。
- 基于这种现象，我们尝试过哪些源数据筛选、降权、保护或 self-paced 方法，当前结果能支持什么、不能支持什么。

## 0. 先说最重要的口径

当前不能把旧 `unfiltered` 绝对准确率和新 `unweighted` 绝对准确率直接横向比较。

原因是旧 `classic_probe_loso` 实验默认只训练 `4 epoch`，而后面 `protected_keep1`、`self_paced`、`loss_drop_protected` 等实验使用的是更充分的 `15 epoch` 静态 LOSO 训练或更完整的 stage1 预训练流程。`epoch` 指模型完整看过训练集的轮数，不是真实时间长度。对 Conformer 这种深度模型而言，`4 epoch` 很可能仍处于欠训练阶段。

因此，旧实验仍然有价值，但价值主要在于同一旧协议内部的相对比较：

| 可用 | 不宜直接使用 |
| --- | --- |
| `filtered - unfiltered` | 旧 `unfiltered` vs 新 `unweighted` 的绝对准确率 |
| `weighted - unfiltered` | 旧 `filtered` vs 新 `classic_weighted` 的绝对准确率 |
| 同一 target trial 上的 `wrong_to_right / right_to_wrong` | 跨脚本、跨 epoch、跨训练流程的绝对排名 |

后续如果要把旧方法和新方法放在同一张主表里，需要在统一协议下重跑。

## 1. 当前主问题定义

我们现在关注的不是泛泛的 EEG 非平稳性，而是一个更具体的现象：

在同一目标被试、同一 pseudo-online stage1 流程中，不同模型或不同适配策略在某些 round 上会同步变好或变差。换句话说，某些 round / trial batch 本身带来的难度变化，可能大于方法之间的平均差异。

这个现象的实验含义是：

- 如果只看整体平均准确率，方法差异可能被 round 难度掩盖。
- 如果某些源 trial 或训练样本天然不稳定，直接加入训练可能会伤害深度模型。
- 但如果事后用目标测试集上“哪些 trial 容易错”来筛测试 trial，会造成评估泄漏。
- 因此，合理方向是只在源训练数据上使用因果可获得的质量分数、传统方法一致性、训练动态或 source-CV 信号做筛选或降权，目标测试集仍完整评估。

## 2. 轮次 / 试次依赖现象线

### 2.1 主要实验：Stage1 round dependency

核心文件：

| 类型 | 路径 |
| --- | --- |
| 指标表 | `00_AI_Management/Output_Drafts/Stage1_Round_Dependency_Indicators_seed42.csv` |
| 指标说明 | `00_AI_Management/Output_Drafts/Stage1_Round_Dependency_Indicators_seed42.md` |
| 主图 | `visualization/stage1_round_dependency_seed42.png` |
| 绘图脚本 | `visualization/plot_stage1_round_dependency.py` |

参与比较的策略为 7 条：

| 策略 | 说明 |
| --- | --- |
| `pretrained_no_update` | Conformer 预训练后不更新 |
| `pretrained_online_ea` | Conformer + online EA |
| `pretrained_online_ea_upper_refit` | Conformer + EA + upper-block refit |
| `pretrained_upper_refit_no_ea` | Conformer + upper-block refit，不做 EA |
| `pretrained_online_ea_upper_refit_3factor` | Conformer + EA + refit + 三因子权重 |
| `pretrained_upper_refit_no_ea_3factor` | Conformer + refit + 三因子权重 |
| `eegnet_pretrained_no_update` | EEGNet no-update 背景基线 |

当前指标：

| Target | 策略数 | 平均逐轮相关 | round effect eta² | strategy effect eta² | 轮次/方法效应比 | 共识低谷轮次 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 7 | 0.7404 | 0.7740 | 0.0036 | 约 215 倍 | 8 |
| S5 | 7 | 0.7017 | 0.7145 | 0.0355 | 约 20 倍 | 13 |
| S9 | 7 | 0.8122 | 0.8344 | 0.0013 | 约 642 倍 | 6 |

解释：

- `avg_pairwise_round_corr` 高，说明不同方法的逐轮准确率曲线同步起伏。
- `round_effect_eta2` 明显大于 `strategy_effect_eta2`，说明“哪一轮”解释的方差远大于“哪种方法”。
- S1、S5、S9 都存在多策略共识低谷，不只是某个模型偶然坏掉。

当前结论：

这条证据较强地支持“stage1 准确率有明显时间 / 试次依赖”。在当前 S1/S5/S9、seed42、7 策略范围内，round effect 明显大于 method effect。

当前限制：

- 主要量化只覆盖 S1/S5/S9，不是 9 被试全量。
- 当前是 seed42 主结果，尚未完整多 seed 复核。
- round 是 10 trial 一组，不等于单 trial 难度；单 trial 需要更细粒度的置信度、传统方法一致性或预测转换分析。

### 2.2 Stage1 方法主表

核心文件：

| 类型 | 路径 |
| --- | --- |
| 总表 | `00_AI_Management/Output_Drafts/Stage1_Total_Comparison_seed42.md` |
| CSV | `00_AI_Management/Output_Drafts/Stage1_Total_Comparison_seed42.csv` |
| 含 EEGNet 表 | `00_AI_Management/Output_Drafts/Stage1_Complete_Strategy_Comparison_with_EEGNet_seed42.md` |
| 图 | `visualization/stage1_total_comparison_seed42.png` |
| 图 | `visualization/stage1_complete_strategy_comparison_with_eegnet_seed42.png` |

主要平均结果，范围为 S1/S5/S9：

| 策略 | avg mean raw acc | avg AULC20 | avg TTT@0.8 | 备注 |
| --- | ---: | ---: | ---: | --- |
| `pretrained_no_update` | 0.6952 | 0.6184 | 6.33 | Conformer 基础预训练 |
| `pretrained_online_ea` | 0.6952 | 0.6202 | 6.33 | EA 单独收益很小 |
| `pretrained_online_ea_upper_refit` | 0.7164 | 0.6544 | 4.67 | refit 带来一定改善 |
| `pretrained_upper_refit_no_ea` | 0.7174 | 0.6561 | 4.67 | 当前 Conformer 变体里较稳 |
| `pretrained_upper_refit_no_ea_3factor` | 0.7208 | 0.6509 | 7.00 | 三因子不明显优于 refit |
| `eegnet_pretrained_no_update` | 0.7242 | 0.6605 | 4.00 | EEGNet no-update 背景基线 |

当前结论：

- 在 S1/S5/S9 上，`upper_refit_no_ea` 比基础 `pretrained_no_update` 有小幅到中等提升。
- `online EA` 单独贡献很弱。
- `3factor` 没有形成稳定明显增益，可以暂时放到次要位置。
- EEGNet no-update 表现不差，说明 backbone 差异也需要作为背景控制。
- 但这些方法间平均差异约为几个百分点，而 round effect eta² 显示轮次主效应远大于方法主效应。

## 3. 多方法共同低谷 / trial 同好同坏验证线

核心目标：

确认“某些 trial 或 round 是跨方法共同困难”是否只存在于 Conformer 家族，还是传统方法、EEGNet、RawPatch 等也有类似趋势。

已完成的相关材料：

| 实验 | 覆盖 | 结果位置 |
| --- | --- | --- |
| EEGNet stage1 no-update | S1/S5/S9 | `online_simulation/eegnet_stage1_seed42/` |
| CSP+LDA stage1 | S5 | `online_simulation/csp_lda_stage1_seed42/sub5/` |
| MDM stage1 | S5 | `online_simulation/mdm_stage1_seed42/sub5/` |
| Sub9 no-update trial agreement | S9 | `online_simulation/sub9_loso_no_update_trial_agreement_seed42/` |
| 可视化 | S5 或 S1/S5/S9 | `visualization/s5_round_dependency_with_csp_lda_mdm_seed42.png`、`visualization/stage1_round_dependency_seed42.png` |

S5 上的补充结果：

| 方法 | mean raw acc | AULC20 | TTT@0.8 | instability 6-20 |
| --- | ---: | ---: | ---: | ---: |
| Conformer no-update | 0.6159 | 0.5132 | 16 | 0.2000 |
| EEGNet no-update | 0.6855 | 0.6158 | 7 | 0.2071 |
| CSP+LDA no-update | 0.6609 | 0.6211 | 13 | 0.2500 |
| MDM no-update | 0.6551 | 0.6289 | 13 | 0.2571 |

当前结论：

- S5 上传统方法和 EEGNet 也表现出明显逐轮波动。
- 多方法共同低谷现象不是 Conformer 家族独有。
- 但目前传统方法只完整补了 S5，不能说已在全被试上充分验证。

## 4. 基于源 trial 质量的筛选 / 降权实验线

### 4.1 旧 `classic_probe_loso`：4 epoch pilot

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/pilot_weighted_loso_from_classical_consensus.py` |
| 9 被试 seed42 明细 | `online_simulation/pilot_weighted_loso_sub*_seed42/` |
| 9 被试 seed43 明细 | `online_simulation/pilot_weighted_loso_sub*_seed43/` |
| 9 被试 seed44 明细 | `online_simulation/pilot_weighted_loso_sub*_seed44/` |
| random control | `online_simulation/pilot_weighted_loso_sub*_seed42_randctrl/` 等 |
| 诊断 dashboard | `00_AI_Management/Output_Drafts/Trial_Level_Diagnostic_Dashboard_seed42.md` |

协议：

- 外层 LOSO：留一个目标被试，只用其他源被试训练。
- 源 trial 质量由传统方法 probe 得到，主要包含 CSP+LDA、MDM、Diag 等。
- `filtered`：硬删除被传统 probe 判为坏的源 trial。
- `weighted`：不删除，只降低坏源 trial 权重。
- `random_weighted`：匹配降权比例和有效样本量的随机对照。
- 重要限制：默认深度模型只训练 4 epoch，因此不能代表模型充分训练后的真实性能。

seed42 关键结果：

| 模型 | 方法 | 基线 | mean acc delta | W→R | R→W | net | 结论 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| ConformerB2 | filtered | unfiltered | -0.0168 | 234 | 283 | -49 | hard filter 有害 |
| ConformerB2 | weighted | unfiltered | +0.0062 | 168 | 151 | +17 | soft weight 小幅正收益 |
| EEGNet | filtered | unfiltered | -0.0865 | 242 | 488 | -246 | hard filter 明显有害 |
| EEGNet | weighted | unfiltered | -0.0307 | 179 | 266 | -87 | soft weight 仍偏负 |

多 seed 粗略趋势：

| 模型 | hard filter 平均趋势 | classic weighted 平均趋势 | random weighted 观察 |
| --- | --- | --- | --- |
| ConformerB2 | seed42/43/44 都为负，约 -0.02 | 接近 0，小幅正负波动 | random 有时也接近或超过 classic |
| EEGNet | 强烈为负，约 -0.10 | 接近 0 到小负 | random 有时接近 classic |
| RawPatch Transformer | hard filter 和 weighted 多为正 | weighted seed42/43/44 平均约 +0.01 | 目前缺 random 对照 |

当前结论：

- hard filter 风险较大，尤其会造成许多 `right_to_wrong`。
- soft weighting 比 hard filter 安全，但收益不稳定。
- RawPatch Transformer 对 soft weighting 的反应更积极，是后续“数据驱动注意力模型可能更需要质量调制”的一个线索。
- random weighted 对照削弱了“传统 probe 一定识别出真正坏 trial”的强断言；目前只能说 classic weighting 可能有用，但需要统一协议和 random control 支撑。

### 4.2 `protected_keep1`：保护可能有用的复杂模式样本

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_source_pattern_helpful_all_targets.py` |
| 结果根目录 | `online_simulation/source_pattern_keep1_all_targets_seed42/` |
| 总报告 | `online_simulation/source_pattern_keep1_all_targets_seed42/all_targets_source_pattern_summary_seed42_helpful1.md` |
| 主图 | `visualization/source_pattern_helpful1_all_targets_seed42.png` |

协议：

- 仍然是静态 LOSO target-E 完整测试。
- 先用传统 probe 找出模式化 / 非模式化倾向。
- 再用 source-CV 中 Conformer 对源 trial 的转换情况识别“可能是复杂但有帮助的模式样本”。
- `pattern_helpful` 将这部分样本保持权重 1，避免被 classic weighting 误伤。
- 最终训练 15 epoch，比旧 4 epoch pilot 更接近主线协议。

9 被试平均结果：

| 变体 | mean acc | 相对 unweighted |
| --- | ---: | ---: |
| `unweighted` | 0.7324 | 0 |
| `classic_weighted` | 0.7281 | -0.0043 |
| `pattern_helpful` | 0.7306 | -0.0018 |

transition 总体趋势：

| 变体 | W→R | R→W | net |
| --- | ---: | ---: | ---: |
| `classic_weighted` | 144 | 159 | -15 |
| `pattern_helpful` | 114 | 121 | -7 |

当前结论：

- `pattern_helpful` 没有带来明确平均准确率提升。
- 但它减少了 classic weighting 的伤害，说明“保护 hard-but-learnable / complex pattern trial”这个方向是合理的。
- 当前更像一个风险控制策略，而不是性能提升策略。

### 4.3 Source-trial weighting 接入 pseudo-online stage1

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_stage1_source_weight_bridge.py` |
| 结果根目录 | `online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/` |
| stage1 总表 | `online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_summary.csv` |
| 静态 target-E 对比 | `online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_summary.csv` |
| 组合图 | `visualization/stage1_source_weight_bridge_s1_s5_s9_seed42_combined.png` |

复核口径：

- 该 bridge run 使用 `pretrain_epochs=15`、`stage1_epochs=20`，不是旧 `classic_probe_loso` 的 4 epoch 静态 pilot。
- 它的主要限制不是训练轮数太少，而是只覆盖 `seed42`，且缺少 `random_source` 与 `weight_decay_source` stage1 对照。
- 已对 `run_stage1_source_weight_bridge.py` 做复核扩展：后续可以直接加入 `random_source` 和 `weight_decay_source` 条件。

静态 target-E 对比：

| Target | unweighted acc | weighted acc | delta | W→R | R→W |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 0.7250 | 0.7188 | -0.0063 | 3 | 5 |
| S5 | 0.6656 | 0.6813 | +0.0156 | 8 | 3 |
| S9 | 0.8188 | 0.8156 | -0.0031 | 15 | 16 |

stage1 no-update 结果：

| Target | unweighted source mean raw | weighted source mean raw | delta |
| --- | ---: | ---: | ---: |
| S1 | 0.7114 | 0.7086 | -0.0029 |
| S5 | 0.6171 | 0.6314 | +0.0143 |
| S9 | 0.7557 | 0.7629 | +0.0071 |

stage1 upper-refit-no-EA 结果：

| Target | unweighted source mean raw | weighted source mean raw | delta |
| --- | ---: | ---: | ---: |
| S1 | 0.7029 | 0.6857 | -0.0171 |
| S5 | 0.7014 | 0.7143 | +0.0129 |
| S9 | 0.7557 | 0.7600 | +0.0043 |

当前结论：

- source weighting 接入 stage1 后不是完全无效，S5、S9 有一些正向迹象，尤其 `upper_refit_no_ea` 的 AULC10、TTT、instability 曾出现改善。
- 但它只覆盖 `seed42`，且当时没有 `random_source` 与 `weight_decay_source` stage1 对照，不能判断收益来自真实源 trial 质量、随机降权扰动，还是普通正则化。
- 因此它只能作为启发性 bridge pilot：源 trial 质量调制可能影响 pseudo-online 冷启动曲线，但不能作为稳定提升结论。

### 4.4 Self-paced / loss-drop-protected 内化权重

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_self_paced_source_weighting.py` |
| self-paced pilot | `online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/` |
| reliability pilot | `online_simulation/reliability_source_weighting_seed42_s1_s5_s9/` |
| 诊断报告 | `00_AI_Management/Output_Drafts/Trial_Level_Diagnostic_Dashboard_reliability_seed42_s1_s5_s9.md` |
| 诊断图 | `visualization/trial_level_transition_diagnostics_reliability_seed42_s1_s5_s9.png` |

reliability pilot 平均结果，范围 S1/S5/S9：

| 变体 | mean acc | HCE rate | 相对 unweighted acc delta | 相对 unweighted HCE delta |
| --- | ---: | ---: | ---: | ---: |
| `unweighted` | 0.7552 | 0.0729 | 0 | 0 |
| `classic_weighted` | 0.7292 | 0.1229 | -0.0260 | +0.0500 |
| `self_paced` | 0.7385 | 0.1354 | -0.0167 | +0.0625 |
| `loss_drop_protected` | 0.7406 | 0.0896 | -0.0146 | +0.0167 |

transition 相对 unweighted：

| 变体 | W→R | R→W | net |
| --- | ---: | ---: | ---: |
| `classic_weighted` | 22 | 47 | -25 |
| `self_paced` | 16 | 32 | -16 |
| `loss_drop_protected` | 12 | 26 | -14 |

当前结论：

- 原始 `self_paced` 没有改善高置信错误，反而 HCE 更高。
- `loss_drop_protected` 比 `self_paced` 和 `classic_weighted` 更安全，HCE 增幅明显变小，R→W 也减少。
- 但它仍未超过 unweighted baseline，说明当前内化权重策略偏保守，减少伤害的同时 rescue 不够。

### 4.5 统一协议核心对照：seed42，S1/S5/S9，15 epoch

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_unified_source_quality_controls.py` |
| 结果根目录 | `online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/` |
| 总报告 | `00_AI_Management/Output_Drafts/Unified_Source_Quality_Controls_seed42_s1_5_9.md` |
| 总表 | `online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_summary_seed42_s1_5_9.csv` |
| trial 级明细 | `online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_trial_detail_long_seed42_s1_5_9.csv` |
| 转换统计 | `online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_transition_counts_seed42_s1_5_9.csv` |
| 高置信错误 | `online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_hce_seed42_s1_5_9.csv` |
| 图 | `visualization/unified_source_quality_controls_seed42_s1_5_9.png` |
| 逐 trial 转换 dashboard | `00_AI_Management/Output_Drafts/Unified_15epoch_Trial_Level_Transition_Dashboard_seed42_s1_5_9.md` |
| 逐 trial 转换图 | `visualization/unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png` |

协议：

- 统一使用 `ConformerB2`、LOSO source training、完整 target-E 测试、15 epoch。
- 覆盖 `S1/S5/S9`，seed 为 `42`。
- 比较 `unweighted`、`classic_weighted`、`random_weighted`、`pattern_helpful`、`loss_drop_protected`。
- `random_weighted` 匹配 `classic_weighted` 的降权比例和有效样本量，用来排除“只是少量降权带来正则化”的解释。

平均准确率：

| 变体 | mean acc | 相对 unweighted |
| --- | ---: | ---: |
| `unweighted` | 0.7552 | 0 |
| `classic_weighted` | 0.7292 | -0.0260 |
| `random_weighted` | 0.7635 | +0.0083 |
| `pattern_helpful` | 0.7302 | -0.0250 |
| `loss_drop_protected` | 0.7406 | -0.0146 |

逐被试准确率：

| Target | unweighted | classic weighted | random weighted | pattern helpful | loss drop protected |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 0.7438 | 0.6594 | 0.7500 | 0.6594 | 0.7094 |
| S5 | 0.7063 | 0.7188 | 0.7156 | 0.7156 | 0.6969 |
| S9 | 0.8156 | 0.8094 | 0.8250 | 0.8156 | 0.8156 |

相对 `unweighted` 的 trial 转换：

| 变体 | W→R | R→W | net |
| --- | ---: | ---: | ---: |
| `classic_weighted` | 22 | 47 | -25 |
| `random_weighted` | 16 | 8 | +8 |
| `pattern_helpful` | 26 | 50 | -24 |
| `loss_drop_protected` | 12 | 26 | -14 |

高置信错误：

| 变体 | mean HCE | 相对 unweighted |
| --- | ---: | ---: |
| `unweighted` | 0.0729 | 0 |
| `classic_weighted` | 0.1229 | +0.0500 |
| `random_weighted` | 0.0615 | -0.0115 |
| `pattern_helpful` | 0.1271 | +0.0542 |
| `loss_drop_protected` | 0.0896 | +0.0167 |

当前结论：

- 在这组统一协议里，`classic_weighted` 和 `pattern_helpful` 没有跑赢 `unweighted`，且都增加了 R→W 和高置信错误。
- `random_weighted` 反而取得最高平均准确率和最低 HCE，说明“降权本身带来的正则化效应”是一个必须认真处理的混杂因素。
- `loss_drop_protected` 比 `classic_weighted` 更安全，但仍未超过 `unweighted`。
- 这组结果要求我们暂时收紧表述：源 trial 质量调制是值得研究的问题，但当前 classic-probe weighting 还不能被写成稳定有效方法。

逐 trial 转换图的读法：

- 上半部分是每个 target 被试的 W→R / R→W 计数，正值表示救回，负值表示误伤。
- 下半部分是完整 target-E trial 热图，每一列是一个测试 trial，每一行是一个变体。
- 颜色含义：蓝色为 W→R，红色为 R→W，绿色为 same right，灰色为 same wrong。
- 这张图仍然不删除任何 target test trial，只用于事后分析每个 trial 被不同训练策略如何改变。

### 4.6 统一协议多 seed 核心稳定性：seed42/43/44，S1/S5/S9

核心文件：

| 类型 | 路径 |
| --- | --- |
| seed43/44 核心结果根目录 | `online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/` |
| seed42/43/44 合并报告 | `00_AI_Management/Output_Drafts/Unified_Core_Seed_Stability_seed42_43_44_s1_5_9.md` |
| 合并结果根目录 | `online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/` |
| 合并图 | `visualization/unified_core_seed_stability_seed42_43_44_s1_5_9.png` |
| 合并脚本 | `visualization/plot_unified_core_seed_stability.py` |

说明：

- seed43/44 的完整 `pattern_helpful` 分支在 source-CV 小模型阶段触发 CUDA CUBLAS 错误。
- 因此这一节只合并四个不依赖 source-CV 的核心变体：`unweighted`、`classic_weighted`、`random_weighted`、`loss_drop_protected`。
- 这不影响当前最关键的问题：`classic_weighted` 是否优于 `random_weighted`，以及随机降权是否只是 seed42 偶然。

平均准确率，范围为 3 seeds × 3 targets：

| 变体 | mean acc | std | 相对 unweighted |
| --- | ---: | ---: | ---: |
| `unweighted` | 0.7455 | 0.0583 | 0 |
| `classic_weighted` | 0.7302 | 0.0652 | -0.0153 |
| `random_weighted` | 0.7556 | 0.0547 | +0.0101 |
| `loss_drop_protected` | 0.7424 | 0.0519 | -0.0031 |

相对 `unweighted` 的胜负次数：

| 变体 | 胜 | 平 | 负 |
| --- | ---: | ---: | ---: |
| `classic_weighted` | 4 | 0 | 5 |
| `random_weighted` | 8 | 0 | 1 |
| `loss_drop_protected` | 3 | 1 | 5 |

相对 `unweighted` 的 trial 转换总数：

| 变体 | W→R | R→W | net |
| --- | ---: | ---: | ---: |
| `classic_weighted` | 83 | 127 | -44 |
| `random_weighted` | 72 | 43 | +29 |
| `loss_drop_protected` | 64 | 73 | -9 |

高置信错误：

| 变体 | mean HCE | 相对 unweighted |
| --- | ---: | ---: |
| `unweighted` | 0.0917 | 0 |
| `classic_weighted` | 0.1299 | +0.0382 |
| `random_weighted` | 0.0861 | -0.0056 |
| `loss_drop_protected` | 0.1056 | +0.0139 |

当前结论：

- `random_weighted` 在 9 个 seed-target pair 中 8 次高于 `unweighted`，平均提升约 1.0 个百分点。
- `classic_weighted` 4 胜 5 负，平均下降约 1.5 个百分点，且 R→W 明显多于 W→R。
- 这说明 seed42 上 random 更好的现象不是完全孤例。
- 但当前每个 seed 仍只有一次 random draw，所以还不能说“随机降权分布稳定优于 unweighted”；下一步需要做 random repeats。

### 4.7 Random repeats 与正则化归因实验

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_random_repeats_regularization_controls.py` |
| 结果根目录 | `online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/` |
| 报告 | `00_AI_Management/Output_Drafts/Random_Repeats_Regularization_Controls_seed42_43_44_s1_5_9.md` |
| 图 | `visualization/random_repeats_regularization_controls_seed42_43_44_s1_5_9.png` |
| summary | `online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_summary.csv` |
| trial 明细 | `online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_trial_detail_long.csv` |
| random 分布 | `online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_pair_distribution.csv` |

协议：

- 覆盖 `seed42/43/44 × S1/S5/S9`。
- 每个 seed-target 做 `10` 次 `random_repeat`。
- 每次随机降权都匹配 `classic_weighted` 的降权比例、subject×label 分层和权重分布。
- 加入两个普通正则化对照：`weight_decay_1e-3` 和 `label_smoothing_0.1`。
- `unweighted`、`classic_weighted`、`loss_drop_protected` 从已有统一 15 epoch 结果读取作为上下文。

聚合结果：

| 变体 | mean acc | mean delta vs unweighted | wins/ties/losses vs unweighted |
| --- | ---: | ---: | --- |
| `random_repeat_distribution` | 0.7405 | -0.0050 | 44 / 5 / 41 |
| `classic_weighted` | 0.7302 | -0.0153 | 4 / 0 / 5 |
| `loss_drop_protected` | 0.7424 | -0.0031 | 3 / 1 / 5 |
| `weight_decay_1e-3` | 0.7451 | -0.0003 | 4 / 0 / 5 |
| `label_smoothing_0.1` | 0.7302 | -0.0153 | 3 / 0 / 6 |

关键观察：

- `random_repeat_distribution` 的平均值没有稳定超过 `unweighted`，整体略低 `-0.0050`。
- 单次 `random_weighted` 在上一节表现较好，经过 10 次重采样后看，更像一次偏幸运的 draw，而不是稳定随机降权效应。
- `classic_weighted` 仍明显弱于 random repeat 分布：9 个 seed-target 中有 6 个 target 的 `classic_weighted` 低于该 target 的 random mean。
- `weight_decay_1e-3` 几乎等于 `unweighted`，说明普通参数正则化可以达到“不伤害”的程度，但没有形成明确提升。
- `label_smoothing_0.1` 在当前设置下偏负，和 `classic_weighted` 接近。

当前结论：

- 不能说“随机降权稳定更好”。
- 也不能说“classic probe 提供了有效源 trial 质量信息”；它不仅没超过 unweighted，也低于 random repeat 的平均水平。
- 更稳的解释是：当前 Conformer 对源样本权重扰动敏感，但传统 probe 定义的坏 trial 与 Conformer 训练需求并不充分对齐。
- 下一步如果继续做方法，应从更贴近深度模型训练动态的质量估计入手，而不是继续强化传统 probe hard/soft filter。

### 4.8 Stage1 bridge early20 统一复核：seed42/43/44，S1/S5/S9

核心文件：

| 类型 | 路径 |
| --- | --- |
| 脚本 | `online_simulation/run_stage1_source_weight_bridge.py` |
| 汇总脚本 | `visualization/plot_stage1_source_bridge_early20_controls.py` |
| 结果根目录 | `online_simulation/stage1_source_weight_bridge_early20/` |
| 合并报告 | `00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Early20_Controls_seed42_43_44_s1_5_9.md` |
| 合并图 | `visualization/stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png` |

协议：

- 覆盖 `seed42/43/44 × S1/S5/S9`，共 9 个 seed-target pair。
- source pretrain 使用 `15 epoch`。
- stage1 在线 refit 使用 `20 epoch`。
- 为了聚焦冷启动早期，只跑 `max_rounds=20`，因此可比较 `AULC10/AULC20`、`TTT@0.8`、`instability_6_20`，但不把 tail 70 轮作为结论。
- 条件包含 `unweighted_source`、`weighted_source`、`random_source`、`weight_decay_source`。
- stage1 策略包含 `pretrained_no_update` 与 `pretrained_upper_refit_no_ea`。

平均结果：

| strategy | source condition | mean raw acc | Acc@10 | AULC10 | AULC20 | TTT@0.8 | instability 6-20 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `pretrained_no_update` | `unweighted_source` | 0.6211 | 0.6567 | 0.6537 | 0.6184 | 6.3333 | 0.1833 |
| `pretrained_no_update` | `weighted_source` | 0.6244 | 0.6544 | 0.6506 | 0.6211 | 6.2222 | 0.1817 |
| `pretrained_no_update` | `random_source` | 0.6194 | 0.6544 | 0.6512 | 0.6170 | 6.1111 | 0.1786 |
| `pretrained_no_update` | `weight_decay_source` | 0.6256 | 0.6544 | 0.6506 | 0.6222 | 4.8889 | 0.1817 |
| `pretrained_upper_refit_no_ea` | `unweighted_source` | 0.6433 | 0.6622 | 0.6599 | 0.6418 | 5.2222 | 0.1841 |
| `pretrained_upper_refit_no_ea` | `weighted_source` | 0.6567 | 0.6756 | 0.6704 | 0.6556 | 5.7778 | 0.1746 |
| `pretrained_upper_refit_no_ea` | `random_source` | 0.6489 | 0.6689 | 0.6654 | 0.6465 | 4.7778 | 0.1921 |
| `pretrained_upper_refit_no_ea` | `weight_decay_source` | 0.6472 | 0.6633 | 0.6605 | 0.6447 | 5.6667 | 0.1913 |

相对 `unweighted_source` 的关键 delta：

| strategy | condition | Δ mean raw acc | Δ AULC10 | Δ AULC20 | Δ TTT@0.8 | Δ instability |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `pretrained_no_update` | `weighted_source` | +0.0033 | -0.0031 | +0.0026 | -0.1111 | -0.0016 |
| `pretrained_no_update` | `random_source` | -0.0017 | -0.0025 | -0.0015 | -0.2222 | -0.0048 |
| `pretrained_no_update` | `weight_decay_source` | +0.0044 | -0.0031 | +0.0038 | -1.4444 | -0.0016 |
| `pretrained_upper_refit_no_ea` | `weighted_source` | +0.0133 | +0.0105 | +0.0137 | +0.5556 | -0.0095 |
| `pretrained_upper_refit_no_ea` | `random_source` | +0.0056 | +0.0056 | +0.0047 | -0.4444 | +0.0079 |
| `pretrained_upper_refit_no_ea` | `weight_decay_source` | +0.0039 | +0.0006 | +0.0029 | +0.4444 | +0.0071 |

当前结论：

- `weighted_source` 不会普遍提升 no-update；在 `pretrained_no_update` 下，它和 random/weight_decay 基本都只是近中性小扰动。
- `weighted_source + upper_refit_no_ea` 是这次 early20 复核里最有潜力的组合：mean raw acc、Acc@10、AULC10、AULC20、instability 都优于 `unweighted_source`。
- 但 `weighted_source + upper_refit_no_ea` 的 TTT@0.8 没有变快，平均还略慢；所以不能说它全面改善冷启动。
- `random_source` 也能带来一部分 AULC 增益，但 instability 变差；`weight_decay_source` 更接近普通正则化小扰动。
- 这说明早期 bridge pilot 的积极信号没有完全消失，但它更像“source weighting 与 online upper-refit 存在交互”，不是“classic source weighting 单独提高预训练模型”。

下一步判断：

- 不建议立刻补全部 70 轮 × 全条件。更合理的是只对 `upper_refit_no_ea` 分支补 full-70，条件保留 `unweighted_source`、`weighted_source`、`random_source`、`weight_decay_source`。
- 若 full-70 后 `weighted_source` 仍在 AULC10/AULC20 和 instability 上优于两个对照，才值得把 source weighting 接进主方法叙事。
- 如果 full-70 中优势消失，source weighting 只能作为 trial-dependency 诊断工具，不应作为性能方法。

### 4.9 Stage1 bridge full70 统一复核：seed42/43/44，S1/S5/S9

核心文件：

| 类型 | 路径 |
| --- | --- |
| 汇总脚本 | `visualization/plot_stage1_source_bridge_full70_controls.py` |
| 结果根目录 | `online_simulation/stage1_source_weight_bridge_full70/` |
| 合并报告 | `00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Full70_Controls_seed42_43_44_s1_5_9.md` |
| 合并图 | `visualization/stage1_source_bridge_full70_controls_seed42_43_44_s1_5_9.png` |

协议：

- 只保留早期复核中最有潜力的策略：`pretrained_upper_refit_no_ea`。
- 覆盖 `seed42/43/44 × S1/S5/S9`，共 9 个 seed-target pair。
- source pretrain 使用 `15 epoch`。
- stage1 在线 refit 使用 `20 epoch`。
- 跑满 `max_rounds=70`，目的不是重新定义冷启动指标，而是检查 `weighted_source` 的前段收益是否伴随后段副作用。
- 条件包含 `unweighted_source`、`weighted_source`、`random_source`、`weight_decay_source`。

平均结果：

| strategy | source condition | mean raw acc | Acc@10 | AULC10 | AULC20 | TTT@0.8 | tail acc last10 | instability 6-20 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `pretrained_upper_refit_no_ea` | `unweighted_source` | 0.7224 | 0.6622 | 0.6599 | 0.6418 | 5.2222 | 0.7033 | 0.1841 |
| `pretrained_upper_refit_no_ea` | `weighted_source` | 0.7278 | 0.6756 | 0.6704 | 0.6556 | 5.7778 | 0.6989 | 0.1746 |
| `pretrained_upper_refit_no_ea` | `random_source` | 0.7211 | 0.6689 | 0.6654 | 0.6465 | 4.7778 | 0.6989 | 0.1921 |
| `pretrained_upper_refit_no_ea` | `weight_decay_source` | 0.7206 | 0.6633 | 0.6605 | 0.6447 | 5.6667 | 0.6967 | 0.1913 |

相对 `unweighted_source` 的关键 delta：

| condition | Δ mean raw acc | Δ Acc@10 | Δ AULC10 | Δ AULC20 | Δ TTT@0.8 | Δ tail acc last10 | Δ instability |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `weighted_source` | +0.0054 | +0.0133 | +0.0105 | +0.0137 | +0.5556 | -0.0044 | -0.0095 |
| `random_source` | -0.0013 | +0.0067 | +0.0056 | +0.0047 | -0.4444 | -0.0044 | +0.0079 |
| `weight_decay_source` | -0.0017 | +0.0011 | +0.0006 | +0.0029 | +0.4444 | -0.0067 | +0.0071 |

逐 pair 稳定性摘要：

- `weighted_source` 相对 `unweighted_source`：
- `mean_raw_acc` 在 `9` 个 pair 中为 `6 / 1 / 2`（更高 / 持平 / 更低）。
- `AULC20` 为 `7 / 1 / 1`，这是当前最稳的优势指标。
- `instability_6_20` 在“越低越好”的口径下为 `6 / 1 / 2`，说明中前段稳定性大体改善。
- `tailacc_last10` 为 `4 / 1 / 4`，后段尾部准确率没有形成稳定优势。
- `TTT@0.8` 在“越低越好”的口径下仅为 `2 / 5 / 2`，没有证明达到阈值速度更快。

当前结论：

- `weighted_source + upper_refit_no_ea` 的早期优势在 full70 中没有消失；它仍在 `Acc@10`、`AULC10`、`AULC20` 和 `instability_6_20` 上保持相对最优。
- 但这种优势不是“全面提升”。它没有稳定提高 `tailacc_last10`，也没有让 `TTT@0.8` 更快。
- 因而目前最稳妥的说法不是“source weighting 提升了整体 pseudo-online 性能”，而是：
- `weighted_source` 更像是在改善冷启动前段质量和中前段稳定性，并且这一效果主要出现在 `upper_refit_no_ea` 这条在线更新分支上。
- `random_source` 与 `weight_decay_source` 都能带来部分小幅波动，但没有同时复制 `weighted_source` 在 `AULC20` 和 `instability` 上的组合优势。

阶段判断更新：

- 现在可以把 `weighted_source + upper_refit_no_ea` 保留为一条“条件成立的候选方法线”。
- 但还不能把它写成通用源 trial 质量方法，更不能推广到 `no-update` 或静态 LOSO 全局提升。
- 因此 source weighting 目前的定位应是：
- 一条对冷启动早期有潜力的 bridge 方案，而不是已经完成验证的通用性能方法。

## 5. 当前可以得到的综合结论

### 5.1 比较稳的结论

1. `stage1` 中存在强烈的 round / trial batch 依赖。

S1/S5/S9 的逐轮准确率跨方法高度同步，round effect eta² 明显大于 strategy effect eta²。这支持“某些时间段 / trial batch 本身对结果影响很大”。

2. 旧 4 epoch 实验不能代表 Conformer 的充分训练性能。

旧 `classic_probe_loso` 可以用来说明 hard filter / soft weight 在相同 pilot 协议内的相对影响，但不能和新 15 epoch 结果做绝对准确率比较。

3. hard filter 风险明显。

无论 EEGNet 还是 Conformer，直接删除传统方法认为坏的源 trial 经常造成大量 `right_to_wrong`，尤其 EEGNet 受损明显。

4. soft weighting 比 hard filtering 更合理。

soft weighting 通常更少伤害原本能判对的 trial。RawPatch Transformer 上 weighted 的正向迹象尤其值得关注。

5. 保护复杂模式样本是有意义的。

`pattern_helpful` 和 `loss_drop_protected` 都显示：不要简单把“传统方法不擅长 / 早期训练困难”的样本全部当坏样本；其中一部分可能是对深度模型有益的复杂模式样本。

6. `weighted_source + upper_refit_no_ea` 已经具备“冷启动前段候选方法”的证据。

在统一协议的 `early20` 和 `full70` 复核下，它都优于 `unweighted_source` 的 `AULC20`，并且中前段 instability 更低。这说明 source-side weighting 的信号并没有随着 full70 验证而消失。

### 5.2 目前还不能强说的结论

1. 不能说“传统 probe 筛选一定能提升深度模型整体准确率”。

原因是 random weighted 有时也接近 classic weighted，说明部分收益可能只是降权带来的正则化效应。

2. 不能说“过滤 bad trial 后模型一定更好”。

当前更准确的说法是：硬过滤风险大，软降权有时有小收益，但效果依赖模型、被试、训练轮数和协议。

3. 不能说“self-paced 已经解决了高置信错误”。

当前 `loss_drop_protected` 只是比原始 self-paced 更安全，但没有超过 unweighted。

4. 不能把目标测试集上的共同低谷直接用于训练筛选。

目标 trial 的 probe flags 或共同低谷只能作为事后解释。如果把目标测试集中“大家都错”的 trial 剔除再报告性能，会失去学术有效性。

## 6. 证据等级划分

| 证据 | 等级 | 理由 |
| --- | --- | --- |
| Stage1 round dependency 指标 | A- | 指标清晰，跨 7 策略，S1/S5/S9 一致，但还缺多 seed / 9 被试 |
| Stage1 total comparison | B+ | 协议较统一，可用作方法背景，但 round effect 使方法排序需要谨慎 |
| classic_probe_loso 4 epoch | B- | 有逐 trial 细节和多 seed，但 epoch 偏少，只能作 pilot |
| random weighted control | B | 很重要的排除性控制，但尚未整合进主 dashboard |
| RawPatch weighted | B | 结果有趣，支持数据驱动模型假设，但需要 random control 和统一 epoch |
| protected_keep1 all-target | B+ | 9 被试、15 epoch、协议较完整，但平均提升不明显 |
| stage1 source-weight bridge | B | 已接入 pseudo-online，但只覆盖 S1/S5/S9 |
| self-paced / loss-drop-protected | B- | 思路合理，安全性改善，但性能未超过 unweighted |
| 统一协议核心对照 | A-/B+ | 协议统一且含 random control，但目前只覆盖 seed42、S1/S5/S9 |
| 统一协议多 seed 核心稳定性 | A- | seed42/43/44 × S1/S5/S9 已完成核心四变体 |
| random repeats + 正则化归因 | A- | 90 次 random repeat 加两个正则化对照，较好排除了“单次随机好运”的误判 |

## 7. 如果要把这些结果写成论文主线

较稳妥的论文叙事是：

1. 先报告 `stage1` 轮次依赖现象。

重点不是“我们的方法最好”，而是“在冷启动 pseudo-online 中，局部 trial batch 难度是强混杂因素，甚至大于方法主效应”。

2. 再提出源 trial 质量调制问题。

如果 target 流中存在明显共同低谷，那么 source 数据中也可能存在对深度模型有害或有益程度不同的 trial。我们不筛 target 测试 trial，只在 source training side 做质量建模。

3. 再区分三类样本。

| 类型 | 可能含义 | 方法含义 |
| --- | --- | --- |
| 明显非模式化 / 低质量样本 | 传统方法和深度模型都不稳定 | 可降权，但不宜直接用 target 结果定义 |
| 简单模式化样本 | 传统方法能稳定识别 | 保留，作为稳定基础 |
| 复杂模式化样本 | 传统方法不一定好，但深度模型可能学到 | 需要保护，不能被粗暴过滤 |

4. 方法结果要用“安全性 + 效益”共同评价。

仅看 overall acc 不够，应同时报告：

| 指标 | 用途 |
| --- | --- |
| full target-E accuracy | 主性能，不能删测试 trial |
| AULC10 / AULC20 | 冷启动早期面积 |
| TTT@0.8 | 达到可用阈值速度 |
| instability | 在线初期稳定性 |
| W→R / R→W | 方法救回与误伤的 trial |
| high-confidence error | 置信错误风险 |
| random weighted control | 排除单纯正则化解释 |

这里还需要补一个当前阶段的口径收紧：

- 在当前 pseudo-online 设定下，`TTT` 与 `TailAcc` 仍应保留，但不再主导路线判断。
- 原因不是它们没有信息，而是当前 replay 实验仍存在明显 round / batch 依赖，且尚未进入真实在线反馈闭环。
- 因此：
- `TTT` 容易被单个早期 batch 的偶然翻转放大；
- `TailAcc` 也不能被直接等同为真实在线长期使用后的尾部平台。
- 现阶段更稳的指标层级应为：

| 层级 | 指标 |
| --- | --- |
| 主指标 | `AULC10` |
| 并列主参考 | `AULC20` |
| 重要辅指标 | `MeanAcc@5/10`、`Instability@6:20` |
| 降级辅指标 | `TTT`、`TailAcc` |

## 8. 建议下一步

1. 暂停继续大改算法，先锁定当前候选方法与叙事。

当前最重要的不是再发散出新的筛选/加权变体，而是先把主线收紧：

- 指标上，锁定 `AULC10 / AULC20 + MeanAcc@5/10 + Instability@6:20` 为当前主判断口径，不再让 `TTT / TailAcc` 主导结论。
- 方法上，不再继续大改 source weighting 机制；当前保留 `weighted_source + upper_refit_no_ea` 作为“条件成立的冷启动候选线”。
- 也就是说，现阶段不再把目标写成“再造一个更复杂的新算法”，而是先确认这条候选线的边界、泛化性和设备迁移性。

2. 暂停继续强化 classic-probe filtering，转向更贴近深度模型训练动态的质量估计。

random repeats 已显示：随机降权并非稳定提升，但 classic-probe weighting 更不理想。下一步方法设计应减少对传统 probe 的硬依赖。

| 变体 | 目的 |
| --- | --- |
| `unweighted` | 主基线 |
| `classic_weighted` | 传统 probe soft weighting |
| `random_weighted` | 正则化控制 |
| `pattern_helpful` | 保护复杂模式样本 |
| `loss_drop_protected` | 训练内化质量调制 |

更值得尝试的方向是：

| 方向 | 原因 |
| --- | --- |
| loss dynamics / forgetting events | 直接观察深度模型对每个源 trial 的学习过程 |
| 多模型一致性但不含目标测试 trial | 只在 source-CV 中估计样本可靠性，避免目标泄漏 |
| 温和正则化 + soft weighting | `weight_decay_1e-3` 近似不伤害，可作为更安全 baseline |
| 不再 hard filter | 当前多条线都显示 hard/strong filtering 容易误伤 |

3. 做 epoch 学习曲线控制。

建议先跑 `4, 8, 12, 15, 25, 40`，确认 15 epoch 是否足够，以及旧 4 epoch 结果到底偏差多大。

4. 将 random control 和 RawPatch 纳入统一 diagnostic dashboard。

目前它们有逐 trial detail，但还没有被正式整合进主 dashboard。整合后可以更严谨地判断“classic probe 是否真的比随机降权更有信息”。

5. 不要把当前结果写成“筛掉坏 trial 即可提升性能”。

更稳妥的标题方向是：

源数据质量调制能揭示并部分缓解 MI-BCI 冷启动中的局部 trial 难度与模型误伤问题。

## 9. 当前判断与下一步决策

### 9.1 现在应当怎么判断

当前最稳的主结论不是“某个筛选方法已经成功”，而是：

**MI-BCI 冷启动评估中存在强 trial / round 依赖；这种依赖足以显著干扰方法优劣判断。**

这条结论目前证据最强，原因是：

| 证据 | 支撑点 |
| --- | --- |
| Stage1 round dependency | S1/S5/S9 上跨 7 条策略逐轮曲线高度同步 |
| eta² 对比 | round effect 明显大于 strategy effect |
| EEGNet / CSP+LDA / MDM 补充 | 共同波动不是 Conformer 家族独有 |
| trial transition 诊断 | 不同训练策略主要是在同一批 target trial 上发生 W→R / R→W 转换 |

因此，论文或阶段报告的第一层判断可以是：

> 在 pseudo-online 冷启动阶段，trial / round 局部难度是一个强混杂因素。若只报告整体平均准确率，可能会把 trial batch 本身的难度变化误读为方法差异。

第二层判断是：

**源 trial 质量调制是一个合理方向，但当前证据只支持“条件成立的冷启动 bridge 候选”，还不支持“通用有效方法”。**

这条需要收紧，原因是：

| 方法线 | 当前判断 |
| --- | --- |
| hard filter | 风险较大，容易制造 R→W |
| classic weighted 静态 LOSO | 多 seed 统一协议下低于 unweighted，也低于 random repeats 平均 |
| `weighted_source + upper_refit_no_ea` | 在 stage1 early20 与 full70 中表现出稳定的前段优势，但收益集中在 AULC / instability，而不是 tail 或 TTT |
| pattern_helpful | 能减少部分误伤，但没有带来稳定增益 |
| loss_drop_protected | 比 classic/self-paced 安全，但仍未超过 unweighted |
| random repeats | 单次 random 好结果不稳定，说明随机降权不是可靠方法，但也说明 classic probe 目前信息量不足 |
| weight_decay_1e-3 | 基本不伤害，可作为安全正则化基线，但不是源质量方法 |

所以目前不能写成：

> 我们发现 bad trial，删掉或降权后模型性能稳定提高。

更稳妥的写法是：

> 传统 probe 给出的低质量源 trial 标记与深度模型需求并不充分一致。简单删除或降权会误伤一部分可学习样本，因此源质量建模需要同时考虑可靠性、复杂模式保护与训练动态。

> 但在 pseudo-online 冷启动桥接设置中，source-side weighting 与 online upper-refit 之间出现了条件性的正交互：它更像是在改善冷启动前段质量和稳定性，而不是普遍提高整体准确率。

第三层判断是：

**当前阶段应锁定指标与叙事，不再让 `TTT / TailAcc` 主导路线判断，也不再继续大改算法。**

这条判断的含义是：

| 维度 | 当前锁定 |
| --- | --- |
| 指标主线 | `AULC10`、`AULC20`、`MeanAcc@5/10`、`Instability@6:20` |
| 指标次线 | `TTT`、`TailAcc` 保留但降级 |
| 方法候选 | `weighted_source + upper_refit_no_ea` |
| 方法定位 | 当前最有潜力的 cold-start bridge 候选线 |
| 暂不做的事 | 围绕 source weighting 再继续堆复杂新机制 |

这样做的原因是：

- 当前 pseudo-online 仍未摆脱强 round dependency，因此 `TTT` 与 `TailAcc` 的解释力有限；
- `weighted_source + upper_refit_no_ea` 已经有足够积极的 early-stage 结果，可以进入“候选方案”状态；
- 继续做更多算法分支，会让问题重新发散，反而削弱当前最清楚的证据链。

### 9.2 现在最关键的分叉

下一步不要再围绕 `classic_weighted` 做小修小补。当前更像是质量分数本身不够，而不是阈值没调好。

可以把路线分成三层：

| 层级 | 目标 | 是否继续 |
| --- | --- | --- |
| 现象层 | 证明 round / trial 依赖强于方法效应 | 继续强化，作为主轴 |
| 诊断层 | 解释哪些 trial 被救回、哪些被误伤 | 继续做，但不作为最终性能主张 |
| 方法层 | 设计源侧质量调制方法 | 换质量估计方式，不再依赖单一传统 probe |

我现在的判断是：

**主线应从“筛 bad trial”改成“源样本可靠性与可学习性建模”。**

这个改法很重要，因为“bad trial”暗示样本本身客观无效，但我们的结果显示存在至少三类样本：

| 类型 | 现象 | 方法含义 |
| --- | --- | --- |
| 低可靠样本 | 多方法都难、训练中不稳定 | 可降权 |
| 简单可靠样本 | 传统方法和深度模型都容易 | 保留为稳定基础 |
| 复杂可学习样本 | 传统方法可能不擅长，但深度模型可能受益 | 需要保护，不能粗暴过滤 |

### 9.3 下一步最建议做什么

优先级 1：做 `loss dynamics / forgetting events` 源样本质量分数。

具体含义：

| 信号 | 含义 |
| --- | --- |
| early loss 高且长期不降 | 可能是低可靠样本 |
| 反复从对变错 | 可能是不稳定样本 |
| 初期错但后期稳定变对 | 可能是复杂可学习样本 |
| 多个 source-CV fold 都表现差 | 更可信的低质量证据 |

这一方向比 classic probe 更贴近深度模型，因为它直接问：

> 这个源 trial 在训练过程中到底是被模型学会了、反复遗忘了，还是一直学不会？

优先级 2：把它做成 soft weighting，不做 hard filter。

建议初版只做三档权重：

| 样本类型 | 建议权重 |
| --- | ---: |
| 稳定可学 | 1.0 |
| 不确定 / 普通 | 0.7 |
| 高遗忘 / 长期高 loss | 0.3 |

不要设 0。现在证据已经很清楚：删除比降权危险。

优先级 3：统一协议下评估，不再混用 4 epoch 旧结果。

最小核心对照应当是：

| 变体 | 作用 |
| --- | --- |
| `unweighted` | 主基线 |
| `weight_decay_1e-3` | 普通正则化安全基线 |
| `random_repeat_distribution` | 随机降权分布对照 |
| `classic_weighted` | 传统 probe 对照 |
| `loss_dynamics_weighted` | 新方法 |

评价指标保留完整 target-E，不筛测试 trial：

| 指标 | 用途 |
| --- | --- |
| accuracy | 主性能 |
| W→R / R→W | 是否救回多于误伤 |
| HCE | 是否减少高置信错误 |
| AULC10 / AULC20 | 是否改善冷启动早期 |
| instability | 是否更稳定 |

### 9.4 外部 MI 数据集与跨设备补强的当前判断

如果在转向自采数据之前，只再补一条公开外部 `MI` 证据线，那么当前最合适的不是继续扩 `2a/2b`，而是利用已经打通的 `PhysioNet eegmmidb`。

原因很现实：

| 备选 | 当前状态 | 适合现在吗 |
| --- | --- | --- |
| `PhysioNet eegmmidb` | 已有原始数据、预处理产物、训练脚本与 `9` 被试正式结果 | 是 |
| `OpenBMI-MI` | 方向上更理想，但当前仍卡在数据接入与预处理层 | 暂不适合作为眼前主线 |

`PhysioNet eegmmidb` 这条线目前已经能支持一层有价值的外部判断：

> 当前中央区低通道 `MI` 方案并不是只在 `BCI IV 2a/2b` 这套竞赛数据上成立，它在不同来源、不同采样率、不同 run 组织方式的公开 `MI` 数据上也能继续跑通。

但这条线也有很明确的边界。它现在回答的是：

- 当前模型和通道方案有没有跨公开数据源的外部有效性

它还没有真正回答：

- 从公开竞赛数据预训练，再迁移到另一设备或自采系统时，是否一定需要显式迁移 / 对齐补强

原因是当前 `PhysioNet` 结果仍然是**数据集内训练 / 测试**，而不是：

- `2b -> PhysioNet` 直接跨数据集零样本或少样本迁移
- `公开数据 -> 自采设备` 的真实跨硬件迁移

所以，现阶段最稳的判断应收紧为：

| 问题 | 当前判断 |
| --- | --- |
| 是否需要一条公开外部 `MI` 补强 | 需要，`PhysioNet` 已经足够承担这条角色 |
| 是否已经证明“不需要跨设备迁移补强” | 没有 |
| 是否已经证明“必须上重型迁移方法” | 也没有 |

更准确地说，当前证据支持的是：

> 模型主干本身具备一定跨数据源可迁移性，但 source-side weighting 主要解决的是源样本质量问题，不直接解决设备 / 域偏移问题。因此，一旦转向自采设备，仍应预留一层轻量迁移补强。

这里的“轻量迁移补强”不建议一开始就做得很重。当前更合理的是：

| 层级 | 建议 |
| --- | --- |
| 第一层 | 通道映射、重采样、统一时间窗与基础归一化 |
| 第二层 | 首批目标数据上的 `EA / re-centering / BN statistics refresh` 这类轻量对齐 |
| 第三层 | `upper_refit` 这类有限个体化更新 |
| 暂缓 | 一开始就上复杂 domain-adversarial 或重型跨域迁移 |

因此，如果把“外部数据补强”和“自采前准备”压缩成一句执行建议，可以写成：

> 当前先把 `PhysioNet eegmmidb` 作为公开外部 `MI` 补充验证固定下来；而面向自采设备时，不应直接假设 source weighting 足够，应额外准备一层轻量对齐或迁移控制，但暂不需要把路线升级为重型跨域学习。

### 9.5 最小执行方案

为了不让实验继续膨胀，建议下一轮只做一个最小闭环：

1. `seed42`，`S1/S5/S9`，15 epoch，先验证代码和诊断。
2. 如果 `loss_dynamics_weighted` 在 W→R/R→W 或 HCE 上有明显更安全趋势，再扩到 `seed43/44`。
3. 如果多 seed 后仍不优于 `weight_decay_1e-3` 或 random repeats，就停止方法线，转为以 round dependency 作为主要发现。
4. 如果多 seed 后优于 random repeats 且不增加 HCE，再接入 stage1 pseudo-online，看 AULC10/AULC20/TTT。

这个顺序的好处是：

| 顺序 | 为什么 |
| --- | --- |
| 先静态 LOSO | 便宜，能快速看 trial 转换 |
| 再多 seed | 排除随机好运 |
| 再 stage1 | 只把有希望的方法接入昂贵流程 |
| 最后写论文方法 | 避免过早包装一个不稳定方法 |

必要复核：stage1 bridge 统一对照。

| 条件 | 用途 |
| --- | --- |
| `unweighted_source` | stage1 主基线 |
| `weighted_source` | 早期 classic source weighting 复核 |
| `random_source` | 匹配降权比例和权重分布的随机源降权对照 |
| `weight_decay_source` | 普通源预训练正则化对照 |

该复核应沿用：

| 参数 | 建议值 |
| --- | --- |
| source pretrain epochs | `15` |
| stage1 train epochs | `20` |
| target subjects | 先 `S1/S5/S9` |
| seeds | 先 `42/43/44` |
| strategies | `pretrained_no_update` 和 `pretrained_upper_refit_no_ea` |

判断口径：

| 结果 | 解释 |
| --- | --- |
| `weighted_source` 优于 `random_source` 和 `weight_decay_source` | classic source quality 可能有真实信息 |
| `weighted_source` 只接近 `random_source` | 更像样本扰动 / 正则化 |
| `weight_decay_source` 接近或超过 `weighted_source` | 方法创新应转向训练正则化或 loss dynamics |
| 三者都不稳定 | stage1 source weighting 暂停，保留 round dependency 主线 |

### 9.5 当前可以对外讲的版本

如果现在要做组会或论文 framing，建议这样说：

> 我们首先发现，在 MI-BCI pseudo-online 冷启动中，某些 trial batch 会被多种模型和适配策略共同判难，round effect 在当前实验中明显大于 method effect。这提示冷启动评估不能只看平均准确率，还需要显式报告局部时间依赖与 trial-level 转换。

> 基于这一发现，我们进一步尝试在 source side 做 trial quality modulation。结果显示，简单的传统 probe 筛选或降权并不稳定，甚至可能误伤深度模型原本可正确识别的样本；随机降权和普通正则化对照也表明，部分收益可能来自正则化而非真实质量识别。

> 因此，下一步方法重点从“删除坏 trial”转向“建模源样本可靠性与可学习性”，尤其关注训练动态、遗忘事件和复杂可学习样本保护。

## 10. 文件索引

| 内容 | 路径 |
| --- | --- |
| 轮次依赖指标 | `00_AI_Management/Output_Drafts/Stage1_Round_Dependency_Indicators_seed42.md` |
| stage1 总比较 | `00_AI_Management/Output_Drafts/Stage1_Total_Comparison_seed42.md` |
| stage1 含 EEGNet 比较 | `00_AI_Management/Output_Drafts/Stage1_Complete_Strategy_Comparison_with_EEGNet_seed42.md` |
| 旧 trial-level dashboard | `00_AI_Management/Output_Drafts/Trial_Level_Diagnostic_Dashboard_seed42.md` |
| reliability dashboard | `00_AI_Management/Output_Drafts/Trial_Level_Diagnostic_Dashboard_reliability_seed42_s1_s5_s9.md` |
| 统一协议核心对照 | `00_AI_Management/Output_Drafts/Unified_Source_Quality_Controls_seed42_s1_5_9.md` |
| 统一协议逐 trial 转换 dashboard | `00_AI_Management/Output_Drafts/Unified_15epoch_Trial_Level_Transition_Dashboard_seed42_s1_5_9.md` |
| 统一协议多 seed 核心稳定性 | `00_AI_Management/Output_Drafts/Unified_Core_Seed_Stability_seed42_43_44_s1_5_9.md` |
| random repeats 与正则化归因 | `00_AI_Management/Output_Drafts/Random_Repeats_Regularization_Controls_seed42_43_44_s1_5_9.md` |
| protected_keep1 总报告 | `online_simulation/source_pattern_keep1_all_targets_seed42/all_targets_source_pattern_summary_seed42_helpful1.md` |
| source-weight bridge 总表 | `online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_summary.csv` |
| source-weight bridge 组合图 | `visualization/stage1_source_weight_bridge_s1_s5_s9_seed42_combined.png` |
| stage1 source bridge early20 统一复核 | `00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Early20_Controls_seed42_43_44_s1_5_9.md` |
| stage1 source bridge full70 统一复核 | `00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Full70_Controls_seed42_43_44_s1_5_9.md` |
| stage1 source bridge early20 图 | `visualization/stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png` |
| stage1 source bridge full70 图 | `visualization/stage1_source_bridge_full70_controls_seed42_43_44_s1_5_9.png` |
| 统一协议核心对照图 | `visualization/unified_source_quality_controls_seed42_s1_5_9.png` |
| 统一协议逐 trial 转换图 | `visualization/unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png` |
| 统一协议多 seed 核心稳定性图 | `visualization/unified_core_seed_stability_seed42_43_44_s1_5_9.png` |
| random repeats 与正则化归因图 | `visualization/random_repeats_regularization_controls_seed42_43_44_s1_5_9.png` |
| 轮次依赖主图 | `visualization/stage1_round_dependency_seed42.png` |
| transition 诊断图 | `visualization/trial_level_transition_diagnostics_seed42.png` |
| reliability transition 图 | `visualization/trial_level_transition_diagnostics_reliability_seed42_s1_s5_s9.png` |
