# Raw-Patch Transformer Weighted LOSO Pilot on Sub9

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3280`
- Hard-filter removed: `504` (15.37%)
- Weighted-downweighted trials: `626` (19.09%)
- Weighted effective sample sum: `2894.3`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                9 |   0.79375  |       0.704268 |           3280 |                 3280   |
| raw_patch_transformer | filtered   |                9 |   0.775    |       0.758993 |           2776 |                 2776   |
| raw_patch_transformer | weighted   |                9 |   0.759375 |       0.70122  |           3280 |                 2894.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.8855   |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.934    |
|                2 |       1 |        200 |              121 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              110 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                   12 |          0.7 |      0.982857 |
|                4 |       1 |        210 |               63 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               34 |                   42 |          0.2 |      0.847619 |
|                6 |       0 |        200 |                0 |                   40 |          0.4 |      0.919    |
|                6 |       1 |        200 |               66 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.9055   |
|                7 |       1 |        200 |               90 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |                6 |                   44 |          0.2 |      0.919545 |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub9_seed42_thr3/sub9_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub9_seed42_thr3/sub9_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub9_seed42_thr3/sub9_raw_patch_transformer_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub9_seed42_thr3/sub9_raw_patch_transformer_compare.png`