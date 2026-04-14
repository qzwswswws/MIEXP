# 9被试柱形图数据说明

- 传统方法：`CSP+LDA`，协议为同被试 `T -> E`，不做留一。
- `EEGNet / Conformer / Raw-Patch Transformer`：使用 `LOSO unfiltered` 的 held-out `E.mat` test accuracy。

## 平均准确率

- `CSP+LDA (T->E)`: `0.7026`
- `EEGNet (LOSO)`: `0.7315`
- `Conformer (LOSO)`: `0.7088`
- `Raw-Patch Transformer (LOSO)`: `0.6912`

## 文件

- 图：`/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/subject9_method_bar_seed42.png`
- 数据：`/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Subject9_Method_Bar_SourceData_seed42.csv`
