import flet as ft
import theme

from components.screen import Screen
from components.routineCard import RoutineCard
from state import StateContext


@ft.component
def RoutinesScreen():

    page = ft.context.page
    state = ft.use_context(StateContext)

    # Navegar para a seleção de planilhas
    def open_excel():
        page.navigate("/planilhas")

    # Verifica se existe uma planilha selecionada
    excel_connected = bool(state.workbook_path)

    excel_status = (
        "Planilha conectada"
        if excel_connected
        else "Aguardando planilha"
    )

    bdd_status = (
        "Planilha concetada"
        if True
        else "Aguardando planilha"
    )

    excel_status_color = (
        theme.Palette.SUCCESS
        if excel_connected
        else theme.Palette.WARNING
    )

    bdd_status_color = (
        theme.Palette.SUCCESS
        if True
        else theme.Palette.WARNING
    )

    body = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=theme.Space.XL,

        controls=[

            # Cabeçalho da página
            ft.Column(
                spacing=theme.Space.S,

                controls=[
                    ft.Text(
                        "AUTOMAÇÃO / FINANCEIRO",
                        color=theme.Palette.SECONDARY,
                        theme_style=theme.Text.LABEL,
                        weight=ft.FontWeight.W_600,
                    ),

                    ft.Text(
                        "Minhas rotinas",
                        color=theme.Palette.TEXT,
                        theme_style=theme.Text.DISPLAY,
                        weight=ft.FontWeight.W_700,
                    ),

                    ft.Text(
                        "Gerencie e execute suas automações.",
                        color=theme.Palette.MUTED,
                        theme_style=theme.Text.BODY,
                    ),
                ],
            ),

            # Catálogo de rotinas
            ft.ResponsiveRow(
                spacing=theme.Space.L,
                run_spacing=theme.Space.L,

                controls=[

                    # Card Excel
                    ft.Column(
                        col={"xs": 12, "md": 6, "lg": 4},

                        controls=[
                            RoutineCard(
                                title="Excel Automation",

                                description=(
                                    "Automatize processos financeiros "
                                    "e operações em planilhas Excel."
                                ),

                                icon=ft.Icons.TABLE_CHART,

                                status=excel_status,

                                status_color=excel_status_color,

                                on_click=open_excel,

                                button_label="Abrir Excel",

                                button_icon=ft.Icons.ARROW_FORWARD,
                            ),
                        ],
                    ),

                    ft.Column(
                        col={"xs": 12, "md": 6, "lg": 4},

                        controls=[
                            RoutineCard(
                                title="Excel to CSV",

                                description= (
                                    "Essa rotina irá pegar o arquivo selecionado, entrará no BDD" \
                                    " e irá converter a tabela para CSV salvando na mesma pasta" \
                                    " de origem."
                                ),

                                icon=ft.Icons.IMPORT_EXPORT,

                                status=bdd_status,

                                status_color=bdd_status_color,

                                on_click=open_excel,

                                button_label="Abrir Excel",

                                button_icon=ft.Icons.ARROW_FORWARD,
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

    return Screen(
        "Rotinas",
        body,
        tab="/rotinas",
    )