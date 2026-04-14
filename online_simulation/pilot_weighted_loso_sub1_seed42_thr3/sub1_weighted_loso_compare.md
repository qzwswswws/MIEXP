# Weighted LOSO Pilot on Sub1

- Source T trials total: `3280`
- Hard-filter removed: `536` (16.34%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2874.3`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                1 |   0.734375 |       0.704268 |           3280 |                 3280   |
| eegnet       | filtered   |                1 |   0.55625  |       0.781818 |           2744 |                 2744   |
| eegnet       | weighted   |                1 |   0.753125 |       0.689024 |           3280 |                 2874.3 |
| conformer_b2 | unfiltered |                1 |   0.653125 |       0.716463 |           3280 |                 3280   |
| conformer_b2 | filtered   |                1 |   0.634375 |       0.796364 |           2744 |                 2744   |
| conformer_b2 | weighted   |                1 |   0.646875 |       0.67378  |           3280 |                 2874.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.883    |
|                2 |       1 |        200 |               94 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              122 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |               93 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               32 |                   42 |          0.2 |      0.85381  |
|                6 |       0 |        200 |                0 |                   38 |          0.4 |      0.9205   |
|                6 |       1 |        200 |               81 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               79 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |                8 |                   44 |          0.2 |      0.908182 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               27 |                   40 |          0.2 |      0.853    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_thr3/sub1_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_thr3/sub1_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_thr3/sub1_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_thr3/sub1_weighted_loso_compare.png`