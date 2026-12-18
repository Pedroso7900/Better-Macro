"""App-wide services, state, and routes."""

import theme
from components.screen import CompactContext
from state import AppState, StateContext
from views.home import HomeScreen
from views.planilhas import WorkbooksScreen
from views.configuracoes import SettingsScreen
from views.routines import RoutinesScreen

import flet as ft

ROUTES = [
    ft.Route(component=HomeScreen),
    ft.Route(path="planilhas", component=WorkbooksScreen),
    ft.Route(path="configuracoes", component=SettingsScreen),
    ft.Route(path="rotinas", component=RoutinesScreen)
]


def is_compact(width) -> bool:
    return not width or width < theme.COMPACT_BREAKPOINT


@ft.component
def App():
    page = ft.context.page
    compact, set_compact = ft.use_state(lambda: is_compact(page.width))
    state, _ = ft.use_state(lambda: AppState(ft.FilePicker()))

    def watch_width():
        def on_resize(e):
            set_compact(is_compact(e.width))

        page.on_resize = on_resize
        return lambda: setattr(page, "on_resize", None)

    ft.use_effect(watch_width, [])
    return StateContext(
        state,
        lambda: CompactContext(compact, lambda: ft.Router(ROUTES, manage_views=True)),
    )
