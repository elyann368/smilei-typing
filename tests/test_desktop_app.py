from __future__ import annotations

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, Qt  # noqa: E402
from PySide6.QtGui import QKeyEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from smilei_typing.app import CodeEditor, CodeMinimap, MainWindow  # noqa: E402


class DesktopAppSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication(["smilei-inspector-tests"])

    def test_editor_has_line_numbers_and_minimap(self) -> None:
        editor = CodeEditor("Cascadia Code", 11)
        editor.setPlainText("Main(\n    geometry='2Dcartesian',\n)\n")
        minimap = CodeMinimap(editor)

        self.assertGreater(editor.line_number_area_width(), 20)
        self.assertGreater(editor.line_number_area.sizeHint().width(), 20)
        self.assertEqual(minimap.width(), 118)

    def test_main_window_modes_and_font_settings(self) -> None:
        window = MainWindow()
        self.addCleanup(window.close)

        self.assertIs(window.workspace_stack.currentWidget(), window.code_page)
        window.toggle_workspace_mode()
        self.assertIs(window.workspace_stack.currentWidget(), window.visualization_page)
        window.toggle_workspace_mode()
        self.assertIs(window.workspace_stack.currentWidget(), window.code_page)

        window._show_check_result(
            {
                "ok": True,
                "summary": "",
                "validation_errors": [],
                "block_counts": {},
                "block_locations": [],
                "species": ["Au"],
                "geometry": "2Dcartesian",
                "grid_length": [10.0, 8.0],
                "length_scales": {"normalized": 1.0, "um": 0.149896229},
            }
        )
        self.assertTrue(window.full_box_check.isChecked())
        self.assertEqual(window.xmin_spin.value(), 0.0)
        self.assertEqual(window.xmax_spin.value(), 10.0)
        self.assertEqual(window.ymin_spin.value(), 0.0)
        self.assertEqual(window.ymax_spin.value(), 8.0)

        window.editor_font_size = 11
        window._apply_editor_appearance()
        old_size = window.editor_font_size
        window.adjust_font_size(1)
        self.assertEqual(window.editor_font_size, old_size + 1)
        self.assertEqual(window.editor.font().pointSize(), old_size + 1)

        event = QKeyEvent(
            QEvent.Type.KeyPress,
            Qt.Key.Key_Minus,
            Qt.KeyboardModifier.ControlModifier,
            "-",
        )
        window.editor.keyPressEvent(event)
        self.assertEqual(window.editor_font_size, old_size)


if __name__ == "__main__":
    unittest.main()
