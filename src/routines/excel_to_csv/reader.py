from pathlib import Path

from openpyxl import load_workbook
from python_calamine import CalamineWorkbook


class BinaryWorksheet:

    def __init__(self, sheet):
        self.title = sheet.name
        self._values = sheet.to_python(
            skip_empty_area=False
        )

    def reset_dimensions(self):
        pass

    def iter_rows(
        self,
        min_row=1,
        max_row=None,
        min_col=1,
        max_col=None,
        values_only=True,
    ):
        end_row = (
            max_row
            if max_row is not None
            else len(self._values)
        )

        for index in range(min_row - 1, end_row):

            row = (
                self._values[index]
                if index < len(self._values)
                else []
            )

            values = row[min_col - 1:max_col]

            if max_col is not None:
                width = max_col - min_col + 1

                values = values + [None] * (
                    width - len(values)
                )

            yield tuple(values)


class BinaryWorkbook:

    def __init__(self, source):
        self._workbook = CalamineWorkbook.from_path(
            str(source)
        )

        self.sheetnames = self._workbook.sheet_names

    def __getitem__(self, sheet_name):
        sheet = self._workbook.get_sheet_by_name(
            sheet_name
        )

        return BinaryWorksheet(sheet)

    def close(self):
        self._workbook.close()


def open_excel_workbook(source: Path):

    if source.suffix.lower() == ".xlsb":
        return BinaryWorkbook(source)

    return load_workbook(
        source,
        read_only=True,
        data_only=True,
        keep_links=False,
    )