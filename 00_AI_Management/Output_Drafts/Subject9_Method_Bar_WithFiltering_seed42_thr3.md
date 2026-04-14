# 9被试柱形图（含 filtered / weighted）

- 传统方法：`CSP+LDA`，协议为同被试 `T -> E`，不做留一。
- `EEGNet / ConformerB2 / Raw-Patch Transformer`：使用 `LOSO`，并展示 `unfiltered / filtered / weighted`。

## 平均准确率

- `CSP+LDA (T->E)`: `0.7026`
- `EEGNet unfiltered`: `0.7315`
- `EEGNet filtered`: `0.6370`
- `EEGNet weighted`: `0.7241`
- `Conformer unfiltered`: `0.7083`
- `Conformer filtered`: `0.6934`
- `Conformer weighted`: `0.6992`
- `RawPatch unfiltered`: `0.6912`
- `RawPatch filtered`: `0.6676`
- `RawPatch weighted`: `0.6830`

## 文件

- 图：`/home/woqiu/下载/git/MI_Algorithm_Workbench/visualization/subject9_method_bar_with_filtering_seed42_thr3.png`
- 数据：`/home/woqiu/下载/git/MI_Algorithm_Workbench/00_AI_Management/Output_Drafts/Subject9_Method_Bar_WithFiltering_SourceData_seed42_thr3.csv`
