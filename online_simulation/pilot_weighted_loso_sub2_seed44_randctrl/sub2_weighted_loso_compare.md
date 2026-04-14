# Weighted LOSO Pilot on Sub2

- Source T trials total: `3280`
- Hard-filter removed: `1162` (35.43%)
- Weighted-downweighted trials: `601` (18.32%)
- Weighted effective sample sum: `2887.1`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                2 |   0.589286 |       0.707317 |           3280 |                 3280   |
| eegnet       | filtered        |                2 |   0.503571 |       0.900943 |           2118 |                 2118   |
| eegnet       | weighted        |                2 |   0.614286 |       0.722561 |           3280 |                 2887.1 |
| eegnet       | random_weighted |                2 |   0.603571 |       0.734756 |           3280 |                 2887.1 |
| conformer_b2 | unfiltered      |                2 |   0.557143 |       0.710366 |           3280 |                 3280   |
| conformer_b2 | filtered        |                2 |   0.532143 |       0.929245 |           2118 |                 2118   |
| conformer_b2 | weighted        |                2 |   0.560714 |       0.740854 |           3280 |                 2887.1 |
| conformer_b2 | random_weighted |                2 |   0.575    |       0.713415 |           3280 |                 2887.1 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              106 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               22 |                   40 |          0.2 |      0.893    |
|                3 |       0 |        200 |               44 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              138 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              125 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               83 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               58 |                   42 |          0.2 |      0.842857 |
|                6 |       0 |        200 |               10 |                   24 |          0.4 |      0.949    |
|                6 |       1 |        200 |              124 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               35 |                   40 |          0.4 |      0.8875   |
|                7 |       1 |        200 |              101 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              153 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               17 |                   44 |          0.2 |      0.905909 |
|                9 |       0 |        200 |               74 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               72 |                   40 |          0.2 |      0.845    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub2_seed44_randctrl/sub2_weighted_loso_compare.png`