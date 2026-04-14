# Source Pattern-helpful Weighting Pilot: S1,2,3,4,5,6,7,9 -> S8

No target-8 labels or probe flags are used to select source training samples. Source trial categories are estimated only within source-subject cross-validation.

## Final S8 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target_E_acc
      unweighted    42          3240           3240.000000                    0                  0      0.731481      0.800000
classic_weighted    42          3240           2833.899902                  610                  0      0.728395      0.725000
 pattern_helpful    42          3240           2834.500000                  608                  0      0.728395      0.771875

## Source-side selected samples

- Source trials: `3240`
- Classic-pattern trials (`n_wrong<=1`): `2122`
- Classic weighted-down trials: `610`
- Candidate helpful pattern trials: `108`
- Candidate risky non-pattern trials: `96`
- Helpful upweight value: `1.0`

## Target8 transition counts vs unweighted

- `classic_weighted`: wrong->right `1`, right->wrong `25`, same_right `231`, same_wrong `63`
- `pattern_helpful`: wrong->right `2`, right->wrong `11`, same_right `245`, same_wrong `62`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target8_seed42_helpful1/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target8_seed42_helpful1/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target8_seed42_helpful1/target8_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target8_seed42_helpful1/target8_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/target8_seed42_helpful1/target8_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_target8_seed42.png`