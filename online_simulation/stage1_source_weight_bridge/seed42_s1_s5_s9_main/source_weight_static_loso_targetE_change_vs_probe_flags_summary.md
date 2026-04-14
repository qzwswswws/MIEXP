# Static LOSO Changed Trials vs Classical Probe Flags

This is a post-hoc diagnostic plot. The filter/weighting flags are computed on target E with labels only to inspect whether changed predictions coincide with trial-level difficulty markers. It is not a valid training-time filtering rule for target test data.

## Summary

 target_subject  n_trials  unweighted_acc  weighted_acc  delta_acc  probe_filter_bad  probe_weighted_down  wrong_to_right  right_to_wrong  changed_any  w2r_in_filter_bad  r2w_in_filter_bad  w2r_in_weighted_down  r2w_in_weighted_down  changed_in_filter_bad  changed_in_weighted_down  w2r_filter_recall  r2w_filter_recall  w2r_weighted_recall  r2w_weighted_recall
              1       320        0.725000      0.718750  -0.006250               117                   51               3               5            8                  0                  5                     1                     2                      5                         3           0.000000             1.0000             0.333333             0.400000
              5       320        0.665625      0.681250   0.015625               127                   64               8               3           11                  0                  3                     2                     1                      3                         3           0.000000             1.0000             0.250000             0.333333
              9       320        0.818750      0.815625  -0.003125                84                   60              15              16           31                  1                 13                     2                     6                     14                         8           0.066667             0.8125             0.133333             0.375000

## Artifacts

- Merged detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_change_vs_probe_flags_merged_detail.csv`
- Overlap summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_change_vs_probe_flags_overlap_summary.csv`
- Overlay plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_weight_static_loso_targetE_change_vs_probe_flags_s1_s5_s9_seed42.png`