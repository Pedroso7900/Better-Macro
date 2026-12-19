import flet as ft
import theme

from components.vehicle_panel import VehiclePanel


@ft.component
def ActualsConsolidationView():

    return ft.Column(
        spacing=theme.Space.XL,

        controls=[
            ft.Text(
                "Actuals Consolidation",
                theme_style=theme.Text.DISPLAY,
                weight=ft.FontWeight.W_700
            ),

            ft.Text(
                "Configure os parâmetros e veículos "
                "para filtrar do cartouche.",
                color=theme.Palette.MUTED
            ),

            VehiclePanel()
        ]
    )