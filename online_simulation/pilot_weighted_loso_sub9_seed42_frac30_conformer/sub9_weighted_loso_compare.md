# Weighted LOSO Pilot on Sub9

- Source T trials total: `3280`
- Hard-filter removed: `1220` (37.20%)
- Weighted-downweighted trials: `913` (27.84%)
- Weighted effective sample sum: `2731.6`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                9 |   0.8      |       0.679878 |           3280 |                 3280   |
| conformer_b2 | filtered   |                9 |   0.740625 |       0.941748 |           2060 |                 2060   |
| conformer_b2 | weighted   |                9 |   0.80625  |       0.707317 |           3280 |                 2731.6 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               27 |                   60 |          0.2 |      0.8555   |
|                2 |       0 |        200 |                4 |                   45 |          0.4 |      0.9265   |
|                2 |       1 |        200 |              180 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               46 |                   60 |          0.4 |      0.841    |
|                3 |       1 |        200 |              135 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                   12 |          0.7 |      0.982857 |
|                4 |       1 |        210 |              124 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |               77 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               60 |                   63 |          0.2 |      0.791905 |
|                6 |       0 |        200 |               14 |                   60 |          0.4 |      0.889    |
|                6 |       1 |        200 |              120 |                   60 |          0.2 |      0.76     |
|                7 |       0 |        200 |               23 |                   55 |          0.4 |      0.883    |
|                7 |       1 |        200 |              130 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              166 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               11 |                   66 |          0.2 |      0.889545 |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac30_conformer/sub9_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac30_conformer/sub9_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac30_conformer/sub9_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac30_conformer/sub9_weighted_loso_compare.png`