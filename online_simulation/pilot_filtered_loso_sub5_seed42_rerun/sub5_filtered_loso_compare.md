# Pilot Filtered LOSO on Sub5

- Source T trials before filtering: `3260`
- Source T trials after filtering: `2048`
- Removed trials: `1212` (37.18%)
- Bad-trial rule: classical consensus wrong count `>= 2`

## Model comparison

| model        | setting    |   target_subject |   test_acc |   best_val_acc |   train_trials |
|:-------------|:-----------|-----------------:|-----------:|---------------:|---------------:|
| eegnet       | unfiltered |                5 |   0.65625  |       0.705521 |           3260 |
| eegnet       | filtered   |                5 |   0.540625 |       0.814634 |           2048 |
| conformer_b2 | unfiltered |                5 |   0.615625 |       0.687117 |           3260 |
| conformer_b2 | filtered   |                5 |   0.646875 |       0.936585 |           2048 |

## Source trial score summary

|   scored_subject |   label |   n_trials |   n_bad |   bad_rate |   mean_quality |
|-----------------:|--------:|-----------:|--------:|-----------:|---------------:|
|                1 |       0 |        200 |     116 |  0.58      |       0.552212 |
|                1 |       1 |        200 |      18 |  0.09      |       0.597871 |
|                2 |       0 |        200 |      23 |  0.115     |       0.764431 |
|                2 |       1 |        200 |     154 |  0.77      |       0.308652 |
|                3 |       0 |        200 |      46 |  0.23      |       0.727478 |
|                3 |       1 |        200 |     135 |  0.675     |       0.308272 |
|                4 |       0 |        210 |       0 |  0         |       0.877194 |
|                4 |       1 |        210 |     130 |  0.619048  |       0.334632 |
|                6 |       0 |        200 |      14 |  0.07      |       0.799818 |
|                6 |       1 |        200 |     120 |  0.6       |       0.371265 |
|                7 |       0 |        200 |      39 |  0.195     |       0.74669  |
|                7 |       1 |        200 |     100 |  0.5       |       0.39056  |
|                8 |       0 |        220 |     157 |  0.713636  |       0.489852 |
|                8 |       1 |        220 |      15 |  0.0681818 |       0.606284 |
|                9 |       0 |        200 |      78 |  0.39      |       0.633758 |
|                9 |       1 |        200 |      67 |  0.335     |       0.504659 |

- Trial scores: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_filtered_loso_sub5_seed42_rerun/sub5_source_trial_scores.csv`
- Model results: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_filtered_loso_sub5_seed42_rerun/sub5_filtered_loso_compare.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/pilot_filtered_loso_sub5_seed42_rerun/sub5_filtered_loso_compare.png`