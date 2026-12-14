"""models.py 的单元测试。

这一组测试只测 Dish 这一个类：不读写文件、不碰终端，纯内存操作。
覆盖重点：默认值、类型转换、边界值、非法输入。
"""

import unittest

from models import CATEGORIES, MAX_DESC_LEN, MAX_NAME_LEN, MAX_PRICE, Dish


def make_dish(**overrides) -> Dish:
    """测试辅助：先给一个「合法样本」，再用 overrides 改个别字段。"""
    data = dict(
        id=1,
        name="麻婆豆腐",
        category="Sichuan",
        price=28.0,
        spicy=2,
        rating=4.8,
        available=True,
        tags=["下饭"],
        desc="麻辣",
    )
    data.update(overrides)
    return Dish(**data)


class TestDishValid(unittest.TestCase):
    """合法输入应该被正常接受，并按规则整理。"""

    def test_正常创建(self):
        dish = make_dish()
        self.assertEqual(dish.id, 1)
        self.assertEqual(dish.name, "麻婆豆腐")
        self.assertEqual(dish.price, 28.0)

    def test_可选字段有默认值(self):
        dish = Dish(1, "白切鸡", "Cantonese", 48)
        self.assertEqual(dish.spicy, 0)
        self.assertEqual(dish.rating, 5.0)
        self.assertTrue(dish.available)
        self.assertEqual(dish.tags, [])
        self.assertEqual(dish.desc, "")

    def test_菜名和分类会自动去首尾空格(self):
        dish = make_dish(name="  麻婆豆腐  ", category=" Sichuan ")
        self.assertEqual(dish.name, "麻婆豆腐")
        self.assertEqual(dish.category, "Sichuan")

    def test_价格四舍五入到分(self):
        self.assertEqual(make_dish(price=28.456).price, 28.46)

    def test_评分四舍五入到一位小数(self):
        self.assertEqual(make_dish(rating=4.84).rating, 4.8)

    def test_标签会去掉空串和空格(self):
        dish = make_dish(tags=[" 下饭 ", "", "招牌", "   "])
        self.assertEqual(dish.tags, ["下饭", "招牌"])

    def test_to_dict_与_from_dict_往返一致(self):
        dish = make_dish()
        restored = Dish.from_dict(dish.to_dict())
        self.assertEqual(dish, restored)  # dataclass 自动生成了 __eq__

    def test_from_dict_缺少可选字段时用默认值(self):
        dish = Dish.from_dict({"id": 7, "name": "酸梅汤", "category": "Drinks", "price": 8})
        self.assertEqual(dish.spicy, 0)
        self.assertEqual(dish.rating, 5.0)
        self.assertTrue(dish.available)

    # ---------- 上限与标签整理（本次新增的校验规则） ----------

    def test_标签会去重且保留第一次出现的写法(self):
        dish = make_dish(tags=["Tofu", "tofu", "  Tofu  ", "spicy", ""])
        self.assertEqual(dish.tags, ["Tofu", "spicy"])

    def test_简介会去掉首尾空格(self):
        dish = make_dish(desc="  麻辣鲜香  ")
        self.assertEqual(dish.desc, "麻辣鲜香")

    def test_价格上限值本身合法(self):
        dish = make_dish(price=MAX_PRICE)
        self.assertEqual(dish.price, MAX_PRICE)

    def test_菜名和简介长度上限值本身合法(self):
        dish = make_dish(name="菜" * MAX_NAME_LEN, desc="x" * MAX_DESC_LEN)
        self.assertEqual(len(dish.name), MAX_NAME_LEN)
        self.assertEqual(len(dish.desc), MAX_DESC_LEN)


    def test_白名单里的每个分类都能创建(self):
        for category in CATEGORIES:
            with self.subTest(category=category):
                self.assertEqual(make_dish(category=category).category, category)

    def test_分类前后空格会被去掉后再校验(self):
        # 去空格发生在白名单判断之前，所以 "  Hunan " 应当合法
        self.assertEqual(make_dish(category="  Hunan  ").category, "Hunan")


class TestDishInvalid(unittest.TestCase):
    """非法输入必须抛 ValueError —— 这是「Data Class Validation」的核心。"""

    def test_各种非法输入都会抛异常(self):
        cases = {
            "空菜名": dict(name=""),
            "纯空格菜名": dict(name="   "),
            "价格为零": dict(price=0),
            "负价格": dict(price=-5),
            "价格是字符串": dict(price="28"),
            "价格是布尔": dict(price=True),
            "辣度为负": dict(spicy=-1),
            "辣度超过上限": dict(spicy=4),
            "评分过低": dict(rating=0.9),
            "评分过高": dict(rating=5.1),
            "id 为零": dict(id=0),
            "id 为负数": dict(id=-1),
            "id 是小数": dict(id=1.5),
            "标签不是列表": dict(tags="下饭"),
            "分类为空": dict(category=""),
        }
        for label, overrides in cases.items():
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    make_dish(**overrides)

    def test_分类必须在白名单里(self):
        # 拼错的分类不会被静默接受：统计和筛选依赖分类是封闭集合
        for bad in ["Sichuanese", "sichuan", "SICHUAN", " Sichuanese"]:
            with self.subTest(category=bad):
                with self.assertRaises(ValueError):
                    make_dish(category=bad)


    def test_from_dict_缺少必填字段会抛_KeyError(self):
        with self.assertRaises(KeyError):
            Dish.from_dict({"name": "没有 id"})

    def test_价格超过上限会抛异常(self):
        with self.assertRaises(ValueError):
            make_dish(price=MAX_PRICE + 0.01)

    def test_菜名超过长度上限会抛异常(self):
        with self.assertRaises(ValueError):
            make_dish(name="菜" * (MAX_NAME_LEN + 1))

    def test_简介超过长度上限会抛异常(self):
        with self.assertRaises(ValueError):
            make_dish(desc="x" * (MAX_DESC_LEN + 1))


if __name__ == "__main__":
    unittest.main()
