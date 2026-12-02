"""
Nhóm 1 — Cấu trúc dữ liệu và code Pythonic (bài 1–4)
=====================================================

File này gồm 2 phần:
  - PHẦN 1: khung code. Bạn viết code vào các hàm/method có `raise NotImplementedError`.
  - PHẦN 2: test có sẵn. Không cần sửa phần này; bạn CÓ THỂ thêm test của riêng bạn.

Cách chạy:
  1. Cài pytest:            uv add --dev pytest     (hoặc: pip install pytest)
  2. Chạy toàn bộ test:     pytest practices/nhom1.py -v
  3. Chạy test một bài:     pytest practices/nhom1.py -v -k bai1     (bai1, bai2, bai3, bai4)
  4. Kiểm tra style:        ruff check practices/nhom1.py && ruff format practices/nhom1.py

Lúc mới bắt đầu, mọi test đều FAILED (NotImplementedError). Mục tiêu: tất cả PASSED.
Đề bài đầy đủ nằm trong tài liệu "20 bài luyện tập Python — từ JavaScript đến AI/LLM".
"""

from __future__ import annotations

import copy

# Các import dưới đây là gợi ý công cụ cho từng bài; xóa "noqa" khi bạn đã dùng đến.
import re  # noqa: F401  (bài 1)
from collections import Counter, OrderedDict, defaultdict  # noqa: F401  (bài 1, 4, 2)
from collections.abc import Hashable
from dataclasses import dataclass
from functools import reduce
from pathlib import Path
from typing import Any

import pytest

# =============================================================================
# PHẦN 1 — KHUNG CODE
# =============================================================================


# -----------------------------------------------------------------------------
# Bài 1. Phân tích tần suất từ ★
# -----------------------------------------------------------------------------
def top_words(path: Path, n: int, stopwords: set[str]) -> list[tuple[str, int]]:
    """Trả về tối đa `n` từ xuất hiện nhiều nhất trong file `path`.

    Quy tắc:
      - Chuyển văn bản về chữ thường.
      - Tách từ bằng re.findall(r"\\w+", text).
      - Bỏ các từ nằm trong `stopwords`.
      - Sắp theo số lần giảm dần; bằng số lần thì theo chữ cái tăng dần.

    Ràng buộc: dùng collections.Counter, KHÔNG tự đếm bằng dict.
    Gợi ý: Counter.most_common() KHÔNG sắp các từ bằng số lần theo chữ cái.
    """
    # TODO: viết code của bạn ở đây
    with open(path, encoding="utf-8") as f:
        text = f.read()
    words = re.findall(r"\w+", text.lower())
    counter = Counter(word for word in words if word not in stopwords)
    # counter.items(): danh sách các cặp (từ, số_lần), vd [("a", 2), ("b", 2)]
    # sorted(..., key=...): sắp xếp theo khóa do lambda trả về
    #   lambda kv: kv là một cặp (từ, số_lần) -> kv[0] là từ, kv[1] là số lần
    #   -kv[1]: đảo dấu số lần để sắp GIẢM dần (số lần lớn đứng trước)
    #   kv[0]: khi bằng số lần thì so sánh từ theo chữ cái TĂNG dần
    #   Khóa là tuple (-số_lần, từ): Python so sánh phần tử đầu trước, bằng nhau mới xét phần tử sau
    # [:n]: cắt lấy tối đa n phần tử đầu (an toàn nếu có ít hơn n từ)
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


