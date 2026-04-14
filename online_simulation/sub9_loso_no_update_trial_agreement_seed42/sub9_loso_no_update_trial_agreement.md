# Sub9 LOSO No-Update Trial Agreement

All methods are trained once on source-subject `T.mat` only and evaluated on held-out target `E.mat` trial-by-trial.

## Per-method summary

| method                |   test_acc |   n_wrong_trials |   mean_confidence |
|:----------------------|-----------:|-----------------:|------------------:|
| csp_lda               |   0.796875 |               65 |          0.593489 |
| mdm                   |   0.7375   |               84 |          0.108659 |
| diag_lda              |   0.5      |              160 |          0        |
| eegnet                |   0.828125 |               55 |          0.236033 |
| conformer_b2          |   0.809375 |               61 |          0.622681 |
| raw_patch_transformer |   0.796875 |               65 |          0.493066 |

## Consensus counts

- `ge4_wrong_trials`: `49`
- `ge5_wrong_trials`: `29`
- `all6_wrong_trials`: `5`
- `all6_right_trials`: `102`

## Files

- Detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42/sub9_loso_no_update_trial_detail.csv`
- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42/sub9_loso_no_update_trial_summary.csv`
- Pairwise CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42/sub9_loso_no_update_pairwise.csv`
- Consensus CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42/sub9_loso_no_update_consensus.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42/sub9_loso_no_update_trial_agreement.png`