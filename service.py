"""
业务逻辑层（service.py）
======================
这一层全部是「纯函数」：输入一个列表，返回一个新的列表。
不读文件、不打印、不读终端输入 —— 所以测试时不需要任何环境。

纯函数的三点好处：
  1. pytest 里传几个 Dish 进去就能断言结果，不用模拟文件或键盘；
  2. 同样输入永远得到同样输出，出 bug 好复现；
  3. 以后把界面换成 GUI，这一层一行都不用改。

评分对应：
  Features 列 "Pro Features (Filtering, Partial Match Search etc.)"
  DX 列 "Automated Testing (Unit Testing on Model)"
"""

from __future__ import annotations

import random

from models import Dish


def next_id(dishes: list[Dish]) -> int:
    """算下一个可用 id。

    max(..., default=0) 处理空列表的情况：一个菜都没有时，返回 1 而不是报错。
    """
    return max((dish.id for dish in dishes), default=0) + 1


def find_by_id(dishes: list[Dish], dish_id: int) -> Dish | None:
    """按 id 找菜。找不到返回 None（而不是抛异常，交给界面层决定怎么提示）。"""
    for dish in dishes:
        if dish.id == dish_id:
            return dish
    return None


def add_dish(dishes: list[Dish], dish: Dish) -> list[Dish]:
    """添加。返回新列表而不是 dishs.append()，保证调用方原来的列表不被偷偷改掉。"""
    return [*dishes, dish]


def update_dish(dishes: list[Dish], updated: Dish) -> list[Dish]:
    """按 id 替换。列表推导式：id 相同就用新对象，否则原样保留。"""
    return [updated if dish.id == updated.id else dish for dish in dishes]


def delete_dish(dishes: list[Dish], dish_id: int) -> list[Dish]:
    """删除：只保留 id 不等于目标值的元素。"""
    return [dish for dish in dishes if dish.id != dish_id]


def filter_dishes(
    dishes: list[Dish],
    *,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    max_spicy: int | None = None,
    min_rating: float | None = None,
    available_only: bool = False,
) -> list[Dish]:
    """组合筛选：多个条件同时生效（AND 关系）。

    用关键字参数（* 后面那些）是为了调用时写清楚每个值是什么，
    避免 filter_dishes(dishes, None, 20, 50) 这种一眼看不懂的调用。

    价格和评分都是「闭区间」：等于边界值也算命中（min_price=28 能筛到 28 元的菜）。

    如果 min_price > max_price 直接抛 ValueError，而不是返回空列表：
    这是调用方填错了，静默返回空表格只会让人以为「店里没有这种菜」，
    排查方向全错。
    """
    if min_price is not None and max_price is not None and min_price > max_price:
        raise ValueError(
            f"min_price ({min_price}) cannot be greater than max_price ({max_price})"
        )

    result: list[Dish] = []
    for dish in dishes:
        if category is not None and dish.category != category:
            continue  # 分类不符，跳过这一条，看下一个
        if min_price is not None and dish.price < min_price:
            continue
        if max_price is not None and dish.price > max_price:
            continue
        if max_spicy is not None and dish.spicy > max_spicy:
            continue  # 「最高辣度 1」= 只要不辣和微辣
        if min_rating is not None and dish.rating < min_rating:
            continue  # 「评分不低于 4.5」= 4.5 分及以上
        if available_only and not dish.available:
            continue
        result.append(dish)
    return result


def _split_terms(keyword: str) -> list[str]:
    """把查询串拆成词：空格分词，但双引号里的空格不拆。

    'spicy "chilli fish"' → ['spicy', 'chilli fish']

    引号只用来「保护空格」，本身不参与匹配 —— 这样带空格的菜名
    （Sweet & Sour Pork 这种）也能被当成一个整体短语搜。
    引号不配对时（用户只打了一个 "），剩下的部分整体当作一个词，
    不抛异常：搜索框里输错不该让程序崩。
    """
    terms: list[str] = []
    buffer: list[str] = []
    in_quotes = False
    for char in keyword:
        if char == '"':
            in_quotes = not in_quotes
            continue
        if char.isspace() and not in_quotes:
            if buffer:
                terms.append("".join(buffer))
                buffer = []
            continue
        buffer.append(char)
    if buffer:
        terms.append("".join(buffer))
    return terms


