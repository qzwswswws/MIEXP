# Attention Backbone Filter Compare on S1/S5/S9

## Mean test accuracy

| model | setting | mean_test_acc | subject_values |
|:--|:--|--:|:--|
| eegnet | unfiltered | 0.746875 | S1=0.7344/S5=0.6562/S9=0.8500 |
| eegnet | filtered | 0.604167 | S1=0.5875/S5=0.5406/S9=0.6844 |
| eegnet | weighted | 0.740625 | S1=0.6969/S5=0.6969/S9=0.8281 |
| conformer_b2 | unfiltered | 0.678125 | S1=0.6375/S5=0.5750/S9=0.8219 |
| conformer_b2 | filtered | 0.668750 | S1=0.6125/S5=0.6594/S9=0.7344 |
| conformer_b2 | weighted | 0.709375 | S1=0.6656/S5=0.6719/S9=0.7906 |
| raw_patch_transformer | unfiltered | 0.705208 | S1=0.6875/S5=0.6344/S9=0.7937 |
| raw_patch_transformer | filtered | 0.685417 | S1=0.6312/S5=0.6750/S9=0.7500 |
| raw_patch_transformer | weighted | 0.712500 | S1=0.6906/S5=0.6562/S9=0.7906 |

## Weighted minus unfiltered delta

| model | S1 | S5 | S9 | mean_delta |
|:--|--:|--:|--:|--:|
| eegnet | -0.037500 | 0.040625 | -0.021875 | -0.006250 |
| conformer_b2 | 0.028125 | 0.096875 | -0.031250 | 0.031250 |
| raw_patch_transformer | 0.003125 | 0.021875 | -0.003125 | 0.007292 |