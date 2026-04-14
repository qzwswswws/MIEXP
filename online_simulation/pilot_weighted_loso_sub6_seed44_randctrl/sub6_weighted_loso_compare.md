# Weighted LOSO Pilot on Sub6

- Source T trials total: `3280`
- Hard-filter removed: `1233` (37.59%)
- Weighted-downweighted trials: `623` (18.99%)
- Weighted effective sample sum: `2882.5`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                6 |   0.821875 |       0.716463 |           3280 |                 3280   |
| eegnet       | filtered        |                6 |   0.825    |       0.912195 |           2047 |                 2047   |
| eegnet       | weighted        |                6 |   0.85625  |       0.722561 |           3280 |                 2882.5 |
| eegnet       | random_weighted |                6 |   0.865625 |       0.722561 |           3280 |                 2882.5 |
| conformer_b2 | unfiltered      |                6 |   0.825    |       0.685976 |           3280 |                 3280   |
| conformer_b2 | filtered        |                6 |   0.8375   |       0.946341 |           2047 |                 2047   |
| conformer_b2 | weighted        |                6 |   0.73125  |       0.70122  |           3280 |                 2882.5 |
| conformer_b2 | random_weighted |                6 |   0.8375   |       0.692073 |           3280 |                 2882.5 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              101 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               23 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |               11 |                   40 |          0.4 |      0.9235   |
|                2 |       1 |        200 |              172 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               40 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              146 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    9 |          0.7 |      0.987143 |
|                4 |       1 |        210 |              136 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               77 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               58 |                   42 |          0.2 |      0.844762 |
|                7 |       0 |        200 |               28 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |              120 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              160 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               14 |                   44 |          0.2 |      0.91     |
|                9 |       0 |        200 |               72 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               75 |                   40 |          0.2 |      0.844    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub6_seed44_randctrl/sub6_weighted_loso_compare.png`