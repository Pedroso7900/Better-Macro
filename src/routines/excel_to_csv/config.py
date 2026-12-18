"""Configuration and Excel range validation, independent of the UI."""

from dataclasses import dataclass
from pathlib import Path
import re

from openpyxl.utils.cell import get_column_letter, range_boundaries


SHEET_NAME = "bdd"
SUPPORTED_EXTENSIONS = (".xlsx", ".xlsm", ".xlsb")
# Absolute and relative cell references are both accepted, e.g. $A$1:$B$24.
_RANGE_RE = re.compile(r"\$?[A-Z]{1,3}\$?[1-9][0-9]*(?::\$?[A-Z]{1,3}\$?[1-9][0-9]*)?", re.I)


@dataclass(frozen=True, slots=True)
class CellRange:
    min_row: int
    min_col: int
    max_row: int
    max_col: int

    @property
    def rows(self) -> int:
        return self.max_row - self.min_row + 1

    @property
    def columns(self) -> int:
        return self.max_col - self.min_col + 1

    @property
    def address(self) -> str:
        first = f"{get_column_letter(self.min_col)}{self.min_row}"
        last = f"{get_column_letter(self.max_col)}{self.max_row}"
        return f"{first}:{last}"


def parse_range(value: str) -> CellRange:
    """Validate a rectangular A1 reference without accepting whole columns."""
    value = value.strip().upper()
    if not _RANGE_RE.fullmatch(value):
        raise ValueError("Informe um intervalo válido, por exemplo A1:B24.")
    min_col, min_row, max_col, max_row = range_boundaries(value)
    if not (1 <= min_col <= max_col <= 16_384 and 1 <= min_row <= max_row <= 1_048_576):
        raise ValueError("O intervalo está invertido ou fora dos limites do Excel.")
    return CellRange(min_row, min_col, max_row, max_col)


@dataclass(frozen=True, slots=True)
class ExportConfig:
    source: Path
    manual_range: str | None = None
    sheet_name: str = SHEET_NAME
    delimiter: str = ","

    @property
    def automatic(self) -> bool:
        return self.manual_range is None
