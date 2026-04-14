# Weighted LOSO Pilot on Sub2

- Source T trials total: `3280`
- Hard-filter removed: `1162` (35.43%)
- Weighted-downweighted trials: `310` (9.45%)
- Weighted effective sample sum: `3069.8`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                2 |   0.582143 |       0.70122  |           3280 |                 3280   |
| conformer_b2 | filtered   |                2 |   0.560714 |       0.886792 |           2118 |                 2118   |
| conformer_b2 | weighted   |                2 |   0.546429 |       0.695122 |           3280 |                 3069.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              106 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               22 |                   20 |          0.2 |      0.926    |
|                3 |       0 |        200 |               44 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              138 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              125 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |               83 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               58 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |               10 |                   20 |          0.4 |      0.955    |
|                6 |       1 |        200 |              124 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               35 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              101 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              153 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               17 |                   22 |          0.2 |      0.935909 |
|                9 |       0 |        200 |               74 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               72 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac10_conformer/sub2_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac10_conformer/sub2_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac10_conformer/sub2_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_frac10_conformer/sub2_weighted_loso_compare.png`