# Random Repeats and Regularization Controls

This experiment tests whether random source-trial downweighting is a lucky draw, a stable sample-level regularizer, or replaceable by ordinary regularization.

- Seeds: `42,43,44`
- Target subjects: `1,5,9`
- Random repeats per seed-target: `10`
- Epochs: `15`
- Downweight frac: `0.2`
- Baseline and classic/loss-drop context are read from existing unified 15-epoch runs.

## Aggregate Controls

                   variant  mean_acc  mean_delta_vs_unweighted  std_delta_vs_unweighted  wins_vs_unweighted  ties_vs_unweighted  losses_vs_unweighted
random_repeat_distribution  0.740521                 -0.004965                 0.027334                  44                   5                    41
          classic_weighted  0.730208                 -0.015278                 0.033864                   4                   0                     5
       loss_drop_protected  0.742361                 -0.003125                 0.028106                   3                   1                     5
         weight_decay_1e-3  0.745139                 -0.000347                 0.015482                   4                   0                     5
       label_smoothing_0.1  0.730208                 -0.015278                 0.035430                   3                   0                     6

## Random Repeat Distribution by Seed x Target

 seed  target_subject  unweighted_acc  classic_weighted_acc  random_mean_acc  random_std_acc  random_min_acc  random_max_acc  random_mean_delta_vs_unweighted  random_win_rate_vs_unweighted  random_win_rate_vs_classic  classic_percentile_within_random
   42               1        0.743750              0.659375         0.693750        0.031187        0.646875        0.740625                        -0.050000                            0.0                         0.8                               0.2
   42               5        0.706250              0.718750         0.689375        0.022845        0.656250        0.721875                        -0.016875                            0.4                         0.1                               0.9
   42               9        0.815625              0.809375         0.813125        0.006525        0.800000        0.825000                        -0.002500                            0.3                         0.6                               0.4
   43               1        0.712500              0.665625         0.726250        0.020068        0.703125        0.775000                         0.013750                            0.8                         1.0                               0.0
   43               5        0.706250              0.728125         0.705313        0.031032        0.618750        0.731250                        -0.000938                            0.6                         0.2                               0.8
   43               9        0.806250              0.821875         0.817500        0.007016        0.803125        0.828125                         0.011250                            0.9                         0.3                               0.7
   44               1        0.731250              0.693750         0.723438        0.019428        0.690625        0.759375                        -0.007812                            0.4                         0.9                               0.1
   44               5        0.659375              0.671875         0.674687        0.010593        0.659375        0.687500                         0.015312                            0.8                         0.6                               0.4
   44               9        0.828125              0.803125         0.821250        0.007369        0.812500        0.831250                        -0.006875                            0.2                         1.0                               0.0

## Transition Counts vs Unweighted

                   variant  n_pairs  total_wrong_to_right  total_right_to_wrong  total_net_gain
          classic_weighted        9                    83                   127             -44
       label_smoothing_0.1        9                    48                    92             -44
       loss_drop_protected        9                    64                    73              -9
random_repeat_distribution       90                   632                   775            -143
         weight_decay_1e-3        9                    37                    38              -1

## High-confidence Error

                   variant  mean_hce  std_hce
          classic_weighted  0.129861 0.059991
       label_smoothing_0.1  0.093750 0.055683
       loss_drop_protected  0.105556 0.052216
random_repeat_distribution  0.093750 0.045760
                unweighted  0.091667 0.052501
         weight_decay_1e-3  0.089583 0.048588

## Interpretation Guide

- If `random_repeat_distribution` stays above zero with low variance, random downweighting has a stable regularization effect.
- If `classic_weighted` falls below the random distribution, the current classical probe is not adding useful source-quality information for Conformer.
- If weight decay or label smoothing matches random repeats, the gain may be ordinary regularization rather than sample selection.

## Artifacts

- Summary CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_summary.csv`
- Trial detail CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_trial_detail_long.csv`
- Pivot CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_trial_detail_pivot.csv`
- Random-pair CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_pair_distribution.csv`
- Control summary CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/regularization_control_summary.csv`
- Transition CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_transition_counts.csv`
- HCE CSV: `MI_Algorithm_Workbench/online_simulation/random_repeats_regularization_controls_seed42_43_44_s1_s5_s9/random_repeats_regularization_hce.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/random_repeats_regularization_controls_seed42_43_44_s1_5_9.png`