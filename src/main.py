import logging

import flet as ft
import theme
from app import App
from database.connection import initialize_database

LOG_LEVEL = logging.INFO
logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
logging.getLogger("app").setLevel(LOG_LEVEL)


def main(page: ft.Page):
    page.title = "MacroPilot"
    page.theme = theme.build_theme()
    page.dark_theme = theme.build_dark_theme()
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = theme.Palette.BACKGROUND
    page.render_views(App)

initialize_database()

ft.run(main)
