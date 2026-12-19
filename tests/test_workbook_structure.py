"""Lightweight OOXML integrity checks without additional dependencies.

These are structural checks. They do not execute Excel's full calculation engine.
"""
from pathlib import Path
import unittest
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "workbook" / "fund_accounting_nav_case.xlsx"
SPREADSHEET_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class WorkbookStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not XLSX.exists():
            raise AssertionError(f"Missing workbook: {XLSX}")
        cls.archive = zipfile.ZipFile(XLSX)
        cls.xml = "\n".join(cls.archive.read(n).decode("utf-8") for n in cls.archive.namelist()
                            if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))

    @classmethod
    def tearDownClass(cls):
        cls.archive.close()

    def test_archive_has_all_expected_sheets(self):
        self.assertIsNone(self.archive.testzip())
        root = ET.fromstring(self.archive.read("xl/workbook.xml"))
        names = {node.attrib["name"] for node in root.findall(".//s:sheet", SPREADSHEET_NS)}
        expected = {"START_HERE", "Inputs", "Prices", "Holdings", "Cash_Ledger", "NAV_Workings",
                    "Share_Classes", "Reconciliation", "Control_Pack", "Bond_Yield", "Private_Capital",
                    "Sources", "Pivot_Practice"}
        self.assertEqual(names, expected)

    def test_formula_functions_present(self):
        for formula in ("XLOOKUP", "SUMIFS", "XIRR", "COUNTIFS"):
            with self.subTest(formula=formula):
                self.assertIn(formula, self.xml)

    def test_no_excel_error_cells(self):
        # Don't flag ordinary README text. Check actual error-valued cell types.
        for fname in (n for n in self.archive.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")):
            root = ET.fromstring(self.archive.read(fname))
            errors = [el.attrib.get("r") for el in root.findall(".//s:c", SPREADSHEET_NS)
                      if el.attrib.get("t") == "e"]
            self.assertEqual(errors, [], f"Excel errors in {fname}: {errors}")


if __name__ == "__main__":
    unittest.main()
