import theme
from components.screen import Screen
from state import StateContext

import flet as ft


@ft.component
def WorkbooksScreen():
    state = ft.use_context(StateContext)

    async def choose_workbook():
        await state.select_workbook()

    selected = bool(state.workbook_path)
    file_status = "Planilha conectada" if selected else "Nenhuma planilha selecionada"
    file_color = theme.Palette.SUCCESS if selected else theme.Palette.WARNING

    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.XL,
        controls=[
            ft.Column(
                spacing=theme.Space.S,
                controls=[
                    ft.Text("FONTES DE DADOS", color=theme.Palette.SECONDARY, theme_style=theme.Text.LABEL, weight=ft.FontWeight.W_600),
                    ft.Text("Planilhas", color=theme.Palette.TEXT, theme_style=theme.Text.DISPLAY, weight=ft.FontWeight.W_700),
                    ft.Text("Escolha a pasta de trabalho Excel que será usada pela rotina.", color=theme.Palette.MUTED, theme_style=theme.Text.BODY),
                ],
            ),
            ft.Container(
                padding=theme.Space.XXL,
                bgcolor=theme.Palette.SURFACE,
                border=ft.Border.all(1, theme.Palette.BORDER),
                border_radius=theme.Radius.L,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=theme.Space.L,
                    controls=[
                        ft.Container(
                            width=theme.Size.LARGE_ICON * 2,
                            height=theme.Size.LARGE_ICON * 2,
                            alignment=ft.Alignment.CENTER,
                            border_radius=theme.Radius.L,
                            bgcolor=theme.Palette.ICON_TILE,
                            content=ft.Icon(ft.Icons.TABLE_CHART, size=theme.Size.LARGE_ICON, color=theme.Palette.SECONDARY),
                        ),
                        ft.Text(file_status, color=file_color, theme_style=theme.Text.TITLE),
                        ft.Text(
                            state.workbook_name if selected else "Formatos compatíveis: .xlsx, .xlsm e .xls",
                            color=theme.Palette.MUTED,
                            theme_style=theme.Text.BODY,
                            text_align=ft.TextAlign.CENTER,
                            max_lines=2,
                        ),
                        ft.FilledButton(
                            content=ft.Text("Escolher arquivo" if not selected else "Trocar planilha"),
                            icon=ft.Icons.FOLDER_OPEN,
                            on_click=choose_workbook,
                            style=ft.ButtonStyle(
                                bgcolor=theme.Palette.PRIMARY,
                                color=theme.Palette.TEXT,
                                padding=ft.Padding.symmetric(horizontal=theme.Space.XL, vertical=theme.Space.M),
                            ),
                        ),
                    ],
                ),
            ),
            ft.Container(
                padding=theme.Space.L,
                bgcolor=ft.Colors.with_opacity(0.08, theme.Palette.SECONDARY),
                border=ft.Border.all(1, theme.Palette.BORDER),
                border_radius=theme.Radius.M,
                content=ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    spacing=theme.Space.M,
                    controls=[
                        ft.Icon(ft.Icons.INFO_OUTLINE, color=theme.Palette.SECONDARY, size=theme.Size.ICON),
                        ft.Text(
                            "A versão atual demonstra o fluxo e os logs sem modificar a planilha. A automação real do Excel será conectada às rotinas específicas do seu processo.",
                            color=theme.Palette.MUTED,
                            theme_style=theme.Text.BODY,
                            expand=True,
                        ),
                    ],
                ),
            ),
        ],
    )
    return Screen("Planilhas", body, tab="/planilhas")
