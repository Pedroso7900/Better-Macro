from collections.abc import Callable

import flet as ft
import theme


@ft.component
def RoutineCard(
    title: str,
    description: str,
    icon: ft.IconData,
    status: str,
    status_color: str,
    on_click: Callable,
    button_label: str = "Abrir rotina",
    button_icon: ft.IconData = ft.Icons.ARROW_FORWARD,
    disabled: bool = False,
):

    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Palette.SURFACE,
        border=ft.Border.all(
            1,
            theme.Palette.BORDER,
        ),
        border_radius=theme.Radius.L,

        content=ft.Column(
            spacing=theme.Space.L,

            controls=[

                # Ícone da rotina
                ft.Container(
                    width=56,
                    height=56,
                    alignment=ft.Alignment.CENTER,
                    bgcolor=theme.Palette.ICON_TILE,
                    border_radius=theme.Radius.M,

                    content=ft.Icon(
                        icon,
                        size=theme.Size.LARGE_ICON,
                        color=theme.Palette.SECONDARY,
                    ),
                ),

                # Nome e descrição
                ft.Column(
                    spacing=theme.Space.S,

                    controls=[
                        ft.Text(
                            title,
                            color=theme.Palette.TEXT,
                            theme_style=theme.Text.TITLE,
                            weight=ft.FontWeight.W_700,
                        ),

                        ft.Text(
                            description,
                            color=theme.Palette.MUTED,
                            theme_style=theme.Text.BODY,
                        ),
                    ],
                ),

                # Indicador de status
                ft.Row(
                    spacing=theme.Space.S,

                    controls=[
                        ft.Container(
                            width=8,
                            height=8,
                            bgcolor=status_color,
                            border_radius=theme.Radius.XL,
                        ),

                        ft.Text(
                            status,
                            color=status_color,
                            theme_style=theme.Text.LABEL,
                        ),
                    ],
                ),

                # Botão de ação
                ft.FilledButton(
                    content=ft.Text(button_label),
                    icon=button_icon,
                    on_click=on_click,
                    disabled=disabled,

                    style=ft.ButtonStyle(
                        bgcolor=theme.Palette.PRIMARY,
                        color=theme.Palette.TEXT,
                        padding=ft.Padding.symmetric(
                            horizontal=theme.Space.XL,
                            vertical=theme.Space.M,
                        ),
                    ),
                ),
            ],
        ),
    )