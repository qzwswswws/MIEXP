#!/bin/bash
set -e

PYTHON_CMD="/home/woqiu/anaconda3/envs/eegconformer/bin/python"

# Seed 42
$PYTHON_CMD online_simulation/run_stage1_source_weight_bridge.py \
    --subjects 1 5 9 \
    --seed 42 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed42_s1_s5_s9_controls > run_seed42.log 2>&1 &
PID1=$!

# Seed 43
$PYTHON_CMD online_simulation/run_stage1_source_weight_bridge.py \
    --subjects 1 5 9 \
    --seed 43 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed43_s1_s5_s9_controls > run_seed43.log 2>&1 &
PID2=$!

# Seed 44
$PYTHON_CMD online_simulation/run_stage1_source_weight_bridge.py \
    --subjects 1 5 9 \
    --seed 44 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed44_s1_s5_s9_controls > run_seed44.log 2>&1 &
PID3=$!

echo "Started parallel runs: $PID1 $PID2 $PID3"
wait $PID1
wait $PID2
wait $PID3

echo "All seeds finished. Generating plots and report..."
$PYTHON_CMD visualization/plot_stage1_source_bridge_full70_controls.py

echo "Experiment full-70 parallel completed."
