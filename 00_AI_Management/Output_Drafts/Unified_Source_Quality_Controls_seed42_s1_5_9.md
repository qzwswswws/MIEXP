# Unified Source-quality Control Experiment

All variants use the same ConformerB2 backbone, full target-E evaluation, LOSO source training, and 15-epoch protocol unless noted.

- Seeds: `42`
- Target subjects: `1,5,9`
- Epochs: `15`
- Source-CV epochs for protected helpful scoring: `4`
- Downweight frac: `0.2`
- HCE threshold: `0.6`

## Mean Accuracy

            variant  mean_acc  std_acc  mean_delta_vs_unweighted
         unweighted  0.755208 0.045381                  0.000000
   classic_weighted  0.729167 0.061679                 -0.026042
    random_weighted  0.763542 0.045667                  0.008333
    pattern_helpful  0.730208 0.064617                 -0.025000
loss_drop_protected  0.740625 0.053278                 -0.014583

## Per Seed x Target Accuracy

 seed  target_subject  unweighted  classic_weighted  random_weighted  pattern_helpful  loss_drop_protected
   42               1    0.743750          0.659375         0.750000         0.659375             0.709375
   42               5    0.706250          0.718750         0.715625         0.715625             0.696875
   42               9    0.815625          0.809375         0.825000         0.815625             0.815625

## Delta vs Unweighted

 seed  target_subject  unweighted  classic_weighted  random_weighted  pattern_helpful  loss_drop_protected
   42               1         0.0         -0.084375         0.006250        -0.084375            -0.034375
   42               5         0.0          0.012500         0.009375         0.009375            -0.009375
   42               9         0.0         -0.006250         0.009375         0.000000             0.000000

## Trial Transition Counts vs Unweighted

            variant  n_pairs  total_wrong_to_right  total_right_to_wrong  total_net_gain
   classic_weighted        3                    22                    47             -25
    random_weighted        3                    16                     8               8
    pattern_helpful        3                    26                    50             -24
loss_drop_protected        3                    12                    26             -14

## High-confidence Error

            variant  mean_hce  mean_hce_delta_vs_unweighted
         unweighted  0.072917                      0.000000
   classic_weighted  0.122917                      0.050000
    random_weighted  0.061458                     -0.011458
    pattern_helpful  0.127083                      0.054167
loss_drop_protected  0.089583                      0.016667

## Artifacts

- Summary CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_summary_seed42_s1_5_9.csv`
- Trial detail CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_trial_detail_long_seed42_s1_5_9.csv`
- Pivot CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_trial_detail_pivot_seed42_s1_5_9.csv`
- Transition CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_transition_counts_seed42_s1_5_9.csv`
- HCE CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed42_s1_s5_s9/unified_source_quality_hce_seed42_s1_5_9.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_source_quality_controls_seed42_s1_5_9.png`