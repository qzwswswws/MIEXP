# Raw-Patch Transformer Weighted LOSO Pilot on Sub6

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3280`
- Hard-filter removed: `1233` (37.59%)
- Weighted-downweighted trials: `623` (18.99%)
- Weighted effective sample sum: `2882.5`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                6 |   0.728125 |       0.667683 |           3280 |                 3280   |
| raw_patch_transformer | filtered   |                6 |   0.83125  |       0.917073 |           2047 |                 2047   |
| raw_patch_transformer | weighted   |                6 |   0.75     |       0.667683 |           3280 |                 2882.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              101 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               23 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |               11 |                   40 |          0.4 |      0.9235   |
|                2 |       1 |        200 |              172 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               40 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              146 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    9 |          0.7 |      0.987143 |
|                4 |       1 |        210 |              136 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               77 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               58 |                   42 |          0.2 |      0.844762 |
|                7 |       0 |        200 |               28 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |              120 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              160 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               14 |                   44 |          0.2 |      0.91     |
|                9 |       0 |        200 |               72 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               75 |                   40 |          0.2 |      0.844    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub6_seed43/sub6_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub6_seed43/sub6_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub6_seed43/sub6_raw_patch_transformer_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub6_seed43/sub6_raw_patch_transformer_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub6_seed43/sub6_raw_patch_transformer_compare.png`