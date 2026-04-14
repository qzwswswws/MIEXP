# Weighted LOSO Pilot on Sub6

- Source T trials total: `3280`
- Hard-filter removed: `1233` (37.59%)
- Weighted-downweighted trials: `913` (27.84%)
- Weighted effective sample sum: `2719.3`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                6 |     0.7875 |       0.661585 |           3280 |                 3280   |
| conformer_b2 | filtered   |                6 |     0.85   |       0.873171 |           2047 |                 2047   |
| conformer_b2 | weighted   |                6 |     0.825  |       0.676829 |           3280 |                 2719.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              101 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               23 |                   60 |          0.2 |      0.8585   |
|                2 |       0 |        200 |               11 |                   49 |          0.4 |      0.91     |
|                2 |       1 |        200 |              172 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               40 |                   60 |          0.4 |      0.85     |
|                3 |       1 |        200 |              146 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    9 |          0.7 |      0.987143 |
|                4 |       1 |        210 |              136 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |               77 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               58 |                   63 |          0.2 |      0.791905 |
|                7 |       0 |        200 |               28 |                   54 |          0.4 |      0.877    |
|                7 |       1 |        200 |              120 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              160 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               14 |                   66 |          0.2 |      0.88     |
|                9 |       0 |        200 |               72 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               75 |                   60 |          0.2 |      0.784    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac30_conformer/sub6_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac30_conformer/sub6_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac30_conformer/sub6_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_frac30_conformer/sub6_weighted_loso_compare.png`