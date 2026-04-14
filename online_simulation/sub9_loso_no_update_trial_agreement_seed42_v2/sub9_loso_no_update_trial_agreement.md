# Sub9 LOSO No-Update Trial Agreement

All methods are trained once on source-subject `T.mat` only and evaluated on held-out target `E.mat` trial-by-trial.
Filtered / weighted variants use classical-consensus bad-trial scoring with `bad_threshold=2` and `downweight_frac=20%`.

## Per-method summary

| method                           |   test_acc |   n_wrong_trials |   mean_confidence |
|:---------------------------------|-----------:|-----------------:|------------------:|
| diag_lda                         |   0.5      |              160 |          0        |
| csp_lda                          |   0.796875 |               65 |          0.593489 |
| mdm                              |   0.7375   |               84 |          0.108659 |
| eegnet_unfiltered                |   0.85     |               48 |          0.166942 |
| eegnet_filtered                  |   0.684375 |              101 |          0.528546 |
| eegnet_weighted                  |   0.828125 |               55 |          0.272372 |
| conformer_b2_unfiltered          |   0.821875 |               57 |          0.562258 |
| conformer_b2_filtered            |   0.734375 |               85 |          0.868051 |
| conformer_b2_weighted            |   0.790625 |               67 |          0.661917 |
| raw_patch_transformer_unfiltered |   0.8125   |               60 |          0.494867 |
| raw_patch_transformer_filtered   |   0.771875 |               73 |          0.806569 |
| raw_patch_transformer_weighted   |   0.7875   |               68 |          0.484339 |

## Consensus counts

- `ge4_wrong_trials`: `104`
- `ge5_wrong_trials`: `84`
- `all6_wrong_trials`: `67`
- `all6_right_trials`: `269`

## Files

- Detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2/sub9_loso_no_update_trial_detail.csv`
- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2/sub9_loso_no_update_trial_summary.csv`
- Pairwise CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2/sub9_loso_no_update_pairwise.csv`
- Consensus CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2/sub9_loso_no_update_consensus.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_v2/sub9_loso_no_update_trial_agreement.png`