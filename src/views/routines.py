"""Responsive routine catalog: one card per registered routine."""

import flet as ft
import theme

from components.screen import Screen
from components.routineCard import RoutineCard
from routines.registry import ROUTINES, RoutineSpec
from state import StateContext


@ft.component
def RoutinesScreen():
    page = ft.context.page
    state = ft.use_context(StateContext)

    def open_routine(routine: RoutineSpec):
        if state.select_routine(routine.key):
            page.navigate("/planilhas")

    def make_card(routine: RoutineSpec):
        available = routine.available
        selected = available and state.selected_routine == routine.key
        return ft.Container(
            col={"xs": 12, "md": 6, "lg": 4},
            content=RoutineCard(
                title=routine.title,
                description=routine.description,
                icon=getattr(ft.Icons, routine.icon_name),
                status="Selecionada" if selected else "Disponível" if available else "Em desenvolvimento",
                status_color=theme.Palette.SECONDARY if selected else theme.Palette.SUCCESS if available else theme.Palette.MUTED,
                on_click=lambda: open_routine(routine),
                button_label="Configurar" if available else "Em breve",
                disabled=not available or state.is_running,
            ),
        )

    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.XL,
        controls=[
            ft.Column(
                spacing=theme.Space.S,
                controls=[
                    ft.Text("AUTOMAÇÃO / FINANCEIRO", color=theme.Palette.SECONDARY, theme_style=theme.Text.LABEL, weight=ft.FontWeight.W_600),
                    ft.Text("Minhas rotinas", color=theme.Palette.TEXT, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                    ft.Text("Selecione e configure uma automação.", color=theme.Palette.MUTED, theme_style=theme.Text.BODY),
                ],
            ),
            ft.ResponsiveRow(
                spacing=theme.Space.L,
                run_spacing=theme.Space.L,
                controls=[make_card(routine) for routine in ROUTINES],
            ),
        ],
    )
    return Screen("Rotinas", body, tab="/rotinas")
