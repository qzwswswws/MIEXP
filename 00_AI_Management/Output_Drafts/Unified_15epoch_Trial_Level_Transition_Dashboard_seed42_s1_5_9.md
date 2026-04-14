# Unified 15-epoch Trial-level Transition Dashboard

All metrics use the unified 15-epoch ConformerB2 protocol and complete target-E evaluation.

- Seed: `42`
- Target subjects: `1,5,9`
- Baseline: `unweighted`
- Variants: `classic_weighted`, `random_weighted`, `pattern_helpful`, `loss_drop_protected`

## Mean Pairwise Metrics vs Unweighted

            variant  n_subjects  mean_accuracy_delta  total_wrong_to_right  total_right_to_wrong  total_net_gain  mean_rescue_rate  mean_harm_rate
   classic_weighted           3            -0.026042                    22                    47             -25          0.096400        0.065113
    random_weighted           3             0.008333                    16                     8               8          0.068785        0.011230
    pattern_helpful           3            -0.025000                    26                    50             -24          0.121102        0.068944
loss_drop_protected           3            -0.014583                    12                    26             -14          0.051459        0.036565

## Per-target Metrics

 target_subject             variant  base_accuracy  variant_accuracy  accuracy_delta  wrong_to_right  right_to_wrong  net_gain  rescue_rate  harm_rate
              1    classic_weighted       0.743750          0.659375       -0.084375               3              30       -27     0.036585   0.126050
              1     random_weighted       0.743750          0.750000        0.006250               7               5         2     0.085366   0.021008
              1     pattern_helpful       0.743750          0.659375       -0.084375               3              30       -27     0.036585   0.126050
              1 loss_drop_protected       0.743750          0.709375       -0.034375               5              16       -11     0.060976   0.067227
              5    classic_weighted       0.706250          0.718750        0.012500              11               7         4     0.117021   0.030973
              5     random_weighted       0.706250          0.715625        0.009375               5               2         3     0.053191   0.008850
              5     pattern_helpful       0.706250          0.715625        0.009375              10               7         3     0.106383   0.030973
              5 loss_drop_protected       0.706250          0.696875       -0.009375               4               7        -3     0.042553   0.030973
              9    classic_weighted       0.815625          0.809375       -0.006250               8              10        -2     0.135593   0.038314
              9     random_weighted       0.815625          0.825000        0.009375               4               1         3     0.067797   0.003831
              9     pattern_helpful       0.815625          0.815625        0.000000              13              13         0     0.220339   0.049808
              9 loss_drop_protected       0.815625          0.815625        0.000000               3               3         0     0.050847   0.011494

## Interpretation

- `wrong_to_right`: the variant rescues a trial that `unweighted` misclassified.
- `right_to_wrong`: the variant harms a trial that `unweighted` classified correctly.
- The heatmap in the figure shows every target-E trial; each column is one target trial.
- No target test trial is filtered, so this is an analysis figure rather than a selective evaluation.

## Artifacts

- Metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_15epoch_trial_transition_metrics_seed42_s1_5_9.csv`
- Long transition CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_15epoch_trial_transition_long_seed42_s1_5_9.csv`
- Figure: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_15epoch_trial_transition_diagnostics_seed42_s1_5_9.png`