import os
import unittest
from unittest.mock import patch

from test_storage_policy import M


class ProcessingTabLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = M.QtWidgets.QApplication.instance() or M.QtWidgets.QApplication([])

    def setUp(self):
        with patch.object(M, "s", None), patch.object(
            M.ProjectWidget, "_detect_siril_home_dir", return_value=os.getcwd()
        ):
            self.widget = M.ProjectWidget()
        self.addCleanup(self.close_widget)
        self.tabs = self.widget.left_options_tabs
        self.widget.resize(1260, 900)
        self.widget.show()
        self.flush_layout()

    def close_widget(self):
        self.widget.close()
        self.widget.deleteLater()
        self.app.processEvents()

    def flush_layout(self):
        # Allow nested group, tab, and scroll area layouts to propagate their requests.
        for _ in range(6):
            self.app.sendPostedEvents(None, M.QtCore.QEvent.Type.LayoutRequest)
            self.app.processEvents()

    def select_tab(self, index):
        self.tabs.setCurrentIndex(index)
        self.flush_layout()

    def test_shorter_tabs_move_sessions_up_with_only_normal_padding(self):
        heights = []
        sessions_positions = []
        for index in (0, 1, 2, 0):
            self.select_tab(index)
            page = self.tabs.currentWidget()
            boxes = page.findChildren(
                M.QtWidgets.QGroupBox, options=M.QtCore.Qt.FindChildOption.FindDirectChildrenOnly
            )
            gap = page.height() - max(box.geometry().bottom() + 1 for box in boxes)
            self.assertLessEqual(gap, page.layout().contentsMargins().bottom() + 6)
            heights.append(self.tabs.height())
            position = self.widget.sessions_list.parentWidget().mapTo(self.widget, M.QtCore.QPoint())
            sessions_positions.append(position.y())

        self.assertLess(heights[0], heights[1])
        self.assertLess(heights[2], heights[1])
        self.assertLess(sessions_positions[0], sessions_positions[1])
        self.assertLess(sessions_positions[2], sessions_positions[1])
        self.assertEqual(heights[0], heights[3])

    def test_selected_tab_resizes_when_controls_change(self):
        self.select_tab(0)
        initial_method = self.widget.cb_stack_method.currentIndex()
        initial_height = self.tabs.height()
        self.widget.cb_stack_method.setCurrentIndex(3)  # Mean hides rejection parameters.
        self.flush_layout()
        self.assertLess(self.tabs.height(), initial_height)
        self.widget.cb_stack_method.setCurrentIndex(initial_method)
        self.flush_layout()
        self.assertEqual(self.tabs.height(), initial_height)

        self.select_tab(1)
        status = self.widget.lbl_mosaic_feather_status
        original_text = status.text()
        initial_height = self.tabs.height()
        status.setText("Geometry check reported mixed FITS frame sizes. " * 30)
        self.flush_layout()
        self.assertGreater(self.tabs.height(), initial_height)
        status.setText(original_text)
        self.flush_layout()
        self.assertLessEqual(self.tabs.height(), initial_height)
