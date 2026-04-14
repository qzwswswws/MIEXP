"""
批量运行 Subject 2~9（Subject 1 已完成）
用法: python run_all_remaining.py --window_size 8
"""
import argparse
import os, sys, random, datetime, time
import numpy as np
import torch

def run_subject(subject_id, window_size):
    """运行单个被试并返回结果"""
    # 固定随机种子
    seed_n = 42
    random.seed(seed_n)
    np.random.seed(seed_n)
    torch.manual_seed(seed_n)
    torch.cuda.manual_seed(seed_n)
    torch.cuda.manual_seed_all(seed_n)

    # 清理 GPU 缓存
    torch.cuda.empty_cache()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, script_dir)
    import conformer_copy329 as m

    starttime = datetime.datetime.now()
    print(f'\n{"="*60}')
    print(f'  开始训练 Subject {subject_id}  window_size={window_size}  seed={seed_n}')
    print(f'  时间: {starttime.strftime("%Y-%m-%d %H:%M:%S")}')
    print(f'{"="*60}')

    exp = m.ExP(nsub=subject_id, window_size=window_size)
    bestAcc, averAcc, Y_true, Y_pred = exp.train()

    endtime = datetime.datetime.now()
    duration = endtime - starttime
    print(f'\n  Subject {subject_id} 完成: Best={bestAcc:.4f} ({bestAcc*100:.2f}%)  Aver={averAcc:.4f}  耗时={duration}')

    return {
        'subject': subject_id,
        'best_acc': bestAcc,
        'aver_acc': averAcc,
        'duration': str(duration),
        'seed': seed_n,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--window_size', type=int, default=8)
    parser.add_argument('--epochs', type=int, default=250,
                        help='训练轮数（Subject 1 分析表明 250 epoch 已收敛）')
    parser.add_argument('--subjects', type=str, default='2,3,4,5,6,7,8,9',
                        help='要跑的被试编号，逗号分隔，如 2,3,4')
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    os.makedirs('./results', exist_ok=True)

    # Monkey-patch argparse for conformer_copy329 import
    import argparse as _ap
    _real_parse = _ap.ArgumentParser.parse_args
    def _fake_parse(self, args_in=None, namespace=None):
        ns = _ap.Namespace()
        ns.window_size = args.window_size
        return ns
    _ap.ArgumentParser.parse_args = _fake_parse
    import conformer_copy329  # trigger import
    _ap.ArgumentParser.parse_args = _real_parse

    subjects = [int(x.strip()) for x in args.subjects.split(',')]
    results = []

    # Subject 1 已完成的结果直接纳入
    results.append({
        'subject': 1,
        'best_acc': 0.8506944444444444,
        'aver_acc': 0.7346759259259262,
        'duration': '0:05:49',
        'seed': 42,
    })

    print(f'计划运行 Subject: {subjects}')
    print(f'window_size = {args.window_size}')
    total_start = datetime.datetime.now()

    for sid in subjects:
        try:
            result = run_subject(sid, args.window_size)
            results.append(result)
        except Exception as e:
            print(f'\n*** Subject {sid} 失败: {e} ***')
            results.append({
                'subject': sid,
                'best_acc': -1,
                'aver_acc': -1,
                'duration': 'FAILED',
                'seed': 42,
            })

    total_end = datetime.datetime.now()

    # 汇总输出
    print(f'\n\n{"="*70}')
    print(f'  全部完成！window_size={args.window_size}  总耗时: {total_end - total_start}')
    print(f'{"="*70}')
    print(f'{"Subject":>10} {"Best Acc":>12} {"Aver Acc":>12} {"Duration":>15}')
    print(f'{"-"*10:>10} {"-"*12:>12} {"-"*12:>12} {"-"*15:>15}')

    valid_results = []
    for r in sorted(results, key=lambda x: x['subject']):
        if r['best_acc'] >= 0:
            valid_results.append(r)
        status = f"{r['best_acc']*100:.2f}%" if r['best_acc'] >= 0 else "FAILED"
        aver_status = f"{r['aver_acc']*100:.2f}%" if r['aver_acc'] >= 0 else "FAILED"
        print(f"{r['subject']:>10} {status:>12} {aver_status:>12} {r['duration']:>15}")

    if valid_results:
        avg_best = sum(r['best_acc'] for r in valid_results) / len(valid_results)
        avg_aver = sum(r['aver_acc'] for r in valid_results) / len(valid_results)
        print(f'{"-"*10:>10} {"-"*12:>12} {"-"*12:>12} {"-"*15:>15}')
        print(f'{"平均":>10} {avg_best*100:.2f}%{"":>5} {avg_aver*100:.2f}%')

    # 保存到文件
    summary_path = f'./results/all_subjects_ws{args.window_size}_summary.txt'
    with open(summary_path, 'w') as f:
        f.write(f'window_size={args.window_size}\n')
        f.write(f'total_duration={total_end - total_start}\n\n')
        f.write(f'Subject,BestAcc,AverAcc,Duration,Seed\n')
        for r in sorted(results, key=lambda x: x['subject']):
            f.write(f"{r['subject']},{r['best_acc']},{r['aver_acc']},{r['duration']},{r['seed']}\n")
        if valid_results:
            f.write(f'\nAvg Best Acc: {avg_best:.6f}\n')
            f.write(f'Avg Aver Acc: {avg_aver:.6f}\n')
    print(f'\n结果已保存到: {summary_path}')


if __name__ == '__main__':
    main()
