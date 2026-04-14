# MI Experiment Asset Index

更新时间：`2026-04-14`

## 1. 目的与范围

这页索引的目的不是重复解读所有实验结论，而是回答三个管理问题：

1. `MI_Algorithm_Workbench` 里的实验资产分别放在哪里。
2. 哪些目录是正式实验主线，哪些只是辅助实验、debug 或 smoke。
3. `nearalQTpro` 及其实验运行目录里的在线采集资产放在哪里。

本索引覆盖：

- `MI_Algorithm_Workbench`
- `nearalQTpro`
- `nearalQTpro` 实际运行数据目录 `/home/woqiu/文档/nearalQTpro`
- `/home/woqiu/下载/git` 顶层仓库状态

---

## 1.1 `/home/woqiu/下载/git` 顶层仓库状态

当前一级目录中，已经是 git 仓库的有：

- `Charge`
- `EEG-Conformer`
- `ICA`
- `MI_Algorithm_Workbench`
- `forexp`
- `thesis`

当前一级目录中，还不是 git 仓库的有：

- `.vscode`
- `Data_Analysis_Tools`
- `EEGDformer`
- `nearalQTpro`
- `在线实验记录`

另外，已新建一个本地归档仓库：

- [olrecord](/home/woqiu/下载/git/olrecord)

它的定位是把下面这几类当前不在正式仓库内、但对论文和在线实验复现有价值的资产集中归档：

- `nearalQTpro` 源码快照
- `nearalQTpro` 运行时记录、模型、报告、marker
- 旧 `alpha` 在线实验记录
- 关键论文支持文档

---

## 2. 主账本文档

当前最核心的总账本文档有两页：

- 实验主图谱：[MI_Round_Dependency_and_Source_Filtering_Experiment_Map.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/MI_Round_Dependency_and_Source_Filtering_Experiment_Map.md)
- 当前阶段综合状态稿：[Thesis_Status_MI_Experiment_Online_Integration_Analysis_20260414.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Thesis_Status_MI_Experiment_Online_Integration_Analysis_20260414.md)

配套计划稿：

- [Next_Stage_Experiment_Plan_v2.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Next_Stage_Experiment_Plan_v2.md)
- [Rapid_Value_Expansion_Execution_Plan.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Rapid_Value_Expansion_Execution_Plan.md)

---

## 3. MI 主目录索引

| 目录 | 作用 | 备注 |
| --- | --- | --- |
| [online_simulation](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation) | pseudo-online / stage1 / source weighting / diagnostic 原始结果根目录 | 当前最重要的实验资产目录 |
| [visualization](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization) | 图表脚本与导出的 `.png` | 论文图、诊断图、对比图 |
| [results_summaries](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries) | baseline / pilot / external dataset 的汇总 csv | 更偏离线 baseline 线 |
| [00_AI_Management/Output_Drafts](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts) | 管理文档、结论草稿、汇总 md/csv | 当前解释层主入口 |
| [00_AI_Management/Session_Logs](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Session_Logs) | 过程记录、夜间监控、阶段推进日志 | 偏执行过程，不是正式结论 |
| [datasets](/home/woqiu/下载/git/MI_Algorithm_Workbench/datasets) | 原始/预处理数据 | 不是结果目录，但决定实验来源 |

---

## 4. `online_simulation` 资产家族索引

截至当前，`online_simulation` 顶层共有约 `174` 个目录。  
其中只有约 `21` 个目录名被管理文档直接点名；但大量目录属于同一家族的被试级/seed 级拆分结果，不应简单视为“漏记主实验”。

### 4.1 Stage1 主线与冷启动桥接

