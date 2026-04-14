# Sub5 Self-Inclusion Quick Check

这次快测固定用目标被试的 `E.mat` 试次做未见评估，只改变训练池是否包含目标被试自己的 `T.mat`。

|   target_subject | method   |   exclude_acc |   include_acc |   delta_acc |   prediction_agreement |   wrong_jaccard |   hard_overlap_at_k |   exclude_wrong_count |   include_wrong_count |
|-----------------:|:---------|--------------:|--------------:|------------:|-----------------------:|----------------:|--------------------:|----------------------:|----------------------:|
|                5 | csp_lda  |        0.625  |        0.6156 |     -0.0094 |                 0.9656 |          0.9134 |                0.55 |                   120 |                   123 |
|                5 | mdm      |        0.6062 |        0.5969 |     -0.0094 |                 0.9719 |          0.9318 |                0.65 |                   126 |                   129 |
|                5 | eegnet   |        0.6656 |        0.6969 |      0.0312 |                 0.875  |          0.6721 |                0.2  |                   107 |                    97 |

- 输出细节: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_inclusion_trial_effect_sub5_seed42/sub5_self_inclusion_trial_detail.csv`
- 输出汇总: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_inclusion_trial_effect_sub5_seed42/sub5_self_inclusion_summary.csv`
- 共识坏 trial: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_inclusion_trial_effect_sub5_seed42/sub5_self_inclusion_consensus.csv`
- 可视化: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_inclusion_trial_effect_sub5_seed42/sub5_self_inclusion_overview.png`