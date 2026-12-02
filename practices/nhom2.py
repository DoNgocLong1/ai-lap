"""
Nhóm 2 — OOP và dunder methods (bài 5–7)
========================================

File này gồm 2 phần:
  - PHẦN 1: khung code. Bạn viết code vào các hàm/method có `raise NotImplementedError`.
  - PHẦN 2: test có sẵn. Không cần sửa phần này; bạn CÓ THỂ thêm test của riêng bạn.

Cách chạy:
  1. Cài pytest:            uv add --dev pytest     (hoặc: pip install pytest)
  2. Chạy toàn bộ test:     pytest practices/nhom2.py -v
  3. Chạy test một bài:     pytest practices/nhom2.py -v -k bai5     (bai5, bai6, bai7)
  4. Kiểm tra style:        ruff check practices/nhom2.py && ruff format practices/nhom2.py

Lúc mới bắt đầu, gần như mọi test đều FAILED. Mục tiêu: tất cả PASSED.
Ghi chú bài 7: nếu `__init_subclass__` chưa viết, các class JsonExporter, CsvExporter,
MarkdownExporter vẫn định nghĩa được, nhưng registry rỗng nên test bài 7 sẽ FAILED.

Đề bài đầy đủ nằm trong tài liệu "20 bài luyện tập Python — từ JavaScript đến AI/LLM".
"""

from __future__ import annotations

import csv
import dataclasses
import io
import json
import math
import re  # noqa: F401  (bài 6)
from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal
from functools import total_ordering
from typing import Any, ClassVar

import pytest

# =============================================================================
# PHẦN 1 — KHUNG CODE
# =============================================================================


# -----------------------------------------------------------------------------
# Bài 5. Class Vector ★★
# -----------------------------------------------------------------------------
class Vector:
    """Vector n chiều, BẤT BIẾN. Mọi thành phần lưu dưới dạng float.

    Cần hỗ trợ:
      Vector(1, 2, 3), Vector.from_iterable([1, 2, 3])
      repr(v)            → "Vector(1.0, 2.0, 3.0)"
      v + w, v - w       → Vector   (khác số chiều → ValueError)
      v * 2, 2 * v       → Vector   (v * "abc" → TypeError: trả về NotImplemented)
      v == w             → bool
      abs(v)             → float (độ dài)
      len(v)             → int
      v[0] → float,  v[1:] → Vector
      for x in v, list(v)
      v.dot(w)           → float    (khác số chiều → ValueError)
      v.cosine_similarity(w) → float trong [-1, 1]  (có vector 0 → ValueError)

    Ràng buộc: KHÔNG dùng NumPy. Gán v[0] = 1 PHẢI gây lỗi.
    Gợi ý: lưu thành phần trong một tuple; math.hypot, math.sqrt.
    """

    def __init__(self, *components: float) -> None:
        # TODO
        raise NotImplementedError

    @classmethod
    def from_iterable(cls, values: Iterable[float]) -> Vector:
        # TODO
        raise NotImplementedError

    def __repr__(self) -> str:
        # TODO
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO
        raise NotImplementedError

    def __iter__(self) -> Iterator[float]:
        # TODO
        raise NotImplementedError

    def __getitem__(self, index: int | slice) -> float | Vector:
        # TODO
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        # TODO
        raise NotImplementedError

    def __add__(self, other: Vector) -> Vector:
        # TODO
        raise NotImplementedError

    def __sub__(self, other: Vector) -> Vector:
        # TODO
        raise NotImplementedError

    def __mul__(self, scalar: float) -> Vector:
        # TODO
        raise NotImplementedError

    def __rmul__(self, scalar: float) -> Vector:
        # TODO
        raise NotImplementedError

    def __abs__(self) -> float:
        # TODO
        raise NotImplementedError

    def dot(self, other: Vector) -> float:
        # TODO
        raise NotImplementedError

    def cosine_similarity(self, other: Vector) -> float:
        # TODO
        raise NotImplementedError


# -----------------------------------------------------------------------------
# Bài 6. Class Money ★★
# -----------------------------------------------------------------------------
class CurrencyMismatchError(Exception):
    """Ném ra khi tính toán hoặc so sánh thứ tự giữa hai loại tiền tệ khác nhau (đã viết sẵn)."""


DECIMALS: dict[str, int] = {
    "VND": 0,
    "USD": 2,
}  # tiền tệ khác: mặc định 2 chữ số thập phân


