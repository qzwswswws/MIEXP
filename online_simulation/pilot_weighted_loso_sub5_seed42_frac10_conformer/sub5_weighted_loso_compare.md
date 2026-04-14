# Weighted LOSO Pilot on Sub5

- Source T trials total: `3260`
- Hard-filter removed: `1212` (37.18%)
- Weighted-downweighted trials: `312` (9.57%)
- Weighted effective sample sum: `3050.0`
- Weighted rule: bottom `10%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                5 |   0.61875  |       0.662577 |           3260 |                   3260 |
| conformer_b2 | filtered   |                5 |   0.603125 |       0.931707 |           2048 |                   2048 |
| conformer_b2 | weighted   |                5 |   0.640625 |       0.677914 |           3260 |                   3050 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              116 |                   20 |          0.4 |      0.94     |
|                1 |       1 |        200 |               18 |                   20 |          0.2 |      0.929    |
|                2 |       0 |        200 |               23 |                   20 |          0.4 |      0.94     |
|                2 |       1 |        200 |              154 |                   20 |          0.2 |      0.92     |
|                3 |       0 |        200 |               46 |                   20 |          0.4 |      0.94     |
|                3 |       1 |        200 |              135 |                   20 |          0.2 |      0.92     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              130 |                   21 |          0.2 |      0.92     |
|                6 |       0 |        200 |               14 |                   20 |          0.4 |      0.949    |
|                6 |       1 |        200 |              120 |                   20 |          0.2 |      0.92     |
|                7 |       0 |        200 |               39 |                   20 |          0.4 |      0.94     |
|                7 |       1 |        200 |              100 |                   20 |          0.2 |      0.92     |
|                8 |       0 |        220 |              157 |                   22 |          0.4 |      0.94     |
|                8 |       1 |        220 |               15 |                   22 |          0.2 |      0.938636 |
|                9 |       0 |        200 |               78 |                   20 |          0.4 |      0.94     |
|                9 |       1 |        200 |               67 |                   20 |          0.2 |      0.92     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac10_conformer/sub5_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac10_conformer/sub5_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac10_conformer/sub5_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed42_frac10_conformer/sub5_weighted_loso_compare.png`