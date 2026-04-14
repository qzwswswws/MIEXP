# Stage1 Source-Weight Bridge

Comparison: original source pretraining vs classical-probe weighted source pretraining, then the same stage1 pseudo-online protocol.

## Source pretraining

| pretrain_condition   |   exclude_subject |   seed |   weighted |   train_trials |   downweighted_trials |   effective_weight_sum |   best_val_acc |   source_e_acc |   elapsed_sec | weights_path                                                                                                                                                                 | source_weight_csv                                                                                                                                  |
|:---------------------|------------------:|-------:|-----------:|---------------:|----------------------:|-----------------------:|---------------:|---------------:|--------------:|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------|
| unweighted_source    |                 1 |     42 |          0 |           3280 |                     0 |                 3280   |       0.719512 |       0.755159 |       153.143 | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub1/unweighted_source/loso_exclude_sub1_unweighted_source.pt | nan                                                                                                                                                |
| weighted_source      |                 1 |     42 |          1 |           3280 |                   615 |                 2874.3 |       0.713415 |       0.75     |       155.929 | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub1/weighted_source/loso_exclude_sub1_weighted_source.pt     | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub1/sub1_weighted_trial_scores.csv |
| unweighted_source    |                 5 |     42 |          0 |           3260 |                     0 |                 3260   |       0.693252 |       0.740476 |       136.238 | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub5/unweighted_source/loso_exclude_sub5_unweighted_source.pt | nan                                                                                                                                                |
| weighted_source      |                 5 |     42 |          1 |           3260 |                   617 |                 2868.8 |       0.705521 |       0.738889 |       137.37  | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub5/weighted_source/loso_exclude_sub5_weighted_source.pt     | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub5/sub5_weighted_trial_scores.csv |
| unweighted_source    |                 9 |     42 |          0 |           3280 |                     0 |                 3280   |       0.72561  |       0.731746 |       132.536 | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub9/unweighted_source/loso_exclude_sub9_unweighted_source.pt | nan                                                                                                                                                |
| weighted_source      |                 9 |     42 |          1 |           3280 |                   626 |                 2894.3 |       0.72561  |       0.737698 |       133.404 | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub9/weighted_source/loso_exclude_sub9_weighted_source.pt     | /home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/sub9/sub9_weighted_trial_scores.csv |

## Stage1 summary

| pretrain_condition   |   target_subject |   seed | strategy                     |   meanacc_at_10 |   aulc10 |   aulc20 |   ttt_0p8 |   instability_6_20 |   tailacc_last10 |
|:---------------------|-----------------:|-------:|:-----------------------------|----------------:|---------:|---------:|----------:|-------------------:|-----------------:|
| unweighted_source    |                1 |     42 | pretrained_no_update         |            0.81 | 0.811111 | 0.686842 |         2 |           0.221429 |             0.65 |
| unweighted_source    |                1 |     42 | pretrained_upper_refit_no_ea |            0.83 | 0.833333 | 0.697368 |         3 |           0.214286 |             0.63 |
| weighted_source      |                1 |     42 | pretrained_no_update         |            0.81 | 0.811111 | 0.681579 |         2 |           0.207143 |             0.63 |
| weighted_source      |                1 |     42 | pretrained_upper_refit_no_ea |            0.83 | 0.827778 | 0.689474 |         1 |           0.185714 |             0.59 |
| unweighted_source    |                5 |     42 | pretrained_no_update         |            0.5  | 0.5      | 0.513158 |        16 |           0.2      |             0.55 |
| unweighted_source    |                5 |     42 | pretrained_upper_refit_no_ea |            0.53 | 0.527778 | 0.615789 |         7 |           0.192857 |             0.64 |
| weighted_source      |                5 |     42 | pretrained_no_update         |            0.5  | 0.5      | 0.523684 |        16 |           0.2      |             0.55 |
| weighted_source      |                5 |     42 | pretrained_upper_refit_no_ea |            0.57 | 0.561111 | 0.655263 |         7 |           0.142857 |             0.65 |
| unweighted_source    |                9 |     42 | pretrained_no_update         |            0.61 | 0.594444 | 0.639474 |         1 |           0.135714 |             0.84 |
| unweighted_source    |                9 |     42 | pretrained_upper_refit_no_ea |            0.65 | 0.633333 | 0.655263 |         6 |           0.2      |             0.79 |
| weighted_source      |                9 |     42 | pretrained_no_update         |            0.65 | 0.638889 | 0.642105 |         8 |           0.171429 |             0.81 |
| weighted_source      |                9 |     42 | pretrained_upper_refit_no_ea |            0.68 | 0.677778 | 0.639474 |         6 |           0.192857 |             0.79 |

## Mean across subjects

| strategy                     | pretrain_condition   |   meanacc_at_10 |   aulc10 |   aulc20 |   ttt_0p8 |   instability_6_20 |   tailacc_last10 |
|:-----------------------------|:---------------------|----------------:|---------:|---------:|----------:|-------------------:|-----------------:|
| pretrained_no_update         | unweighted_source    |        0.64     | 0.635185 | 0.613158 |   6.33333 |           0.185714 |         0.68     |
| pretrained_no_update         | weighted_source      |        0.653333 | 0.65     | 0.615789 |   8.66667 |           0.192857 |         0.663333 |
| pretrained_upper_refit_no_ea | unweighted_source    |        0.67     | 0.664815 | 0.65614  |   5.33333 |           0.202381 |         0.686667 |
| pretrained_upper_refit_no_ea | weighted_source      |        0.693333 | 0.688889 | 0.661404 |   4.66667 |           0.173809 |         0.676667 |

## Weighted minus unweighted

|   target_subject | strategy                     |   delta_meanacc10 |   delta_aulc10 |   delta_aulc20 |   delta_instability_6_20 |
|-----------------:|:-----------------------------|------------------:|---------------:|---------------:|-------------------------:|
|                1 | pretrained_no_update         |              0    |       0        |      -0.005263 |                -0.014286 |
|                1 | pretrained_upper_refit_no_ea |              0    |      -0.005555 |      -0.007894 |                -0.028572 |
|                5 | pretrained_no_update         |              0    |       0        |       0.010526 |                 0        |
|                5 | pretrained_upper_refit_no_ea |              0.04 |       0.033333 |       0.039474 |                -0.05     |
|                9 | pretrained_no_update         |              0.04 |       0.044445 |       0.002631 |                 0.035715 |
|                9 | pretrained_upper_refit_no_ea |              0.03 |       0.044445 |      -0.015789 |                -0.007143 |

## Artifacts

- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_summary.csv`
- Rounds CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_rounds.csv`
- Pretrain CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_pretrain.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/stage1_source_weight_bridge_metrics.png`