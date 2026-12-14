"""
程序入口（main.py）
==================
只做两件事：把数据读进来，把界面跑起来。
不写业务规则 —— 业务规则在 service.py，数据怎么存归 storage.py。

这叫「组装」：main 是唯一知道 storage 和 ui 都存在的文件。

命令行参数（`python main.py --help` 看全部）：
  --data PATH   指定数据文件，默认 data/dishes.json。
                演示时想用一份干净的测试数据，就 `--data data/demo.json`，
                不会动到正式那本账。
  --version     只打印版本号然后退出。
"""

from __future__ import annotations

import argparse
import sys
from functools import partial
from pathlib import Path

import storage
import ui

# 版本号集中在这里：以前 ui.print_banner 里写死一个 "v1.4"，
# 改版本要记得改两处，早晚忘一处。现在 ui 只负责显示，号码由入口给。
VERSION = "1.5"


def _configure_console_encoding() -> None:
    """把标准输出切到 UTF-8。

    Windows 的 GBK 控制台（尤其是重定向到管道时）遇到 `¥` 这类字符会抛
    UnicodeEncodeError 直接打断程序 —— 表格打了一半就崩。这里统一改成
    UTF-8；改不动就退化成替换字符，宁可显示成 `?` 也不要崩。
    """
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if encoding in ("", "utf8"):
            continue
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """解析命令行参数。单独抽出来是为了能在测试里直接调用它。"""
    parser = argparse.ArgumentParser(
        prog="food-manager",
        description="Food Manager - command line dish management (course team project).",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=storage.DATA_FILE,
        metavar="PATH",
        help="path of the JSON data file (default: data/dishes.json)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"Food Manager {VERSION}",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    _configure_console_encoding()
    args = parse_args(argv)

    # 启动第一行就告诉用户数据到底存在哪儿：出问题时不用猜程序读的是哪个文件
    dishes = storage.load_dishes(args.data)
    print(f"  data file: {args.data}  ({len(dishes)} dishes)")

    # 把「保存到哪一个文件」绑定进保存函数，再交给界面层（依赖注入）。
    # 这样 ui 依旧只负责调用 save(新的列表)，完全不知道数据写去了哪里。
    ui.run(dishes, partial(storage.save_dishes, path=args.data), version=VERSION)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # 用户按 Ctrl+C 或关掉输入流时，干净地退出而不是抛一堆红色报错
        print("\nExited.")
