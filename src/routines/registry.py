"""One catalog entry per routine; the UI generates cards from this list."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RoutineSpec:
    key: str
    title: str
    description: str
    icon_name: str
    available: bool = True


ROUTINES = (
    RoutineSpec(
        key="excel_automation",
        title="Excel Automation",
        description="Automatize processos financeiros e operações em planilhas.",
        icon_name="TABLE_CHART",
        available=False,
    ),
    RoutineSpec(
        key="excel_to_csv",
        title="Excel to CSV",
        description="Exporte a tabela da aba BDD para CSV na pasta de origem.",
        icon_name="IMPORT_EXPORT",
    ),
    RoutineSpec(
        key="actuals_consolidation",
        title="Actuals Consolidation",
        description="Atualize consultas e consolide indicadores financeiros.",
        icon_name="ASSESSMENT",
        available=True,
    ),
)

ROUTINES_BY_KEY = {routine.key: routine for routine in ROUTINES}
