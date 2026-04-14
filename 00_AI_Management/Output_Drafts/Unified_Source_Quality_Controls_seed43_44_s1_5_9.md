# Unified Source-quality Control Experiment

All variants use the same ConformerB2 backbone, full target-E evaluation, LOSO source training, and 15-epoch protocol unless noted.

- Seeds: `43,44`
- Target subjects: `1,5,9`
- Epochs: `15`
- Source-CV epochs for protected helpful scoring: `4`
- Downweight frac: `0.2`
- HCE threshold: `0.6`
- Skip pattern-helpful source-CV: `True`

## Mean Accuracy

            variant  mean_acc  std_acc  mean_delta_vs_unweighted
         unweighted  0.740625 0.058630                  0.000000
   classic_weighted  0.730729 0.061408                 -0.009896
    random_weighted  0.751563 0.053908                  0.010937
loss_drop_protected  0.743229 0.046541                  0.002604

## Per Seed x Target Accuracy

 seed  target_subject  unweighted  classic_weighted  random_weighted  loss_drop_protected
   43               1    0.712500          0.665625         0.721875             0.703125
   43               5    0.706250          0.728125         0.731250             0.737500
   43               9    0.806250          0.821875         0.809375             0.809375
   44               1    0.731250          0.693750         0.712500             0.693750
   44               5    0.659375          0.671875         0.693750             0.712500
   44               9    0.828125          0.803125         0.840625             0.803125

## Delta vs Unweighted

 seed  target_subject  unweighted  classic_weighted  random_weighted  loss_drop_protected
   43               1         0.0         -0.046875         0.009375            -0.009375
   43               5         0.0          0.021875         0.025000             0.031250
   43               9         0.0          0.015625         0.003125             0.003125
   44               1         0.0         -0.037500        -0.018750            -0.037500
   44               5         0.0          0.012500         0.034375             0.053125
   44               9         0.0         -0.025000         0.012500            -0.025000

## Trial Transition Counts vs Unweighted

            variant  n_pairs  total_wrong_to_right  total_right_to_wrong  total_net_gain
   classic_weighted        6                    61                    80             -19
    random_weighted        6                    56                    35              21
loss_drop_protected        6                    52                    47               5

## High-confidence Error

            variant  mean_hce  mean_hce_delta_vs_unweighted
         unweighted  0.101042                      0.000000
   classic_weighted  0.133333                      0.032292
    random_weighted  0.098437                     -0.002604
loss_drop_protected  0.113542                      0.012500

## Artifacts

- Summary CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/unified_source_quality_summary_seed43_44_s1_5_9.csv`
- Trial detail CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/unified_source_quality_trial_detail_long_seed43_44_s1_5_9.csv`
- Pivot CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/unified_source_quality_trial_detail_pivot_seed43_44_s1_5_9.csv`
- Transition CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/unified_source_quality_transition_counts_seed43_44_s1_5_9.csv`
- HCE CSV: `MI_Algorithm_Workbench/online_simulation/unified_source_quality_controls_seed43_44_s1_s5_s9_core/unified_source_quality_hce_seed43_44_s1_5_9.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_source_quality_controls_seed43_44_s1_5_9.png`