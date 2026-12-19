"""Reference tests and negative controls for the fund accounting model."""
import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from shutil import copytree

from src.controls import DATA, build_summary, money, xirr
from datetime import date


class FundAccountingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_summary()

    def test_nav_and_fee_fund_a(self):
        a = self.result["funds"]["FUND-A"]
        self.assertEqual(Decimal(a["portfolio_value_pln"]), Decimal("20600.00"))
        self.assertEqual(Decimal(a["book_cash_pln"]), Decimal("12500.00"))
        self.assertEqual(Decimal(a["management_fee_accrual_pln"]), Decimal("32.63"))
        self.assertEqual(Decimal(a["nav_pln"]), Decimal("33052.37"))
        self.assertEqual(Decimal(a["nav_per_unit_pln"]), Decimal("10.3289"))

    def test_nav_fund_b(self):
        b = self.result["funds"]["FUND-B"]
        self.assertEqual(Decimal(b["nav_pln"]), Decimal("28488.91"))
        self.assertEqual(b["exception_count"], 0)
        self.assertIn("CLEAR", b["review_status"])

    def test_expected_three_open_exceptions(self):
        ex = self.result["exceptions"]
        self.assertEqual(len(ex), 3)
        self.assertEqual({e["type"] for e in ex}, {"CASH", "HOLDING", "PRICE"})
        self.assertEqual(self.result["funds"]["FUND-A"]["cash_difference_pln"], "500.00")
        self.assertIn("DO NOT RELEASE", self.result["funds"]["FUND-A"]["review_status"])

    def test_class_allocations_reconcile(self):
        for fund in self.result["funds"].values():
            total = sum((Decimal(r["allocated_nav_pln"]) for r in fund["share_class_allocations"]), Decimal(0))
            self.assertEqual(total, Decimal(fund["nav_pln"]))

    def test_private_investor_balances(self):
        p = self.result["private_capital"]
        self.assertTrue(p["reconciles"])
        self.assertEqual(p["fund_nav_pln"], "141000.00")
        self.assertEqual(p["net_valuation_gain_and_income_pln"], "7000.00")

    def test_bond_xirr_root_and_sanity(self):
        b = self.result["bond"]
        self.assertGreater(b["dated_xirr"], 0.10)
        self.assertLess(b["dated_xirr"], 0.14)
        self.assertTrue(b["above_threshold"])

    def test_missing_cashflow_sign_fails(self):
        with self.assertRaises(ValueError):
            xirr([(date(2026, 1, 1), Decimal("100")), (date(2026, 6, 1), Decimal("10"))])

    def test_mismatched_share_class_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "data"
            copytree(DATA, target)
            classes_file = target / "share_classes.csv"
            with classes_file.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            rows[0]["units"] = "1900"  # intentionally corrupt total from 3200 to 3100
            with classes_file.open("w", newline="", encoding="utf-8") as handle:
                w = csv.DictWriter(handle, fieldnames=rows[0].keys())
                w.writeheader(); w.writerows(rows)
            with self.assertRaises(ValueError):
                build_summary(target)


if __name__ == "__main__":
    unittest.main()
