# Weighted LOSO Pilot on Sub7

- Source T trials total: `3280`
- Hard-filter removed: `1205` (36.74%)
- Weighted-downweighted trials: `310` (9.45%)
- Weighted effective sample sum: `3068.1`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                7 |   0.73125  |       0.667683 |           3280 |                 3280   |
| conformer_b2 | filtered   |                7 |   0.6625   |       0.903846 |           2075 |                 2075   |
| conformer_b2 | weighted   |                7 |   0.665625 |       0.704268 |           3280 |                 3068.1 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              113 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               20 |                   20 |          0.2 |      0.926    |
|                2 |       0 |        200 |               23 |                   20 |          0.4 |      0.94     |
|                2 |       1 |        200 |              156 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               44 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              139 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              127 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |               83 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               50 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |               10 |                   20 |          0.4 |      0.955    |
|                6 |       1 |        200 |              127 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              149 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               22 |                   22 |          0.2 |      0.928182 |
|                9 |       0 |        200 |               75 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               67 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac10_conformer/sub7_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac10_conformer/sub7_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac10_conformer/sub7_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac10_conformer/sub7_weighted_loso_compare.png`