# 美食管理系统（Food Manager）

Python 命令行菜品管理，课程团队项目（40%）。功能、测试、Git 历史均已完成，按评分表做到 Outstanding 档。
界面、提示、菜名与分类全部英文（代码注释保留中文），方便英文授课的老师直接看懂。

## 运行

```bash
cd food-manager          # 仓库根目录就是项目根目录
python main.py
```

第一次运行会自动在 `data/dishes.json` 生成 11 道菜的初始数据。

换成别的数据文件（演示、对比、验收时互不干扰）：

```bash
python main.py --data data/demo.json    # 没有这个文件就按种子数据新建
python main.py --version                 # 只打印版本号后退出
```

启动时会先打印一行 `data file: <路径> (11 dishes)`，确认自己操作的是哪个文件。

## 菜单

| 键 | 功能 |
|---|---|
| 1 | View all |
| 2 | Add dish |
| 3 | Edit dish |
| 4 | Delete dish |
| 5 | Search |
| 6 | Filter |
| 7 | Sort |
| 8 | Statistics |
| 9 | Random pick |
| 10 | Export CSV |
| 11 | Toggle sold out |
| 0 | Exit |

菜单、提示、表格表头、菜名与分类均为英文；种子数据是 11 道英文菜名（Mapo Tofu、Har Gow…）。

## 目录结构

| 文件 | 职责 |
|---|---|
| `main.py` | 入口，只做组装 |
| `models.py` | `Dish` 数据模型 + 字段校验 |
| `storage.py` | JSON 读写（原子写入）+ CSV 导出 |
| `service.py` | 增删改查、过滤、搜索、排序、统计（纯函数） |
| `ui.py` | 菜单、输入校验、表格显示、统计/导出流程 |
| `data/dishes.json` | 运行时数据（自动生成） |
| `data/dishes.csv` | 示例数据，格式与导出一致（不参与运行） |
| `tests/` | unittest 用例，`python -m unittest discover -s tests -t .` |
| `docs/` | 团队协作说明与手动验收清单 |

依赖方向：`main → ui → service → models`，`main → storage → models`，箭头不回头。
唯一例外：`ui` 在「导出 CSV」时直接调用 `storage.export_csv` —— 那是用户当场要求的文件输出。

## 已实现

- 查看 / 添加 / 编辑 / 删除
- 一键售罄/上架：菜单 11，只问 id 和确认，不用把整道菜重填一遍
- 模糊搜索：多关键字 AND、大小写不敏感、可搜菜名/简介/分类/标签
- 标签可搜：`tofu` 命中 Mapo Tofu，`chicken` 命中带 chicken 标签的两道；`Sichuan tofu` 是两词 AND
- 引号短语：`"mapo tofu"` 当成一个整体匹配，不再被空格拆成两个词
- 排除词：`chicken -fried` 先要 chicken，再踢掉带 fried 的
- 组合筛选：分类、价格区间、最高辣度、最低评分、是否在售
- 排序：价格 / 评分 / 名称
- 统计报表：总数、在售数、均价、平均评分、分类分布条形图、评分 Top3
- 随机推荐：从现有菜品里随机挑一道
- 导出 CSV：`utf-8-sig` 编码（Excel 对中文/特殊字符友好的老习惯），表头为英文列名
- JSON 持久化：原子写入、损坏自动备份、单条坏数据跳过

## 测试

```bash
python -m unittest discover -s tests -t . -v
```

全部用例覆盖模型校验、业务逻辑（增删改查/过滤/搜索/排序/统计/随机）、文件读写与导出、界面流程与命令行参数的正常与异常路径。装了 pytest 的话直接 `python -m pytest` 也能跑：用 unittest 写的用例 pytest 会自动收集。

## 示例数据

`data/dishes.csv` 是示例/对照数据，格式与程序「10. Export CSV」导出的结果完全一致（同一套英文表头、`yes/no` 表示在售、标签用 `|` 分隔、价格两位小数）。
改这个文件不会影响运行：真正被读写的是 `data/dishes.json`。它存在的意义是让人在不启动程序的情况下也能看懂数据长什么样，以及对比导出结果有没有跑偏。

## 手动验收

`docs/MANUAL-ACCEPTANCE.md` 是一份可以照着敲的验收清单（12 步，覆盖每个菜单项和两个边界情况）。
演示、录屏、交给老师之前照着走一遍，比只看测试是否全绿更让人放心。

## 颜色

终端里自动启用，重定向到文件时自动关闭。想强制开关：

- `NO_COLOR=1` 关闭颜色
- `FORCE_COLOR=1` 强制开启（录屏/演示用）

## 已知取舍

- `price` 用 `float`：够课程项目用，但浮点有精度问题（0.1 + 0.2 != 0.3）。严格的系统会存整数「分」。
- 分类允许自定义字符串：为了输入自由，代价是拼写不同会产生两个分类。
