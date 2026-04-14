# Weighted LOSO Pilot on Sub4

- Source T trials total: `3260`
- Hard-filter removed: `1273` (39.05%)
- Weighted-downweighted trials: `926` (28.40%)
- Weighted effective sample sum: `2693.5`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                4 |   0.83125  |       0.625767 |           3260 |                 3260   |
| conformer_b2 | filtered   |                4 |   0.915625 |       0.909548 |           1987 |                 1987   |
| conformer_b2 | weighted   |                4 |   0.878125 |       0.668712 |           3260 |                 2693.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |               95 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               31 |                   60 |          0.2 |      0.8425   |
|                2 |       0 |        200 |                4 |                   37 |          0.4 |      0.9385   |
|                2 |       1 |        200 |              178 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               35 |                   60 |          0.4 |      0.8575   |
|                3 |       1 |        200 |              152 |                   60 |          0.2 |      0.76     |
|                5 |       0 |        210 |               50 |                   63 |          0.4 |      0.838571 |
|                5 |       1 |        210 |               80 |                   63 |          0.2 |      0.771429 |
|                6 |       0 |        200 |                3 |                   31 |          0.4 |      0.949    |
|                6 |       1 |        200 |              176 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               28 |                   60 |          0.4 |      0.868    |
|                7 |       1 |        200 |              124 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              149 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               23 |                   66 |          0.2 |      0.864091 |
|                9 |       0 |        200 |               65 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               80 |                   60 |          0.2 |      0.789    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac30_conformer/sub4_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac30_conformer/sub4_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac30_conformer/sub4_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_frac30_conformer/sub4_weighted_loso_compare.png`