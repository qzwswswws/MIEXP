# Source Pattern-helpful Weighting Pilot: S2,3,4,5,6,7,8,9 -> S1

No target-1 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S1 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.722561       0.73125
classic_weighted    42          3280           2874.299805                  615                  0      0.710366       0.68125
 pattern_helpful    42          3280           2876.100098                  609                  0      0.719512       0.69375

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2088`
- Classic weighted-down trials: `615`
- Candidate helpful pattern trials: `131`
- Candidate risky non-pattern trials: `99`
- Helpful upweight value: `1.0`

## Target1 transition counts vs unweighted

- `classic_weighted`: wrong->right `12`, right->wrong `28`, same_right `206`, same_wrong `74`
- `pattern_helpful`: wrong->right `12`, right->wrong `24`, same_right `210`, same_wrong `74`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target1_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target1_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target1_seed42_helpful1/target1_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target1_seed42_helpful1/target1_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target1_seed42_helpful1/target1_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target1_seed42.png`