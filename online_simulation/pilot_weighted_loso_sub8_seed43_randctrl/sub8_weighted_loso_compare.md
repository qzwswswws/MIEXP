# Weighted LOSO Pilot on Sub8

- Source T trials total: `3240`
- Hard-filter removed: `1118` (34.51%)
- Weighted-downweighted trials: `610` (18.83%)
- Weighted effective sample sum: `2833.9`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                8 |   0.796875 |       0.703704 |           3240 |                 3240   |
| eegnet       | filtered        |                8 |   0.753125 |       0.896714 |           2122 |                 2122   |
| eegnet       | weighted        |                8 |   0.815625 |       0.70679  |           3240 |                 2833.9 |
| eegnet       | random_weighted |                8 |   0.79375  |       0.716049 |           3240 |                 2833.9 |
| conformer_b2 | unfiltered      |                8 |   0.665625 |       0.694444 |           3240 |                 3240   |
| conformer_b2 | filtered        |                8 |   0.7875   |       0.943662 |           2122 |                 2122   |
| conformer_b2 | weighted        |                8 |   0.728125 |       0.722222 |           3240 |                 2833.9 |
| conformer_b2 | random_weighted |                8 |   0.753125 |       0.703704 |           3240 |                 2833.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              129 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               14 |                   40 |          0.2 |      0.907    |
|                2 |       0 |        200 |               36 |                   40 |          0.4 |      0.886    |
|                2 |       1 |        200 |              133 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               65 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              113 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                3 |                    4 |          0.4 |      0.99     |
|                4 |       1 |        210 |               92 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |              116 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               31 |                   42 |          0.2 |      0.869048 |
|                6 |       0 |        200 |               45 |                   40 |          0.4 |      0.88     |
|                6 |       1 |        200 |               71 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               43 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               98 |                   40 |          0.2 |      0.84     |
|                9 |       0 |        200 |               94 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               35 |                   40 |          0.2 |      0.8585   |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed43_randctrl/sub8_weighted_loso_compare.png`