"""Control-tree and application-state smoke tests using the Flet Python API.

These do not require a desktop window or Electron/Flutter runtime.
"""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import flet as ft

from components.dashboard import ExecutionCard, ProgressPanel
from components.routineCard import RoutineCard
from routines.excel_to_csv.view import ExcelToCsvView
from routines.registry import ROUTINES
from state import AppState
import views.planilhas as planilhas
import views.routines as routines


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.state = AppState(ft.FilePicker())
        page = SimpleNamespace(navigate=lambda route: None)
        patches = (
            patch.object(ft, "use_context", return_value=self.state),
            patch.object(ft, "context", SimpleNamespace(page=page)),
            patch.object(routines, "RoutineCard", RoutineCard.__wrapped__),
            patch.object(routines, "Screen", lambda title, body, **kwargs: body),
            patch.object(planilhas, "Screen", lambda title, body, **kwargs: body),
            patch.dict(planilhas.CONFIG_VIEWS, {"excel_to_csv": ExcelToCsvView.__wrapped__}),
        )
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def test_registry_drives_equal_height_cards(self):
        grid = routines.RoutinesScreen.__wrapped__().controls[-1]
        self.assertEqual(len(grid.controls), len(ROUTINES))
        self.assertEqual(len({card.content.height for card in grid.controls}), 1)
        self.assertFalse(self.state.select_routine("excel_automation"))
        self.assertTrue(self.state.select_routine("excel_to_csv"))
        self.assertEqual(set(planilhas.CONFIG_VIEWS), {r.key for r in ROUTINES if r.available})

    def test_contextual_view_and_manual_range_switch(self):
        self.assertEqual(type(planilhas.WorkbooksScreen.__wrapped__()).__name__, "Column")
        self.state.select_routine("excel_to_csv")
        for auto in (True, False):
            self.state.set_auto_range(auto)
            view = ExcelToCsvView.__wrapped__()
            controls = [
                control
                for panel in view.controls if isinstance(panel, ft.Container)
                for control in panel.content.controls
            ]
            self.assertEqual(any(isinstance(item, ft.TextField) for item in controls), not auto)

    def test_progress_bar_supports_both_phases(self):
        self.state.is_running = True
        self.state.run_status = "running"
        self.state.progress = None
        self.assertIsNone(ProgressPanel.__wrapped__().content.controls[1].value)
        self.state.progress = 25
        self.state.eta_seconds = 6
        self.assertEqual(ProgressPanel.__wrapped__().content.controls[1].value, 0.25)
        self.assertIsInstance(ExecutionCard.__wrapped__(), ft.Container)


class StateTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_execution_updates_dashboard_state(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "demo.xlsx"
            shutil.copyfile(Path(__file__).resolve().parents[1] / "sample_data/demo.xlsx", source)
            state = AppState(ft.FilePicker())
            self.assertTrue(state.select_routine("excel_to_csv"))
            state.workbook_path = str(source)
            await state.run_selected()
            self.assertEqual(state.run_status, "done")
            self.assertEqual(state.progress, 100)
            self.assertEqual(state.processed_rows, 5)
            self.assertTrue(Path(state.output_path).is_file())
            self.assertFalse(state.is_running)
            self.assertTrue(any("BDD!A1:E5" in entry for entry in state.logs))
            state.auto_range = False
            state.manual_range = "invalid"
            self.assertFalse(state.validate_configuration())
            self.assertTrue(state.config_error)


if __name__ == "__main__":
    unittest.main()
