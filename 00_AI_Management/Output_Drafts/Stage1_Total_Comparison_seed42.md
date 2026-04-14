# Stage1 Total Comparison (Seed42)

可无缝并入同一张主图的，是所有 `stage1` 家族且协议一致的结果：
- `pretrained_no_update`
- `pretrained_online_ea`
- `pretrained_online_ea_upper_refit`
- `pretrained_upper_refit_no_ea`
- `pretrained_online_ea_upper_refit_3factor`
- `pretrained_upper_refit_no_ea_3factor`

此外，`eegnet_pretrained_no_update` 也采用相同的 `stage1` 协议，因此可以作为 backbone-level 背景基线一并展示；但它不是完整的 EEGNet EA/refit 家族实验。

| strategy                                 |   avg_aulc20 |   avg_meanacc_at_10 |   avg_mean_raw_acc |   avg_instability_6_20 |   avg_ttt_0p8 |
|:-----------------------------------------|-------------:|--------------------:|-------------------:|-----------------------:|--------------:|
| pretrained_no_update                     |     0.618421 |            0.65     |           0.695169 |               0.185714 |       6.33333 |
| pretrained_online_ea                     |     0.620175 |            0.65     |           0.695169 |               0.180952 |       6.33333 |
| pretrained_online_ea_upper_refit         |     0.654386 |            0.67     |           0.716425 |               0.211905 |       4.66667 |
| pretrained_upper_refit_no_ea             |     0.65614  |            0.673333 |           0.717391 |               0.202381 |       4.66667 |
| pretrained_online_ea_upper_refit_3factor |     0.652632 |            0.656667 |           0.720773 |               0.221428 |       4.66667 |
| pretrained_upper_refit_no_ea_3factor     |     0.650877 |            0.663333 |           0.720773 |               0.207143 |       7       |
| eegnet_pretrained_no_update              |     0.660526 |            0.69     |           0.724155 |               0.185714 |       4       |