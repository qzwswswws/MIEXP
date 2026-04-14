# Weighted LOSO Pilot on Sub2

- Source T trials total: `3280`
- Hard-filter removed: `1162` (35.43%)
- Weighted-downweighted trials: `877` (26.74%)
- Weighted effective sample sum: `2726.9`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                2 |   0.582143 |       0.70122  |           3280 |                 3280   |
| conformer_b2 | filtered   |                2 |   0.560714 |       0.886792 |           2118 |                 2118   |
| conformer_b2 | weighted   |                2 |   0.592857 |       0.695122 |           3280 |                 2726.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              106 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               22 |                   60 |          0.2 |      0.863    |
|                3 |       0 |        200 |               44 |                   60 |          0.4 |      0.844    |
|                3 |       1 |        200 |              138 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              125 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |               83 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               58 |                   63 |          0.2 |      0.79     |
|                6 |       0 |        200 |               10 |                   24 |          0.4 |      0.949    |
|                6 |       1 |        200 |              124 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               35 |                   49 |          0.4 |      0.874    |
|                7 |       1 |        200 |              101 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              153 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               17 |                   66 |          0.2 |      0.875909 |
|                9 |       0 |        200 |               74 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               72 |                   60 |          0.2 |      0.785    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac30_conformer/sub2_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac30_conformer/sub2_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac30_conformer/sub2_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac30_conformer/sub2_weighted_loso_compare.png`