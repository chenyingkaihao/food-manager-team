"""ui.py 的流程测试，外加 main.py 的命令行参数解析。

界面层平时最难测（要真的打字、真的盯屏幕），但它的每个 flow 其实都是
「收一个列表 → 问几个问题 → 调 save(新列表)」的纯流程。
把 input() 和 save 换掉，就能在没有终端的情况下断言：
  - 该保存的改了没有；
  - 不该保存的（用户取消、id 不存在）有没有误写。
这类测试的价值不在覆盖率，而在「重构 ui 时不用手动点十遍菜单」。
"""

import contextlib
import io
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import main
import storage
import ui
from models import Dish

TMP = Path(__file__).resolve().parent / "_tmp"


def make_dishes() -> list[Dish]:
    return [
        Dish(1, "Mapo Tofu", "Sichuan", 28, 2, 4.8, True, ["tofu"], "spicy"),
        Dish(2, "Har Gow", "Cantonese", 22, 0, 4.9, False, ["dim sum"], "shrimp"),
    ]


def feed(*answers: str):
    """把一串键盘输入伪装成 input() 的返回值：第 n 次 input() 拿第 n 个答案。"""
    return patch("builtins.input", side_effect=list(answers))


class TestToggleAvailable(unittest.TestCase):
    """菜单 11：把一道菜在在售 / 售罄之间切换。"""

    def test_售罄的菜会被重新上架(self):
        saved: list[list[Dish]] = []
        with feed("2", ""), contextlib.redirect_stdout(io.StringIO()):
            # "" 表示 ask_yes_no 直接回车 = 用默认值 True
            ui.toggle_available_flow(make_dishes(), saved.append)

        self.assertEqual(len(saved), 1)
        self.assertTrue(saved[0][1].available)    # 2 号原来是停售
        self.assertTrue(saved[0][0].available)    # 1 号本来在售，不该被碰

    def test_在售的菜会被标成售罄(self):
        saved: list[list[Dish]] = []
        with feed("1", "y"), contextlib.redirect_stdout(io.StringIO()):
            ui.toggle_available_flow(make_dishes(), saved.append)

        self.assertFalse(saved[0][0].available)
        self.assertEqual(saved[0][0].id, 1)

    def test_用户取消时不保存(self):
        saved: list[list[Dish]] = []
        with feed("2", "n"), contextlib.redirect_stdout(io.StringIO()):
            ui.toggle_available_flow(make_dishes(), saved.append)

        self.assertEqual(saved, [])

    def test_id_不存在时不保存(self):
        saved: list[list[Dish]] = []
        with feed("99"), contextlib.redirect_stdout(io.StringIO()):
            ui.toggle_available_flow(make_dishes(), saved.append)

        self.assertEqual(saved, [])


class TestExportCsvFlow(unittest.TestCase):
    """菜单 10：导出 CSV 的文件名处理。"""

    def setUp(self):
        shutil.rmtree(TMP, ignore_errors=True)
        TMP.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(TMP, ignore_errors=True)

    def test_文件名没后缀时自动补_csv(self):
        with patch.object(storage, "DATA_DIR", TMP), \
                feed("menu"), contextlib.redirect_stdout(io.StringIO()):
            ui.export_csv_flow(make_dishes())

        self.assertTrue((TMP / "menu.csv").exists())

    def test_已经带后缀时不重复添加(self):
        with patch.object(storage, "DATA_DIR", TMP), \
                feed("today.CSV"), contextlib.redirect_stdout(io.StringIO()):
            ui.export_csv_flow(make_dishes())

        self.assertTrue((TMP / "today.CSV").exists())

    def test_空列表不导出也不问文件名(self):
        # 不给 feed 任何答案：只要它调用了 input() 就会抛 StopIteration
        with feed(), contextlib.redirect_stdout(io.StringIO()):
            ui.export_csv_flow([])

        self.assertEqual(list(TMP.iterdir()), [])


class TestMenuWiring(unittest.TestCase):
    """菜单和 run() 的分发有没有对上。"""

    def test_菜单项的按键齐全且不重复(self):
        keys = [key for key, _ in ui.MENU_ITEMS]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(keys, ["1", "2", "3", "4", "5", "6", "7",
                               "8", "9", "10", "11", "0"])

    def test_每个功能都有对应的分发分支(self):
        # 菜单里有几项，run() 里就应该有几个 choice 分支（含 0=退出）
        source = Path(ui.__file__).read_text(encoding="utf-8")
        for key, _ in ui.MENU_ITEMS:
            if key == "0":
                continue
            # 菜单第一项用的是 if，其余是 elif，所以这里只认 choice == "n"
            self.assertIn(f'choice == "{key}"', source)

    def test_回车选_0_能干净退出(self):
        with feed("0"), contextlib.redirect_stdout(io.StringIO()):
            ui.run(make_dishes(), lambda dishes: None, version="9.9")
        # 走到这里没抛异常就算通过


class TestCommandLine(unittest.TestCase):
    """main.py 的 --data / --version 解析。"""

    def test_默认数据文件是_data_dishes_json(self):
        self.assertEqual(main.parse_args([]).data, storage.DATA_FILE)

    def test_可以指定别的数据文件(self):
        self.assertEqual(main.parse_args(["--data", "demo.json"]).data, Path("demo.json"))

    def test_版本号参数直接退出(self):
        with contextlib.redirect_stdout(io.StringIO()) as buffer:
            with self.assertRaises(SystemExit):
                main.parse_args(["--version"])
        self.assertIn(main.VERSION, buffer.getvalue())

    def test_data_后面少给一个值时报错退出(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main.parse_args(["--data"])


if __name__ == "__main__":
    unittest.main()
