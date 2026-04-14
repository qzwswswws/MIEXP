# Weighted LOSO Pilot on Sub6

- Source T trials total: `3280`
- Hard-filter removed: `1233` (37.59%)
- Weighted-downweighted trials: `316` (9.63%)
- Weighted effective sample sum: `3068.0`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                6 |   0.7875   |       0.661585 |           3280 |                   3280 |
| conformer_b2 | filtered   |                6 |   0.85     |       0.873171 |           2047 |                   2047 |
| conformer_b2 | weighted   |                6 |   0.828125 |       0.664634 |           3280 |                   3068 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              101 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               23 |                   20 |          0.2 |      0.923    |
|                2 |       0 |        200 |               11 |                   20 |          0.4 |      0.9535   |
|                2 |       1 |        200 |              172 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               40 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              146 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    9 |          0.7 |      0.987143 |
|                4 |       1 |        210 |              136 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |               77 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               58 |                   21 |          0.2 |      0.92     |
|                7 |       0 |        200 |               28 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              120 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              160 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               14 |                   22 |          0.2 |      0.94     |
|                9 |       0 |        200 |               72 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               75 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac10_conformer/sub6_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac10_conformer/sub6_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac10_conformer/sub6_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac10_conformer/sub6_weighted_loso_compare.png`