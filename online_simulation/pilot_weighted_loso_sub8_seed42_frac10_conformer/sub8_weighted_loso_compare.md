# Weighted LOSO Pilot on Sub8

- Source T trials total: `3240`
- Hard-filter removed: `1118` (34.51%)
- Weighted-downweighted trials: `307` (9.48%)
- Weighted effective sample sum: `3027.1`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                8 |    0.78125 |       0.679012 |           3240 |                 3240   |
| conformer_b2 | filtered   |                8 |    0.7625  |       0.953052 |           2122 |                 2122   |
| conformer_b2 | weighted   |                8 |    0.74375 |       0.691358 |           3240 |                 3027.1 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              129 |                   20 |          0.4 |         0.94  |
|                1 |       1 |        200 |               14 |                   20 |          0.2 |         0.937 |
|                2 |       0 |        200 |               36 |                   20 |          0.4 |         0.94  |
|                2 |       1 |        200 |              133 |                   20 |          0.2 |         0.92  |
|                3 |       0 |        200 |               65 |                   20 |          0.4 |         0.94  |
|                3 |       1 |        200 |              113 |                   20 |          0.2 |         0.92  |
|                4 |       0 |        210 |                3 |                    4 |          0.4 |         0.99  |
|                4 |       1 |        210 |               92 |                   21 |          0.2 |         0.92  |
|                5 |       0 |        210 |              116 |                   21 |          0.4 |         0.94  |
|                5 |       1 |        210 |               31 |                   21 |          0.2 |         0.92  |
|                6 |       0 |        200 |               45 |                   20 |          0.4 |         0.94  |
|                6 |       1 |        200 |               71 |                   20 |          0.2 |         0.92  |
|                7 |       0 |        200 |               43 |                   20 |          0.4 |         0.94  |
|                7 |       1 |        200 |               98 |                   20 |          0.2 |         0.92  |
|                9 |       0 |        200 |               94 |                   20 |          0.4 |         0.94  |
|                9 |       1 |        200 |               35 |                   20 |          0.2 |         0.92  |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac10_conformer/sub8_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac10_conformer/sub8_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac10_conformer/sub8_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_frac10_conformer/sub8_weighted_loso_compare.png`