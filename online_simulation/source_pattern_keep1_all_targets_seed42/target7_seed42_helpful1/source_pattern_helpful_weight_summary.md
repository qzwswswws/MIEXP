# Source Pattern-helpful Weighting Pilot: S1,2,3,4,5,6,8,9 -> S7

No target-7 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S7 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.728659      0.750000
classic_weighted    42          3280           2889.899902                  600                  0      0.713415      0.721875
 pattern_helpful    42          3280           2894.699707                  584                  0      0.734756      0.728125

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2075`
- Classic weighted-down trials: `600`
- Candidate helpful pattern trials: `101`
- Candidate risky non-pattern trials: `177`
- Helpful upweight value: `1.0`

## Target7 transition counts vs unweighted

- `classic_weighted`: wrong->right `7`, right->wrong `16`, same_right `224`, same_wrong `73`
- `pattern_helpful`: wrong->right `2`, right->wrong `9`, same_right `231`, same_wrong `78`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target7_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target7_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target7_seed42_helpful1/target7_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target7_seed42_helpful1/target7_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target7_seed42_helpful1/target7_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target7_seed42.png`