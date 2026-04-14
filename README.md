# MI Algorithm Workbench

这个目录用于承接论文后续算法推进工作，目标是把旧目录中已经验证过一部分的主线代码、结果摘要和 AI 协作入口收束到一个干净的工作区里。

## 目录说明

- `00_AI_Management/`: AI 协作入口、工作协议、Prompt 模板、进度记录。
- `baselines/`: 当前优先保留的 baseline 主线代码。
- `candidates/`: 论文候选模型代码，优先放 `EdgeMIFormer` 相关实现。
- `preprocessing/`: 数据预处理脚本与辅助文件。
- `results_summaries/`: 从旧目录筛出的结果汇总表，便于后续整理论文表格。
- `visualization/`: 结构图与可视化脚本。
- `runs/`: 后续新实验日志、图表、临时输出建议统一存放在这里。
- `exports/`: ONNX、权重导出、部署中间产物建议统一存放在这里。
- `archive_refs/`: 旧目录来源说明和保留下来的参考记录。

## 当前保留的主线文件

- baseline 候选：`baselines/conformer_copy.py`
- baseline 变体：`baselines/conformer_copy329.py`
- 论文候选模型：`candidates/EdgeMIcformer.py`
- 复杂度工具：`baselines/jisuanliang.py`

## 使用约定

1. 先恢复 baseline，再推进候选模型。
2. 先冻结协议，再做低通道和部署实验。
3. 新实验不要再散落回 `EEGDformer/` 或 `EEG-Conformer/`，统一回写到本工作区。
4. 若数据目录不是默认的 `/home/woqiu/下载/standard_2a_data/`，请先设置环境变量 `BCI2A_DATA_ROOT`。

## 旧目录处理原则

这次整理默认采用“精选复制到新工作区，旧目录保留作归档参考”的策略，避免直接打断历史实验链。
