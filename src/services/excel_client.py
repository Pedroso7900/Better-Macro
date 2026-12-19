from contextlib import contextmanager
from pathlib import Path

import pythoncom
import win32com.client


@contextmanager
def open_excel_workbook(
    file_path: str | Path,
    read_only: bool = True,
    visible: bool = False
):
    path = Path(file_path).expanduser().resolve()

    if not path.is_file():
        raise FileNotFoundError(
            "Planilha não encontrada."
        )

    pythoncom.CoInitialize()

    excel = None
    workbook = None

    try:
        excel = win32com.client.DispatchEx(
            "Excel.Application"
        )

        excel.Visible = visible
        excel.EnableEvents = False
        excel.AutomationSecurity = 3

        workbook = excel.Workbooks.Open(
            str(path),
            UpdateLinks=0,
            ReadOnly=read_only,
            AddToMru=False
        )

        yield workbook

    finally:
        try:
            if workbook is not None:
                workbook.Close(SaveChanges=False)
        finally:
            try:
                if excel is not None:
                    excel.Quit()
            finally:
                pythoncom.CoUninitialize()