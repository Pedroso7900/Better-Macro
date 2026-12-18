"""Dashboard panels for routine execution and process logs."""

import theme
from state import StateContext

import flet as ft


@ft.component
def ExecutionCard():
    state = ft.use_context(StateContext)
    page = ft.context.page

    async def start_or_open():
        if not state.workbook_path:
            page.navigate("/planilhas")
        else:
            await state.run_demo()

    def stop():
        state.request_stop()

    status = (
        "EM EXECUÇÃO" if state.is_running else
        "CONCLUÍDA" if state.run_status == "done" else
        "PRONTO" if state.workbook_path else "SEM PLANILHA"
    )
    status_color = (
        theme.Palette.SUCCESS if state.run_status == "done" else
        theme.Palette.SECONDARY if state.is_running else
        theme.Palette.MUTED if state.workbook_path else theme.Palette.WARNING
    )
    action_label = "Parar rotina" if state.is_running else "Iniciar rotina"
    action_icon = ft.Icons.STOP_CIRCLE if state.is_running else ft.Icons.PLAY_ARROW
    action = stop if state.is_running else start_or_open

    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Palette.SURFACE,
        border=ft.Border.all(1, theme.Palette.BORDER),
        border_radius=theme.Radius.L,
        content=ft.Column(
            spacing=theme.Space.L,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            tight=True,
                            spacing=theme.Space.XS,
                            controls=[
                                ft.Text("Rotina selecionada", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                                ft.Row(
                                    spacing=theme.Space.S,
                                    controls=[
                                        ft.Icon(ft.Icons.TABLE_CHART, color=theme.Palette.SECONDARY, size=theme.Size.ICON),
                                        ft.Text(state.workbook_name or "Escolha uma planilha Excel", color=theme.Palette.TEXT, theme_style=theme.Text.TITLE, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                                    ],
                                ),
                            ],
                        ),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
                            border_radius=theme.Radius.XL,
                            bgcolor=ft.Colors.with_opacity(0.12, status_color),
                            content=ft.Row(
                                tight=True,
                                spacing=theme.Space.S,
                                controls=[
                                    ft.Container(width=theme.Space.S, height=theme.Space.S, bgcolor=status_color, border_radius=theme.Radius.XL),
                                    ft.Text(status, color=status_color, theme_style=theme.Text.LABEL),
                                ],
                            ),
                        ),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            "A execução de demonstração simula as etapas; ela não altera o arquivo Excel.",
                            color=theme.Palette.MUTED,
                            theme_style=theme.Text.BODY,
                            expand=True,
                        ),
                        ft.FilledButton(
                            content=ft.Text(action_label),
                            icon=action_icon,
                            on_click=action,
                            disabled=state.is_running and state.run_status != "running",
                            style=ft.ButtonStyle(
                                bgcolor=theme.Palette.PRIMARY if not state.is_running else theme.Palette.ERROR,
                                color=theme.Palette.TEXT,
                                padding=ft.Padding.symmetric(horizontal=theme.Space.XL, vertical=theme.Space.M),
                            ),
                        ),
                    ],
                ),
            ],
        ),
    )


@ft.component
def ProgressPanel():
    state = ft.use_context(StateContext)
    remaining = f"~{state.eta_seconds} s" if state.is_running else "—"
    status_color = theme.Palette.SUCCESS if state.run_status == "done" else theme.Palette.SECONDARY
    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Palette.SURFACE,
        border=ft.Border.all(1, theme.Palette.BORDER),
        border_radius=theme.Radius.L,
        content=ft.Column(
            spacing=theme.Space.L,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            tight=True,
                            spacing=theme.Space.XS,
                            controls=[
                                ft.Text("Progresso da rotina", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                                ft.Text(state.active_step, color=theme.Palette.TEXT, theme_style=theme.Text.TITLE, max_lines=2),
                            ],
                        ),
                        ft.Text(f"{state.progress}%", color=theme.Palette.PRIMARY, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                    ],
                ),
                ft.ProgressBar(
                    value=state.progress / 100,
                    bar_height=theme.Size.PROGRESS,
                    color=theme.Palette.SECONDARY if state.run_status == "done" else theme.Palette.PRIMARY,
                    bgcolor=theme.Palette.BORDER,
                    border_radius=theme.Radius.XL,
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            tight=True,
                            spacing=theme.Space.S,
                            controls=[
                                ft.Icon(ft.Icons.BOLT, color=status_color, size=theme.Size.ICON),
                                ft.Text("Execução concluída" if state.run_status == "done" else "Etapa atual", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                            ],
                        ),
                        ft.Row(
                            tight=True,
                            spacing=theme.Space.S,
                            controls=[
                                ft.Icon(ft.Icons.SCHEDULE, color=theme.Palette.MUTED, size=theme.Size.ICON),
                                ft.Text(f"Tempo restante  {remaining}", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                            ],
                        ),
                    ],
                ),
            ],
        ),
    )


@ft.component
def LogsPanel():
    state = ft.use_context(StateContext)
    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Palette.SURFACE,
        border=ft.Border.all(1, theme.Palette.BORDER),
        border_radius=theme.Radius.L,
        content=ft.Column(
            spacing=theme.Space.M,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            tight=True,
                            spacing=theme.Space.S,
                            controls=[
                                ft.Icon(ft.Icons.TERMINAL, color=theme.Palette.SECONDARY, size=theme.Size.ICON),
                                ft.Text("Logs da execução", theme_style=theme.Text.TITLE, color=theme.Palette.TEXT),
                            ],
                        ),
                        ft.Text(f"{len(state.logs)} eventos", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                    ],
                ),
                ft.Container(
                    height=theme.Size.LOGS,
                    padding=theme.Space.M,
                    bgcolor=theme.Palette.BACKGROUND,
                    border=ft.Border.all(1, theme.Palette.BORDER),
                    border_radius=theme.Radius.M,
                    content=ft.Column(
                        expand=True,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=theme.Space.S,
                        controls=[
                            ft.Row(
                                spacing=theme.Space.S,
                                vertical_alignment=ft.CrossAxisAlignment.START,
                                controls=[
                                    ft.Text("›", color=theme.Palette.SECONDARY, weight=ft.FontWeight.BOLD),
                                    ft.Text(entry, color=theme.Palette.MUTED, theme_style=theme.Text.LABEL, expand=True, selectable=True),
                                ],
                            )
                            for entry in state.logs
                        ],
                    ),
                ),
            ],
        ),
    )
