# Weighted LOSO Pilot on Sub4

- Source T trials total: `3260`
- Hard-filter removed: `560` (17.18%)
- Weighted-downweighted trials: `640` (19.63%)
- Weighted effective sample sum: `2854.4`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                4 |   0.859375 |       0.677914 |           3260 |                 3260   |
| eegnet       | filtered   |                4 |   0.71875  |       0.692593 |           2700 |                 2700   |
| eegnet       | weighted   |                4 |   0.79375  |       0.665644 |           3260 |                 2854.4 |
| conformer_b2 | unfiltered |                4 |   0.890625 |       0.625767 |           3260 |                 3260   |
| conformer_b2 | filtered   |                4 |   0.871875 |       0.766667 |           2700 |                 2700   |
| conformer_b2 | weighted   |                4 |   0.85     |       0.671779 |           3260 |                 2854.4 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               21 |                   40 |          0.2 |      0.8725   |
|                2 |       0 |        200 |                0 |                   37 |          0.4 |      0.9385   |
|                2 |       1 |        200 |              137 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.8875   |
|                3 |       1 |        200 |              130 |                   40 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               51 |                   42 |          0.2 |      0.84     |
|                6 |       0 |        200 |                0 |                   31 |          0.4 |      0.949    |
|                6 |       1 |        200 |               93 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.898    |
|                7 |       1 |        200 |               81 |                   40 |          0.2 |      0.84     |
|                8 |       0 |        220 |                0 |                   44 |          0.4 |      0.88     |
|                8 |       1 |        220 |               16 |                   44 |          0.2 |      0.894091 |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               31 |                   40 |          0.2 |      0.849    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_thr3/sub4_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_thr3/sub4_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_thr3/sub4_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub4_seed42_thr3/sub4_weighted_loso_compare.png`