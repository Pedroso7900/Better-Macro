"""Read an Excel worksheet and export a rectangular range as CSV.

The service does not import Flet. Progress and cancellation are callbacks so
the same routine can run from a desktop UI, test, or future CLI.
"""

import csv
from collections.abc import Callable
from dataclasses import dataclass
from math import ceil
from pathlib import Path
from time import perf_counter
from typing import TextIO

from .reader import open_excel_workbook

from .config import CellRange, ExportConfig, SUPPORTED_EXTENSIONS, parse_range


class ExportCancelled(Exception):
    """A cooperative cancellation, not a processing failure."""


@dataclass(frozen=True, slots=True)
class ProgressUpdate:
    phase: str
    message: str
    percent: int | None = None
    eta_seconds: int | None = None
    processed: int = 0
    total: int = 0


@dataclass(frozen=True, slots=True)
class ExportResult:
    output_path: Path
    sheet_name: str
    cell_range: CellRange
    rows: int
    elapsed_seconds: float


ProgressCallback = Callable[[ProgressUpdate], None]
CancelCallback = Callable[[], bool]


def _has_value(value) -> bool:
    return value is not None and not (isinstance(value, str) and not value.strip())


def _check_cancel(is_cancelled: CancelCallback) -> None:
    if is_cancelled():
        raise ExportCancelled("Execução interrompida pelo usuário.")


def detect_range(worksheet, is_cancelled: CancelCallback = lambda: False) -> CellRange:
    """Find the bounding rectangle of cells with actual values, not formatting."""
    # Ignore possibly inflated/stale dimensions stored in the workbook metadata.
    worksheet.reset_dimensions()
    first_row = first_col = last_row = last_col = None
    for row_num, row in enumerate(worksheet.iter_rows(values_only=True), start=1):
        _check_cancel(is_cancelled)
        for col_num, value in enumerate(row, start=1):
            if _has_value(value):
                first_row = row_num if first_row is None else first_row
                last_row = row_num
                first_col = col_num if first_col is None else min(first_col, col_num)
                last_col = col_num if last_col is None else max(last_col, col_num)
    if first_row is None:
        raise ValueError(f"A aba {worksheet.title} não contém valores para exportar.")
    return CellRange(first_row, first_col, last_row, last_col)


def estimate_remaining(elapsed: float, completed: int, total: int) -> int | None:
    """Estimate remaining seconds from the observed average processing rate."""
    if completed <= 0 or total <= 0:
        return None
    return ceil(max(0.0, elapsed / completed * (total - completed)))


def _open_output(source: Path) -> tuple[Path, TextIO]:
    """Reserve a new CSV without overwriting an existing file."""
    suffix = 0
    while True:
        name = f"bdd_export.csv"
        target = source.with_name(name)
        try:
            return target, target.open("x", newline="", encoding="utf-8-sig")
        except FileExistsError:
            suffix += 1


def export_excel_to_csv(
    config: ExportConfig,
    on_progress: ProgressCallback = lambda update: None,
    is_cancelled: CancelCallback = lambda: False,
) -> ExportResult:
    """Export cached cell values; never save or modify the source workbook."""
    start = perf_counter()
    source = Path(config.source)
    if source.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("Selecione um arquivo .xlsx ou .xlsm. O formato .xls não é suportado.")
    if not source.is_file():
        raise FileNotFoundError("A planilha selecionada não foi encontrada.")

    manual = None if config.automatic else parse_range(config.manual_range)
    _check_cancel(is_cancelled)
    on_progress(ProgressUpdate("loading", f"Carregando {source.name}..."))
    workbook = open_excel_workbook(source)
    output_path = None
    try:
        _check_cancel(is_cancelled)
        sheet_name = next(
            (
                name
                for name in workbook.sheetnames
                if name.casefold() == config.sheet_name.strip().casefold()
            ),
            None
        )

        if sheet_name is None:

            available_sheets = ", ".join(workbook.sheetnames)

            raise ValueError(
                f"A aba '{config.sheet_name}' não foi encontrada. "
                f"Abas disponíveis: {available_sheets}"
            )

        worksheet = workbook[sheet_name]

        if manual is None:
            on_progress(ProgressUpdate("detecting", f"Detectando os limites da tabela na aba {config.sheet_name}..."))
            cell_range = detect_range(worksheet, is_cancelled)
        else:
            cell_range = manual

        _check_cancel(is_cancelled)
        total = cell_range.rows
        on_progress(ProgressUpdate(
            "writing", f"Exportando {config.sheet_name}!{cell_range.address}",
            percent=0, processed=0, total=total,
        ))
        output_path, output = _open_output(source)
        # Measure the writing stage only, since loading/range discovery may
        # have different costs and don't yet have a reliable row count.
        write_start = perf_counter()
        last_event = write_start
        last_percent = -1
        has_data = False
        processed = 0
        with output:
            writer = csv.writer(output, delimiter=config.delimiter)
            rows = worksheet.iter_rows(
                min_row=cell_range.min_row,
                max_row=cell_range.max_row,
                min_col=cell_range.min_col,
                max_col=cell_range.max_col,
                values_only=True,
            )
            for row in rows:
                _check_cancel(is_cancelled)
                has_data = has_data or any(_has_value(value) for value in row)
                writer.writerow(row)
                processed += 1
                now = perf_counter()
                percent = min(99, int(processed / total * 100))
                # Coalesce progress events so large files don't flood the UI.
                if now - last_event >= 0.15 or (processed == total and percent != last_percent):
                    on_progress(ProgressUpdate(
                        "writing", f"Exportando {processed:,} de {total:,} linhas".replace(",", "."),
                        percent, estimate_remaining(now - write_start, processed, total),
                        processed, total,
                    ))
                    last_event = now
                    last_percent = percent
            if not has_data:
                raise ValueError("O intervalo informado está vazio.")
            # Some workbooks omit trailing empty rows. Preserve the exact
            # selected rectangle when the user explicitly requests them.
            while processed < total:
                _check_cancel(is_cancelled)
                writer.writerow([None] * cell_range.columns)
                processed += 1
                now = perf_counter()
                if now - last_event >= 0.15 or processed == total:
                    on_progress(ProgressUpdate(
                        "writing", f"Exportando {processed:,} de {total:,} linhas".replace(",", "."),
                        min(99, int(processed / total * 100)),
                        estimate_remaining(now - write_start, processed, total),
                        processed, total,
                    ))
                    last_event = now
        _check_cancel(is_cancelled)
        elapsed = perf_counter() - start
        return ExportResult(output_path, "bdd_export", cell_range, processed, elapsed)
    except BaseException:
        # Never leave an incomplete CSV or overwrite a previous export.
        if output_path is not None:
            output_path.unlink(missing_ok=True)
        raise
    finally:
        workbook.close()
 