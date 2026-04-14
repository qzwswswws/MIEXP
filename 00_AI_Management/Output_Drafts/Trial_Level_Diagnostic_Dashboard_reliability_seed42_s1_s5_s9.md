# Trial-level Diagnostic Dashboard

All primary metrics are computed on complete target-E test streams. No target trial is removed from evaluation.

- Seed: `42`
- High-confidence error margin threshold: `0.6`

## Absolute Metrics

        experiment        model             variant  n_subjects  mean_accuracy  mean_high_conf_error_rate  mean_nll  mean_brier  mean_ece
classic_probe_loso conformer_b2            filtered           3       0.668750                   0.282292  1.284275    0.292602  0.283632
classic_probe_loso conformer_b2          unfiltered           3       0.678125                   0.126042  0.626440    0.215556  0.145108
classic_probe_loso conformer_b2            weighted           3       0.709375                   0.127083  0.604263    0.202168  0.125000
classic_probe_loso       eegnet            filtered           3       0.604167                   0.075000  0.654741    0.234389  0.175384
classic_probe_loso       eegnet          unfiltered           3       0.746875                   0.000000  0.608337    0.208826  0.172437
classic_probe_loso       eegnet            weighted           3       0.740625                   0.000000  0.591502    0.201890  0.154036
   protected_keep1 conformer_b2    classic_weighted           3       0.735417                   0.137500  0.605070    0.194731  0.129144
   protected_keep1 conformer_b2     pattern_helpful           3       0.744792                   0.119792  0.551574    0.182494  0.110098
   protected_keep1 conformer_b2          unweighted           3       0.744792                   0.112500  0.539216    0.177901  0.096512
        self_paced conformer_b2    classic_weighted           3       0.729167                   0.122917  0.565791    0.185778  0.115560
        self_paced conformer_b2 loss_drop_protected           3       0.740625                   0.089583  0.551936    0.181008  0.102935
        self_paced conformer_b2          self_paced           3       0.738542                   0.135417  0.589973    0.190234  0.131199
        self_paced conformer_b2          unweighted           3       0.755208                   0.072917  0.515649    0.170541  0.088502

## Pairwise Metrics vs Baseline

        experiment        model             variant  n_subjects  mean_accuracy_delta  mean_net_gain  total_wrong_to_right  total_right_to_wrong  mean_rescue_rate  mean_harm_rate  mean_high_conf_error_delta  mean_nll_delta  mean_brier_delta
classic_probe_loso conformer_b2            filtered           3        -9.375000e-03      -3.000000                   129                   138          0.407456        0.217951                    0.156250        0.657835          0.077046
classic_probe_loso conformer_b2            weighted           3         3.125000e-02      10.000000                    87                    57          0.268399        0.088602                    0.001042       -0.022177         -0.013388
classic_probe_loso       eegnet            filtered           3        -1.427083e-01     -45.666667                    98                   235          0.361765        0.338184                    0.075000        0.046404          0.025563
classic_probe_loso       eegnet            weighted           3        -6.250000e-03      -2.000000                    59                    65          0.236104        0.091934                    0.000000       -0.016836         -0.006935
   protected_keep1 conformer_b2    classic_weighted           3        -9.375000e-03      -3.000000                    63                    72          0.257203        0.101310                    0.025000        0.065854          0.016830
   protected_keep1 conformer_b2     pattern_helpful           3         3.700743e-17       0.000000                    56                    56          0.235191        0.078776                    0.007292        0.012358          0.004594
        self_paced conformer_b2    classic_weighted           3        -2.604167e-02      -8.333333                    22                    47          0.096400        0.065113                    0.050000        0.050142          0.015237
        self_paced conformer_b2 loss_drop_protected           3        -1.458333e-02      -4.666667                    12                    26          0.051459        0.036565                    0.016667        0.036287          0.010467
        self_paced conformer_b2          self_paced           3        -1.666667e-02      -5.333333                    16                    32          0.070397        0.044179                    0.062500        0.074324          0.019693

## Interpretation Guide

- `wrong_to_right`: trials rescued by a variant relative to its unfiltered/unweighted baseline.
- `right_to_wrong`: trials harmed by a variant relative to its baseline.
- `net_gain`: `wrong_to_right - right_to_wrong`; equal to accuracy delta times trial count.
- `harm_rate`: proportion of baseline-correct trials turned wrong.
- `rescue_rate`: proportion of baseline-wrong trials turned correct.
- `high_conf_error_rate`: wrong predictions with reconstructed confidence probability above the threshold.
- `NLL/Brier/ECE`: reconstructed from predicted label plus confidence margin, so they are diagnostic approximations rather than exact probability logs.

## Artifacts

- Normalized detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9/trial_level_normalized_detail_reliability_seed42_s1_s5_s9.csv`
- Absolute metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9/trial_level_absolute_metrics_reliability_seed42_s1_s5_s9.csv`
- Pairwise metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9/trial_level_pairwise_metrics_reliability_seed42_s1_s5_s9.csv`
- Transition detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9/trial_level_transition_detail_reliability_seed42_s1_s5_s9.csv`
- Round metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_reliability_seed42_s1_s5_s9/trial_level_round_metrics_reliability_seed42_s1_s5_s9.csv`
- Transition plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/trial_level_transition_diagnostics_reliability_seed42_s1_s5_s9.png`