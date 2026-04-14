# Source Pattern-helpful Weighting Pilot: S1,2,3,5,6,7,8,9 -> S4

No target-4 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S4 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3260           3260.000000                    0                  0      0.680982      0.878125
classic_weighted    42          3260           2854.399902                  640                  0      0.723926      0.900000
 pattern_helpful    42          3260           2856.500000                  633                  0      0.690184      0.896875

## Source-side selected samples

- Source trials: `3260`
- Classic-pattern trials (`n_wrong<=1`): `1987`
- Classic weighted-down trials: `640`
- Candidate helpful pattern trials: `125`
- Candidate risky non-pattern trials: `117`
- Helpful upweight value: `1.0`

## Target4 transition counts vs unweighted

- `classic_weighted`: wrong->right `11`, right->wrong `4`, same_right `277`, same_wrong `28`
- `pattern_helpful`: wrong->right `9`, right->wrong `3`, same_right `278`, same_wrong `30`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target4_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target4_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target4_seed42_helpful1/target4_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target4_seed42_helpful1/target4_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target4_seed42_helpful1/target4_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target4_seed42.png`