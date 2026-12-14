"""service.py 的单元测试。

service 全是纯函数，所以这一组测试最省事：构造几个 Dish，直接断言返回的列表。
不需要文件、不需要终端、不需要网络 —— 这就是「把业务逻辑和 I/O 分开」的回报。
"""

import unittest

from models import Dish
from service import (
    add_dish,
    delete_dish,
    filter_dishes,
    find_by_id,
    next_id,
    random_dish,
    search_dishes,
    sort_dishes,
    stats,
    update_dish,
)


def make_dishes() -> list[Dish]:
    """每次调用都返回一份全新的数据，避免测试之间互相污染。"""
    return [
        Dish(1, "麻婆豆腐", "Sichuan", 28, 2, 4.8, True, ["下饭", "招牌"], "麻辣鲜香"),
        Dish(2, "白切鸡", "Cantonese", 48, 0, 4.5, True, ["清淡"], "皮爽肉滑"),
        Dish(3, "剁椒鱼头", "Hunan", 68, 3, 4.6, False, ["招牌"], "鲜辣"),
        Dish(4, "Tiramisu", "Western", 26, 0, 4.8, True, ["Dessert"], "coffee"),
    ]


class TestNextId(unittest.TestCase):
    def test_空列表从1开始(self):
        self.assertEqual(next_id([]), 1)

    def test_取最大id加一(self):
        self.assertEqual(next_id(make_dishes()), 5)

    def test_有空洞时也不会重复(self):
        # 删掉中间一条后，下一个 id 仍然应该比现有最大 id 大
        dishes = delete_dish(make_dishes(), 2)
        self.assertEqual(next_id(dishes), 5)


class TestFindById(unittest.TestCase):
    def test_能找到(self):
        dish = find_by_id(make_dishes(), 2)
        self.assertIsNotNone(dish)
        self.assertEqual(dish.name, "白切鸡")

    def test_找不到返回_None(self):
        self.assertIsNone(find_by_id(make_dishes(), 99))


class TestAddUpdateDelete(unittest.TestCase):
    def test_添加不会修改原列表(self):
        dishes = make_dishes()
        new_dish = Dish(5, "酸梅汤", "Drinks", 8)
        result = add_dish(dishes, new_dish)
        self.assertEqual(len(result), 5)
        self.assertEqual(len(dishes), 4)  # 原列表保持 4 条，纯函数

    def test_按_id_更新且保持顺序(self):
        dishes = make_dishes()
        updated = Dish(2, "白切鸡", "Cantonese", 52, 0, 4.6, True, ["清淡"], "涨价了")
        result = update_dish(dishes, updated)
        self.assertEqual([d.id for d in result], [1, 2, 3, 4])
        self.assertEqual(result[1].price, 52)

    def test_更新不存在的_id_不改变任何数据(self):
        dishes = make_dishes()
        result = update_dish(dishes, Dish(99, "幽灵菜", "Other", 10))
        self.assertEqual([d.id for d in result], [1, 2, 3, 4])

    def test_删除指定_id(self):
        result = delete_dish(make_dishes(), 2)
        self.assertEqual([d.id for d in result], [1, 3, 4])

    def test_删除不存在的_id_不报错也不改变数据(self):
        result = delete_dish(make_dishes(), 99)
        self.assertEqual(len(result), 4)


class TestFilter(unittest.TestCase):
    def test_不给条件时返回全部(self):
        self.assertEqual(len(filter_dishes(make_dishes())), 4)

    def test_按分类筛选(self):
        result = filter_dishes(make_dishes(), category="Sichuan")
        self.assertEqual([d.id for d in result], [1])

    def test_价格区间边界包含等于(self):
        result = filter_dishes(make_dishes(), min_price=28, max_price=48)
        self.assertEqual([d.id for d in result], [1, 2])

    def test_最高辣度是上限(self):
        self.assertEqual([d.id for d in filter_dishes(make_dishes(), max_spicy=1)], [2, 4])

    def test_只看在售(self):
        self.assertEqual([d.id for d in filter_dishes(make_dishes(), available_only=True)],
                         [1, 2, 4])

    def test_多条件组合(self):
        result = filter_dishes(make_dishes(), category="Cantonese", max_price=50, available_only=True)
        self.assertEqual([d.id for d in result], [2])

    def test_条件互不满足时返回空列表(self):
        # 条件各自合法、只是没有菜同时满足 —— 这种情况仍然返回空列表
        result = filter_dishes(make_dishes(), category="Hunan", available_only=True)
        self.assertEqual(result, [])

    def test_价格区间填反时改为抛异常(self):
        # 行为变更（本次 PR）：区间填反属于「调用方写错」，不再静默返回空列表。
        # 原来的断言是 assertEqual(result, [])，会让人误以为「店里确实没有这个价位的菜」。
        with self.assertRaises(ValueError):
            filter_dishes(make_dishes(), min_price=100, max_price=10)

    def test_不存在的分类返回空列表(self):
        self.assertEqual(filter_dishes(make_dishes(), category="火星菜"), [])