@total_ordering
@dataclass(frozen=True)
class Money:
    """Số tiền bất biến, dùng Decimal.

    Yêu cầu:
      - __post_init__:
          * amount KHÔNG phải Decimal → TypeError (cấm float).
          * currency không phải 3 chữ cái viết hoa → ValueError.
          * Làm tròn amount theo DECIMALS (Decimal.quantize).
            Lưu ý: dataclass frozen → dùng object.__setattr__(self, "amount", ...).
      - Money.of("10.50", "USD"): nhận str, int hoặc Decimal. float → TypeError.
      - +, - giữa hai Money cùng tiền tệ; khác tiền tệ → CurrencyMismatchError.
      - Nhân với int hoặc Decimal (cả m * 3 và 3 * m). float → TypeError.
      - <, <=, >, >= khác tiền tệ → CurrencyMismatchError.
        == khác tiền tệ → False (theo quy ước của Python, == không ném lỗi).
      - allocate(ratios): chia theo tỷ lệ, tổng các phần == số tiền ban đầu.
        Phần dư (theo đơn vị nhỏ nhất) cộng lần lượt vào các phần đầu tiên.
        Tỷ lệ âm, hoặc tổng tỷ lệ <= 0 → ValueError.
      - str(m): "1,000,000 VND", "12.50 USD".
    """

    amount: Decimal
    currency: str

    def __post_init__(self) -> None:
        # TODO
        raise NotImplementedError

    @classmethod
    def of(cls, amount: str | int | Decimal, currency: str) -> Money:
        # TODO
        raise NotImplementedError

    def __add__(self, other: Money) -> Money:
        # TODO
        raise NotImplementedError

    def __sub__(self, other: Money) -> Money:
        # TODO
        raise NotImplementedError

    def __mul__(self, factor: int | Decimal) -> Money:
        # TODO
        raise NotImplementedError

    def __rmul__(self, factor: int | Decimal) -> Money:
        # TODO
        raise NotImplementedError

    def __lt__(self, other: Money) -> bool:
        # TODO
        raise NotImplementedError

    def allocate(self, ratios: list[int]) -> list[Money]:
        # TODO
        raise NotImplementedError

    def __str__(self) -> str:
        # TODO
        raise NotImplementedError


# -----------------------------------------------------------------------------
# Bài 7. Plugin registry ★★★
# -----------------------------------------------------------------------------
class UnknownFormatError(LookupError):
    """Ném ra khi tên định dạng chưa được đăng ký (đã viết sẵn)."""