| 家族 | 目录/文件 |
| --- | --- |
| stage1 source-weight bridge 主线 | [stage1_source_weight_bridge](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge) |
| early20 控制复核 | [stage1_source_weight_bridge_early20](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_early20) |
| full70 控制复核 | [stage1_source_weight_bridge_full70](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70) |
| 已完成三被试 full70 报告 | [Stage1_Source_Bridge_Full70_Controls_seed42_43_44_s1_s5_s9.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Full70_Controls_seed42_43_44_s1_s5_s9.md) |
| 已完成三被试 early20 报告 | [Stage1_Source_Bridge_Early20_Controls_seed42_43_44_s1_5_9.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Stage1_Source_Bridge_Early20_Controls_seed42_43_44_s1_5_9.md) |
| 当前进行中的全被试扩展 | [seed42_all_subjects_controls](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/seed42_all_subjects_controls), [seed43_all_subjects_controls](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/seed43_all_subjects_controls), [seed44_all_subjects_controls](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/seed44_all_subjects_controls) |

### 4.2 Stage1 代表性对照家族

| 家族 | 目录/文件 | 状态 |
| --- | --- | --- |
| Conformer refit 对照 | [stage1_refit_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_refit_seed42) | 已产出，建议补登记 |
| alignment 对照 | [stage1_alignment_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_alignment_seed42), [stage1_alignment_seed43](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_alignment_seed43), [stage1_alignment_seed44](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_alignment_seed44) | 已产出，建议补登记 |
| 3-factor 加权 refit | [stage1_3factor_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_3factor_seed42) | 已产出，目录内有 [RUN_NOTE.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_3factor_seed42/RUN_NOTE.md) |
| EEGNet stage1 | [eegnet_stage1_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/eegnet_stage1_seed42) | 已记录 |
| CSP+LDA stage1 | [csp_lda_stage1_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/csp_lda_stage1_seed42) | 已记录 |
| MDM stage1 | [mdm_stage1_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/mdm_stage1_seed42) | 已记录 |

### 4.3 源 trial 质量筛选 / 降权家族

| 家族 | 目录/文件 | 说明 |
| --- | --- | --- |
| classic probe LOSO 全家族 | `pilot_weighted_loso_sub*_seed42/43/44/` | 被试级明细很多，但家族已在主图谱中记录 |
| random control 变体 | `pilot_weighted_loso_sub*_seed42_randctrl/` 等 | classic weighting 的随机对照 |
| thr3 变体 | `pilot_weighted_loso_sub*_seed42_thr3/` | 阈值变体，建议补一行 lineage |
| frac10 / frac30 变体 | `pilot_weighted_loso_sub*_seed42_frac10_conformer/`, `...frac30...` | 降权强度 sweep |
| 加权 LOSO 汇总 | [Weighted_LOSO_S1_S5_S9_Summary_seed42.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Weighted_LOSO_S1_S5_S9_Summary_seed42.md), [Weighted_LOSO_AllSubjects_Summary_seed42.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Weighted_LOSO_AllSubjects_Summary_seed42.md) |
| 统一协议对照 | [unified_source_quality_controls_seed42_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9), [unified_source_quality_core_seed42_43_44_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9) | 当前正式比较口径 |
| random repeats / regularization controls | [random_repeats_regularization_controls_seed42_43_44_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9) | 已记录 |
| self-paced / reliability 内化权重 | [self_paced_source_weighting_seed42_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9), [reliability_source_weighting_seed42_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/reliability_source_weighting_seed42_s1_s5_s9) | 已记录 |

### 4.4 Trial 级诊断与一致性家族

| 家族 | 目录/文件 | 说明 |
| --- | --- | --- |
| no-update 一致性主版本 | [sub9_loso_no_update_trial_agreement_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42) | 已记录 |
| no-update 一致性派生版 | [sub9_loso_no_update_trial_agreement_seed42_v2](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2), [sub9_loso_no_update_trial_agreement_seed42_thr3_split](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split) | 建议补“为什么有 v2 / split” |
| 统一 trial 诊断 | [trial_level_diagnostics_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42), [trial_level_diagnostics_reliability_seed42_s1_s5_s9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9) | 已记录 |
| 自身纳入效应快测 | [self_inclusion_trial_effect_sub5_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_inclusion_trial_effect_sub5_seed42) | 有独立 summary，建议补入主图谱 |
| same-subject T→E 经典 probe | `subject_te_csp_lda_sub*_seed42/` | 辅助 probe 结果，建议补一句用途说明 |

