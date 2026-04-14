# Self-paced Source-trial Weighting Pilot

- Seed: `42`
- Epochs: `15`
- Warmup epochs: `4`
- Dynamic strategies: `self_paced,loss_drop_protected`
- Downweight frac: `0.2`
- Weight range for low-reliability trials: `0.2` to `0.7`
- EMA beta: `0.7`
- Loss-drop protection quantile: `0.65`
- Correct-EMA protection minimum: `0.7`

## Mean Accuracy

            variant  mean_acc  std_acc
         unweighted  0.755208 0.045381
   classic_weighted  0.729167 0.061679
         self_paced  0.738542 0.045667
loss_drop_protected  0.740625 0.053278

## Per-target Accuracy

 target_subject  unweighted  classic_weighted  self_paced  loss_drop_protected
              1    0.743750          0.659375    0.706250             0.709375
              5    0.706250          0.718750    0.706250             0.696875
              9    0.815625          0.809375    0.803125             0.815625

## Delta vs Unweighted

 target_subject  classic_weighted_delta  self_paced_delta  self_paced_vs_classic  loss_drop_protected_delta  loss_drop_protected_vs_classic
              1               -0.084375           -0.0375               0.046875                  -0.034375                        0.050000
              5                0.012500            0.0000              -0.012500                  -0.009375                       -0.021875
              9               -0.006250           -0.0125              -0.006250                   0.000000                        0.006250

## Artifacts

- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/reliability_source_weighting_seed42_s1_s5_s9/self_paced_summary_seed42_s1_5_9.csv`
- Detail long CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/reliability_source_weighting_seed42_s1_s5_s9/self_paced_trial_detail_long_seed42_s1_5_9.csv`
- Detail pivot CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/reliability_source_weighting_seed42_s1_s5_s9/self_paced_trial_detail_pivot_seed42_s1_5_9.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/self_paced_source_weighting_seed42_s1_5_9.png`