class Exporter(ABC):
    """Lớp trừu tượng. Lớp con tự đăng ký vào `_registry` khi được định nghĩa:

        class JsonExporter(Exporter, format_name="json"): ...

    __init_subclass__ cần:
      - Thiếu format_name → TypeError.
      - format_name đã có trong registry → ValueError (trước khi đăng ký).
      - Đăng ký: _registry[format_name] = cls
    Ghi chú: test dùng thuộc tính `_registry`, KHÔNG đổi tên thuộc tính này.
    """

    _registry: ClassVar[dict[str, type[Exporter]]] = {}

    def __init_subclass__(cls, format_name: str | None = None, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        # TODO: kiểm tra và đăng ký `cls` vào Exporter._registry

    @abstractmethod
    def export(self, records: list[dict[str, Any]]) -> str:
        """Chuyển list dict (cùng tập key) thành chuỗi."""


def get_exporter(name: str) -> Exporter:
    """Trả về INSTANCE của exporter có tên `name`.

    Tên không tồn tại → UnknownFormatError với thông báo dạng:
        'xml'. Available: csv, json, markdown
    """
    # TODO
    raise NotImplementedError


def available_formats() -> list[str]:
    """Danh sách tên định dạng đã đăng ký, sắp xếp tăng dần."""
    # TODO
    raise NotImplementedError


class JsonExporter(Exporter, format_name="json"):
    """JSON giữ nguyên tiếng Việt có dấu (ensure_ascii=False)."""

    def export(self, records: list[dict[str, Any]]) -> str:
        # TODO
        raise NotImplementedError


class CsvExporter(Exporter, format_name="csv"):
    """CSV: dòng đầu là tên cột (theo key của record đầu tiên). List rỗng → "".

    Ràng buộc: dùng module csv (csv.DictWriter + io.StringIO), KHÔNG tự nối chuỗi.
    """

    def export(self, records: list[dict[str, Any]]) -> str:
        # TODO
        raise NotImplementedError


class MarkdownExporter(Exporter, format_name="markdown"):
    """Bảng Markdown, các dòng nối bằng "\\n", KHÔNG có "\\n" ở cuối. List rỗng → "".

    | name | age |
    | --- | --- |
    | An | 25 |
    """

    def export(self, records: list[dict[str, Any]]) -> str:
        # TODO
        raise NotImplementedError


# =============================================================================
# PHẦN 2 — TEST (không cần sửa)
# =============================================================================


# ----------------------------- Bài 5 ----------------------------------------
def test_bai5_vi_du_trong_de():
    v, w = Vector(3, 4), Vector(1, 0)
    assert abs(v) == 5.0
    assert v + w == Vector(4, 4)
    assert 2 * v == Vector(6, 8)
    assert v.dot(w) == 3.0
    assert math.isclose(v.cosine_similarity(w), 0.6)


def test_bai5_repr_va_kieu_float():
    assert repr(Vector(1, 2, 3)) == "Vector(1.0, 2.0, 3.0)"
    assert all(isinstance(x, float) for x in Vector(1, 2))


def test_bai5_from_iterable():
    assert Vector.from_iterable(x for x in [1, 2, 3]) == Vector(1, 2, 3)


def test_bai5_len_iter_getitem():
    v = Vector(1, 2, 3)
    assert len(v) == 3
    assert list(v) == [1.0, 2.0, 3.0]
    assert v[0] == 1.0
    assert v[-1] == 3.0
    assert v[1:] == Vector(2, 3)
    assert isinstance(v[1:], Vector)


def test_bai5_tru_va_nhan_hai_phia():
    v = Vector(5, 7)
    assert v - Vector(2, 3) == Vector(3, 4)
    assert v * 2 == 2 * v == Vector(10, 14)
    assert v * 0.5 == Vector(2.5, 3.5)


def test_bai5_khac_so_chieu():
    with pytest.raises(ValueError):
        Vector(1, 2) + Vector(1, 2, 3)
    with pytest.raises(ValueError):
        Vector(1, 2) - Vector(1)
    with pytest.raises(ValueError):
        Vector(1, 2).dot(Vector(1, 2, 3))


def test_bai5_cosine_vector_0():
    with pytest.raises(ValueError):
        Vector(0, 0).cosine_similarity(Vector(1, 1))


def test_bai5_cosine_nguoc_chieu_va_cung_chieu():
    assert math.isclose(Vector(1, 2).cosine_similarity(Vector(2, 4)), 1.0)
    assert math.isclose(Vector(1, 0).cosine_similarity(Vector(-3, 0)), -1.0)


def test_bai5_nhan_voi_chuoi_gay_type_error():
    with pytest.raises(TypeError):
        Vector(1, 2) * "abc"
    with pytest.raises(TypeError):
        "abc" * Vector(1, 2)


def test_bai5_so_sanh_voi_kieu_khac():
    assert Vector(1, 2) != (1.0, 2.0)
    assert Vector(1, 2) != Vector(1, 2, 0)


def test_bai5_bat_bien():
    v = Vector(1, 2)
    with pytest.raises(TypeError):
        v[0] = 10  # type: ignore[index]
    assert v == Vector(1, 2)


# ----------------------------- Bài 6 ----------------------------------------
def test_bai6_vi_du_trong_de():
    a, b = Money.of("10.00", "USD"), Money.of("5.50", "USD")
    assert a + b == Money(Decimal("15.50"), "USD")
    assert a > b
    with pytest.raises(CurrencyMismatchError):
        a + Money.of("1000", "VND")


def test_bai6_lam_tron_theo_tien_te():
    assert Money.of("100", "USD").amount == Decimal("100.00")
    assert str(Money.of("100", "USD").amount) == "100.00"
    assert str(Money.of(5000, "VND").amount) == "5000"


def test_bai6_cam_float():
    with pytest.raises(TypeError):
        Money.of(0.1, "USD")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Money(0.1, "USD")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Money.of("1", "USD") * 1.5  # type: ignore[operator]


@pytest.mark.parametrize("currency", ["usd", "US", "USDT", "U1D", ""])
def test_bai6_currency_sai_dinh_dang(currency):
    with pytest.raises(ValueError):
        Money.of("1", currency)


def test_bai6_tru_va_nhan():
    m = Money.of("10.00", "USD")
    assert m - Money.of("2.50", "USD") == Money.of("7.50", "USD")
    assert m * 3 == 3 * m == Money.of("30.00", "USD")
    assert m * Decimal("1.5") == Money.of("15.00", "USD")


def test_bai6_so_sanh():
    a, b = Money.of("1", "USD"), Money.of("2", "USD")
    assert a < b and a <= b and b > a and b >= a
    assert Money.of("1", "USD") != Money.of("1", "VND")  # == khác tiền tệ → False
    with pytest.raises(CurrencyMismatchError):
        _ = Money.of("1", "USD") < Money.of("1", "VND")


def test_bai6_sorted():
    items = [Money.of(x, "VND") for x in ("300", "100", "200")]
    assert [str(m) for m in sorted(items)] == ["100 VND", "200 VND", "300 VND"]


def test_bai6_bat_bien():
    m = Money.of("1", "USD")
    with pytest.raises(dataclasses.FrozenInstanceError):
        m.amount = Decimal(2)  # type: ignore[misc]


def test_bai6_allocate_vi_du_trong_de():
    parts = Money.of("100", "VND").allocate([1, 1, 1])
    assert [p.amount for p in parts] == [Decimal(34), Decimal(33), Decimal(33)]


def test_bai6_allocate_usd_khong_chia_het():
    parts = Money.of("0.05", "USD").allocate([3, 7])
    assert [p.amount for p in parts] == [Decimal("0.02"), Decimal("0.03")]
    assert sum((p.amount for p in parts), Decimal(0)) == Decimal("0.05")


def test_bai6_allocate_tong_luon_bang_ban_dau():
    m = Money.of("1000", "VND")
    parts = m.allocate([1, 2, 3, 4, 5, 6, 7])
    assert sum((p.amount for p in parts), Decimal(0)) == m.amount
    assert all(p.currency == "VND" for p in parts)


@pytest.mark.parametrize("ratios", [[0, 0], [1, -1], []])
def test_bai6_allocate_ty_le_khong_hop_le(ratios):
    with pytest.raises(ValueError):
        Money.of("100", "VND").allocate(ratios)


def test_bai6_str():
    assert str(Money.of("1000000", "VND")) == "1,000,000 VND"
    assert str(Money.of("12.5", "USD")) == "12.50 USD"
    assert str(Money.of("1234.5", "USD")) == "1,234.50 USD"


# ----------------------------- Bài 7 ----------------------------------------
RECORDS = [{"name": "An", "age": 25}, {"name": "Bình", "age": 30}]


@pytest.fixture
def clean_registry():
    """Khôi phục registry sau test, để class định nghĩa trong test không ảnh hưởng test khác."""
    saved = dict(Exporter._registry)
    yield
    Exporter._registry.clear()
    Exporter._registry.update(saved)


def test_bai7_available_formats():
    assert available_formats() == ["csv", "json", "markdown"]


def test_bai7_get_exporter_tra_ve_instance():
    exporter = get_exporter("json")
    assert isinstance(exporter, JsonExporter)
    assert isinstance(exporter, Exporter)


def test_bai7_ten_khong_ton_tai():
    with pytest.raises(UnknownFormatError) as exc:
        get_exporter("xml")
    message = str(exc.value)
    assert "xml" in message
    assert "csv, json, markdown" in message


def test_bai7_khong_khoi_tao_lop_truu_tuong():
    with pytest.raises(TypeError):
        Exporter()  # type: ignore[abstract]


def test_bai7_markdown_vi_du_trong_de():
    assert get_exporter("markdown").export(RECORDS) == (
        "| name | age |\n| --- | --- |\n| An | 25 |\n| Bình | 30 |"
    )


def test_bai7_json_giu_tieng_viet():
    output = get_exporter("json").export(RECORDS)
    assert "Bình" in output
    assert json.loads(output) == RECORDS


def test_bai7_csv_co_dau_phay_va_ngoac_kep():
    records = [{"name": 'Nguyễn "Út" An', "note": "a, b, c"}]
    output = get_exporter("csv").export(records)
    rows = list(csv.DictReader(io.StringIO(output)))
    assert rows == [{"name": 'Nguyễn "Út" An', "note": "a, b, c"}]


def test_bai7_csv_doc_lai_dung():
    rows = list(csv.DictReader(io.StringIO(get_exporter("csv").export(RECORDS))))
    assert rows == [{"name": "An", "age": "25"}, {"name": "Bình", "age": "30"}]


def test_bai7_list_rong():
    assert get_exporter("csv").export([]) == ""
    assert get_exporter("markdown").export([]) == ""
    assert json.loads(get_exporter("json").export([])) == []


def test_bai7_ten_trung(clean_registry):
    with pytest.raises(ValueError):

        class AnotherJson(Exporter, format_name="json"):
            def export(self, records):
                return ""

    assert get_exporter("json").__class__ is JsonExporter


def test_bai7_thieu_format_name(clean_registry):
    with pytest.raises(TypeError):

        class NoName(Exporter):
            def export(self, records):
                return ""


def test_bai7_lop_moi_tu_dang_ky(clean_registry):
    class TsvExporter(Exporter, format_name="tsv"):
        def export(self, records):
            return "\n".join("\t".join(str(v) for v in r.values()) for r in records)

    assert available_formats() == ["csv", "json", "markdown", "tsv"]
    assert get_exporter("tsv").export(RECORDS) == "An\t25\nBình\t30"
