# Selection Manifest

本工作区当前主要从 `EEGDformer/` 中抽取了以下主线内容：

- `conformer_copy.py`: baseline 候选主入口
- `conformer_copy329.py`: 带窗口参数的 baseline 变体
- `EdgeMIcformer.py`: 论文候选模型入口
- `jisuanliang.py`: 复杂度统计工具
- `rms_norm.py`: baseline 依赖
- `eun.sh`: 旧批量扫参脚本
- `results_summaries/*.csv`: 旧实验的汇总结果

没有直接迁入的内容主要包括：

- 大量 `logs*` 历史运行目录
- 早期 ICA 分支
- 结果不完整或命名混乱的旧图片与空日志

处理原则：

- 新工作区承接“后续推进”。
- 旧目录继续保留，作为历史归档和回溯参考。
