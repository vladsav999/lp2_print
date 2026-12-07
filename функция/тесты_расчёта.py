"""Тесты правила расчёта страниц и стоимости."""

import importlib.util
import os
import unittest

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "расчёт_стоимости.py")
spec = importlib.util.spec_from_file_location("calc", PATH)
calc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calc)


class TestCalculate(unittest.TestCase):
    def test_base_case(self):
        r = calc.calculate(pages=4, copies=3, print_type="bw")
        self.assertEqual(r["printed_pages"], 12)
        self.assertEqual(r["total_cost"], 60)

    def test_below_threshold_499(self):
        r = calc.calculate(pages=499, copies=1, print_type="bw")
        self.assertEqual(r["total_cost"], 2495)

    def test_threshold_500(self):
        r = calc.calculate(pages=500, copies=1, print_type="bw")
        self.assertEqual(r["base_cost"], 2500)
        self.assertEqual(r["discount_amount"], 125)
        self.assertEqual(r["total_cost"], 2375)

    def test_threshold_2000(self):
        r = calc.calculate(pages=2000, copies=1, print_type="bw")
        self.assertEqual(r["discount_rate"], 10)
        self.assertEqual(r["total_cost"], 9000)

    def test_max_pages_5000(self):
        r = calc.calculate(pages=100, copies=50, print_type="bw")
        self.assertEqual(r["printed_pages"], 5000)
        self.assertEqual(r["total_cost"], 22500)

    def test_min_order_photo(self):
        r = calc.calculate(pages=1, copies=1, print_type="bw")
        self.assertEqual(r["base_cost"], 5)
        self.assertEqual(r["total_cost"], 10)
        self.assertTrue(r["applied_min_cost"])

    def test_rounding_half_up(self):
        calc.PRICE_LISTS["тест"] = calc.PriceList(
            version="тест", valid_from="2026-06-01",
            price_bw_kop=475, price_color_kop=1200,
            min_order_kop=1000, tiers=((500, 5), (2000, 10)))
        r = calc.calculate(pages=505, copies=1, print_type="bw",
                           price_list_version="тест")
        self.assertEqual(r["base_cost"], 2398.75)
        self.assertEqual(r["discount_amount"], 119.94)
        self.assertEqual(r["total_cost"], 2278.81)

    def test_copies_less_than_one(self):
        with self.assertRaises(calc.CalcError) as ctx:
            calc.calculate(pages=5, copies=0, print_type="bw")
        self.assertEqual(ctx.exception.field, "copies")

    def test_over_limit(self):
        with self.assertRaises(calc.CalcError):
            calc.calculate(pages=1667, copies=3, print_type="bw")

    def test_version_in_result(self):
        r = calc.calculate(pages=1, copies=1, print_type="color")
        self.assertEqual(r["price_list_version"], "2026-01")


if __name__ == "__main__":
    unittest.main(verbosity=2)
