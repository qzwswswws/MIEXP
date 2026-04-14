# Weighted LOSO Pilot on Sub9

- Source T trials total: `3280`
- Hard-filter removed: `1220` (37.20%)
- Weighted-downweighted trials: `319` (9.73%)
- Weighted effective sample sum: `3073.7`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                9 |   0.8      |       0.679878 |           3280 |                 3280   |
| conformer_b2 | filtered   |                9 |   0.740625 |       0.941748 |           2060 |                 2060   |
| conformer_b2 | weighted   |                9 |   0.8      |       0.707317 |           3280 |                 3073.7 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               27 |                   20 |          0.2 |      0.926    |
|                2 |       0 |        200 |                4 |                   20 |          0.4 |      0.964    |
|                2 |       1 |        200 |              180 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               46 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              135 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                   12 |          0.7 |      0.982857 |
|                4 |       1 |        210 |              124 |                   21 |          0.2 |      0.92     |
|                5 |       0 |        210 |               77 |                   21 |          0.4 |      0.94     |
|                5 |       1 |        210 |               60 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |               14 |                   20 |          0.4 |      0.949    |
|                6 |       1 |        200 |              120 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               23 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              130 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              166 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               11 |                   22 |          0.2 |      0.949545 |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac10_conformer/sub9_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac10_conformer/sub9_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac10_conformer/sub9_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed42_frac10_conformer/sub9_weighted_loso_compare.png`