# Weighted LOSO Pilot on Sub2

- Source T trials total: `3280`
- Hard-filter removed: `521` (15.88%)
- Weighted-downweighted trials: `601` (18.32%)
- Weighted effective sample sum: `2887.1`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                2 |   0.617857 |       0.743902 |           3280 |                 3280   |
| eegnet       | filtered   |                2 |   0.514286 |       0.797101 |           2759 |                 2759   |
| eegnet       | weighted   |                2 |   0.560714 |       0.704268 |           3280 |                 2887.1 |
| conformer_b2 | unfiltered |                2 |   0.6      |       0.704268 |           3280 |                 3280   |
| conformer_b2 | filtered   |                2 |   0.6      |       0.804348 |           2759 |                 2759   |
| conformer_b2 | weighted   |                2 |   0.589286 |       0.704268 |           3280 |                 2887.1 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.893    |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              129 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              100 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               39 |                   42 |          0.2 |      0.842857 |
|                6 |       0 |        200 |                0 |                   24 |          0.4 |      0.949    |
|                6 |       1 |        200 |               99 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.8875   |
|                7 |       1 |        200 |               93 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               12 |                   44 |          0.2 |      0.905909 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               35 |                   40 |          0.2 |      0.845    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_thr3/sub2_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_thr3/sub2_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_thr3/sub2_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed42_thr3/sub2_weighted_loso_compare.png`