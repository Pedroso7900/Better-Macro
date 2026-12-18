import theme
from components.screen import Screen

import flet as ft


@ft.component
def SettingsScreen():
    detailed_logs, set_detailed_logs = ft.use_state(True)
    confirm_overwrite, set_confirm_overwrite = ft.use_state(True)
    autosave, set_autosave = ft.use_state(False)

    def setting_row(title, description, value, on_change):
        return ft.Container(
            padding=ft.Padding.symmetric(vertical=theme.Space.M),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                spacing=theme.Space.L,
                controls=[
                    ft.Column(
                        spacing=theme.Space.XS,
                        expand=True,
                        controls=[
                            ft.Text(title, color=theme.Palette.TEXT, theme_style=theme.Text.BODY, weight=ft.FontWeight.W_600),
                            ft.Text(description, color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                        ],
                    ),
                    ft.Switch(value=value, active_color=theme.Palette.SECONDARY, on_change=on_change),
                ],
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
                    ft.Text("PREFERÊNCIAS", color=theme.Palette.SECONDARY, theme_style=theme.Text.LABEL, weight=ft.FontWeight.W_600),
                    ft.Text("Configurações", color=theme.Palette.TEXT, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                    ft.Text("Ajuste como o MacroPilot acompanha suas execuções.", color=theme.Palette.MUTED, theme_style=theme.Text.BODY),
                ],
            ),
            ft.Container(
                padding=theme.Space.XL,
                bgcolor=theme.Palette.SURFACE,
                border=ft.Border.all(1, theme.Palette.BORDER),
                border_radius=theme.Radius.L,
                content=ft.Column(
                    spacing=theme.Space.S,
                    controls=[
                        ft.Text("Execução", color=theme.Palette.TEXT, theme_style=theme.Text.TITLE),
                        setting_row(
                            "Logs detalhados",
                            "Exibe cada etapa no painel de execução.",
                            detailed_logs,
                            lambda e: set_detailed_logs(e.control.value),
                        ),
                        ft.Divider(color=theme.Palette.BORDER, thickness=1),
                        setting_row(
                            "Confirmar antes de substituir",
                            "Solicita confirmação antes de sobrescrever uma planilha.",
                            confirm_overwrite,
                            lambda e: set_confirm_overwrite(e.control.value),
                        ),
                        ft.Divider(color=theme.Palette.BORDER, thickness=1),
                        setting_row(
                            "Salvar logs automaticamente",
                            "Preferência visual para futuras execuções reais.",
                            autosave,
                            lambda e: set_autosave(e.control.value),
                        ),
                    ],
                ),
            ),
            ft.Container(
                padding=theme.Space.L,
                border=ft.Border.all(1, theme.Palette.BORDER),
                border_radius=theme.Radius.M,
                content=ft.Row(
                    spacing=theme.Space.M,
                    controls=[
                        ft.Icon(ft.Icons.INFO_OUTLINE, color=theme.Palette.MUTED, size=theme.Size.ICON),
                        ft.Text("Estas opções ficam nesta sessão. A persistência será adicionada junto da configuração das rotinas reais.", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL, expand=True),
                    ],
                ),
            ),
        ],
    )
    return Screen("Configurações", body, tab="/configuracoes")
