#!/bin/bash
# 文件名: run_experiments.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

MAX_RETRIES=5

for WINDOW_SIZE in {1..25}; do
    ATTEMPT=1
    SUCCESS=false
    
    while [ $ATTEMPT -le $MAX_RETRIES ]; do
        echo "尝试执行 window_size=${WINDOW_SIZE} (第 ${ATTEMPT} 次尝试)"
        
        # 使用CUDA_VISIBLE_DEVICES控制GPU内存
        CUDA_VISIBLE_DEVICES=0 python conformer_copy329.py \
            --window_size $WINDOW_SIZE \
        
        if [ $? -eq 0 ]; then
            SUCCESS=true
            echo "window_size=${WINDOW_SIZE} 执行成功"
            break
        else
            echo "window_size=${WINDOW_SIZE} 第 ${ATTEMPT} 次尝试失败"
            ((ATTEMPT++))
            

        fi
    done
    
    if ! $SUCCESS; then
        echo "警告：window_size=${WINDOW_SIZE} 在 ${MAX_RETRIES} 次尝试后仍失败"
    fi
done

echo "所有参数执行完成"
