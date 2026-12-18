"""Dashboard panels for routine execution and process logs."""

import theme
from state import StateContext

import flet as ft


@ft.component
def ExecutionCard():
    state = ft.use_context(StateContext)
    page = ft.context.page

    def configure():
        page.navigate("/planilhas" if state.selected_routine else "/rotinas")

    status, status_color = {
        "running": ("EM EXECUÇÃO", theme.Palette.SECONDARY),
        "done": ("CONCLUÍDA", theme.Palette.SUCCESS),
        "stopped": ("INTERROMPIDA", theme.Palette.WARNING),
        "error": ("FALHA", theme.Palette.ERROR),
        "idle": ("PRONTO" if state.workbook_path else "AGUARDANDO", theme.Palette.MUTED),
    }[state.run_status]

    action = state.request_stop if state.is_running else configure
    action_label = (
        "Cancelando..." if state.cancellation_requested else
        "Parar rotina" if state.is_running else
        "Configurar rotina" if state.selected_routine else "Escolher rotina"
    )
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
                            expand=True,
                            spacing=theme.Space.XS,
                            controls=[
                                ft.Text("Rotina selecionada", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                                ft.Text(state.routine_title, color=theme.Palette.TEXT, theme_style=theme.Text.TITLE, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(state.workbook_name or "Nenhuma planilha selecionada", color=theme.Palette.MUTED, theme_style=theme.Text.BODY, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ],
                        ),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
                            border_radius=theme.Radius.XL,
                            bgcolor=ft.Colors.with_opacity(0.12, status_color),
                            content=ft.Row(
                                tight=True, spacing=theme.Space.S,
                                controls=[
                                    ft.Container(width=theme.Space.S, height=theme.Space.S, bgcolor=status_color, border_radius=theme.Radius.XL),
                                    ft.Text(status, color=status_color, theme_style=theme.Text.LABEL),
                                ],
                            ),
                        ),
                    ],
                ),
                *([
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.CHECK_CIRCLE, color=theme.Palette.SUCCESS),
                            ft.Text(f"Salvo em: {state.output_path}", color=theme.Palette.SUCCESS, selectable=True, expand=True),
                        ],
                    ),
                ] if state.output_path else []),
                ft.FilledButton(
                    content=ft.Text(action_label),
                    icon=ft.Icons.STOP_CIRCLE if state.is_running else ft.Icons.SETTINGS,
                    on_click=action,
                    disabled=state.cancellation_requested,
                    style=ft.ButtonStyle(
                        bgcolor=theme.Palette.ERROR if state.is_running else theme.Palette.PRIMARY,
                        color=theme.Palette.TEXT,
                        padding=ft.Padding.symmetric(horizontal=theme.Space.XL, vertical=theme.Space.M),
                    ),
                ),
            ],
        ),
    )


@ft.component
def ProgressPanel():
    state = ft.use_context(StateContext)
    if state.is_running:
        remaining = f"~{state.eta_seconds} s" if state.eta_seconds is not None else "Calculando..."
    else:
        remaining = "0 s" if state.run_status == "done" else "—"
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
                            expand=True,
                            spacing=theme.Space.XS,
                            controls=[
                                ft.Text("Progresso da rotina", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                                ft.Text(state.active_step, color=theme.Palette.TEXT, theme_style=theme.Text.TITLE, max_lines=2),
                            ],
                        ),
                        ft.Text(
                            "..." if state.progress is None else f"{state.progress}%",
                            color=theme.Palette.PRIMARY, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700,
                        ),
                    ],
                ),
                ft.ProgressBar(
                    value=None if state.progress is None else state.progress / 100,
                    bar_height=theme.Size.PROGRESS,
                    color=theme.Palette.SECONDARY if state.run_status == "done" else theme.Palette.PRIMARY,
                    bgcolor=theme.Palette.BORDER,
                    border_radius=theme.Radius.XL,
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            f"{state.processed_rows:,} / {state.total_rows:,} linhas".replace(",", ".") if state.total_rows else "Etapa atual",
                            color=theme.Palette.MUTED, theme_style=theme.Text.LABEL,
                        ),
                        ft.Row(
                            tight=True, spacing=theme.Space.S,
                            controls=[
                                ft.Icon(ft.Icons.SCHEDULE, color=status_color, size=theme.Size.ICON),
                                ft.Text(f"Tempo restante: {remaining}", color=theme.Palette.MUTED, theme_style=theme.Text.LABEL),
                            ],
                        ),
                    ],
                ),
                *([ft.Text(f"Tempo total: {state.elapsed_seconds:.2f} s", color=theme.Palette.SUCCESS, theme_style=theme.Text.LABEL)] if state.elapsed_seconds is not None else []),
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