class TestSearch(unittest.TestCase):
    def test_按菜名部分匹配(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "豆腐")], [1])

    def test_按简介部分匹配(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "皮爽")], [2])

    def test_按标签匹配(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "招牌")], [1, 3])

    def test_按分类匹配(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "Cantonese")], [2])

    def test_英文不分大小写(self):
        for keyword in ("Tiramisu", "tiramisu", "TIRAMISU"):
            with self.subTest(keyword=keyword):
                self.assertEqual([d.id for d in search_dishes(make_dishes(), keyword)], [4])

    def test_多个关键字必须全部命中(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "Sichuan 豆腐")], [1])
        self.assertEqual(search_dishes(make_dishes(), "Sichuan 白切鸡"), [])

    def test_空关键字返回空列表(self):
        self.assertEqual(search_dishes(make_dishes(), ""), [])
        self.assertEqual(search_dishes(make_dishes(), "   "), [])

    def test_没找到时返回空列表(self):
        self.assertEqual(search_dishes(make_dishes(), "不存在的菜"), [])

    def test_搜索不会修改原列表(self):
        dishes = make_dishes()
        search_dishes(dishes, "招牌")
        self.assertEqual(len(dishes), 4)


class TestSort(unittest.TestCase):
    def test_按价格升序(self):
        self.assertEqual([d.id for d in sort_dishes(make_dishes(), by="price")], [4, 1, 2, 3])

    def test_按价格降序(self):
        self.assertEqual(
            [d.id for d in sort_dishes(make_dishes(), by="price", reverse=True)],
            [3, 2, 1, 4],
        )

    def test_按评分排序(self):
        self.assertEqual([d.id for d in sort_dishes(make_dishes(), by="rating")],
                         [2, 3, 1, 4])

    def test_按名称排序(self):
        dishes = [
            Dish(1, "Banana", "Snacks", 5),
            Dish(2, "Apple", "Snacks", 4),
            Dish(3, "Cherry", "Snacks", 6),
        ]
        self.assertEqual([d.id for d in sort_dishes(dishes, by="name")], [2, 1, 3])

    def test_不支持的排序字段抛异常(self):
        with self.assertRaises(ValueError):
            sort_dishes(make_dishes(), by="不存在的字段")

    def test_排序不修改原列表顺序(self):
        dishes = make_dishes()
        sort_dishes(dishes, by="price")
        self.assertEqual([d.id for d in dishes], [1, 2, 3, 4])


class TestStats(unittest.TestCase):
    def test_空列表返回零值(self):
        data = stats([])
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["avg_price"], 0.0)
        self.assertEqual(data["top_rated"], [])

    def test_计数与平均(self):
        data = stats(make_dishes())
        self.assertEqual(data["count"], 4)
        self.assertEqual(data["available"], 3)
        self.assertEqual(data["avg_price"], 42.5)
        self.assertEqual(data["avg_rating"], round((4.8 + 4.5 + 4.6 + 4.8) / 4, 2))

    def test_分类数量不同时多的排前面(self):
        dishes = [
            Dish(1, "A", "Sichuan", 10),
            Dish(2, "B", "Sichuan", 10),
            Dish(3, "C", "Cantonese", 10),
        ]
        self.assertEqual(list(stats(dishes)["by_category"].items()), [("Sichuan", 2), ("Cantonese", 1)])

    def test_评分最高只取三道且按评分降序(self):
        data = stats(make_dishes())
        self.assertEqual(len(data["top_rated"]), 3)
        self.assertEqual([d.rating for d in data["top_rated"]], [4.8, 4.8, 4.6])


class TestRandomDish(unittest.TestCase):
    def test_空列表返回_None(self):
        self.assertIsNone(random_dish([]))

    def test_返回的永远是列表里的元素(self):
        dishes = make_dishes()
        for _ in range(20):
            self.assertIn(random_dish(dishes), dishes)

    def test_同一个随机种子结果可复现(self):
        import random as _random

        first = random_dish(make_dishes(), _random.Random(42))
        second = random_dish(make_dishes(), _random.Random(42))
        self.assertEqual(first.id, second.id)


class TestFilterByRating(unittest.TestCase):
    """新增的 min_rating 参数：评分下限（闭区间）。"""

    def test_评分下限是闭区间(self):
        # 4.6 分的那道菜必须留下，否则「不低于 4.6」就名不副实
        ids = [d.id for d in filter_dishes(make_dishes(), min_rating=4.6)]
        self.assertEqual(ids, [1, 3, 4])

    def test_评分下限等于最低分时全部命中(self):
        self.assertEqual(len(filter_dishes(make_dishes(), min_rating=4.5)), 4)

    def test_评分下限高于所有菜时返回空(self):
        self.assertEqual(filter_dishes(make_dishes(), min_rating=5.0), [])

    def test_评分与在售条件同时生效(self):
        # 3 号评分够但停售，应该被 available_only 过滤掉
        ids = [d.id for d in filter_dishes(
            make_dishes(), min_rating=4.6, available_only=True)]
        self.assertEqual(ids, [1, 4])

    def test_评分下限与价格上限同时生效(self):
        # 4.6 分以上：1/3/4；再限价格不超过 48：3 号 68 元被剔除。
        # 两个条件都是闭区间，边界上的 2 号因为 4.5 分低于下限，不进结果。
        ids = [d.id for d in filter_dishes(make_dishes(), min_rating=4.6, max_price=48)]
        self.assertEqual(ids, [1, 4])


