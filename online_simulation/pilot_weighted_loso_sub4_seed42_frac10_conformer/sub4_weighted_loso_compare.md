# Weighted LOSO Pilot on Sub4

- Source T trials total: `3260`
- Hard-filter removed: `1273` (39.05%)
- Weighted-downweighted trials: `326` (10.00%)
- Weighted effective sample sum: `3042.9`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                4 |   0.83125  |       0.625767 |           3260 |                 3260   |
| conformer_b2 | filtered   |                4 |   0.915625 |       0.909548 |           1987 |                 1987   |
| conformer_b2 | weighted   |                4 |   0.93125  |       0.674847 |           3260 |                 3042.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |               95 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               31 |                   20 |          0.2 |      0.92     |
|                2 |       0 |        200 |                4 |                   20 |          0.4 |      0.964    |
|                2 |       1 |        200 |              178 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               35 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              152 |                   20 |          0.2 |      0.92     |
|                5 |       0 |        210 |               50 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               80 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |                3 |                   20 |          0.4 |      0.9655   |
|                6 |       1 |        200 |              176 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               28 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              124 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              149 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               23 |                   22 |          0.2 |      0.925455 |
|                9 |       0 |        200 |               65 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               80 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac10_conformer/sub4_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac10_conformer/sub4_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac10_conformer/sub4_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac10_conformer/sub4_weighted_loso_compare.png`