"""Host screen for the configuration form of the selected routine."""

import flet as ft
import theme

from components.screen import Screen
from routines.excel_to_csv.view import ExcelToCsvView
from state import StateContext
from routines.actuals_consolidation.view import (
    ActualsConsolidationView
)

# Other routines can register their own form here without duplicating this screen.
CONFIG_VIEWS = {
    "excel_to_csv": ExcelToCsvView,

    "actuals_consolidation": ActualsConsolidationView,
}


@ft.component
def WorkbooksScreen():
    state = ft.use_context(StateContext)
    page = ft.context.page
    config_view = CONFIG_VIEWS.get(state.selected_routine)
    content = (
        config_view()
        if config_view
        else ft.Column(
            spacing=theme.Space.L,
            controls=[
                ft.Text("Configuração de rotinas", theme_style=theme.Text.DISPLAY, color=theme.Palette.TEXT, weight=ft.FontWeight.W_700),
                ft.Text("Escolha uma rotina no catálogo para abrir sua tela de configuração.", color=theme.Palette.MUTED),
                ft.FilledButton("Ver rotinas", icon=ft.Icons.ASSIGNMENT, on_click=lambda: page.navigate("/rotinas")),
            ],
        )
    )
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.XL,
        controls=[
            ft.Container(content=content, padding=ft.Padding.only(top=theme.Space.XL, bottom=theme.Space.XL)),
        ],
    )
    return Screen(state.routine_title if config_view else "Planilhas", body, tab="/planilhas")
