# Weighted LOSO Pilot on Sub6

- Source T trials total: `3280`
- Hard-filter removed: `521` (15.88%)
- Weighted-downweighted trials: `623` (18.99%)
- Weighted effective sample sum: `2882.5`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                6 |   0.853125 |       0.710366 |           3280 |                 3280   |
| eegnet       | filtered   |                6 |   0.81875  |       0.757246 |           2759 |                 2759   |
| eegnet       | weighted   |                6 |   0.878125 |       0.685976 |           3280 |                 2882.5 |
| conformer_b2 | unfiltered |                6 |   0.8      |       0.670732 |           3280 |                 3280   |
| conformer_b2 | filtered   |                6 |   0.75625  |       0.775362 |           2759 |                 2759   |
| conformer_b2 | weighted   |                6 |   0.8      |       0.698171 |           3280 |                 2882.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               17 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.9235   |
|                2 |       1 |        200 |              116 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              124 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    9 |          0.7 |      0.987143 |
|                4 |       1 |        210 |               85 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               37 |                   42 |          0.2 |      0.844762 |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |               94 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               12 |                   44 |          0.2 |      0.91     |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               36 |                   40 |          0.2 |      0.844    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_thr3/sub6_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_thr3/sub6_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_thr3/sub6_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed42_thr3/sub6_weighted_loso_compare.png`