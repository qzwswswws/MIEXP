# Weighted LOSO Pilot on Sub7

- Source T trials total: `3280`
- Hard-filter removed: `1205` (36.74%)
- Weighted-downweighted trials: `600` (18.29%)
- Weighted effective sample sum: `2889.9`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                7 |   0.721875 |       0.716463 |           3280 |                 3280   |
| eegnet       | filtered        |                7 |   0.540625 |       0.899038 |           2075 |                 2075   |
| eegnet       | weighted        |                7 |   0.6      |       0.682927 |           3280 |                 2889.9 |
| eegnet       | random_weighted |                7 |   0.653125 |       0.722561 |           3280 |                 2889.9 |
| conformer_b2 | unfiltered      |                7 |   0.709375 |       0.704268 |           3280 |                 3280   |
| conformer_b2 | filtered        |                7 |   0.6875   |       0.889423 |           2075 |                 2075   |
| conformer_b2 | weighted        |                7 |   0.640625 |       0.70122  |           3280 |                 2889.9 |
| conformer_b2 | random_weighted |                7 |   0.7125   |       0.698171 |           3280 |                 2889.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              113 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               20 |                   40 |          0.2 |      0.896    |
|                2 |       0 |        200 |               23 |                   40 |          0.4 |      0.9055   |
|                2 |       1 |        200 |              156 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               44 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              139 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              127 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               83 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               50 |                   42 |          0.2 |      0.841905 |
|                6 |       0 |        200 |               10 |                   23 |          0.4 |      0.9505   |
|                6 |       1 |        200 |              127 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              149 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               22 |                   44 |          0.2 |      0.898182 |
|                9 |       0 |        200 |               75 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               67 |                   40 |          0.2 |      0.846    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_randctrl/sub7_weighted_loso_compare.png`