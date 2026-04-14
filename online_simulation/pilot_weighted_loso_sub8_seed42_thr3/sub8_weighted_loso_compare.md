# Weighted LOSO Pilot on Sub8

- Source T trials total: `3240`
- Hard-filter removed: `506` (15.62%)
- Weighted-downweighted trials: `610` (18.83%)
- Weighted effective sample sum: `2833.9`
- Weighted rule: bottom `20%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| eegnet       | unfiltered |                8 |   0.75625  |       0.716049 |           3240 |                 3240   |
| eegnet       | filtered   |                8 |   0.828125 |       0.781022 |           2734 |                 2734   |
| eegnet       | weighted   |                8 |   0.775    |       0.712963 |           3240 |                 2833.9 |
| conformer_b2 | unfiltered |                8 |   0.70625  |       0.703704 |           3240 |                 3240   |
| conformer_b2 | filtered   |                8 |   0.746875 |       0.766423 |           2734 |                 2734   |
| conformer_b2 | weighted   |                8 |   0.725    |       0.697531 |           3240 |                 2833.9 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                1 |       1 |        200 |               12 |                   40 |          0.2 |      0.907    |
|                2 |       0 |        200 |                0 |                   40 |          0.4 |      0.886    |
|                2 |       1 |        200 |              103 |                   40 |          0.2 |      0.84     |
|                3 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                3 |       1 |        200 |              111 |                   40 |          0.2 |      0.84     |
|                4 |       0 |        210 |                0 |                    4 |          0.4 |      0.99     |
|                4 |       1 |        210 |               85 |                   42 |          0.2 |      0.84     |
|                5 |       0 |        210 |                0 |                   42 |          0.4 |      0.88     |
|                5 |       1 |        210 |               28 |                   42 |          0.2 |      0.869048 |
|                6 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                6 |       1 |        200 |               67 |                   40 |          0.2 |      0.84     |
|                7 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                7 |       1 |        200 |               71 |                   40 |          0.2 |      0.84     |
|                9 |       0 |        200 |                0 |                   40 |          0.4 |      0.88     |
|                9 |       1 |        200 |               29 |                   40 |          0.2 |      0.8585   |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_thr3/sub8_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_thr3/sub8_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_thr3/sub8_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub8_seed42_thr3/sub8_weighted_loso_compare.png`