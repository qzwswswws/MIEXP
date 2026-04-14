# Raw-Patch Transformer Weighted LOSO Pilot on Sub3

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3280`
- Hard-filter removed: `1181` (36.01%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2893.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                3 |   0.5125   |        0.70122 |           3280 |                 3280   |
| raw_patch_transformer | filtered   |                3 |   0.521875 |        0.92381 |           2099 |                 2099   |
| raw_patch_transformer | weighted   |                3 |   0.540625 |        0.67378 |           3280 |                 2893.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               23 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |               13 |                   40 |          0.4 |      0.9205   |
|                2 |       1 |        200 |              168 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              134 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               77 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               59 |                   42 |          0.2 |      0.84381  |
|                6 |       0 |        200 |                5 |                   34 |          0.4 |      0.9415   |
|                6 |       1 |        200 |              134 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               28 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |              116 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              158 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               16 |                   44 |          0.2 |      0.905455 |
|                9 |       0 |        200 |               73 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               74 |                   40 |          0.2 |      0.845    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub3_seed43/sub3_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub3_seed43/sub3_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub3_seed43/sub3_raw_patch_transformer_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub3_seed43/sub3_raw_patch_transformer_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub3_seed43/sub3_raw_patch_transformer_compare.png`