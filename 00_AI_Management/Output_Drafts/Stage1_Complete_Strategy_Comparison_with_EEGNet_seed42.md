# Stage1 Complete Strategy Comparison With EEGNet (Seed42)


说明：这里新增的 EEGNet 行仅为 `eegnet_pretrained_no_update`，用于和当前 Conformer stage1 家族做 backbone-level 背景比较，不代表 EEGNet 已完成同等的 EA/refit 家族实验。


| strategy                             |   avg_mean_raw_acc |   avg_meanacc_at_10 |   avg_meanacc_at_20 |   avg_aulc10 |   avg_aulc20 |   avg_instability_6_20 |   avg_tailacc_last10 |
|:-------------------------------------|-------------------:|--------------------:|--------------------:|-------------:|-------------:|-----------------------:|---------------------:|
| eegnet_pretrained_no_update          |           0.724155 |            0.69     |            0.661667 |     0.690741 |     0.660526 |               0.185714 |             0.72     |
| pretrained_upper_refit_no_ea         |           0.717391 |            0.673333 |            0.66     |     0.668519 |     0.65614  |               0.202381 |             0.67     |
| pretrained_online_ea_upper_refit     |           0.716425 |            0.67     |            0.658333 |     0.666667 |     0.654386 |               0.211905 |             0.663333 |
| pretrained_upper_refit_no_ea_3factor |           0.720773 |            0.663333 |            0.655    |     0.657407 |     0.650877 |               0.207143 |             0.693333 |
| pretrained_online_ea                 |           0.695169 |            0.65     |            0.623333 |     0.646296 |     0.620175 |               0.180952 |             0.66     |
| pretrained_no_update                 |           0.695169 |            0.65     |            0.621667 |     0.646296 |     0.618421 |               0.185714 |             0.663333 |