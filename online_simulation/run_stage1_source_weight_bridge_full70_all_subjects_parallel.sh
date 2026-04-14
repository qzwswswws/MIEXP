#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

PYTHON_CMD="/home/woqiu/anaconda3/envs/eegconformer/bin/python"
SUBJECTS="1 2 3 4 5 6 7 8 9"

# Seed 42
$PYTHON_CMD -u online_simulation/run_stage1_source_weight_bridge.py \
    --subjects $SUBJECTS \
    --seed 42 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --resume \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed42_all_subjects_controls > run_full70_all_subjects_seed42.log 2>&1 &
PID1=$!

# Seed 43
$PYTHON_CMD -u online_simulation/run_stage1_source_weight_bridge.py \
    --subjects $SUBJECTS \
    --seed 43 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --resume \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed43_all_subjects_controls > run_full70_all_subjects_seed43.log 2>&1 &
PID2=$!

# Seed 44
$PYTHON_CMD -u online_simulation/run_stage1_source_weight_bridge.py \
    --subjects $SUBJECTS \
    --seed 44 \
    --pretrain_epochs 15 \
    --stage1_epochs 20 \
    --max_rounds 70 \
    --conditions unweighted_source weighted_source random_source weight_decay_source \
    --strategies pretrained_upper_refit_no_ea \
    --resume \
    --output_root online_simulation/stage1_source_weight_bridge_full70/seed44_all_subjects_controls > run_full70_all_subjects_seed44.log 2>&1 &
PID3=$!

echo "Started parallel all-subject runs: $PID1 $PID2 $PID3"
wait $PID1
wait $PID2
wait $PID3

echo "All seeds finished. Generating all-subject plots and report..."
$PYTHON_CMD visualization/plot_stage1_source_bridge_full70_controls.py \
    --subjects 1 2 3 4 5 6 7 8 9 \
    --subject-tag all_subjects \
    --subject-label S1-S9 \
    --output-label seed42_43_44_all_subjects

echo "Full70 all-subject experiment completed."
