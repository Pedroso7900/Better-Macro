import theme
from components.dashboard import ExecutionCard, LogsPanel, ProgressPanel
from components.screen import Screen

import flet as ft


@ft.component
def HomeScreen():
    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.L,
        controls=[
            ft.Container(
                padding=ft.Padding.only(top=theme.Space.XL, bottom=theme.Space.S),
                content=ft.Column(
                    spacing=theme.Space.S,
                    controls=[
                        ft.Text("AUTOMAÇÃO  /  FINANCEIRO", color=theme.Palette.SECONDARY, theme_style=theme.Text.LABEL, weight=ft.FontWeight.W_600),
                        ft.Text("Central de rotinas", color=theme.Palette.TEXT, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                        ft.Text("Acompanhe cada etapa da execução em um só lugar.", color=theme.Palette.MUTED, theme_style=theme.Text.BODY),
                    ],
                ),
            ),
            ExecutionCard(),
            ProgressPanel(),
            LogsPanel(),
            ft.Container(height=theme.Space.XL),
        ],
    )
    return Screen("Central de rotinas", body, tab="/")