def search_dishes(dishes: list[Dish], keyword: str) -> list[Dish]:
    """模糊搜索（部分匹配）。

    规则：
      - 关键字按空格拆成多个词，必须「全部命中」才算找到（AND），
        例如输入 "川菜 豆腐"，两道条件都满足的菜才返回；
      - 双引号把带空格的词锁成一个整体：`"chilli fish"` 只匹配连在一起出现的文本；
      - 词前加 `-` 表示排除：`chicken -peanut` = 有 chicken 但没有 peanut；
      - 只写排除词时返回「没被排除的全部」，一个词都没写才返回空列表；
      - 命中范围是菜名、简介、分类、标签这些「人可能记得的信息」；
      - 用 casefold() 统一大小写，它比 lower() 对非英文字符处理得更彻底。
    """
    terms = _split_terms(keyword)
    include = [term.casefold() for term in terms if not term.startswith("-")]
    exclude = [term[1:].casefold() for term in terms if term.startswith("-") and len(term) > 1]
    if not include and not exclude:
        return []

    hits: list[Dish] = []
    for dish in dishes:
        # 把这道菜所有可搜索的文字拼成一整段，只搜索一次
        text = " ".join([dish.name, dish.desc, dish.category, *dish.tags]).casefold()
        # all(...)：每个关键字都在这段文字里出现过（子串匹配，不要求从头或整词）
        if not all(word in text for word in include):
            continue
        # any(...)：命中任意一个排除词就整条丢掉
        if any(word in text for word in exclude):
            continue
        hits.append(dish)
    return hits


# 排序字段名 → 取排序键的函数。以后要加字段，只在这里加一行。
SORT_KEYS = {
    "name": lambda dish: dish.name,
    "price": lambda dish: dish.price,
    "rating": lambda dish: dish.rating,
    "spicy": lambda dish: dish.spicy,
}


def sort_dishes(dishes: list[Dish], by: str = "price", reverse: bool = False) -> list[Dish]:
    """排序。sorted() 返回新列表，不修改传进来的原列表。"""
    key_func = SORT_KEYS.get(by)
    if key_func is None:
        raise ValueError(f"不支持的排序字段：{by}")
    return sorted(dishes, key=key_func, reverse=reverse)


def stats(dishes: list[Dish]) -> dict:
    """统计报表数据。返回一个普通字典，方便界面层随便取、也方便测试断言。"""
    if not dishes:
        return {
            "count": 0,
            "available": 0,
            "avg_price": 0.0,
            "avg_rating": 0.0,
            "by_category": {},
            "top_rated": [],
        }

    by_category: dict[str, int] = {}
    for dish in dishes:
        by_category[dish.category] = by_category.get(dish.category, 0) + 1

    # 按数量降序、同数量按分类名升序，报表看起来才整齐
    by_category = dict(sorted(by_category.items(), key=lambda kv: (-kv[1], kv[0])))

    return {
        "count": len(dishes),
        "available": sum(1 for dish in dishes if dish.available),
        "avg_price": round(sum(d.price for d in dishes) / len(dishes), 2),
        "avg_rating": round(sum(d.rating for d in dishes) / len(dishes), 2),
        "by_category": by_category,
        # 评分最高的三道，评分相同按价格低的在前
        "top_rated": sorted(dishes, key=lambda d: (-d.rating, d.price))[:3],
    }


def random_dish(dishes: list[Dish], rng: random.Random | None = None) -> Dish | None:
    """随机推荐一道菜。传入 rng 可以复现结果，测试时用得上。"""
    if not dishes:
        return None
    return (rng or random).choice(dishes)
