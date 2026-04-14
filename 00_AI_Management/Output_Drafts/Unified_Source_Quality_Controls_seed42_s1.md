# Unified Source-quality Control Experiment

All variants use the same ConformerB2 backbone, full target-E evaluation, LOSO source training, and 15-epoch protocol unless noted.

- Seeds: `42`
- Target subjects: `1`
- Epochs: `1`
- Source-CV epochs for protected helpful scoring: `1`
- Downweight frac: `0.2`
- HCE threshold: `0.6`

## Mean Accuracy

            variant  mean_acc  std_acc  mean_delta_vs_unweighted
         unweighted  0.528125      0.0                  0.000000
   classic_weighted  0.546875      0.0                  0.018750
    random_weighted  0.537500      0.0                  0.009375
    pattern_helpful  0.546875      0.0                  0.018750
loss_drop_protected  0.528125      0.0                  0.000000

## Per Seed x Target Accuracy

 seed  target_subject  unweighted  classic_weighted  random_weighted  pattern_helpful  loss_drop_protected
   42               1    0.528125          0.546875           0.5375         0.546875             0.528125

## Delta vs Unweighted

 seed  target_subject  unweighted  classic_weighted  random_weighted  pattern_helpful  loss_drop_protected
   42               1         0.0           0.01875         0.009375          0.01875                  0.0

## Trial Transition Counts vs Unweighted

            variant  n_pairs  total_wrong_to_right  total_right_to_wrong  total_net_gain
   classic_weighted        1                    11                     5               6
    random_weighted        1                     7                     4               3
    pattern_helpful        1                    11                     5               6
loss_drop_protected        1                     0                     0               0

## High-confidence Error

            variant  mean_hce  mean_hce_delta_vs_unweighted
         unweighted      0.00                          0.00
   classic_weighted      0.05                          0.05
    random_weighted      0.00                          0.00
    pattern_helpful      0.05                          0.05
loss_drop_protected      0.00                          0.00

## Artifacts

- Summary CSV: `MI_Algorithm_Workbench/online_simulation/_smoke_unified_source_quality_controls_base2/unified_source_quality_summary_seed42_s1.csv`
- Trial detail CSV: `MI_Algorithm_Workbench/online_simulation/_smoke_unified_source_quality_controls_base2/unified_source_quality_trial_detail_long_seed42_s1.csv`
- Pivot CSV: `MI_Algorithm_Workbench/online_simulation/_smoke_unified_source_quality_controls_base2/unified_source_quality_trial_detail_pivot_seed42_s1.csv`
- Transition CSV: `MI_Algorithm_Workbench/online_simulation/_smoke_unified_source_quality_controls_base2/unified_source_quality_transition_counts_seed42_s1.csv`
- HCE CSV: `MI_Algorithm_Workbench/online_simulation/_smoke_unified_source_quality_controls_base2/unified_source_quality_hce_seed42_s1.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_source_quality_controls_seed42_s1.png`