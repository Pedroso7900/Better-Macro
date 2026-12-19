import flet as ft
import theme

from database.vehicles_repository import (
    list_vehicles,
    add_vehicle,
    remove_vehicle,
)


@ft.component
def VehiclePanel():

    vehicles, set_vehicles = ft.use_state(
        lambda: list_vehicles()
    )

    new_code, set_new_code = ft.use_state("")
    message, set_message = ft.use_state("")

    def add():

        try:
            add_vehicle(new_code)

            set_vehicles(list_vehicles())
            set_new_code("")
            set_message("Veículo cadastrado.")

        except ValueError as error:
            set_message(str(error))

    def remove(code):

        remove_vehicle(code)

        set_vehicles(list_vehicles())
        set_message("Veículo removido.")

    def vehicle_row(code):

        return ft.Row(
            controls=[
                ft.Icon(ft.Icons.DIRECTIONS_CAR),

                ft.Text(
                    code,
                    expand=True
                ),

                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    icon_color=theme.Palette.ERROR,
                    on_click=lambda: remove(code)
                )
            ]
        )

    return ft.Container(
        padding=theme.Space.XL,
        bgcolor=theme.Palette.SURFACE,
        border_radius=theme.Radius.L,

        content=ft.Column(
            spacing=theme.Space.M,
            controls=[
                ft.Text(
                    "Veículos selecionados",
                    theme_style=theme.Text.TITLE
                ),

                ft.Text(
                    f"{len(vehicles)} veículos ativos"
                ),

                ft.Row(
                    controls=[
                        ft.TextField(
                            label="SMACC Code",
                            value=new_code,
                            expand=True,
                            on_change=lambda e: set_new_code(
                                e.control.value or ""
                            )
                        ),

                        ft.FilledButton(
                            "Adicionar",
                            icon=ft.Icons.ADD,
                            on_click=add
                        )
                    ]
                ),

                ft.Divider(),

                *[
                    vehicle_row(code)
                    for code in vehicles
                ],

                ft.Text(message)
            ]
        )
    )