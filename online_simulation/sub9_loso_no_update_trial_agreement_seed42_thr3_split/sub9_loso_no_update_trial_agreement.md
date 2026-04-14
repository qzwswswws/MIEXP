# Sub9 LOSO No-Update Trial Agreement

All methods are trained once on source-subject `T.mat` only and evaluated on held-out target `E.mat` trial-by-trial.
Filtered / weighted variants use classical-consensus bad-trial scoring with `bad_threshold=3` and `downweight_frac=20%`.

## Per-method summary

| method                           |   test_acc |   n_wrong_trials |   mean_confidence |
|:---------------------------------|-----------:|-----------------:|------------------:|
| diag_lda                         |   0.5      |              160 |         0         |
| csp_lda                          |   0.796875 |               65 |         0.593489  |
| mdm                              |   0.7375   |               84 |         0.108659  |
| eegnet_unfiltered                |   0.85     |               48 |         0.166942  |
| eegnet_filtered                  |   0.684375 |              101 |         0.367046  |
| eegnet_weighted                  |   0.775    |               72 |         0.221551  |
| conformer_b2_unfiltered          |   0.775    |               72 |         0.0278475 |
| conformer_b2_filtered            |   0.778125 |               71 |         0.749159  |
| conformer_b2_weighted            |   0.809375 |               61 |         0.606326  |
| raw_patch_transformer_unfiltered |   0.828125 |               55 |         0.450429  |
| raw_patch_transformer_filtered   |   0.803125 |               63 |         0.607731  |
| raw_patch_transformer_weighted   |   0.803125 |               63 |         0.553554  |

## Consensus counts

- `ge4_wrong_trials_all_methods`: `100`
- `ge5_wrong_trials_all_methods`: `84`
- `ge6_wrong_trials_all_methods`: `65`
- `ge4_wrong_trials_top_block`: `51`
- `ge5_wrong_trials_top_block`: `33`
- `all6_wrong_trials_top_block`: `7`

## Files

- Detail CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split/sub9_loso_no_update_trial_detail.csv`
- Summary CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split/sub9_loso_no_update_trial_summary.csv`
- Pairwise CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split/sub9_loso_no_update_pairwise.csv`
- Consensus CSV: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split/sub9_loso_no_update_consensus.csv`
- Plot: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/sub9_loso_no_update_trial_agreement_seed42_thr3_split/sub9_loso_no_update_trial_agreement.png`