# Weighted LOSO Pilot on Sub9

- Source T trials total: `3280`
- Hard-filter removed: `1220` (37.20%)
- Weighted-downweighted trials: `626` (19.09%)
- Weighted effective sample sum: `2894.3`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                9 |   0.853125 |       0.695122 |           3280 |                 3280   |
| eegnet       | filtered        |                9 |   0.509375 |       0.762136 |           2060 |                 2060   |
| eegnet       | weighted        |                9 |   0.80625  |       0.689024 |           3280 |                 2894.3 |
| eegnet       | random_weighted |                9 |   0.834375 |       0.707317 |           3280 |                 2894.3 |
| conformer_b2 | unfiltered      |                9 |   0.753125 |       0.695122 |           3280 |                 3280   |
| conformer_b2 | filtered        |                9 |   0.79375  |       0.966019 |           2060 |                 2060   |
| conformer_b2 | weighted        |                9 |   0.790625 |       0.664634 |           3280 |                 2894.3 |
| conformer_b2 | random_weighted |                9 |   0.796875 |       0.719512 |           3280 |                 2894.3 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               27 |                   40 |          0.2 |      0.8855   |
|                2 |       0 |        200 |                4 |                   40 |          0.4 |      0.934    |
|                2 |       1 |        200 |              180 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               46 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              135 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                   12 |          0.7 |      0.982857 |
|                4 |       1 |        210 |              124 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               77 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               60 |                   42 |          0.2 |      0.847619 |
|                6 |       0 |        200 |               14 |                   40 |          0.4 |      0.919    |
|                6 |       1 |        200 |              120 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               23 |                   40 |          0.4 |      0.9055   |
|                7 |       1 |        200 |              130 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              166 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               11 |                   44 |          0.2 |      0.919545 |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub9_seed43_randctrl/sub9_weighted_loso_compare.png`