class TestFilterArgumentCheck(unittest.TestCase):
    """参数写错要立刻报错，不能静默返回空列表。"""

    def test_价格区间填反时抛异常(self):
        with self.assertRaises(ValueError):
            filter_dishes(make_dishes(), min_price=50, max_price=20)

    def test_价格区间上下相同是合法的(self):
        ids = [d.id for d in filter_dishes(make_dishes(), min_price=28, max_price=28)]
        self.assertEqual(ids, [1])

    def test_只给一个边界不报错(self):
        self.assertEqual(len(filter_dishes(make_dishes(), max_price=30)), 2)


class TestSearchAdvanced(unittest.TestCase):
    """带引号的短语、以及 -排除词 两种查询语法。"""

    def test_引号把带空格的菜名锁成一个整体(self):
        dishes = [
            Dish(1, "Sweet and Sour Pork", "Northeastern", 38, 0, 4.3, True, [], "crisp"),
            Dish(2, "Sour Cream Cake", "Western", 26, 0, 4.1, True, [], "soft"),
        ]
        # "and Sour" 在 1 号菜名里连续出现，在 2 号里没有
        self.assertEqual([d.id for d in search_dishes(dishes, '"and Sour"')], [1])
        # 顺序反过来就不再是同一段连续文本
        self.assertEqual(search_dishes(dishes, '"Sour and"'), [])

    def test_引号里的词仍然不区分大小写(self):
        dishes = [Dish(1, "Har Gow", "Cantonese", 22, 0, 4.9, True, [], "shrimp")]
        self.assertEqual(len(search_dishes(dishes, '"har gow"')), 1)

    def test_排除词把命中项剔除(self):
        # "辣" 命中 1 号和 3 号；-鲜辣 把 3 号剔除
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "辣 -鲜辣")], [1])

    def test_只写排除词时返回没被排除的全部(self):
        self.assertEqual([d.id for d in search_dishes(make_dishes(), "-Cantonese")], [1, 3, 4])

    def test_排除词全命中时返回空(self):
        self.assertEqual(search_dishes(make_dishes(), "招牌 -招牌"), [])

    def test_只剩一个减号时当作普通关键字(self):
        # "-" 后面没内容，不该被当成排除词，也不该崩
        self.assertEqual(search_dishes(make_dishes(), "-"), [])

    def test_拆词函数保留引号内的空格(self):
        from service import _split_terms

        self.assertEqual(_split_terms('a "b c"'), ["a", "b c"])

    def test_引号不配对时按整段处理不报错(self):
        from service import _split_terms

        self.assertEqual(_split_terms('a "b c'), ["a", "b c"])


class TestEmptyData(unittest.TestCase):
    """数据为空时四个查询入口都必须安全返回，不能抛异常。"""

    def test_空列表上搜索返回空列表(self):
        self.assertEqual(search_dishes([], "豆腐"), [])

    def test_空列表上筛选返回空列表(self):
        self.assertEqual(filter_dishes([], category="Sichuan", min_price=10), [])

    def test_空列表上排序返回空列表(self):
        self.assertEqual(sort_dishes([], by="price"), [])

    def test_空列表上统计不报错(self):
        data = stats([])
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["by_category"], {})

    def test_搜索词里没有有效内容时返回空(self):
        # 纯空格、纯引号、多个减号：都不该被当成关键字去匹配
        for keyword in ("   ", '""', '- -'):
            with self.subTest(keyword=keyword):
                self.assertEqual(search_dishes(make_dishes(), keyword), [])


class TestSearchExcludeCaseInsensitive(unittest.TestCase):
    """排除词和普通词一样走 casefold()，大小写不该影响结果。"""

    def test_排除词不区分大小写(self):
        # Tiramisu 的 name 是 Tiramisu、tags 是 Dessert
        for keyword in ("-Tiramisu", "-TIRAMISU", "-tiramisu"):
            with self.subTest(keyword=keyword):
                self.assertEqual([d.id for d in search_dishes(make_dishes(), keyword)], [1, 2, 3])

    def test_排除词与包含词混用时两边都走大小写折叠(self):
        # 大写包含词 + 大写排除词，应等价于全小写版本
        self.assertEqual(
            [d.id for d in search_dishes(make_dishes(), "SICHUAN -白切鸡")],
            [d.id for d in search_dishes(make_dishes(), "sichuan -白切鸡")],
        )


if __name__ == "__main__":
    unittest.main()
