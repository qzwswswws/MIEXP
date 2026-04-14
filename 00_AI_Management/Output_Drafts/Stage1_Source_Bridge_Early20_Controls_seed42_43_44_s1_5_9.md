# Stage1 Source Bridge Early20 Controls

- Seeds: `42, 43, 44`
- Target subjects: `S1, S5, S9`
- Source pretrain epochs: `15`
- Stage1 train epochs: `20`
- Max rounds: `20`
- Strategies: `pretrained_no_update`, `pretrained_upper_refit_no_ea`
- Conditions: `unweighted_source`, `weighted_source`, `random_source`, `weight_decay_source`

## Mean Metrics

| strategy                     | pretrain_condition   |   n_pairs |   mean_raw_acc |   meanacc_at_10 |   aulc10 |   aulc20 |   ttt_0p8 |   instability_6_20 |   tailacc_last10 |
|:-----------------------------|:---------------------|----------:|---------------:|----------------:|---------:|---------:|----------:|-------------------:|-----------------:|
| pretrained_no_update         | random_source        |         9 |         0.6194 |          0.6544 |   0.6512 |   0.617  |    6.1111 |             0.1786 |           0.5844 |
| pretrained_no_update         | unweighted_source    |         9 |         0.6211 |          0.6567 |   0.6537 |   0.6184 |    6.3333 |             0.1833 |           0.5856 |
| pretrained_no_update         | weight_decay_source  |         9 |         0.6256 |          0.6544 |   0.6506 |   0.6222 |    4.8889 |             0.1817 |           0.5967 |
| pretrained_no_update         | weighted_source      |         9 |         0.6244 |          0.6544 |   0.6506 |   0.6211 |    6.2222 |             0.1817 |           0.5944 |
| pretrained_upper_refit_no_ea | random_source        |         9 |         0.6489 |          0.6689 |   0.6654 |   0.6465 |    4.7778 |             0.1921 |           0.6289 |
| pretrained_upper_refit_no_ea | unweighted_source    |         9 |         0.6433 |          0.6622 |   0.6599 |   0.6418 |    5.2222 |             0.1841 |           0.6244 |
| pretrained_upper_refit_no_ea | weight_decay_source  |         9 |         0.6472 |          0.6633 |   0.6605 |   0.6447 |    5.6667 |             0.1913 |           0.6311 |
| pretrained_upper_refit_no_ea | weighted_source      |         9 |         0.6567 |          0.6756 |   0.6704 |   0.6556 |    5.7778 |             0.1746 |           0.6378 |

## Mean Delta vs Unweighted Source

| strategy                     | condition           |   n_pairs |   mean_delta_mean_raw_acc |   mean_delta_meanacc_at_10 |   mean_delta_aulc10 |   mean_delta_aulc20 |   mean_delta_ttt_0p8 |   mean_delta_instability_6_20 |   wins_aulc20 |   ties_aulc20 |   losses_aulc20 |   wins_instability_6_20 |   ties_instability_6_20 |   losses_instability_6_20 |
|:-----------------------------|:--------------------|----------:|--------------------------:|---------------------------:|--------------------:|--------------------:|---------------------:|------------------------------:|--------------:|--------------:|----------------:|------------------------:|------------------------:|--------------------------:|
| pretrained_no_update         | random_source       |         9 |                   -0.0017 |                    -0.0022 |             -0.0025 |             -0.0015 |              -0.2222 |                       -0.0048 |             3 |             2 |               4 |                       3 |                       2 |                         4 |
| pretrained_no_update         | weight_decay_source |         9 |                    0.0044 |                    -0.0022 |             -0.0031 |              0.0038 |              -1.4444 |                       -0.0016 |             4 |             2 |               3 |                       2 |                       4 |                         3 |
| pretrained_no_update         | weighted_source     |         9 |                    0.0033 |                    -0.0022 |             -0.0031 |              0.0026 |              -0.1111 |                       -0.0016 |             5 |             0 |               4 |                       3 |                       2 |                         4 |
| pretrained_upper_refit_no_ea | random_source       |         9 |                    0.0056 |                     0.0067 |              0.0056 |              0.0047 |              -0.4444 |                        0.0079 |             6 |             2 |               1 |                       7 |                       0 |                         2 |
| pretrained_upper_refit_no_ea | weight_decay_source |         9 |                    0.0039 |                     0.0011 |              0.0006 |              0.0029 |               0.4444 |                        0.0071 |             5 |             2 |               2 |                       3 |                       4 |                         2 |
| pretrained_upper_refit_no_ea | weighted_source     |         9 |                    0.0133 |                     0.0133 |              0.0105 |              0.0137 |               0.5556 |                       -0.0095 |             7 |             1 |               1 |                       2 |                       1 |                         6 |

## Preliminary Reading

- `weighted_source` is the most positive condition for `pretrained_upper_refit_no_ea` in this early20 run, especially on AULC10/AULC20 and instability.
- The same `weighted_source` does not help `pretrained_no_update`; its effect appears coupled with online upper-block refit.
- `random_source` and `weight_decay_source` are near-neutral controls. They do not reproduce the full weighted-source gain under `upper_refit_no_ea`, but the result is still only S1/S5/S9.
- This supports running a full 70-round confirmation only for the promising branch rather than expanding every condition immediately.

## Artifacts

- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/stage1_source_bridge_early20_controls_seed42_43_44_s1_5_9.png`
- Combined summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_early20/stage1_source_bridge_early20_combined_summary_seed42_43_44_s1_5_9.csv`
- Delta CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_early20/stage1_source_bridge_early20_delta_vs_unweighted_seed42_43_44_s1_5_9.csv`
- Delta summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/stage1_source_weight_bridge_early20/stage1_source_bridge_early20_delta_summary_seed42_43_44_s1_5_9.csv`