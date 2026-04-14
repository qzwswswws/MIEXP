# Source Pattern-helpful Weighting Pilot: S1-S8 -> S9

No target-9 labels or probe flags are used to select source training samples. Source trial categories are estimated only within S1-S8 by source-subject cross-validation.

## Final S9 Static LOSO

         variant  seed  train_trials  effective_weight_sum  downweighted_trials  upweighted_trials  best_val_acc  target9_E_acc
      unweighted    42          3280           3280.000000                    0                  0      0.728659       0.821875
classic_weighted    42          3280           2894.299805                  626                  0      0.725610       0.812500
 pattern_helpful    42          3280           2947.000000                  612                 97      0.722561       0.809375

## Source-side selected samples

- Source trials: `3280`
- Classic-pattern trials (`n_wrong<=1`): `2060`
- Classic weighted-down trials: `626`
- Candidate helpful pattern trials: `97`
- Candidate risky non-pattern trials: `115`
- Helpful upweight value: `1.5`

## Target9 transition counts vs unweighted

- `classic_weighted`: wrong->right `12`, right->wrong `15`, same_right `248`, same_wrong `45`
- `pattern_helpful`: wrong->right `6`, right->wrong `10`, same_right `253`, same_wrong `51`

## Artifacts

- Source CV effect CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42/source_cv_conformer_effects.csv`
- Final source weights CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42/final_source_trial_weights.csv`
- Final summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42/target9_static_loso_summary.csv`
- Final long detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42/target9_static_loso_trial_detail_long.csv`
- Final pivot detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_helpful_weight_s1_s8_to_s9_seed42/target9_static_loso_trial_detail_pivot.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful_weight_s1_s8_to_s9_seed42.png`