# Source Pattern-helpful Weighting Pilot: S1,2,4,5,6,7,8,9 -> S3

No target-3 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S3 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.743902       0.54375
classic_weighted    42          3280           2893.799805                  615                  0      0.740854       0.54375
 pattern_helpful    42          3280           2895.600098                  609                  0      0.746951       0.53125

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2099`
- Classic weighted-down trials: `615`
- Candidate helpful pattern trials: `97`
- Candidate risky non-pattern trials: `50`
- Helpful upweight value: `1.0`

## Target3 transition counts vs unweighted

- `classic_weighted`: wrong->right `14`, right->wrong `14`, same_right `160`, same_wrong `132`
- `pattern_helpful`: wrong->right `10`, right->wrong `14`, same_right `160`, same_wrong `136`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target3_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target3_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target3_seed42_helpful1/target3_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target3_seed42_helpful1/target3_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target3_seed42_helpful1/target3_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target3_seed42.png`