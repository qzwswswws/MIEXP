# Weighted LOSO Pilot on Sub3

- Source T trials total: `3280`
- Hard-filter removed: `1181` (36.01%)
- Weighted-downweighted trials: `881` (26.86%)
- Weighted effective sample sum: `2737.5`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                3 |   0.553125 |       0.676829 |           3280 |                 3280   |
| conformer_b2 | filtered   |                3 |   0.534375 |       0.942857 |           2099 |                 2099   |
| conformer_b2 | weighted   |                3 |   0.56875  |       0.682927 |           3280 |                 2737.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               23 |                   60 |          0.2 |      0.8585   |
|                2 |       0 |        200 |               13 |                   45 |          0.4 |      0.913    |
|                2 |       1 |        200 |              168 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              134 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |               77 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               59 |                   63 |          0.2 |      0.789524 |
|                6 |       0 |        200 |                5 |                   34 |          0.4 |      0.9415   |
|                6 |       1 |        200 |              134 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               28 |                   54 |          0.4 |      0.877    |
|                7 |       1 |        200 |              116 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              158 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               16 |                   66 |          0.2 |      0.875455 |
|                9 |       0 |        200 |               73 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               74 |                   60 |          0.2 |      0.785    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac30_conformer/sub3_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac30_conformer/sub3_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac30_conformer/sub3_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_frac30_conformer/sub3_weighted_loso_compare.png`