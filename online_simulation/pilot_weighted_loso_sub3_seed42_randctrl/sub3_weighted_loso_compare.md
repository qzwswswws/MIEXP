# Weighted LOSO Pilot on Sub3

- Source T trials total: `3280`
- Hard-filter removed: `1181` (36.01%)
- Weighted-downweighted trials: `615` (18.75%)
- Weighted effective sample sum: `2893.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                3 |   0.534375 |       0.740854 |           3280 |                 3280   |
| eegnet       | filtered        |                3 |   0.5375   |       0.942857 |           2099 |                 2099   |
| eegnet       | weighted        |                3 |   0.55625  |       0.713415 |           3280 |                 2893.8 |
| eegnet       | random_weighted |                3 |   0.525    |       0.713415 |           3280 |                 2893.8 |
| conformer_b2 | unfiltered      |                3 |   0.521875 |       0.655488 |           3280 |                 3280   |
| conformer_b2 | filtered        |                3 |   0.559375 |       0.947619 |           2099 |                 2099   |
| conformer_b2 | weighted        |                3 |   0.559375 |       0.70122  |           3280 |                 2893.8 |
| conformer_b2 | random_weighted |                3 |   0.546875 |       0.652439 |           3280 |                 2893.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              103 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               23 |                   40 |          0.2 |      0.8885   |
|                2 |       0 |        200 |               13 |                   40 |          0.4 |      0.9205   |
|                2 |       1 |        200 |              168 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              134 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |               77 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               59 |                   42 |          0.2 |      0.84381  |
|                6 |       0 |        200 |                5 |                   34 |          0.4 |      0.9415   |
|                6 |       1 |        200 |              134 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               28 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |              116 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              158 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               16 |                   44 |          0.2 |      0.905455 |
|                9 |       0 |        200 |               73 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               74 |                   40 |          0.2 |      0.845    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub3_seed42_randctrl/sub3_weighted_loso_compare.png`