### 4.5 Source pattern 家族

| 家族 | 目录/文件 | 说明 |
| --- | --- | --- |
| protected keep1 all-target 主线 | [source_pattern_keep1_all_targets_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42) | 已记录 |
| 单目标 helpful pilot | [source_pattern_helpful_weight_s1_s8_to_s9_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42) | 有独立 summary，建议补入主图谱 |
| 单目标 keep1 pilot | [source_pattern_keep1_weight_s1_s8_to_s9_seed42](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_weight_s1_s8_to_s9_seed42) | 有独立 summary，建议补入主图谱 |

### 4.6 注意力 backbone / RawPatch 家族

| 家族 | 目录/文件 | 说明 |
| --- | --- | --- |
| RawPatch weighting 被试级目录 | `pilot_weighted_raw_patch_sub*_seed42/43/44/` | `36` 个目录，未逐个登记 |
| RawPatch thr3 变体 | `pilot_weighted_raw_patch_sub*_seed42_thr3/` | 阈值变体 |
| Backbone 比较报告 | [Attention_Backbone_Filter_Compare_S1_S5_S9_seed42.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Attention_Backbone_Filter_Compare_S1_S5_S9_seed42.md) | 已有结论性摘要 |

### 4.7 Legacy / overnight / debug

| 家族 | 目录/文件 | 说明 |
| --- | --- | --- |
| 早期 no-EA baseline sweep | [overnight_runs](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs) | 已记录 |
| smoke / cuda debug | `_smoke_*`, `_cuda_debug_*`, [stage1_refit_smoke_sub9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_refit_smoke_sub9), [stage1_smoke_sub9](/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_smoke_sub9) | 不建议进入正式主账本 |

---

## 5. 图表与数据表索引

### 5.1 图表根目录

- 图表总目录：[visualization](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization)

当前最常用图表家族：

| 图表家族 | 代表文件 |
| --- | --- |
| stage1 round dependency | [stage1_round_dependency_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_round_dependency_seed42.png) |
| stage1 总比较 | [stage1_total_comparison_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_total_comparison_seed42.png) |
| source bridge early20 | [stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png) |
| source bridge full70 | [stage1_source_bridge_full70_controls_seed42_43_44_s1_s5_s9.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_source_bridge_full70_controls_seed42_43_44_s1_s5_s9.png) |
| weighted LOSO | [weighted_loso_allsubjects_by_subject_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/weighted_loso_allsubjects_by_subject_seed42.png), [weighted_loso_s1_s5_s9_seed42_clear.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/weighted_loso_s1_s5_s9_seed42_clear.png) |
| unified source quality | [unified_source_quality_controls_seed42_s1_5_9.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_source_quality_controls_seed42_s1_5_9.png), [unified_core_seed_stability_seed42_43_44_s1_5_9.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_core_seed_stability_seed42_43_44_s1_5_9.png) |
| trial diagnostics | [unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png), [trial_level_transition_diagnostics_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/trial_level_transition_diagnostics_seed42.png) |
| attention backbone | [attention_backbone_filter_compare_s1_s5_s9_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/attention_backbone_filter_compare_s1_s5_s9_seed42.png) |
| source pattern | [source_pattern_helpful1_all_targets_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_all_targets_seed42.png), [source_pattern_helpful_weight_s1_s8_to_s9_seed42.png](/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful_weight_s1_s8_to_s9_seed42.png) |

### 5.2 汇总数据表根目录

- baseline / pilot 汇总总目录：[results_summaries](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries)

主要家族：

