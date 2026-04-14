# Weighted LOSO Pilot on Sub7

- Source T trials total: `3280`
- Hard-filter removed: `1205` (36.74%)
- Weighted-downweighted trials: `864` (26.34%)
- Weighted effective sample sum: `2735.7`
- Weighted rule: bottom `30%` within each subject×class get weights by wrong-count map `{0: 1.0, 1: 0.7, 2: 0.4, 3: 0.2}`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |   effective_weight_sum |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|-----------------------:|
| conformer_b2 | unfiltered |                7 |    0.73125 |       0.667683 |           3280 |                 3280   |
| conformer_b2 | filtered   |                7 |    0.6625  |       0.903846 |           2075 |                 2075   |
| conformer_b2 | weighted   |                7 |    0.6875  |       0.698171 |           3280 |                 2735.7 |

## Group summary

|   scored_subject |   label |   n_trials |   hard_bad_count |   downweighted_count |   min_weight |   mean_weight |
|-----------------:|--------:|-----------:|-----------------:|---------------------:|-------------:|--------------:|
|                1 |       0 |        200 |              113 |                   60 |          0.4 |      0.82     |
|                1 |       1 |        200 |               20 |                   60 |          0.2 |      0.866    |
|                2 |       0 |        200 |               23 |                   41 |          0.4 |      0.904    |
|                2 |       1 |        200 |              156 |                   60 |          0.2 |      0.76     |
|                3 |       0 |        200 |               44 |                   56 |          0.4 |      0.85     |
|                3 |       1 |        200 |              139 |                   60 |          0.2 |      0.76     |
|                4 |       0 |        210 |                0 |                    3 |          0.7 |      0.995714 |
|                4 |       1 |        210 |              127 |                   63 |          0.2 |      0.76     |
|                5 |       0 |        210 |               83 |                   63 |          0.4 |      0.82     |
|                5 |       1 |        210 |               50 |                   63 |          0.2 |      0.800476 |
|                6 |       0 |        200 |               10 |                   23 |          0.4 |      0.9505   |
|                6 |       1 |        200 |              127 |                   60 |          0.2 |      0.76     |
|                8 |       0 |        220 |              149 |                   66 |          0.4 |      0.82     |
|                8 |       1 |        220 |               22 |                   66 |          0.2 |      0.868182 |
|                9 |       0 |        200 |               75 |                   60 |          0.4 |      0.82     |
|                9 |       1 |        200 |               67 |                   60 |          0.2 |      0.786    |

- Raw score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac30_conformer/sub7_source_trial_scores.csv`
- Weighted score CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac30_conformer/sub7_weighted_trial_scores.csv`
- Result CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac30_conformer/sub7_weighted_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_weighted_loso_sub7_seed42_frac30_conformer/sub7_weighted_loso_compare.png`