# Trial-level Diagnostic Dashboard

All primary metrics are computed on complete target-E test streams. No target trial is removed from evaluation.

- Seed: `42`
- High-confidence error margin threshold: `0.6`

## Absolute Metrics

        experiment        model          variant  n_subjects  mean_accuracy  mean_high_conf_error_rate  mean_nll  mean_brier  mean_ece
classic_probe_loso conformer_b2         filtered           9       0.692014                   0.258829  1.171404    0.270583  0.258259
classic_probe_loso conformer_b2       unfiltered           9       0.708780                   0.121181  0.590757    0.198872  0.133637
classic_probe_loso conformer_b2         weighted           9       0.714980                   0.140873  0.617257    0.204101  0.137928
classic_probe_loso       eegnet         filtered           9       0.644990                   0.087202  0.637921    0.220657  0.162214
classic_probe_loso       eegnet       unfiltered           9       0.731498                   0.014931  0.576081    0.196021  0.136285
classic_probe_loso       eegnet         weighted           9       0.700843                   0.014931  0.608364    0.205516  0.125954
   protected_keep1 conformer_b2 classic_weighted           9       0.728075                   0.142808  0.618017    0.199870  0.142510
   protected_keep1 conformer_b2  pattern_helpful           9       0.730605                   0.139583  0.597604    0.194850  0.136056
   protected_keep1 conformer_b2       unweighted           9       0.732391                   0.133780  0.592875    0.193503  0.125843
        self_paced conformer_b2 classic_weighted           3       0.729167                   0.122917  0.565791    0.185778  0.115560
        self_paced conformer_b2       self_paced           3       0.738542                   0.135417  0.589973    0.190234  0.131199
        self_paced conformer_b2       unweighted           3       0.755208                   0.072917  0.515649    0.170541  0.088502

## Pairwise Metrics vs Baseline

        experiment        model          variant  n_subjects  mean_accuracy_delta  mean_net_gain  total_wrong_to_right  total_right_to_wrong  mean_rescue_rate  mean_harm_rate  mean_high_conf_error_delta  mean_nll_delta  mean_brier_delta
classic_probe_loso conformer_b2         filtered           9            -0.016766      -5.444444                   234                   283          0.289896        0.143662                1.376488e-01        0.580647          0.071711
classic_probe_loso conformer_b2         weighted           9             0.006200       1.888889                   168                   151          0.208329        0.074001                1.969246e-02        0.026500          0.005228
classic_probe_loso       eegnet         filtered           9            -0.086508     -27.333333                   242                   488          0.314211        0.244811                7.227183e-02        0.061839          0.024635
classic_probe_loso       eegnet         weighted           9            -0.030655      -9.666667                   179                   266          0.256369        0.130670                3.854941e-19        0.032283          0.009494
   protected_keep1 conformer_b2 classic_weighted           9            -0.004315      -1.666667                   144                   159          0.197935        0.078977                9.027778e-03        0.025142          0.006367
   protected_keep1 conformer_b2  pattern_helpful           9            -0.001786      -0.777778                   114                   121          0.160502        0.060581                5.803571e-03        0.004729          0.001347
        self_paced conformer_b2 classic_weighted           3            -0.026042      -8.333333                    22                    47          0.096400        0.065113                5.000000e-02        0.050142          0.015237
        self_paced conformer_b2       self_paced           3            -0.016667      -5.333333                    16                    32          0.070397        0.044179                6.250000e-02        0.074324          0.019693

## Interpretation Guide

- `wrong_to_right`: trials rescued by a variant relative to its unfiltered/unweighted baseline.
- `right_to_wrong`: trials harmed by a variant relative to its baseline.
- `net_gain`: `wrong_to_right - right_to_wrong`; equal to accuracy delta times trial count.
- `harm_rate`: proportion of baseline-correct trials turned wrong.
- `rescue_rate`: proportion of baseline-wrong trials turned correct.
- `high_conf_error_rate`: wrong predictions with reconstructed confidence probability above the threshold.
- `NLL/Brier/ECE`: reconstructed from predicted label plus confidence margin, so they are diagnostic approximations rather than exact probability logs.

## Artifacts

- Normalized detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42/trial_level_normalized_detail_seed42.csv`
- Absolute metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42/trial_level_absolute_metrics_seed42.csv`
- Pairwise metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42/trial_level_pairwise_metrics_seed42.csv`
- Transition detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42/trial_level_transition_detail_seed42.csv`
- Round metrics CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/trial_level_diagnostics_seed42/trial_level_round_metrics_seed42.csv`
- Transition plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/trial_level_transition_diagnostics_seed42.png`

## Missing Inputs

- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target2_seed42/target2_self_paced_trial_detail_long.csv`
- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target3_seed42/target3_self_paced_trial_detail_long.csv`
- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target4_seed42/target4_self_paced_trial_detail_long.csv`
- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target6_seed42/target6_self_paced_trial_detail_long.csv`
- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target7_seed42/target7_self_paced_trial_detail_long.csv`
- `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/self_paced_source_weighting_seed42_s1_s5_s9/target8_seed42/target8_self_paced_trial_detail_long.csv`