| 家族 | 代表文件 |
| --- | --- |
| BCI IV 2b full / pilot | [bciiv2b_full_9sub_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/bciiv2b_full_9sub_latest.csv), [bciiv2b_pilot_2class_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/bciiv2b_pilot_2class_latest.csv) |
| EEGNet | [eegnet_pilot_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/eegnet_pilot_latest.csv) |
| channel combo | [channel_combo_pilot_2class_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/channel_combo_pilot_2class_latest.csv), [channel_combo_pilot_2class_summary.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/channel_combo_pilot_2class_summary.csv) |
| data fraction | [data_fraction_pilot_raw_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/data_fraction_pilot_raw_latest.csv), [data_fraction_pilot_summary_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/data_fraction_pilot_summary_latest.csv) |
| multi-seed reproducibility | [multi_seed_c3c4_2class_summary_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/multi_seed_c3c4_2class_summary_latest.csv), [multi_seed_c3czc4_2class_pilot_summary_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/multi_seed_c3czc4_2class_pilot_summary_latest.csv) |
| KD / confusion | [kd_full_9sub_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/kd_full_9sub_latest.csv), [confusion_analysis_summary.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/confusion_analysis_summary.csv) |
| PhysioNet EEGMMIDB | [physionet_eegmmidb_full_9sub_latest.csv](/home/woqiu/下载/git/MI_Algorithm_Workbench/results_summaries/physionet_eegmmidb_full_9sub_latest.csv) |

### 5.3 管理层总结文件

最常用总结稿：

- [Experiment_Results_Overall_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Experiment_Results_Overall_Summary.md)
- [BCIIV2B_Full_9Sub_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/BCIIV2B_Full_9Sub_Summary.md)
- [P10_PhysioNet_EEGMMIDB_Full_9Sub_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/P10_PhysioNet_EEGMMIDB_Full_9Sub_Summary.md)
- [P7_EEGNet_Pilot_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/P7_EEGNet_Pilot_Summary.md)
- [Channel_Combination_Pilot_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Channel_Combination_Pilot_Summary.md)
- [Data_Fraction_Sensitivity_Summary.md](/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Data_Fraction_Sensitivity_Summary.md)

---

## 6. QT 在线实验资产索引

### 6.1 代码仓库

| 目录 | 作用 |
| --- | --- |
| [nearalQTpro](/home/woqiu/下载/git/nearalQTpro) | 当前 Qt 版在线实验前端源码 |
| [nearalQTpro/mi_pipeline](/home/woqiu/下载/git/nearalQTpro/mi_pipeline) | MI bridge、bootstrap、docs、scripts |
| [nearalQTpro/mi_pipeline/scripts](/home/woqiu/下载/git/nearalQTpro/mi_pipeline/scripts) | Python bridge 脚本 |
| [nearalQTpro/mi_pipeline/bootstrap](/home/woqiu/下载/git/nearalQTpro/mi_pipeline/bootstrap) | 预训练权重与 bootstrap 资源 |
| [nearalQTpro/mi_pipeline/docs](/home/woqiu/下载/git/nearalQTpro/mi_pipeline/docs) | 被试说明等文档资源 |
| [mi_subject_guide.svg](/home/woqiu/下载/git/nearalQTpro/mi_pipeline/docs/mi_subject_guide.svg) | 当前被试流程指引图 |

### 6.2 实际运行数据目录

Qt 实验实际运行数据不在 git 仓库中，而在：

- [/home/woqiu/文档/nearalQTpro/runtime](/home/woqiu/文档/nearalQTpro/runtime)
- [/home/woqiu/文档/nearalQTpro/logs](/home/woqiu/文档/nearalQTpro/logs)

具体结构：

| 目录 | 作用 |
| --- | --- |
| [/home/woqiu/文档/nearalQTpro/runtime/records](/home/woqiu/文档/nearalQTpro/runtime/records) | 按 `subject/session/run` 组织的原始实验记录 |
| [/home/woqiu/文档/nearalQTpro/runtime/models](/home/woqiu/文档/nearalQTpro/runtime/models) | 当前 active 模型与各 arm checkpoint |
| [/home/woqiu/文档/nearalQTpro/runtime/reports](/home/woqiu/文档/nearalQTpro/runtime/reports) | 最新训练/推理 json 报告 |
| [/home/woqiu/文档/nearalQTpro/logs/markers](/home/woqiu/文档/nearalQTpro/logs/markers) | marker 落盘日志 |

当前可见样例：

