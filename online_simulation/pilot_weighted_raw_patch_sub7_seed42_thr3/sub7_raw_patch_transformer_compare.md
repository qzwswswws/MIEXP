# Raw-Patch Transformer Weighted LOSO Pilot on Sub7

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3280`
- Hard-filter removed: `572` (17.44%)
- Weighted-downweighted trials: `600` (18.29%)
- Weighted effective sample sum: `2889.9`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                7 |   0.64375  |       0.667683 |           3280 |                 3280   |
| raw_patch_transformer | filtered   |                7 |   0.6      |       0.760148 |           2708 |                 2708   |
| raw_patch_transformer | weighted   |                7 |   0.715625 |       0.707317 |           3280 |                 2889.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.896    |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.9055   |
|                2 |       1 |        200 |              127 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              132 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              106 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               40 |                   42 |          0.2 |      0.841905 |
|                6 |       0 |        200 |                0 |                   23 |          0.4 |      0.9505   |
|                6 |       1 |        200 |              106 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               13 |                   44 |          0.2 |      0.898182 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               34 |                   40 |          0.2 |      0.846    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub7_seed42_thr3/sub7_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub7_seed42_thr3/sub7_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub7_seed42_thr3/sub7_raw_patch_transformer_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub7_seed42_thr3/sub7_raw_patch_transformer_compare.png`