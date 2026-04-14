# Weighted LOSO Pilot on Sub8

- Source T trials total: `3240`
- Hard-filter removed: `1118` (34.51%)
- Weighted-downweighted trials: `897` (27.69%)
- Weighted effective sample sum: `2670.6`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                8 |   0.78125  |       0.679012 |           3240 |                 3240   |
| conformer_b2 | filtered   |                8 |   0.7625   |       0.953052 |           2122 |                 2122   |
| conformer_b2 | weighted   |                8 |   0.765625 |       0.688272 |           3240 |                 2670.6 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              129 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               14 |                   60 |          0.2 |      0.877    |
|                2 |       0 |        200 |               36 |                   57 |          0.4 |      0.8605   |
|                2 |       1 |        200 |              133 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               65 |                   60 |          0.4 |      0.82     |
|                3 |       1 |        200 |              113 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                3 |                    4 |          0.4 |      0.99     |
|                4 |       1 |        210 |               92 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |              116 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               31 |                   63 |          0.2 |      0.839048 |
|                6 |       0 |        200 |               45 |                   47 |          0.4 |      0.862    |
|                6 |       1 |        200 |               71 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               43 |                   60 |          0.4 |      0.8455   |
|                7 |       1 |        200 |               98 |                   60 |          0.2 |      0.76     |
|                9 |       0 |        200 |               94 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               35 |                   60 |          0.2 |      0.8285   |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac30_conformer/sub8_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac30_conformer/sub8_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac30_conformer/sub8_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac30_conformer/sub8_weighted_loso_compare.png`