# -----------------------------------------------------------------------------
# Bài 2. Nhóm và tổng hợp đơn hàng ★
# -----------------------------------------------------------------------------
def summarize(orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tổng hợp đơn hàng theo khách hàng.

    Mỗi phần tử kết quả: {"customer": str, "order_count": int, "total": int | float}
      - total = tổng quantity * price của mọi sản phẩm trong mọi đơn.
      - Bỏ qua sản phẩm có quantity <= 0.
      - Đơn hàng không có sản phẩm vẫn được tính vào order_count.
      - Sắp theo total giảm dần; bằng total thì theo tên khách hàng tăng dần.

    Ràng buộc: KHÔNG ĐƯỢC thay đổi `orders`. Gợi ý: collections.defaultdict.
    """
    # TODO: viết code của bạn ở đây
    order_count = defaultdict(int)
    total_count = defaultdict(float)
    for order in orders:
        name = order["customer"]
        order_count[name] += 1
        total_count[name] += reduce(
            lambda total, item: (
                total + item["price"] * item["quantity"]
                if item["quantity"] > 0
                else total
            ),
            order["items"],
            0,
        )
    results = [
        {
            "customer": name,
            "order_count": order_count[name],
            "total": total_count[name],
        }
        for name in order_count
    ]
    results.sort(key=lambda r: (-r["total"], r["customer"]))
    return results


# -----------------------------------------------------------------------------
# Bài 3. Deep merge hai dict ★★
# -----------------------------------------------------------------------------
def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Gộp `override` vào `base`, trả về dict MỚI.

    Tại cùng một key:
      - Cả hai là dict  → gộp đệ quy.
      - Cả hai là list  → nối: list của base + list của override.
      - Các trường hợp khác → lấy giá trị của override.
    Key chỉ có ở một bên → giữ nguyên giá trị đó.

    Ràng buộc:
      - KHÔNG ĐƯỢC thay đổi `base` hoặc `override`.
      - Sửa kết quả (kể cả dict/list lồng bên trong) KHÔNG ĐƯỢC ảnh hưởng `base`/`override`.
    """
    # TODO: viết code của bạn ở đây
    result: dict[str, Any] = {}
    for key, value in base.items():
        if key not in override:
            result[key] = copy.deepcopy(value)
            continue
        if isinstance(value, dict) and isinstance(override[key], dict):
            result[key] = deep_merge(value, override[key])
            continue
        if isinstance(value, list) and isinstance(override[key], list):
            result[key] = copy.deepcopy(value) + copy.deepcopy(override[key])
            continue
        result[key] = copy.deepcopy(override[key])
    for key, value in override.items():
        if key not in result:
            result[key] = copy.deepcopy(value)
    return result


# -----------------------------------------------------------------------------
# Bài 4. LRU cache tự viết ★★★
# -----------------------------------------------------------------------------
class LRUCacheOrdered:
    """Phiên bản 1: dùng collections.OrderedDict.

    - get(key): trả về giá trị, hoặc None nếu không có. Key vừa đọc thành "mới dùng nhất".
    - put(key, value): thêm/cập nhật; key thành "mới dùng nhất".
      Vượt capacity → xóa key "lâu không dùng nhất".
    - len(cache), key in cache. `in` KHÔNG ĐƯỢC đổi thứ tự sử dụng.
    - capacity <= 0 → ValueError.
    - get và put chạy O(1).
    """

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity phải > 0")
        self._capacity = capacity
        # Quy ước: đầu = lâu không dùng nhất, cuối = mới dùng nhất
        self._data: OrderedDict[Hashable, Any] = OrderedDict()

    def get(self, key: Hashable) -> Any | None:
        if key not in self._data:
            return None
        self._data.move_to_end(key)  # vừa đọc -> thành mới dùng nhất
        return self._data[key]

    def put(self, key: Hashable, value: Any) -> None:
        if key in self._data:
            self._data.move_to_end(key)  # cập nhật cũng tính là "dùng"
        self._data[key] = value
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)  # xóa phần tử đầu (cũ nhất)

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, key: object) -> bool:
        return key in self._data  # chỉ kiểm tra, KHÔNG đổi thứ tự


@dataclass(slots=True)
class _Node:
    """Nút của danh sách liên kết đôi, dùng cho LRUCacheLinked (đã viết sẵn)."""

    key: Hashable = None
    value: Any = None
    prev: _Node | None = None
    next: _Node | None = None


