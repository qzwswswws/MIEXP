# Weighted LOSO Pilot on Sub1

- Source T trials total: `3280`
- Hard-filter removed: `1192` (36.34%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2874.3`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                1 |   0.63125  |       0.685976 |           3280 |                 3280   |
| eegnet       | filtered        |                1 |   0.646875 |       0.851675 |           2088 |                 2088   |
| eegnet       | weighted        |                1 |   0.66875  |       0.682927 |           3280 |                 2874.3 |
| eegnet       | random_weighted |                1 |   0.715625 |       0.698171 |           3280 |                 2874.3 |
| conformer_b2 | unfiltered      |                1 |   0.65     |       0.70122  |           3280 |                 3280   |
| conformer_b2 | filtered        |                1 |   0.571875 |       0.889952 |           2088 |                 2088   |
| conformer_b2 | weighted        |                1 |   0.65625  |       0.70122  |           3280 |                 2874.3 |
| conformer_b2 | random_weighted |                1 |   0.65     |       0.710366 |           3280 |                 2874.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                2 |       0 |        200 |               38 |                   40 |          0.4 |      0.883    |
|                2 |       1 |        200 |              132 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               48 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              131 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              121 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |              100 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               39 |                   42 |          0.2 |      0.85381  |
|                6 |       0 |        200 |               15 |                   38 |          0.4 |      0.9205   |
|                6 |       1 |        200 |              115 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               49 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               92 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              152 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               18 |                   44 |          0.2 |      0.908182 |
|                9 |       0 |        200 |               83 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               59 |                   40 |          0.2 |      0.853    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub1_seed44_randctrl/sub1_weighted_loso_compare.png`