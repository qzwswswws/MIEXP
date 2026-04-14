# Weighted LOSO Pilot on Sub1

- Source T trials total: `3280`
- Hard-filter removed: `1192` (36.34%)
- Weighted-downweighted trials: `310` (9.45%)
- Weighted effective sample sum: `3067.6`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                1 |   0.6875   |       0.667683 |           3280 |                 3280   |
| conformer_b2 | filtered   |                1 |   0.65625  |       0.885167 |           2088 |                 2088   |
| conformer_b2 | weighted   |                1 |   0.690625 |       0.710366 |           3280 |                 3067.6 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                2 |       0 |        200 |               38 |                   20 |          0.4 |      0.94     |
|                2 |       1 |        200 |              132 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               48 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              131 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              121 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |              100 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               39 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |               15 |                   20 |          0.4 |      0.9475   |
|                6 |       1 |        200 |              115 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               49 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |               92 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              152 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               18 |                   22 |          0.2 |      0.938182 |
|                9 |       0 |        200 |               83 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               59 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac10_conformer/sub1_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac10_conformer/sub1_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac10_conformer/sub1_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac10_conformer/sub1_weighted_loso_compare.png`