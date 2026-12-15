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

    def test_seven_sessions_and_panels_fit_without_list_scrolling_on_the_mosaic_tab(self):
        project = self.widget.project
        project.sessions = [M.Session(name=f"Night {index + 1}") for index in range(7)]
        project.sessions[0].panels = [M.Panel(panel_id=f"P{index + 1}") for index in range(7)]
        project.mosaic_enabled = True
        self.widget.refresh_from_model()
        self.select_tab(1)

        for item_list in (self.widget.sessions_list, self.widget.lst_panels):
            self.assertEqual(item_list.count(), 7)
            self.assertEqual(item_list.verticalScrollBar().maximum(), 0)
            expected_height = (
                7 * item_list.sizeHintForRow(0)
                + 2 * item_list.frameWidth()
                + item_list.horizontalScrollBar().sizeHint().height()
            )
            self.assertEqual(item_list.height(), expected_height)
            last_row = item_list.visualItemRect(item_list.item(6))
            self.assertGreater(last_row.height(), 0)
            self.assertTrue(item_list.viewport().rect().contains(last_row))

    def test_session_and_panel_boxes_keep_their_height_when_window_resizes(self):
        sessions = self.widget.sessions_list
        panels = self.widget.lst_panels
        for index in range(15):
            sessions.addItem(f"Night {index + 2}")
            panels.addItem(f"Panel {index + 1}")

        def list_geometry(item_list):
            return (
                item_list.parentWidget().height(),
                item_list.height(),
                item_list.y(),
            )

        self.flush_layout()
        initial_geometry = [list_geometry(item_list) for item_list in (sessions, panels)]
        for index in (0, 1, 2):
            self.select_tab(index)
            for height in (700, 1200, 1450):
                with self.subTest(tab=index, window_height=height):
                    self.widget.resize(self.widget.width(), height)
                    self.flush_layout()
                    for item_list, expected in zip((sessions, panels), initial_geometry):
                        self.assertEqual(list_geometry(item_list), expected)
                        self.assertGreater(item_list.verticalScrollBar().maximum(), 0)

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