class LRUCacheLinked:
    """Phiên bản 2: KHÔNG dùng OrderedDict. Dùng dict + danh sách liên kết đôi (_Node).

    Hành vi giống hệt LRUCacheOrdered.
    Gợi ý: tạo 2 nút "lính canh" (sentinel) head và tail để không phải xử lý None.
        head <-> [lâu không dùng nhất] <-> ... <-> [mới dùng nhất] <-> tail
    Nên viết 2 hàm phụ: _remove(node) và _append(node).
    """

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity phải > 0")
        self._capacity = capacity
        self._map: dict[Hashable, _Node] = {}  # key -> nút, để tìm nút O(1)
        # Hai nút lính canh: head.next là cũ nhất, tail.prev là mới nhất
        self._head = _Node()
        self._tail = _Node()
        self._head.next = self._tail
        self._tail.prev = self._head

    def _remove(self, node: _Node) -> None:
        # Nối hàng xóm trái và phải của node lại với nhau
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev

    def _append(self, node: _Node) -> None:
        # Chèn node ngay trước tail (vị trí "mới dùng nhất")
        last = self._tail.prev
        assert last is not None
        last.next = node
        node.prev = last
        node.next = self._tail
        self._tail.prev = node

    def get(self, key: Hashable) -> Any | None:
        node = self._map.get(key)
        if node is None:
            return None
        self._remove(node)
        self._append(node)  # chuyển về cuối = mới dùng nhất
        return node.value

    def put(self, key: Hashable, value: Any) -> None:
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._remove(node)
            self._append(node)
            return
        node = _Node(key=key, value=value)
        self._map[key] = node
        self._append(node)
        if len(self._map) > self._capacity:
            oldest = self._head.next  # nút cũ nhất nằm ngay sau head
            assert oldest is not None
            self._remove(oldest)
            del self._map[oldest.key]

    def __len__(self) -> int:
        return len(self._map)

    def __contains__(self, key: object) -> bool:
        return key in self._map  # KHÔNG đổi thứ tự


# =============================================================================
# PHẦN 2 — TEST (không cần sửa)
# =============================================================================


# ----------------------------- Bài 1 ----------------------------------------
@pytest.fixture
def write_text(tmp_path: Path):
    def _write(content: str) -> Path:
        p = tmp_path / "input.txt"
        p.write_text(content, encoding="utf-8")
        return p

    return _write


def test_bai1_vi_du_trong_de(write_text):
    p = write_text("Python is great. Python is easy, and Python is fun!")
    assert top_words(p, 2, {"is", "and"}) == [("python", 3), ("easy", 1)]


def test_bai1_file_rong(write_text):
    assert top_words(write_text(""), 5, set()) == []


def test_bai1_chi_co_stopword(write_text):
    assert top_words(write_text("the a the an"), 3, {"the", "a", "an"}) == []


def test_bai1_n_lon_hon_so_tu(write_text):
    assert top_words(write_text("b a b"), 10, set()) == [("b", 2), ("a", 1)]


def test_bai1_bang_so_lan_sap_theo_chu_cai(write_text):
    p = write_text("c b a c b a d")
    assert top_words(p, 3, set()) == [("a", 2), ("b", 2), ("c", 2)]


def test_bai1_tieng_viet_co_dau(write_text):
    p = write_text("Học Python. học AI, HỌC nữa!")
    assert top_words(p, 1, set()) == [("học", 3)]


# ----------------------------- Bài 2 ----------------------------------------
ORDERS = [
    {"id": 1, "customer": "An", "items": [{"sku": "A", "quantity": 2, "price": 100}]},
    {"id": 2, "customer": "Bình", "items": [{"sku": "B", "quantity": 1, "price": 500}]},
    {
        "id": 3,
        "customer": "An",
        "items": [
            {"sku": "C", "quantity": 3, "price": 50},
            {"sku": "A", "quantity": 1, "price": 100},
        ],
    },
]


def test_bai2_vi_du_trong_de():
    assert summarize(ORDERS) == [
        {"customer": "Bình", "order_count": 1, "total": 500},
        {"customer": "An", "order_count": 2, "total": 450},
    ]


def test_bai2_list_rong():
    assert summarize([]) == []


def test_bai2_don_khong_co_san_pham():
    orders = [{"id": 1, "customer": "An", "items": []}]
    assert summarize(orders) == [{"customer": "An", "order_count": 1, "total": 0}]


def test_bai2_bo_qua_quantity_khong_duong():
    orders = [
        {
            "id": 1,
            "customer": "An",
            "items": [
                {"sku": "A", "quantity": 0, "price": 100},
                {"sku": "B", "quantity": -1, "price": 100},
                {"sku": "C", "quantity": 2, "price": 10},
            ],
        }
    ]
    assert summarize(orders) == [{"customer": "An", "order_count": 1, "total": 20}]


