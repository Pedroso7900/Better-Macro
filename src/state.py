"""Observable UI state; processing runs outside the UI event loop."""

from datetime import datetime
from pathlib import Path
import asyncio
import logging
import threading

import flet as ft

from routines.registry import ROUTINES_BY_KEY
from routines.excel_to_csv.config import ExportConfig, SUPPORTED_EXTENSIONS, parse_range
from routines.excel_to_csv.service import ExportCancelled, ProgressUpdate, export_excel_to_csv

log = logging.getLogger(f"app.{__name__}")
StateContext = ft.create_context(None)


@ft.observable
class AppState:
    def __init__(self, file_picker: ft.FilePicker):
        self._file_picker = file_picker
        self._cancel_event = threading.Event()
        self.selected_routine = ""
        self.workbook_path = ""
        self.auto_range = True
        self.manual_range = "A1:B24"
        self.sheet_name = "bdd"
        self.config_error = ""
        self.is_running = False
        self.cancellation_requested = False
        self.progress: int | None = 0
        self.eta_seconds: int | None = None
        self.active_step = "Pronto para iniciar"
        self.run_status = "idle"
        self.logs = ["Sistema inicializado. Selecione uma rotina para começar."]
        self.output_path = ""
        self.processed_rows = 0
        self.total_rows = 0
        self.elapsed_seconds: float | None = None
        self._last_phase = ""

    @property
    def workbook_name(self) -> str:
        return self.workbook_path.replace("\\", "/").rsplit("/", 1)[-1]

    @property
    def routine_title(self) -> str:
        routine = ROUTINES_BY_KEY.get(self.selected_routine)
        return routine.title if routine else "Escolha uma rotina"

    def set_sheet_name(self, value: str) -> None:
        if not self.is_running:
            self.sheet_name = value
            self.config_error = ""

    def select_routine(self, key: str) -> bool:
        routine = ROUTINES_BY_KEY.get(key)
        if self.is_running or routine is None or not routine.available:
            return False
        if self.selected_routine != key:
            self.selected_routine = key
            self.workbook_path = ""
            self.auto_range = True
            self.manual_range = "A1:B24"
            self.sheet_name = "bdd"
            self._reset_run()
        return True

    def _reset_run(self) -> None:
        self.config_error = ""
        self.progress = 0
        self.eta_seconds = None
        self.active_step = "Pronto para iniciar"
        self.run_status = "idle"
        self.output_path = ""
        self.processed_rows = 0
        self.total_rows = 0
        self.elapsed_seconds = None
        self.logs = ["Aguardando início da rotina."]

    async def select_workbook(self) -> None:
        if self.is_running:
            return
        try:
            files = await self._file_picker.pick_files(
                dialog_title="Selecionar planilha Excel",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=[ext.lstrip(".") for ext in SUPPORTED_EXTENSIONS],
                allow_multiple=False,
            )
            if not files:
                return
            selected = files[0]
            if not selected.path:
                self.config_error = "Selecione um arquivo local no aplicativo desktop."
                return
            self.workbook_path = selected.path
            self._reset_run()
            self._append_log(f"Planilha selecionada: {selected.name}")
        except Exception:
            log.exception("Workbook picker failed")
            self.config_error = "Não foi possível abrir o seletor de planilhas."

    def set_auto_range(self, value: bool) -> None:
        if not self.is_running:
            self.auto_range = value
            self.config_error = ""

    def set_manual_range(self, value: str) -> None:
        if not self.is_running:
            self.manual_range = value
            self.config_error = ""

    def validate_configuration(self) -> bool:
        self.config_error = ""
        if self.selected_routine != "excel_to_csv":
            self.config_error = "Selecione uma rotina disponível."
        elif not self.workbook_path:
            self.config_error = "Escolha o arquivo Excel."
        elif Path(self.workbook_path).suffix.lower() not in SUPPORTED_EXTENSIONS:
            self.config_error = "Selecione um arquivo .xlsx .xlsm ou .xlsb."
        elif not Path(self.workbook_path).is_file():
            self.config_error = "A planilha selecionada não foi encontrada."
        elif not self.auto_range:
            try:
                parse_range(self.manual_range)
            except ValueError as exc:
                self.config_error = str(exc)
        return not self.config_error

    def request_stop(self) -> None:
        if self.is_running and not self.cancellation_requested:
            self.cancellation_requested = True
            self._cancel_event.set()
            self._append_log("Cancelamento solicitado. Finalizando a etapa atual.")

    def _append_log(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.logs = [*self.logs, f"{stamp}  {message}"][-80:]

    def _apply_progress(self, update: ProgressUpdate) -> None:
        if not self.is_running:
            return
        self.active_step = update.message
        self.progress = update.percent
        self.eta_seconds = update.eta_seconds
        self.processed_rows = update.processed
        self.total_rows = update.total
        if self._last_phase != update.phase:
            self._append_log(update.message)
            self._last_phase = update.phase

    async def run_selected(self) -> None:
        if self.is_running or not self.validate_configuration():
            return

        config = ExportConfig(
            source=Path(self.workbook_path),
            manual_range=None if self.auto_range else self.manual_range,
            sheet_name=self.sheet_name.strip(),
        )
        self._reset_run()
        self._cancel_event.clear()
        self.cancellation_requested = False
        self.is_running = True
        self.run_status = "running"
        self.progress = None
        self.active_step = "Preparando execução"
        self._last_phase = ""
        self.logs = []
        self._append_log(f"Rotina iniciada para {self.workbook_name}.")
        loop = asyncio.get_running_loop()

        # The worker thread never writes directly to observable UI state.
        def publish(update: ProgressUpdate):
            loop.call_soon_threadsafe(self._apply_progress, update)

        try:
            result = await asyncio.to_thread(
                export_excel_to_csv, config, publish, self._cancel_event.is_set,
            )
            self.run_status = "done"
            self.progress = 100
            self.eta_seconds = 0
            self.processed_rows = self.total_rows = result.rows
            self.elapsed_seconds = result.elapsed_seconds
            self.output_path = str(result.output_path)
            self.active_step = "CSV gerado com sucesso"
            self._append_log(f"Intervalo exportado: {result.sheet_name}!{result.cell_range.address}.")
            self._append_log(f"{result.rows} linhas em {result.elapsed_seconds:.2f} s.")
            self._append_log(f"Arquivo salvo: {result.output_path}")
        except ExportCancelled:
            self.run_status = "stopped"
            self.active_step = "Execução interrompida"
            if self.progress is None:
                self.progress = 0
            self._append_log("Rotina interrompida; nenhum CSV incompleto foi mantido.")
        except Exception as exc:
            log.exception("Excel export failed")
            self.run_status = "error"
            self.active_step = "Falha na execução"
            if self.progress is None:
                self.progress = 0
            self._append_log(f"Erro: {exc}")
        finally:
            self.is_running = False
            self.cancellation_requested = False
            self.eta_seconds = None if self.run_status != "done" else 0
