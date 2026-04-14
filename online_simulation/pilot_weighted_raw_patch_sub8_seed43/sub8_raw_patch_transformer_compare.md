# Raw-Patch Transformer Weighted LOSO Pilot on Sub8

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3240`
- Hard-filter removed: `1118` (34.51%)
- Weighted-downweighted trials: `610` (18.83%)
- Weighted effective sample sum: `2833.9`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                8 |   0.79375  |       0.66358  |           3240 |                 3240   |
| raw_patch_transformer | filtered   |                8 |   0.790625 |       0.896714 |           2122 |                 2122   |
| raw_patch_transformer | weighted   |                8 |   0.796875 |       0.685185 |           3240 |                 2833.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              129 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.907    |
|                2 |       0 |        200 |               36 |                   40 |          0.4 |      0.886    |
|                2 |       1 |        200 |              133 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               65 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              113 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                3 |                    4 |          0.4 |      0.99     |
|                4 |       1 |        210 |               92 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |              116 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               31 |                   42 |          0.2 |      0.869048 |
|                6 |       0 |        200 |               45 |                   40 |          0.4 |      0.88     |
|                6 |       1 |        200 |               71 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               43 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               98 |                   40 |          0.2 |      0.84     |
|                9 |       0 |        200 |               94 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               35 |                   40 |          0.2 |      0.8585   |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub8_seed43/sub8_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub8_seed43/sub8_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub8_seed43/sub8_raw_patch_transformer_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub8_seed43/sub8_raw_patch_transformer_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub8_seed43/sub8_raw_patch_transformer_compare.png`