"""Расчёт страниц и стоимости. Правило ФТ-05, редакция 0.3.0.

Только стандартная библиотека. Суммы считаются в копейках целыми числами,
поэтому округление половина вверх не зависит от плавающей точки.
"""

from dataclasses import dataclass

KOPECKS = 100


@dataclass(frozen=True)
class PriceList:
    """Прайс-лист это данные с версией, а не числа в коде."""

    version: str
    valid_from: str
    price_bw_kop: int
    price_color_kop: int
    min_order_kop: int
    tiers: tuple  # ((500, 5), (2000, 10))

    def price_kop(self, print_type: str) -> int:
        if print_type == "bw":
            return self.price_bw_kop
        if print_type == "color":
            return self.price_color_kop
        raise ValueError("print_type должен быть bw или color")

    def discount_percent(self, printed_pages: int) -> int:
        percent = 0
        for threshold, value in self.tiers:
            if printed_pages >= threshold:
                percent = value
        return percent


PRICE_LISTS = {
    "2026-01": PriceList(
        version="2026-01",
        valid_from="2026-01-01",
        price_bw_kop=5 * KOPECKS,
        price_color_kop=12 * KOPECKS,
        min_order_kop=10 * KOPECKS,
        tiers=((500, 5), (2000, 10)),
    )
}


class CalcError(Exception):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field
        self.message = message


def round_half_up_kop(value: int) -> int:
    """Округление копеек половина вверх для неотрицательных значений."""
    return (value + 50) // 100


def calculate(pages: int, copies: int, print_type: str,
              price_list_version: str = "2026-01") -> dict:
    """Чистая функция: без ввода-вывода, без HTTP, без хранилища."""
    if copies < 1:
        raise CalcError("copies", "Количество копий должно быть не менее 1")
    prices = PRICE_LISTS.get(price_list_version)
    if prices is None:
        raise CalcError("price_list_version", "Версия прайс-листа не найдена")

    printed_pages = pages * copies
    if printed_pages < 1 or printed_pages > 5000:
        raise CalcError("printed_pages",
                        "Печатных страниц должно быть от 1 до 5000")

    base_kop = printed_pages * prices.price_kop(print_type)
    rate = prices.discount_percent(printed_pages)
    discount_kop = round_half_up_kop(base_kop * rate)
    after_discount_kop = base_kop - discount_kop
    total_kop = max(after_discount_kop, prices.min_order_kop)

    return {
        "printed_pages": printed_pages,
        "base_cost": base_kop / KOPECKS,
        "discount_rate": rate,
        "discount_amount": discount_kop / KOPECKS,
        "total_cost": total_kop / KOPECKS,
        "applied_min_cost": total_kop > after_discount_kop,
        "price_list_version": prices.version,
    }
