# Stage1 Round Dependency Indicators (Seed42)

建议用于指示“准确率是否强依赖具体时间/试次轮次”的几个量化指标：
- `avg_pairwise_round_corr`：不同策略逐轮准确率序列的平均相关性。越高，说明同一轮次高低更同步。
- `round_effect_eta2`：轮次主效应解释的总方差比例。越高，说明“哪一轮”本身比“哪种方法”更决定结果。
- `mean_between_strategy_std`：同一轮跨策略标准差的平均值。越低，说明方法间差异小、轮次共同起伏更强。
- `consensus_low_rounds_ge4_count`：至少 4 条策略同时 <=0.5 的轮次数。越多，说明存在共同低谷。
- `top10_low_recurrence_ge4_count`：出现在至少 4 条策略前 10 个最低轮次中的轮次数。越多，说明“难轮次”在不同方法间可重现。

|   subject |   n_strategies |   avg_pairwise_round_corr |   round_effect_eta2 |   strategy_effect_eta2 |   residual_eta2 |   mean_between_strategy_std |   median_between_strategy_std |   consensus_low_rounds_ge4_count |   consensus_high_rounds_ge4_count |   top10_low_recurrence_ge4_count |
|----------:|---------------:|--------------------------:|--------------------:|-----------------------:|----------------:|----------------------------:|------------------------------:|---------------------------------:|----------------------------------:|---------------------------------:|
|         1 |              7 |                    0.7404 |              0.774  |                 0.0036 |          0.2224 |                      0.0605 |                        0.0495 |                                8 |                                26 |                                9 |
|         5 |              7 |                    0.7017 |              0.7145 |                 0.0355 |          0.25   |                      0.0863 |                        0.0728 |                               13 |                                27 |                                9 |
|         9 |              7 |                    0.8122 |              0.8344 |                 0.0013 |          0.1643 |                      0.0562 |                        0.0495 |                                6 |                                36 |                                9 |