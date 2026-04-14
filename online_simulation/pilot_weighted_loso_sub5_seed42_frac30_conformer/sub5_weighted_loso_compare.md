# Weighted LOSO Pilot on Sub5

- Source T trials total: `3260`
- Hard-filter removed: `1212` (37.18%)
- Weighted-downweighted trials: `895` (27.45%)
- Weighted effective sample sum: `2708.5`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                5 |   0.61875  |       0.662577 |           3260 |                 3260   |
| conformer_b2 | filtered   |                5 |   0.603125 |       0.931707 |           2048 |                 2048   |
| conformer_b2 | weighted   |                5 |   0.675    |       0.662577 |           3260 |                 2708.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              116 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               18 |                   60 |          0.2 |      0.869    |
|                2 |       0 |        200 |               23 |                   56 |          0.4 |      0.8815   |
|                2 |       1 |        200 |              154 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               46 |                   60 |          0.4 |      0.841    |
|                3 |       1 |        200 |              135 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              130 |                   63 |          0.2 |      0.76     |
|                6 |       0 |        200 |               14 |                   41 |          0.4 |      0.9175   |
|                6 |       1 |        200 |              120 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               39 |                   56 |          0.4 |      0.8575   |
|                7 |       1 |        200 |              100 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              157 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               15 |                   66 |          0.2 |      0.878636 |
|                9 |       0 |        200 |               78 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               67 |                   60 |          0.2 |      0.79     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac30_conformer/sub5_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac30_conformer/sub5_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac30_conformer/sub5_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac30_conformer/sub5_weighted_loso_compare.png`