# Weighted LOSO Pilot on Sub1

- Source T trials total: `3280`
- Hard-filter removed: `1192` (36.34%)
- Weighted-downweighted trials: `902` (27.50%)
- Weighted effective sample sum: `2708.0`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                1 |   0.6875   |       0.667683 |           3280 |                   3280 |
| conformer_b2 | filtered   |                1 |   0.65625  |       0.885167 |           2088 |                   2088 |
| conformer_b2 | weighted   |                1 |   0.671875 |       0.72561  |           3280 |                   2708 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                2 |       0 |        200 |               38 |                   60 |          0.4 |      0.853    |
|                2 |       1 |        200 |              132 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               48 |                   60 |          0.4 |      0.838    |
|                3 |       1 |        200 |              131 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              121 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |              100 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               39 |                   63 |          0.2 |      0.82381  |
|                6 |       0 |        200 |               15 |                   38 |          0.4 |      0.9205   |
|                6 |       1 |        200 |              115 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               49 |                   60 |          0.4 |      0.8365   |
|                7 |       1 |        200 |               92 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              152 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               18 |                   66 |          0.2 |      0.878182 |
|                9 |       0 |        200 |               83 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               59 |                   60 |          0.2 |      0.7945   |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac30_conformer/sub1_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac30_conformer/sub1_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac30_conformer/sub1_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed42_frac30_conformer/sub1_weighted_loso_compare.png`