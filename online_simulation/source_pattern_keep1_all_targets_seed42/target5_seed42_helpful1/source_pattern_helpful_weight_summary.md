# Source Pattern-helpful Weighting Pilot: S1,2,3,4,6,7,8,9 -> S5

No target-5 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S5 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3260           3260.000000                    0                  0      0.705521      0.668750
classic_weighted    42          3260           2868.799805                  617                  0      0.720859      0.712500
 pattern_helpful    42          3260           2871.500000                  608                  0      0.708589      0.709375

## Source-side selected samples

- Source trials: `3260`
- Classic-pattern trials (`n_wrong<=1`): `2048`
- Classic weighted-down trials: `617`
- Candidate helpful pattern trials: `131`
- Candidate risky non-pattern trials: `123`
- Helpful upweight value: `1.0`

## Target5 transition counts vs unweighted

- `classic_weighted`: wrong->right `35`, right->wrong `21`, same_right `193`, same_wrong `71`
- `pattern_helpful`: wrong->right `28`, right->wrong `15`, same_right `199`, same_wrong `78`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target5_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target5_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target5_seed42_helpful1/target5_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target5_seed42_helpful1/target5_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target5_seed42_helpful1/target5_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target5_seed42.png`