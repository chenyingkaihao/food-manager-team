# 手动验收清单（Manual Acceptance）

目的：让任何一个人（包括老师、助教、没写过这份代码的队友）都能在不读源码的情况下，
用 10 分钟确认「程序是好的」。

原则：

- 每一条都写清**输入**和**该看到什么**，看到的不一样就是缺陷。
- 用独立数据文件验收，不污染默认的 `data/dishes.json`：

```bash
python main.py --data data/accept.json
```

`data/accept.json` 不存在时会自动按种子数据新建 11 道菜，验收完直接删掉这个文件即可。

---

## A. 启动

| # | 操作 | 该看到 |
|---|---|---|
| A1 | `python main.py --version` | 打印版本号后直接退出，不进菜单 |
| A2 | `python main.py --data data/accept.json` | 先打印 `data file: data\accept.json  (11 dishes)`，再打印横幅和 12 项菜单 |
| A3 | 看菜单 | 1–11 加 0，无重复、无缺号；最后一项是 `[0] Exit` |

## B. 查看与新增

| # | 操作 | 该看到 |
|---|---|---|
| B1 | 选 `1` | 7 列表格（ID / Dish / Category / Price / Spicy / Rating / Stock），先 11 行，末行 `11 dishes` |
| B2 | 选 `2`，Name 输入 `Test Noodles`，其余直接回车 | 分类默认 Other、辣度 0、评分 5.0、在售 yes；提示 `Added #12 Test Noodles`，再选 `1` 能看到第 12 行 |
| B3 | 选 `2`，Name 直接回车 | 提示名称不能为空、取消，库里仍是 11 道 |
| B4 | 选 `2`，Price 输入 `abc` | 提示不是数字并**再次询问**，程序不退出 |

## C. 编辑、删除、售罄

| # | 操作 | 该看到 |
|---|---|---|
| C1 | 选 `3`，ID 输 `12`，Price 输 `18.5`，其余回车 | 提示 `Updated #12 Test Noodles`，选 `1` 看到价格变 18.50 |
| C2 | 选 `11`，ID 输 `1`，确认回车（默认 Yes） | 提示 `#1 Mapo Tofu is now sold out`，表格里 1 号 Stock 变 no |
| C3 | 选 `11`，ID 输 `1`，确认输 `y` | 又变回在售（这是 toggle，不是单向停售） |
| C4 | 选 `11`，ID 输 `99` | 提示没有这个 id，不保存、不崩 |
| C5 | 选 `4`，ID 输 `12`，确认输 `y` | 提示 `Deleted #12 Test Noodles`，库里回到 11 道；**再新增时 id 不回收**，仍是 13 |

## D. 搜索与筛选

| # | 操作 | 该看到 |
|---|---|---|
| D1 | 选 `5`，关键字 `tofu` | 命中 1 道（Mapo Tofu） |
| D2 | 选 `5`，关键字 `"mapo tofu"`（带双引号） | 命中 1 道；引号把两个词当成一个整体 |
| D3 | 选 `5`，关键字 `chicken -fried` | 只留下带 chicken 且不含 fried 的菜（Kung Pao Chicken、White Cut Chicken） |
| D4 | 选 `6`，分类 `Sichuan`、其它回车 | 命中 3 道川菜 |
| D5 | 选 `6`，Min price 输 `100`、Max price 输 `10` | 提示最低价不能大于最高价，回到菜单，程序不崩 |
| D6 | 选 `6`，Min rating 输 `4.7` | 只留下评分 ≥ 4.7 的菜 |

## E. 排序、统计、随机、导出

| # | 操作 | 该看到 |
|---|---|---|
| E1 | 选 `7` → 1.Price → 2.Descending | 价格从 88.00 排到 8.00 |
| E2 | 选 `8` | 总数 11（在售 10）、均价、平均评分、9 个分类的条形图、评分 Top3 |
| E3 | 选 `9` | 随机展示一道菜的详情，多次选择结果会变 |
| E4 | 选 `10`，文件名输 `accept` | 自动补成 `accept.csv` 并落在 `data/` 下，提示导出 11 道 |
| E5 | 用记事本/Excel 打开 `data/accept.csv` | 表头是 `id,name,category,price,spicy,rating,available,tags,description`，在售列是 yes/no，中文不��码 |

## F. 边界

| # | 操作 | 该看到 |
|---|---|---|
| F1 | 菜单里输 `abc` 或 `99` | 提示选项不合法（`Invalid option, enter 0-11.`）、重新询问，不退出 |
| F2 | 选 `0` | 打印 `Goodbye!` 后正常退出，退出码 0 |
| F3 | 运行中按 `Ctrl+C` | 打印换行 + `Exited.`，不留半截的 json |

---

## 验收记录

| 日期 | 验收人 | 数据文件 | 结果 | 备注 |
|---|---|---|---|---|
| | | | | |
