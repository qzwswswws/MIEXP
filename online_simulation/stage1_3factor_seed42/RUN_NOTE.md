# Stage-1 3Factor Weighted Refit Runs

## Purpose

Evaluate whether 3-factor weighted replay improves the two informative stage-1 refit arms under the current pseudo-online protocol.

## Protocol

- Dataset: BCI Competition IV 2b
- Subjects: `S1`, `S5`, `S9`
- Seed: `42`
- Initial calibration: `B0 = 20 trials`
- Online batch size: `10 trials / round`
- Max rounds: `69`
- Train epochs per round: `20`
- Backbone: `ConformerB2`
- Refit scope: last `2` encoder blocks + head

## Strategies

- `pretrained_upper_refit_no_ea_3factor`
- `pretrained_online_ea_upper_refit_3factor`

## 3-Factor Weighting

- `w_time`: round-dependent recency decay
- `w_loss`: EMA-based downweighting for persistently high-loss trials
- `w_proto`: class-conditional prototype-consistency downweighting

Final sample weight:

`w_final = clip(normalize_cls(normalize_global(w_time * w_loss * w_proto)), 0.25, 2.5)`

## Raw Outputs Per Subject

Each subject directory contains:

- `subX_stage1_rounds.csv`: raw round accuracy
- `subX_stage1_summary.csv`: summary metrics
- `subX_stage1_curve.png`: curve plot
- `subX_stage1_weight_trace.csv`: per-history-trial raw weight log
- `subX_stage1_weight_round_summary.csv`: per-round weight summary

## Pretrain Weights

- `sub1`: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub1/loso_exclude_sub1.pt`
- `sub5`: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub5/loso_exclude_sub5.pt`
- `sub9`: `/home/woqiu/下载/git/MI_Algorithm_Workbench/online_simulation/overnight_runs/no_ea_subject_sweep_20260408_v2/sub9/loso_exclude_sub9.pt`
