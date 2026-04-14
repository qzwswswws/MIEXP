"""
单被试验证运行器
用法: python run_single_subject.py --subject 1 --window_size 8
"""
import argparse
import os, sys, random, datetime, time
import numpy as np
import torch

def main():
    parser = argparse.ArgumentParser(description='单被试 EEG Conformer 验证')
    parser.add_argument('--subject', type=int, default=1, help='被试编号 1-9')
    parser.add_argument('--window_size', type=int, default=8, help='局部注意力窗口大小')
    parser.add_argument('--epochs', type=int, default=None, help='覆盖训练轮数（默认用脚本内值450）')
    args = parser.parse_args()

    # 切换到 baselines 目录（保证相对路径正确）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    sys.path.insert(0, script_dir)

    # 确保 results 目录存在
    os.makedirs('./results', exist_ok=True)

    # 固定随机种子
    seed_n = 42
    print(f'[单被试验证] Subject={args.subject}  window_size={args.window_size}  seed={seed_n}')
    random.seed(seed_n)
    np.random.seed(seed_n)
    torch.manual_seed(seed_n)
    torch.cuda.manual_seed(seed_n)
    torch.cuda.manual_seed_all(seed_n)

    # 动态 patch argparse，让 conformer_copy329 可以 import 而不报错
    import argparse as _ap
    _real_parse = _ap.ArgumentParser.parse_args
    def _fake_parse(self, args_in=None, namespace=None):
        ns = _ap.Namespace()
        ns.window_size = args.window_size
        return ns
    _ap.ArgumentParser.parse_args = _fake_parse

    import conformer_copy329 as m
    _ap.ArgumentParser.parse_args = _real_parse  # 还原

    # 可选：覆盖 epoch 数量以快速验证
    if args.epochs is not None:
        m.ExP.__init__.__globals__  # 无法直接改实例属性，用子类覆盖
        original_init = m.ExP.__init__
        def patched_init(self, nsub, window_size):
            original_init(self, nsub, window_size)
            self.n_epochs = args.epochs
        m.ExP.__init__ = patched_init

    starttime = datetime.datetime.now()
    print(f'开始时间: {starttime.strftime("%Y-%m-%d %H:%M:%S")}')

    exp = m.ExP(nsub=args.subject, window_size=args.window_size)
    if args.epochs is not None:
        exp.n_epochs = args.epochs

    bestAcc, averAcc, Y_true, Y_pred = exp.train()

    endtime = datetime.datetime.now()
    print(f'\n{"="*50}')
    print(f'Subject {args.subject}  window_size={args.window_size}')
    print(f'Best Accuracy : {bestAcc:.4f}  ({bestAcc*100:.2f}%)')
    print(f'Aver Accuracy : {averAcc:.4f}  ({averAcc*100:.2f}%)')
    print(f'Duration      : {endtime - starttime}')
    print(f'{"="*50}')

if __name__ == '__main__':
    main()
