# Source Pattern-helpful Weighting Pilot: S1,2,3,4,5,6,7,8 -> S9

No target-9 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S9 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.728659      0.834375
classic_weighted    42          3280           2894.299805                  626                  0      0.737805      0.812500
 pattern_helpful    42          3280           2911.399902                  569                  0      0.737805      0.831250

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2060`
- Classic weighted-down trials: `626`
- Candidate helpful pattern trials: `229`
- Candidate risky non-pattern trials: `275`
- Helpful upweight value: `1.0`

## Target9 transition counts vs unweighted

- `classic_weighted`: wrong->right `16`, right->wrong `23`, same_right `244`, same_wrong `37`
- `pattern_helpful`: wrong->right `16`, right->wrong `17`, same_right `250`, same_wrong `37`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target9_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target9_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target9_seed42_helpful1/target9_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target9_seed42_helpful1/target9_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target9_seed42_helpful1/target9_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target9_seed42.png`