def test_bai2_bang_tong_tien_sap_theo_ten():
    orders = [
        {
            "id": 1,
            "customer": "Cường",
            "items": [{"sku": "A", "quantity": 1, "price": 100}],
        },
        {
            "id": 2,
            "customer": "An",
            "items": [{"sku": "A", "quantity": 1, "price": 100}],
        },
    ]
    assert [r["customer"] for r in summarize(orders)] == ["An", "Cường"]


def test_bai2_khong_thay_doi_input():
    orders = copy.deepcopy(ORDERS)
    summarize(orders)
    assert orders == ORDERS


# ----------------------------- Bài 3 ----------------------------------------
def test_bai3_vi_du_trong_de():
    base = {"db": {"host": "localhost", "port": 5432}, "tags": ["a"], "debug": False}
    override = {"db": {"port": 6543}, "tags": ["b"], "debug": True}
    assert deep_merge(base, override) == {
        "db": {"host": "localhost", "port": 6543},
        "tags": ["a", "b"],
        "debug": True,
    }


def test_bai3_long_ba_cap():
    base = {"a": {"b": {"c": 1, "d": 2}}}
    override = {"a": {"b": {"d": 3, "e": 4}}}
    assert deep_merge(base, override) == {"a": {"b": {"c": 1, "d": 3, "e": 4}}}


def test_bai3_key_chi_co_o_override():
    assert deep_merge({"a": 1}, {"b": {"x": 1}}) == {"a": 1, "b": {"x": 1}}


def test_bai3_khac_kieu_lay_override():
    assert deep_merge({"a": {"x": 1}}, {"a": 5}) == {"a": 5}
    assert deep_merge({"a": [1]}, {"a": "text"}) == {"a": "text"}


def test_bai3_khong_thay_doi_input():
    base = {"db": {"host": "h"}, "tags": ["a"]}
    override = {"db": {"port": 1}, "tags": ["b"], "new": {"k": [1]}}
    base_copy, override_copy = copy.deepcopy(base), copy.deepcopy(override)
    deep_merge(base, override)
    assert base == base_copy
    assert override == override_copy


def test_bai3_sua_ket_qua_khong_anh_huong_input():
    base = {"db": {"host": "h"}, "only_base": {"x": [1]}, "tags": ["a"]}
    override = {"only_override": {"y": [2]}, "tags": ["b"]}
    base_copy, override_copy = copy.deepcopy(base), copy.deepcopy(override)

    result = deep_merge(base, override)
    result["db"]["host"] = "changed"
    result["only_base"]["x"].append(99)
    result["only_override"]["y"].append(99)
    result["tags"].append("c")

    assert base == base_copy
    assert override == override_copy


# ----------------------------- Bài 4 ----------------------------------------
@pytest.fixture(params=[LRUCacheOrdered, LRUCacheLinked], ids=["ordered", "linked"])
def lru_cls(request):
    return request.param


def test_bai4_vi_du_trong_de(lru_cls):
    cache = lru_cls(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    assert len(cache) == 2


def test_bai4_get_key_khong_ton_tai(lru_cls):
    assert lru_cls(2).get("x") is None


def test_bai4_cap_nhat_key_khong_tang_len_va_lam_moi(lru_cls):
    cache = lru_cls(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)  # cập nhật → "a" mới dùng nhất
    assert len(cache) == 2
    cache.put("c", 3)  # xóa "b"
    assert cache.get("a") == 10
    assert cache.get("b") is None


def test_bai4_capacity_1(lru_cls):
    cache = lru_cls(1)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert len(cache) == 1


def test_bai4_in_khong_doi_thu_tu(lru_cls):
    cache = lru_cls(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert "a" in cache  # KHÔNG làm "a" mới dùng nhất
    assert "z" not in cache
    cache.put("c", 3)  # vẫn xóa "a"
    assert "a" not in cache
    assert "b" in cache


@pytest.mark.parametrize("capacity", [0, -1])
def test_bai4_capacity_khong_hop_le(lru_cls, capacity):
    with pytest.raises(ValueError):
        lru_cls(capacity)


def test_bai4_nhieu_thao_tac(lru_cls):
    cache = lru_cls(3)
    for i in range(100):
        cache.put(i, i * i)
    assert len(cache) == 3
    assert [cache.get(i) for i in (97, 98, 99)] == [97 * 97, 98 * 98, 99 * 99]
    assert cache.get(96) is None
