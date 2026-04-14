# Unified Core Seed Stability

This report combines the common four variants across seed42, seed43, and seed44.

- Targets: `S1,S5,S9`
- Seeds: `42,43,44`
- Protocol: `ConformerB2`, LOSO source training, full target-E evaluation, 15 epochs
- Included variants: `unweighted`, `classic_weighted`, `random_weighted`, `loss_drop_protected`
- Note: `pattern_helpful` is excluded here because seed43/44 source-CV triggered CUDA CUBLAS failures; it should be rerun separately if needed.

## Mean Accuracy

            variant     mean      std      min      max
         unweighted 0.745486 0.058340 0.659375 0.828125
   classic_weighted 0.730208 0.065233 0.659375 0.821875
    random_weighted 0.755556 0.054749 0.693750 0.840625
loss_drop_protected 0.742361 0.051872 0.693750 0.815625

## Mean Delta vs Unweighted

            variant      mean      std       min      max
         unweighted  0.000000 0.000000  0.000000 0.000000
   classic_weighted -0.015278 0.035919 -0.084375 0.021875
    random_weighted  0.010069 0.014639 -0.018750 0.034375
loss_drop_protected -0.003125 0.029811 -0.037500 0.053125

## Win Counts vs Unweighted

            variant  win_vs_unweighted  tie_vs_unweighted  loss_vs_unweighted
   classic_weighted                  4                  0                   5
    random_weighted                  8                  0                   1
loss_drop_protected                  3                  1                   5

## Per Seed x Target Accuracy

 seed  target_subject  unweighted  classic_weighted  random_weighted  loss_drop_protected
   42               1    0.743750          0.659375         0.750000             0.709375
   42               5    0.706250          0.718750         0.715625             0.696875
   42               9    0.815625          0.809375         0.825000             0.815625
   43               1    0.712500          0.665625         0.721875             0.703125
   43               5    0.706250          0.728125         0.731250             0.737500
   43               9    0.806250          0.821875         0.809375             0.809375
   44               1    0.731250          0.693750         0.712500             0.693750
   44               5    0.659375          0.671875         0.693750             0.712500
   44               9    0.828125          0.803125         0.840625             0.803125

## Per Seed x Target Delta

 seed  target_subject  unweighted  classic_weighted  random_weighted  loss_drop_protected
   42               1         0.0         -0.084375         0.006250            -0.034375
   42               5         0.0          0.012500         0.009375            -0.009375
   42               9         0.0         -0.006250         0.009375             0.000000
   43               1         0.0         -0.046875         0.009375            -0.009375
   43               5         0.0          0.021875         0.025000             0.031250
   43               9         0.0          0.015625         0.003125             0.003125
   44               1         0.0         -0.037500        -0.018750            -0.037500
   44               5         0.0          0.012500         0.034375             0.053125
   44               9         0.0         -0.025000         0.012500            -0.025000

## Transition Counts vs Unweighted

            variant  n_pairs  total_wrong_to_right  total_right_to_wrong  total_net_gain
   classic_weighted        9                    83                   127             -44
    random_weighted        9                    72                    43              29
loss_drop_protected        9                    64                    73              -9

## High-confidence Error

            variant  mean_hce  std_hce  mean_hce_delta_vs_unweighted
         unweighted  0.091667 0.052501                      0.000000
   classic_weighted  0.129861 0.059991                      0.038194
    random_weighted  0.086111 0.050706                     -0.005556
loss_drop_protected  0.105556 0.052216                      0.013889

## Preliminary Interpretation

- `random_weighted` is the most stable positive control in this run: it beats `unweighted` in 8 of 9 seed-target pairs and has mean delta around +1.0 percentage point.
- `classic_weighted` is not stable: it wins in 4 pairs and loses in 5, with mean delta around -1.5 percentage points.
- `loss_drop_protected` is safer than `classic_weighted` in some targets but remains near neutral overall.
- The next decisive check is multiple random resampling under the same downweight ratio, because the current `random_weighted` still uses one random draw per seed.

## Artifacts

- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/unified_core_summary_seed42_43_44_s1_5_9.csv`
- Accuracy pivot CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/unified_core_accuracy_pivot_seed42_43_44_s1_5_9.csv`
- Delta CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/unified_core_delta_vs_unweighted_seed42_43_44_s1_5_9.csv`
- Transition CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/unified_core_transition_counts_seed42_43_44_s1_5_9.csv`
- HCE CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/unified_source_quality_core_seed42_43_44_s1_s5_s9/unified_core_hce_seed42_43_44_s1_5_9.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/unified_core_seed_stability_seed42_43_44_s1_5_9.png`