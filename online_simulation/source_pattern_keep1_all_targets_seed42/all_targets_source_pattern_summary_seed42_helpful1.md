# Source Pattern-helpful Weighting Across Targets

- Seed: `42`
- Downweight frac: `0.2`
- Helpful/protected weight: `1.0`
- CV epochs: `4`
- Final epochs: `15`

## Mean Accuracy

         variant  mean_acc  std_acc
      unweighted  0.732391 0.113546
classic_weighted  0.728075 0.103181
 pattern_helpful  0.730605 0.107175

## Per-target Accuracy

 target_subject  classic_weighted  pattern_helpful  unweighted
              1          0.681250         0.693750    0.731250
              2          0.621429         0.603571    0.557143
              3          0.543750         0.531250    0.543750
              4          0.900000         0.896875    0.878125
              5          0.712500         0.709375    0.668750
              6          0.834375         0.809375    0.828125
              7          0.721875         0.728125    0.750000
              8          0.725000         0.771875    0.800000
              9          0.812500         0.831250    0.834375

## Delta vs Unweighted

 target_subject  classic_weighted_delta  pattern_helpful_delta
              1               -0.050000              -0.037500
              2                0.064286               0.046429
              3                0.000000              -0.012500
              4                0.021875               0.018750
              5                0.043750               0.040625
              6                0.006250              -0.018750
              7               -0.028125              -0.021875
              8               -0.075000              -0.028125
              9               -0.021875              -0.003125

## Transition Counts vs Unweighted

 target_subject  seed          variant  wrong_to_right  right_to_wrong  same_right  same_wrong
              1    42 classic_weighted              12              28         206          74
              1    42  pattern_helpful              12              24         210          74
              2    42 classic_weighted              34              16         140          90
              2    42  pattern_helpful              25              12         144          99
              3    42 classic_weighted              14              14         160         132
              3    42  pattern_helpful              10              14         160         136
              4    42 classic_weighted              11               4         277          28
              4    42  pattern_helpful               9               3         278          30
              5    42 classic_weighted              35              21         193          71
              5    42  pattern_helpful              28              15         199          78
              6    42 classic_weighted              14              12         253          41
              6    42  pattern_helpful              10              16         249          45
              7    42 classic_weighted               7              16         224          73
              7    42  pattern_helpful               2               9         231          78
              8    42 classic_weighted               1              25         231          63
              8    42  pattern_helpful               2              11         245          62
              9    42 classic_weighted              16              23         244          37
              9    42  pattern_helpful              16              17         250          37

## Source-side Counts

 target_subject  seed  source_trials  classic_pattern_trials  classic_weighted_down_trials  candidate_helpful_pattern_trials  candidate_risky_nonpattern_trials
              1    42           3280                    2088                           615                               131                                 99
              2    42           3280                    2118                           601                               130                                157
              3    42           3280                    2099                           615                                97                                 50
              4    42           3260                    1987                           640                               125                                117
              5    42           3260                    2048                           617                               131                                123
              6    42           3280                    2047                           623                               108                                117
              7    42           3280                    2075                           600                               101                                177
              8    42           3240                    2122                           610                               108                                 96
              9    42           3280                    2060                           626                               229                                275

## Artifacts

- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/all_targets_static_loso_summary_seed42_helpful1.csv`
- Transition CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/all_targets_transition_counts_seed42_helpful1.csv`
- Source count CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/source_pattern_keep1_all_targets_seed42/all_targets_source_counts_seed42_helpful1.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/source_pattern_helpful1_all_targets_seed42.png`