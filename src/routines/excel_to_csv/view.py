"""Configuration form for the Excel-to-CSV routine."""

import flet as ft
import theme

from state import StateContext
from .config import SHEET_NAME


@ft.component
def ExcelToCsvView():
    state = ft.use_context(StateContext)
    page = ft.context.page
    selected = bool(state.workbook_path)
    locked = state.is_running

    async def choose_file():
        await state.select_workbook()

    async def execute():
        if locked or not state.validate_configuration():
            return
        # Await navigation before starting so the dashboard is already open.
        await page.push_route("/")
        await state.run_selected()

    def panel(*controls):
        return ft.Container(
            padding=theme.Space.XL,
            bgcolor=theme.Palette.SURFACE,
            border=ft.Border.all(1, theme.Palette.BORDER),
            border_radius=theme.Radius.L,
            content=ft.Column(spacing=theme.Space.L, controls=list(controls)),
        )

    return ft.Column(
        spacing=theme.Space.XL,
        controls=[
            ft.Column(
                spacing=theme.Space.S,
                controls=[
                    ft.TextButton("Voltar às rotinas", icon=ft.Icons.ARROW_BACK, on_click=lambda: page.navigate("/rotinas")),
                    ft.Text("EXCEL TO CSV", color=theme.Palette.SECONDARY, theme_style=theme.Text.LABEL, weight=ft.FontWeight.W_600),
                    ft.Text("Converter planilha para CSV", color=theme.Palette.TEXT, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                    ft.Text(
                        "Extraia os valores da tabela da aba BDD e salve uma cópia CSV na mesma pasta do arquivo original. A planilha não será modificada.",
                        color=theme.Palette.MUTED, theme_style=theme.Text.BODY,
                    ),
                ],
            ),
            panel(
                ft.Text("Planilha de origem", color=theme.Palette.TEXT, theme_style=theme.Text.TITLE),
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.TABLE_CHART, color=theme.Palette.SECONDARY, size=theme.Size.LARGE_ICON),
                        ft.Column(
                            expand=True, spacing=theme.Space.XS,
                            controls=[
                                ft.Text(state.workbook_name if selected else "Nenhum arquivo selecionado", color=theme.Palette.TEXT, weight=ft.FontWeight.W_600),
                                ft.Text(state.workbook_path if selected else "Formatos .xlsx e .xlsm", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL, selectable=True),
                            ],
                        ),
                    ],
                ),
                ft.FilledButton(
                    "Trocar arquivo" if selected else "Selecionar arquivo",
                    icon=ft.Icons.FOLDER_OPEN, on_click=choose_file, disabled=locked,
                ),
            ),
            panel(
                ft.Text("Configuração da tabela", color=theme.Palette.TEXT, theme_style=theme.Text.TITLE),
                ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.GRID_ON, color=theme.Palette.SECONDARY),
                        ft.TextField(label="nome da aba de origem", hint_text="Ex.: bdd", value=state.sheet_name, on_change=lambda e: state.set_sheet_name(e.control.value or ""),
                                     disabled=locked, expand=True)
                    ],
                ),
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            expand=True, spacing=theme.Space.XS,
                            controls=[
                                ft.Text("Detectar intervalo automaticamente", color=theme.Palette.TEXT, weight=ft.FontWeight.W_600),
                                ft.Text(
                                    "Identifica a primeira e a última célula preenchidas, ignorando a formatação.",
                                    color=theme.Palette.MUTED, theme_style=theme.Text.LABEL,
                                ),
                            ],
                        ),
                        ft.Switch(
                            value=state.auto_range,
                            active_color=theme.Palette.SECONDARY,
                            on_change=lambda e: state.set_auto_range(e.control.value),
                            disabled=locked,
                        ),
                    ],
                ),
                *(
                    [ft.Text(
                        "Se houver outros conteúdos fora da tabela, desative a detecção e informe o intervalo manualmente.",
                        color=theme.Palette.MUTED, theme_style=theme.Text.LABEL,
                    )]
                    if state.auto_range else [
                        ft.TextField(
                            label="Intervalo da tabela",
                            hint_text="Ex.: A1:B24", value=state.manual_range,
                            on_change=lambda e: state.set_manual_range(e.control.value or ""),
                            disabled=locked,
                        ),
                    ]
                ),
            ),
            panel(
                ft.Text("Arquivo de saída", color=theme.Palette.TEXT, theme_style=theme.Text.TITLE),
                ft.Text(
                    "CSV separado por vírgulas, codificação UTF-8 com BOM. Salvo na pasta de origem; arquivos existentes não serão sobrescritos.",
                    color=theme.Palette.MUTED, theme_style=theme.Text.BODY,
                ),
                ft.Text(
                    "Fórmulas são exportadas com os últimos valores salvos pelo Excel; a rotina não recalcula a planilha.",
                    color=theme.Palette.MUTED, theme_style=theme.Text.LABEL,
                ),
                *([ft.Text(state.config_error, color=theme.Palette.ERROR, selectable=True)] if state.config_error else []),
                ft.FilledButton(
                    "Executar conversão", icon=ft.Icons.PLAY_ARROW,
                    on_click=execute, disabled=locked or not selected,
                    style=ft.ButtonStyle(
                        bgcolor=theme.Palette.PRIMARY, color=theme.Palette.TEXT,
                        padding=ft.Padding.symmetric(horizontal=theme.Space.XL, vertical=theme.Space.M),
                    ),
                ),
            ),
        ],
    )
