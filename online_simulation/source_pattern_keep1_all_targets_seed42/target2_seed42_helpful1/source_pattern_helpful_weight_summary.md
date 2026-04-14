# Source Pattern-helpful Weighting Pilot: S1,3,4,5,6,7,8,9 -> S2

No target-2 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S2 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.759146      0.557143
classic_weighted    42          3280           2887.099854                  601                  0      0.756098      0.621429
 pattern_helpful    42          3280           2889.499756                  593                  0      0.765244      0.603571

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2118`
- Classic weighted-down trials: `601`
- Candidate helpful pattern trials: `130`
- Candidate risky non-pattern trials: `157`
- Helpful upweight value: `1.0`

## Target2 transition counts vs unweighted

- `classic_weighted`: wrong->right `34`, right->wrong `16`, same_right `140`, same_wrong `90`
- `pattern_helpful`: wrong->right `25`, right->wrong `12`, same_right `144`, same_wrong `99`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target2_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target2_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target2_seed42_helpful1/target2_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target2_seed42_helpful1/target2_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target2_seed42_helpful1/target2_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target2_seed42.png`