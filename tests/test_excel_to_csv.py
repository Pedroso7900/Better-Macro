"""Pure service tests: no desktop or Flet runtime required."""

import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook
from openpyxl.styles import Font

from routines.excel_to_csv.config import ExportConfig, parse_range
from routines.excel_to_csv.service import (
    ExportCancelled, estimate_remaining, export_excel_to_csv,
)


def read_csv(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle))


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.folder = Path(self.tempdir.name)
        self.source = self.folder / "origem.xlsx"

    def create_workbook(self, sheet="BDD", with_data=True):
        book = Workbook()
        ws = book.active
        ws.title = sheet
        if with_data:
            # Real values start at C3; formatted-only cell must be ignored.
            ws["C3"] = "Nome"
            ws["D3"] = "Preço"
            ws["E3"] = "Ativo"
            ws["C4"] = "Café, \"especial\""
            ws["D4"] = 0
            ws["E4"] = False
            ws["D6"] = 30.5
            ws["Z100"].font = Font(bold=True)
        book.save(self.source)
        book.close()

    def test_automatic_offset_and_ignore_formatting(self):
        self.create_workbook()
        before = hashlib.sha256(self.source.read_bytes()).hexdigest()
        updates = []
        result = export_excel_to_csv(ExportConfig(self.source), updates.append)
        self.assertEqual(result.output_path, self.folder / "origem.csv")
        self.assertEqual(result.cell_range.address, "C3:E6")
        self.assertEqual(result.rows, 4)
        self.assertEqual(read_csv(result.output_path), [
            ["Nome", "Preço", "Ativo"],
            ['Café, "especial"', "0", "False"],
            ["", "", ""],
            ["", "30.5", ""],
        ])
        self.assertEqual(before, hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.assertEqual([event.phase for event in updates[:3]], ["loading", "detecting", "writing"])
        values = [event.percent for event in updates if event.percent is not None]
        self.assertTrue(all(a <= b for a, b in zip(values, values[1:])))
        self.assertTrue(all(p <= 99 for p in values))
        self.assertEqual(updates[-1].processed, 4)

    def test_manual_rectangle_and_trailing_empty_rows(self):
        self.create_workbook()
        result = export_excel_to_csv(ExportConfig(self.source, manual_range="D3:E8"))
        self.assertEqual(result.cell_range.address, "D3:E8")
        self.assertEqual(read_csv(result.output_path), [
            ["Preço", "Ativo"], ["0", "False"], ["", ""], ["30.5", ""], ["", ""], ["", ""],
        ])

    def test_manual_range_after_last_serialized_cell(self):
        book = Workbook()
        ws = book.active
        ws.title = "BDD"
        ws["A1"] = 42
        book.save(self.source)
        book.close()
        result = export_excel_to_csv(ExportConfig(self.source, manual_range="A1:B5"))
        self.assertEqual(read_csv(result.output_path), [["42", ""], ["", ""], ["", ""], ["", ""], ["", ""]])

    def test_existing_result_is_not_overwritten(self):
        self.create_workbook()
        old = self.folder / "origem.csv"
        old.write_text("existing", encoding="utf-8")
        result = export_excel_to_csv(ExportConfig(self.source))
        self.assertEqual(result.output_path.name, "origem_1.csv")
        self.assertEqual(old.read_text(encoding="utf-8"), "existing")

    def test_invalid_sheet(self):
        self.create_workbook(sheet="Outra")
        with self.assertRaisesRegex(ValueError, "BDD"):
            export_excel_to_csv(ExportConfig(self.source))
        self.assertFalse((self.folder / "origem.csv").exists())

    def test_empty_sheet(self):
        self.create_workbook(with_data=False)
        with self.assertRaisesRegex(ValueError, "não contém"):
            export_excel_to_csv(ExportConfig(self.source))
        self.assertFalse((self.folder / "origem.csv").exists())

    def test_empty_manual_range_removes_partial_file(self):
        self.create_workbook()
        with self.assertRaisesRegex(ValueError, "vazio"):
            export_excel_to_csv(ExportConfig(self.source, manual_range="A1:B2"))
        self.assertFalse((self.folder / "origem.csv").exists())

    def test_cancellation_during_writing_cleans_up_csv(self):
        self.create_workbook()
        started = False

        def progress(event):
            nonlocal started
            if event.phase == "writing" and event.processed > 0:
                started = True

        with self.assertRaises(ExportCancelled):
            export_excel_to_csv(ExportConfig(self.source), progress, lambda: started)
        self.assertFalse((self.folder / "origem.csv").exists())
        self.assertTrue(self.source.exists())

    def test_cancellation_before_loading(self):
        self.create_workbook()
        with self.assertRaises(ExportCancelled):
            export_excel_to_csv(ExportConfig(self.source), is_cancelled=lambda: True)
        self.assertFalse((self.folder / "origem.csv").exists())

    def test_legacy_format_rejected(self):
        with self.assertRaisesRegex(ValueError, "não é suportado"):
            export_excel_to_csv(ExportConfig(self.folder / "legacy.xls"))

    def test_range_validation(self):
        self.assertEqual(parse_range(" $a$1:$b$24 ").address, "A1:B24")
        self.assertEqual(parse_range("Z2").address, "Z2:Z2")
        for invalid in ["A:B", "A0:B5", "C2:A1", "XFE1:XFE2", "A1:A1048577", "A1 B2", ""]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse_range(invalid)

    def test_remaining_estimate(self):
        self.assertEqual(estimate_remaining(10, 250, 1000), 30)
        self.assertIsNone(estimate_remaining(0, 0, 1000))
        self.assertEqual(estimate_remaining(10, 1000, 1000), 0)


if __name__ == "__main__":
    unittest.main()
