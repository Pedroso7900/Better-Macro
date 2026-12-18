"""Shared run status and workbook selection for the dashboard."""

from datetime import datetime
import asyncio
import logging

import flet as ft

log = logging.getLogger(f"app.{__name__}")
StateContext = ft.create_context(None)


@ft.observable
class AppState:
    def __init__(self, file_picker: ft.FilePicker):
        self._file_picker = file_picker
        self._stop_requested = False
        self.workbook_path = ""
        self.is_running = False
        self.progress = 0
        self.eta_seconds = 0
        self.active_step = "Pronto para iniciar"
        self.run_status = "idle"
        self.logs = ["Sistema inicializado. Aguardando uma planilha Excel."]

    @property
    def workbook_name(self) -> str:
        return self.workbook_path.replace("\\", "/").rsplit("/", 1)[-1]

    async def select_workbook(self) -> None:
        try:
            files = await self._file_picker.pick_files(
                dialog_title="Selecionar planilha Excel",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "xls"],
                allow_multiple=False,
            )
            if not files:
                return
            selected = files[0]
            self.workbook_path = selected.path or selected.name
            self.progress = 0
            self.run_status = "idle"
            self.active_step = "Pronto para iniciar"
            self.logs = [
                f"Planilha selecionada: {selected.name}",
                "Aguardando início da rotina.",
            ]
            log.info("Workbook selected: %s", selected.name)
        except Exception:
            log.exception("Workbook picker failed")
            self.logs = ["Não foi possível abrir o seletor de planilhas."]

    def request_stop(self) -> None:
        self._stop_requested = True
        self._append_log("Solicitação de parada recebida; encerrando etapa atual.")

    def _append_log(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.logs = [*self.logs, f"{stamp}  {message}"][-80:]

    async def run_demo(self) -> None:
        if self.is_running or not self.workbook_path:
            return
        self._stop_requested = False
        self.is_running = True
        self.run_status = "running"
        self.progress = 0
        stages = [
            "Validando arquivo e estrutura da planilha",
            "Carregando dados da pasta de trabalho",
            "Conferindo campos obrigatórios",
            "Aplicando regras da rotina financeira",
            "Atualizando resultados e fórmulas",
            "Salvando alterações na planilha",
            "Executando conferência final",
        ]
        self.logs = []
        self._append_log(f"Rotina iniciada para {self.workbook_name}.")
        self._append_log("Modo demonstração: etapas simuladas, sem editar o arquivo.")
        try:
            for index, stage in enumerate(stages, start=1):
                if self._stop_requested:
                    self.run_status = "stopped"
                    self.active_step = "Execução interrompida"
                    self._append_log("Rotina interrompida pelo usuário.")
                    return
                self.active_step = stage
                self.eta_seconds = len(stages) - index + 1
                self._append_log(stage)
                await asyncio.sleep(0.65)
                self.progress = round(index / len(stages) * 100)
            self.run_status = "done"
            self.active_step = "Rotina concluída"
            self.eta_seconds = 0
            self._append_log("Rotina concluída com sucesso. Nenhum arquivo foi alterado.")
        except Exception:
            log.exception("Demo routine failed")
            self.run_status = "error"
            self.active_step = "Falha na execução"
            self._append_log("Ocorreu uma falha durante a demonstração.")
        finally:
            self.is_running = False
            self._stop_requested = False
