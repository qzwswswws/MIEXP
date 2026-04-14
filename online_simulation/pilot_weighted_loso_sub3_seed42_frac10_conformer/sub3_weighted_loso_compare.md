# Weighted LOSO Pilot on Sub3

- Source T trials total: `3280`
- Hard-filter removed: `1181` (36.01%)
- Weighted-downweighted trials: `314` (9.57%)
- Weighted effective sample sum: `3071.5`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                3 |   0.553125 |       0.676829 |           3280 |                 3280   |
| conformer_b2 | filtered   |                3 |   0.534375 |       0.942857 |           2099 |                 2099   |
| conformer_b2 | weighted   |                3 |   0.584375 |       0.689024 |           3280 |                 3071.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               23 |                   20 |          0.2 |      0.923    |
|                2 |       0 |        200 |               13 |                   20 |          0.4 |      0.9505   |
|                2 |       1 |        200 |              168 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              134 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |               77 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               59 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |                5 |                   20 |          0.4 |      0.9625   |
|                6 |       1 |        200 |              134 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               28 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              116 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              158 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               16 |                   22 |          0.2 |      0.935455 |
|                9 |       0 |        200 |               73 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               74 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac10_conformer/sub3_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac10_conformer/sub3_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac10_conformer/sub3_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac10_conformer/sub3_weighted_loso_compare.png`