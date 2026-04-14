# Raw-Patch Transformer Weighted LOSO Pilot on Sub5

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3260`
- Hard-filter removed: `1212` (37.18%)
- Weighted-downweighted trials: `617` (18.93%)
- Weighted effective sample sum: `2868.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                5 |   0.61875  |       0.687117 |           3260 |                 3260   |
| raw_patch_transformer | filtered   |                5 |   0.675    |       0.926829 |           2048 |                 2048   |
| raw_patch_transformer | weighted   |                5 |   0.665625 |       0.690184 |           3260 |                 2868.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              116 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               18 |                   40 |          0.2 |      0.899    |
|                2 |       0 |        200 |               23 |                   40 |          0.4 |      0.9055   |
|                2 |       1 |        200 |              154 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               46 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              135 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              130 |                   42 |          0.2 |      0.84     |
|                6 |       0 |        200 |               14 |                   40 |          0.4 |      0.919    |
|                6 |       1 |        200 |              120 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               39 |                   40 |          0.4 |      0.8815   |
|                7 |       1 |        200 |              100 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              157 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               15 |                   44 |          0.2 |      0.908636 |
|                9 |       0 |        200 |               78 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               67 |                   40 |          0.2 |      0.85     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed44/sub5_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed44/sub5_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed44/sub5_raw_patch_transformer_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed44/sub5_raw_patch_transformer_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub5_seed44/sub5_raw_patch_transformer_compare.png`