# Source Pattern-helpful Weighting Pilot: S1,2,3,4,5,7,8,9 -> S6

No target-6 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S6 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.713415      0.828125
classic_weighted    42          3280           2882.500000                  623                  0      0.719512      0.834375
 pattern_helpful    42          3280           2885.799805                  612                  0      0.707317      0.809375

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2047`
- Classic weighted-down trials: `623`
- Candidate helpful pattern trials: `108`
- Candidate risky non-pattern trials: `117`
- Helpful upweight value: `1.0`

## Target6 transition counts vs unweighted

- `classic_weighted`: wrong->right `14`, right->wrong `12`, same_right `253`, same_wrong `41`
- `pattern_helpful`: wrong->right `10`, right->wrong `16`, same_right `249`, same_wrong `45`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target6_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target6_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target6_seed42_helpful1/target6_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target6_seed42_helpful1/target6_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target6_seed42_helpful1/target6_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target6_seed42.png`