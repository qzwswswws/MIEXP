# Weighted LOSO Pilot on Sub5

- Source T trials total: `3260`
- Hard-filter removed: `1212` (37.18%)
- Weighted-downweighted trials: `617` (18.93%)
- Weighted effective sample sum: `2868.8`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                5 |   0.6      |       0.687117 |           3260 |                 3260   |
| eegnet       | filtered   |                5 |   0.509375 |       0.873171 |           2048 |                 2048   |
| eegnet       | weighted   |                5 |   0.69375  |       0.730061 |           3260 |                 2868.8 |
| conformer_b2 | unfiltered |                5 |   0.615625 |       0.693252 |           3260 |                 3260   |
| conformer_b2 | filtered   |                5 |   0.653125 |       0.956098 |           2048 |                 2048   |
| conformer_b2 | weighted   |                5 |   0.675    |       0.714724 |           3260 |                 2868.8 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              116 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               18 |                   40 |          0.2 |      0.899    |
|                2 |       0 |        200 |               23 |                   40 |          0.4 |      0.9055   |
|                2 |       1 |        200 |              154 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |               46 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              135 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    7 |          0.7 |      0.99     |
|                4 |       1 |        210 |              130 |                   42 |          0.2 |      0.84     |
|                6 |       0 |        200 |               14 |                   40 |          0.4 |      0.919    |
|                6 |       1 |        200 |              120 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |               39 |                   40 |          0.4 |      0.8815   |
|                7 |       1 |        200 |              100 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |              157 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               15 |                   44 |          0.2 |      0.908636 |
|                9 |       0 |        200 |               78 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               67 |                   40 |          0.2 |      0.85     |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed44/sub5_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed44/sub5_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed44/sub5_weighted_loso_compare.csv`
- Trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed44/sub5_weighted_loso_trial_detail.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub5_seed44/sub5_weighted_loso_compare.png`