- 被试目录：[subject_001](/home/woqiu/文档/nearalQTpro/runtime/records/subject_001)
- session 目录：[session_001](/home/woqiu/文档/nearalQTpro/runtime/records/subject_001/session_001)
- run 样例：[run_20260411_091109](/home/woqiu/文档/nearalQTpro/runtime/records/subject_001/session_001/run_20260411_091109)
- 最新训练报告：[latest_training_report.json](/home/woqiu/文档/nearalQTpro/runtime/reports/latest_training_report.json)
- 最新推理报告：[latest_inference_report.json](/home/woqiu/文档/nearalQTpro/runtime/reports/latest_inference_report.json)

每个 run 目录当前应关注：

- `mi_raw_eeg.csv`
- `mi_summary.csv`
- `mi_predictions.csv`
- `mi_session.json`

---

## 7. 当前需要补登记的一批资产

这几项建议在主图谱中各补一句，不需要重写长文：

1. `stage1_alignment_seed42/43/44`
2. `stage1_refit_seed42`
3. `self_inclusion_trial_effect_sub5_seed42`
4. `subject_te_csp_lda_sub*_seed42`
5. `pilot_filtered_loso_sub5_seed42_rerun`
6. `source_pattern_helpful_weight_s1_s8_to_s9_seed42`
7. `source_pattern_keep1_weight_s1_s8_to_s9_seed42`
8. `sub9_loso_no_update_trial_agreement_seed42_v2`
9. `sub9_loso_no_update_trial_agreement_seed42_thr3_split`
10. `stage1_source_weight_bridge_full70/seed42_all_subjects_controls` 及其 `seed43/44` 对应目录

这些项目的共同问题不是“完全没有结论”，而是：

- 在目录层面没有被主账本显式挂出；
- 或者存在 `v2 / rerun / split / thr3` 等派生后缀，但没有 lineage 注释。

---

## 8. 建议的后续维护规则

后面新增实验资产时，建议统一做到这四点：

1. 顶层实验根目录只保留“实验家族”，被试级明细继续放子目录。
2. 每个实验家族根目录至少放一个 `README.md` 或 `RUN_NOTE.md`，写清：
   - 目的
   - 协议
   - 对照
   - 输出文件
3. 管理文档只登记“家族级目录”，不要再试图逐个登记每个 `sub/seed` 目录。
4. 对 `rerun / v2 / split / thr3` 这类派生目录，必须写一句“它是为了解决什么问题，与原版差别是什么”。

如果遵守这套规则，后续实验目录继续增长时，索引仍然能维护住。

---

## 9. 本次上传范围与排除项

### 9.1 本次纳入上传

本次 `MI_Algorithm_Workbench` 整理优先纳入以下资产：

1. `00_AI_Management/Output_Drafts/` 中与实验结论、论文写作、结果索引直接相关的 `md/csv`。
2. `visualization/` 中与上述实验对应的绘图脚本与成图 `py/png`。
3. `online_simulation/` 中已完成的正式实验家族、辅助分析脚本、控制实验脚本、可复现的结果目录。
4. `online_simulation/simulate_stage1_2b_matrix.py` 与相关 launcher 的断点恢复修复。

### 9.2 本次不纳入上传

以下内容本次明确排除：

1. `online_simulation/stage1_source_weight_bridge_full70/seed42_all_subjects_controls`
2. `online_simulation/stage1_source_weight_bridge_full70/seed43_all_subjects_controls`
3. `online_simulation/stage1_source_weight_bridge_full70/seed44_all_subjects_controls`

排除理由：当前仍在运行，结果不完整；上传会把半成品与正式结果混在一起。

4. `online_simulation/_cuda_debug_*`
5. `online_simulation/_smoke_*`

排除理由：调试/冒烟用途，不属于论文主证据，也不适合作为正式实验资产长期保存。

6. `online_simulation/MI_Algorithm_Workbench/`

排除理由：意外嵌套目录，不是实验输出，保留只会制造索引噪声。

7. `00_AI_Management/Output_Drafts/Undermind_Research_Prompts_Minimal.md`

排除理由：这是检索提示词工作稿，不是实验结果、方法实现或论文核心支撑资产。
