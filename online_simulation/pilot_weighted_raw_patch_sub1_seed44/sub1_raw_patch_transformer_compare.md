# Raw-Patch Transformer Weighted LOSO Pilot on Sub1

This backbone is intentionally more data-driven than the repo's EEGNet/Conformer variants:
- no handcrafted temporal filter bank
- no depthwise spatial convolution
- no diff-branch feature expansion
- only raw patch projection + self-attention + attention pooling

- Source T trials total: `3280`
- Hard-filter removed: `1192` (36.34%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2874.3`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model                 | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:----------------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| raw_patch_transformer | unfiltered |                1 |   0.659375 |       0.67378  |           3280 |                 3280   |
| raw_patch_transformer | filtered   |                1 |   0.621875 |       0.909091 |           2088 |                 2088   |
| raw_patch_transformer | weighted   |                1 |   0.70625  |       0.704268 |           3280 |                 2874.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                2 |       0 |        200 |               38 |                   40 |          0.4 |      0.883    |
|                2 |       1 |        200 |              132 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               48 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              131 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              121 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |              100 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               39 |                   42 |          0.2 |      0.85381  |
|                6 |       0 |        200 |               15 |                   38 |          0.4 |      0.9205   |
|                6 |       1 |        200 |              115 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               49 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               92 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              152 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               18 |                   44 |          0.2 |      0.908182 |
|                9 |       0 |        200 |               83 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               59 |                   40 |          0.2 |      0.853    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub1_seed44/sub1_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub1_seed44/sub1_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub1_seed44/sub1_raw_patch_transformer_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub1_seed44/sub1_raw_patch_transformer_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_raw_patch_sub1_seed44/sub1_raw_patch_transformer_compare.png`