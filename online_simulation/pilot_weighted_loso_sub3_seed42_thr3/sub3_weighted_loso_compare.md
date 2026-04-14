# Weighted LOSO Pilot on Sub3

- Source T trials total: `3280`
- Hard-filter removed: `499` (15.21%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2893.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                3 |   0.534375 |       0.740854 |           3280 |                 3280   |
| eegnet       | filtered   |                3 |   0.5125   |       0.767025 |           2781 |                 2781   |
| eegnet       | weighted   |                3 |   0.553125 |       0.719512 |           3280 |                 2893.8 |
| conformer_b2 | unfiltered |                3 |   0.590625 |       0.70122  |           3280 |                 3280   |
| conformer_b2 | filtered   |                3 |   0.59375  |       0.781362 |           2781 |                 2781   |
| conformer_b2 | weighted   |                3 |   0.521875 |       0.695122 |           3280 |                 2893.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               17 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.9205   |
|                2 |       1 |        200 |              118 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |               94 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               38 |                   42 |          0.2 |      0.84381  |
|                6 |       0 |        200 |                0 |                   34 |          0.4 |      0.9415   |
|                6 |       1 |        200 |               89 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |               94 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               14 |                   44 |          0.2 |      0.905455 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               35 |                   40 |          0.2 |      0.845    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_thr3/sub3_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_thr3/sub3_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_thr3/sub3_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_thr3/sub3_weighted_loso_compare.png`