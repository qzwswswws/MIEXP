# Weighted LOSO Summary on All Subjects (S1-S9)

## Mean test accuracy

| model | setting | mean_test_acc |
|:--|:--|--:|
| eegnet | unfiltered | 0.731498 |
| eegnet | filtered | 0.644990 |
| eegnet | weighted | 0.700843 |
| conformer_b2 | unfiltered | 0.708780 |
| conformer_b2 | filtered | 0.692014 |
| conformer_b2 | weighted | 0.714980 |

## Weighted minus unfiltered by subject

| subject | EEGNet baseline | EEGNet delta | Conformer baseline | Conformer delta |
|--:|--:|--:|--:|--:|
| 1 | 0.734375 | -0.037500 | 0.637500 | 0.028125 |
| 2 | 0.617857 | -0.032143 | 0.557143 | 0.021429 |
| 3 | 0.534375 | 0.021875 | 0.571875 | 0.015625 |
| 4 | 0.859375 | -0.006250 | 0.912500 | -0.034375 |
| 5 | 0.656250 | 0.040625 | 0.575000 | 0.096875 |
| 6 | 0.853125 | -0.146875 | 0.809375 | -0.006250 |
| 7 | 0.721875 | -0.121875 | 0.740625 | -0.031250 |
| 8 | 0.756250 | 0.028125 | 0.753125 | -0.003125 |
| 9 | 0.850000 | -0.021875 | 0.821875 | -0.031250 |

- `eegnet` baseline-vs-delta corr: `-0.3925`

- `conformer_b2` baseline-vs-delta corr: `-0.7671`