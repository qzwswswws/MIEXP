# Raw-Patch Transformer Weighted LOSO Pilot on Sub5

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3260`
- Hard-filter removed: `546` (16.75%)
- Weighted-downweighted trials: `617` (18.93%)
- Weighted effective sample sum: `2868.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                5 |   0.634375 |       0.653374 |           3260 |                 3260   |
| raw_patch_transformer | filtered   |                5 |   0.609375 |       0.753676 |           2714 |                 2714   |
| raw_patch_transformer | weighted   |                5 |   0.6375   |       0.668712 |           3260 |                 2868.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.899    |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.9055   |
|                2 |       1 |        200 |              105 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              125 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |               93 |                   42 |          0.2 |      0.84     |
|                6 |       0 |        200 |                0 |                   40 |          0.4 |      0.919    |
|                6 |       1 |        200 |               79 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.8815   |
|                7 |       1 |        200 |               88 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               12 |                   44 |          0.2 |      0.908636 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               30 |                   40 |          0.2 |      0.85     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed42_thr3/sub5_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed42_thr3/sub5_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed42_thr3/sub5_raw_patch_transformer_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed42_thr3/sub5_raw_patch_transformer_compare.png`