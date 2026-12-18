"""Design tokens for the MacroPilot Dark Tech interface."""

import flet as ft

SEED = "#5485FF"

class Palette:
    PRIMARY = "#5485FF"
    SECONDARY = "#2DD4BF"
    BACKGROUND = "#0B1220"
    SURFACE = "#131D2E"
    BORDER = "#29374C"
    TEXT = "#F1F5F9"
    MUTED = "#A8B6CB"
    SUCCESS = "#4ADE80"
    WARNING = "#FBBF24"
    ERROR = "#FB7185"
    INDICATOR = "#203A66"
    ICON_TILE = "#1A2A45"


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32
    XXXL = 40


class Radius:
    S = 8
    M = 12
    L = 16
    XL = 20


class Size:
    SIDEBAR = 228
    CONTENT = 1120
    LOGS = 250
    ROUTINE_CARD = 302
    ICON = 22
    LARGE_ICON = 34
    PROGRESS = 12


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM


MAX_CONTENT_WIDTH = Size.CONTENT
COMPACT_BREAKPOINT = 720


def build_theme() -> ft.Theme:
    return ft.Theme(
        color_scheme_seed=SEED,
        use_material3=True,
        scaffold_bgcolor=Palette.BACKGROUND,
        card_bgcolor=Palette.SURFACE,
    )


def build_dark_theme() -> ft.Theme:
    return build_theme()
