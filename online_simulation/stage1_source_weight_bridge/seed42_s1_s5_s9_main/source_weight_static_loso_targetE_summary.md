# Static LOSO Trial Changes After Source-trial Weighting

Evaluation uses the source-pretrained Conformer checkpoints directly on held-out target E trials, without online accumulation, EA, or upper-block refit.

## Summary

 target_subject eval_split  n_trials  unweighted_acc  weighted_acc  delta_acc  wrong_to_right  right_to_wrong  same_right  same_wrong
              1          E       320        0.725000      0.718750  -0.006250               3               5         227          85
              5          E       320        0.665625      0.681250   0.015625               8               3         210          99
              9          E       320        0.818750      0.815625  -0.003125              15              16         246          43

## Artifacts

- Per-trial detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_trial_detail.csv`
- Wrong-to-right CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_wrong_to_right.csv`
- Right-to-wrong CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge/seed42_s1_s5_s9_main/source_weight_static_loso_targetE_right_to_wrong.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_weight_static_loso_targetE_s1_s5_s9_seed42.png`