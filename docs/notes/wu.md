# Wu Haoyang (吴昊阳)

- Role: sample data and documentation
- Student ID: 202683900019
- Modules: `data/dishes.csv`（示例数据）、`README.md`、`docs/MANUAL-ACCEPTANCE.md`

## 我做了什么

1. **示例数据对齐导出格式**：原来的 `data/dishes.csv` 是中文表头 + 中文菜名，
   跟程序「10. Export CSV」导出的结果（英文表头、`yes/no`、`|` 分隔标签、两位小数）
   完全对不上，谁拿它当参照都会被误导。现在这份文件就是按导出的真实格式重新生成的，
   11 条数据与 `storage.SEED_DISHES` 一一对应。
2. **README 补齐运行说明**：原来说明里的 `cd 2026-11-10-food-management-project` 是错的
   （仓库根目录就是项目根目录），补上 `--data` / `--version` 两个参数和启动时的数据文件提示，
   菜单表补第 11 项，功能清单补售罄切换、引号短语、排除词、最低评分筛选。
3. **新增手动验收清单** `docs/MANUAL-ACCEPTANCE.md`：20 个可照敲的步骤，
   分 A–F 六组，覆盖每个菜单项和边界情况，末尾留验收记录表。

## 验收范围

- 数据文件改动不影响任何代码路径，`data/dishes.json` 才是运行时数据。
- 文档里的命令我自己跑过：`python main.py --version`、`--data data/accept.json`、
  导出 CSV 与 `data/dishes.csv` 逐行比对一致。
