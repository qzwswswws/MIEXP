# Weighted LOSO Pilot on Sub4

- Source T trials total: `3260`
- Hard-filter removed: `1273` (39.05%)
- Weighted-downweighted trials: `640` (19.63%)
- Weighted effective sample sum: `2854.4`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`
- Random-weighted control: `enabled`

## Model comparison

| model        | setting         |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:----------------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered      |                4 |   0.871875 |       0.653374 |           3260 |                 3260   |
| eegnet       | filtered        |                4 |   0.784375 |       0.788945 |           1987 |                 1987   |
| eegnet       | weighted        |                4 |   0.865625 |       0.699387 |           3260 |                 2854.4 |
| eegnet       | random_weighted |                4 |   0.865625 |       0.674847 |           3260 |                 2854.4 |
| conformer_b2 | unfiltered      |                4 |   0.865625 |       0.693252 |           3260 |                 3260   |
| conformer_b2 | filtered        |                4 |   0.909375 |       0.914573 |           1987 |                 1987   |
| conformer_b2 | weighted        |                4 |   0.915625 |       0.668712 |           3260 |                 2854.4 |
| conformer_b2 | random_weighted |                4 |   0.878125 |       0.674847 |           3260 |                 2854.4 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |               95 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               31 |                   40 |          0.2 |      0.8725   |
|                2 |       0 |        200 |                4 |                   37 |          0.4 |      0.9385   |
|                2 |       1 |        200 |              178 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               35 |                   40 |          0.4 |      0.8875   |
|                3 |       1 |        200 |              152 |                   40 |          0.2 |      0.84     |
|                5 |       0 |        210 |               50 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               80 |                   42 |          0.2 |      0.84     |
|                6 |       0 |        200 |                3 |                   31 |          0.4 |      0.949    |
|                6 |       1 |        200 |              176 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               28 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |              124 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              149 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               23 |                   44 |          0.2 |      0.894091 |
|                9 |       0 |        200 |               65 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               80 |                   40 |          0.2 |      0.849    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_weighted_trial_scores.csv`
- Random weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_random_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed44_randctrl/sub4_weighted_loso_compare.png`