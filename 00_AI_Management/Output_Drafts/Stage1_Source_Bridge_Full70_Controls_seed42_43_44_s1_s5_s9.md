# Stage1 Source Bridge Full70 Controls

- Seeds: `42, 43, 44`
- Target subjects: `S1, S5, S9`
- Source pretrain epochs: `15`
- Stage1 train epochs: `20`
- Max rounds: `70`
- Strategies: `pretrained_upper_refit_no_ea`
- Conditions: `unweighted_source, weighted_source, random_source, weight_decay_source`

## Mean Metrics

| strategy                     | pretrain_condition  | n_pairs | mean_raw_acc | meanacc_at_10 | aulc10 | aulc20 | ttt_0p8 | tailacc_last10 | instability_6_20 |
| ---------------------------- | ------------------- | ------- | ------------ | ------------- | ------ | ------ | ------- | -------------- | ---------------- |
| pretrained_upper_refit_no_ea | random_source       | 9       | 0.7211       | 0.6689        | 0.6654 | 0.6465 | 4.7778  | 0.6989         | 0.1921           |
| pretrained_upper_refit_no_ea | unweighted_source   | 9       | 0.7224       | 0.6622        | 0.6599 | 0.6418 | 5.2222  | 0.7033         | 0.1841           |
| pretrained_upper_refit_no_ea | weight_decay_source | 9       | 0.7206       | 0.6633        | 0.6605 | 0.6447 | 5.6667  | 0.6967         | 0.1913           |
| pretrained_upper_refit_no_ea | weighted_source     | 9       | 0.7278       | 0.6756        | 0.6704 | 0.6556 | 5.7778  | 0.6989         | 0.1746           |

## Mean Delta vs Unweighted Source

| strategy                     | condition           | n_pairs | mean_delta_mean_raw_acc | mean_delta_meanacc_at_10 | mean_delta_aulc10 | mean_delta_aulc20 | mean_delta_ttt_0p8 | mean_delta_tailacc_last10 | wins_aulc20 | ties_aulc20 | losses_aulc20 | mean_delta_instability_6_20 | wins_instability_6_20 | ties_instability_6_20 | losses_instability_6_20 |
| ---------------------------- | ------------------- | ------- | ----------------------- | ------------------------ | ----------------- | ----------------- | ------------------ | ------------------------- | ----------- | ----------- | ------------- | --------------------------- | --------------------- | --------------------- | ----------------------- |
| pretrained_upper_refit_no_ea | random_source       | 9       | -0.0013                 | 0.0067                   | 0.0056            | 0.0047            | -0.4444            | -0.0044                   | 6           | 2           | 1             | 0.0079                      | 7                     | 0                     | 2                       |
| pretrained_upper_refit_no_ea | weight_decay_source | 9       | -0.0017                 | 0.0011                   | 0.0006            | 0.0029            | 0.4444             | -0.0067                   | 5           | 2           | 2             | 0.0071                      | 3                     | 4                     | 2                       |
| pretrained_upper_refit_no_ea | weighted_source     | 9       | 0.0054                  | 0.0133                   | 0.0105            | 0.0137            | 0.5556             | -0.0044                   | 7           | 1           | 1             | -0.0095                     | 2                     | 1                     | 6                       |

## Preliminary Reading

This report aims to answer whether `weighted_source` combined with `upper_refit_no_ea` maintains its positive early traits through the full 70 pseudo-online rounds without sacrificing the latter stages compared to `unweighted_source` and random/regularization controls.

## Artifacts

- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_source_bridge_full70_controls_seed42_43_44_s1_s5_s9.png`
- Combined summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/stage1_source_bridge_full70_combined_summary_seed42_43_44_s1_s5_s9.csv`
- Delta CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/stage1_source_bridge_full70_delta_vs_unweighted_seed42_43_44_s1_s5_s9.csv`
- Delta summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_full70/stage1_source_bridge_full70_delta_summary_seed42_43_44_s1_s5_s9.csv`