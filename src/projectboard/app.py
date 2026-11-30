"""The ProjectBoard window: one read-only view over the read model.

This module renders; it does not decide. Grouping, ordering, waiting-on and ``next_action`` all
come from ``projectboard.model`` and the kit (A2, A3). There is no write path here: the buttons are
Refresh, which re-reads through the read model, and Copy. Selecting a task paints the banner from
memory first and loads the detail on a worker (FOUNDATION-05).
"""

from __future__ import annotations

import ctypes
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QBrush, QColor, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from projectboard.cockpit import CockpitPanel
from projectboard.control import Control
from projectboard.model import (
    HUMAN_LABEL,
    Board,
    DiscoveryError,
    Project,
    Task,
    group_by_status,
    waiting_on_me,
)
from projectboard.models_dialog import ModelsDialog

PROJECT_COLUMNS = ("ID", "Status", "Waiting on", "Title")
INBOX_COLUMNS = ("Project", "ID", "Status", "Waiting on")
CLOCK_FORMAT = "%H:%M:%S"
LOADING_DETAIL = "loading detail…"
DETAIL_UNAVAILABLE = "detail unavailable — Refresh to retry"
ICON_NAME = "projectboard.ico"
ICON_PATH = Path(__file__).with_name(ICON_NAME)

# --- terminal skin -----------------------------------------------------------------------
# Colour and type only (FOUNDATION-09): every widget stays exactly where it is. The whole skin is
# this one block - the palette, the status tints and the sheet - so it is re-tuned in one place.

INK = "#0b0b0b"
FRAME = "#3f3f3f"
TEXT = "#c9c9c9"
DIM = "#7d7d7d"
MUTED = "#6f9f6f"
GREEN = "#8bd450"
YELLOW = "#ffd24a"
MAGENTA = "#d98fe0"
CYAN = "#74d0e8"
RED = "#ff6b6b"

STATUS_COLORS = {
    "draft": DIM,
    "specced": DIM,
    "approved": YELLOW,
    "in_progress": CYAN,
    "verifying": CYAN,
    "in_review": GREEN,
    "blocked": RED,
    "needs_design": MAGENTA,
}

THEME = f"""
/* ProjectBoard terminal skin: colours and type only, nothing moves. */
QWidget {{
    background-color: {INK};
    color: {TEXT};
    font-family: "Cascadia Mono", "Cascadia Code", "Consolas", "JetBrains Mono",
                 "DejaVu Sans Mono", monospace;
    font-size: 12px;
}}
QMainWindow {{ background-color: {INK}; }}
QTabWidget::pane {{ border: 1px solid {FRAME}; top: -1px; }}
QTabBar {{ background-color: {INK}; }}
QTabBar::tab {{
    background-color: #161616;
    color: {DIM};
    border: 1px solid {FRAME};
    border-bottom: none;
    padding: 3px 14px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{ background-color: {INK}; color: {GREEN}; }}
QTabBar::tab:hover {{ color: {TEXT}; }}
QTreeWidget {{
    background-color: {INK};
    alternate-background-color: #0e0e0e;
    border: 1px solid {FRAME};
    gridline-color: #1c1c1c;
}}
QTreeWidget::item {{ padding: 1px 3px; }}
QTreeWidget::item:hover {{ background-color: #161616; }}
QTreeWidget::item:selected {{ background-color: #173a1c; color: #e8ffe8; }}
QHeaderView::section {{
    background-color: #2b2b2b;
    color: {GREEN};
    border: none;
    border-bottom: 1px solid {FRAME};
    padding: 3px 4px;
}}
QPushButton {{
    background-color: #161616;
    color: {TEXT};
    border: 1px solid {FRAME};
    padding: 3px 12px;
}}
QPushButton:hover {{ color: {GREEN}; border-color: {GREEN}; }}
QPushButton:pressed {{ background-color: #173a1c; }}
QComboBox {{
    background-color: #101010;
    color: {TEXT};
    border: 1px solid {FRAME};
    padding: 2px 8px;
}}
QComboBox:hover {{ border-color: {GREEN}; }}
QComboBox::drop-down {{ border: none; width: 16px; }}
QComboBox QAbstractItemView {{
    background-color: #101010;
    color: {TEXT};
    border: 1px solid {FRAME};
    selection-background-color: #173a1c;
    selection-color: #e8ffe8;
}}
QLabel {{ background: transparent; }}
QLabel#status {{ color: {MUTED}; }}
QLabel#banner {{ border-left: 2px solid {GREEN}; padding-left: 10px; color: #e2ffe2; }}
QLabel#banner[gate="human"] {{ border-left-color: {MAGENTA}; color: #f6e6f9; }}
QLabel#banner[gate="none"] {{ border-left-color: {FRAME}; color: {TEXT}; }}
QLabel#detail {{ border-left: 2px solid {FRAME}; padding-left: 10px; color: #b4b4b4; }}
QPlainTextEdit, QLineEdit {{
    background-color: #101010;
    color: {TEXT};
    border: 1px solid {FRAME};
    padding: 4px;
    selection-background-color: #173a1c;
}}
QCheckBox {{ color: {TEXT}; }}
QScrollArea {{ border: 1px solid {FRAME}; }}
QLabel#chatState {{ color: {MUTED}; }}
QLabel#chatTask {{ color: {CYAN}; }}
QLabel#chatHint {{ color: {DIM}; }}
QLabel#chatMessage {{ color: {YELLOW}; }}
QLabel#chatMessage[kind="error"] {{ color: {RED}; }}
QLabel#formSection {{ color: {GREEN}; font-size: 13px; font-weight: bold; padding-top: 4px; }}
QLabel#formTitle {{ color: {GREEN}; font-size: 13px; font-weight: bold; }}
QLabel#formField {{ color: {TEXT}; font-size: 13px; }}
QLabel#formHint {{ color: {DIM}; font-size: 12px; }}
QPushButton#formOption {{ padding: 6px 10px; text-align: left; font-size: 13px; }}
QScrollBar:vertical {{ background: {INK}; width: 12px; }}
QScrollBar::handle:vertical {{ background: {FRAME}; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: {GREEN}; }}
QScrollBar:horizontal {{ background: {INK}; height: 12px; }}
QScrollBar::handle:horizontal {{ background: {FRAME}; min-width: 24px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: {INK}; }}
QToolTip {{ background-color: #161616; color: {GREEN}; border: 1px solid {FRAME}; }}
"""


def _task_of(item: QTreeWidgetItem | None) -> Task | None:
    if item is None:
        return None
    value = item.data(0, Qt.ItemDataRole.UserRole)
    return value if isinstance(value, Task) else None


def _dark_title_bar(window: QWidget) -> None:
    """Ask Windows for a dark title bar; a cosmetic hint, never a failure (FOUNDATION-09).

    Skipped on the offscreen platform: forcing a native handle there crashes the test run.
    """
    if sys.platform != "win32":
        return
    if QGuiApplication.platformName() in {"offscreen", "minimal"}:
        return
    try:
        handle = ctypes.c_void_p(int(window.winId()))
        for attribute in (20, 19):  # 20: Windows 10 2004+/11, 19: older Windows 10
            value = ctypes.c_int(1)
            result = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                handle,
                attribute,
                ctypes.byref(value),
                ctypes.sizeof(value),
            )
            if result == 0:
                return
    except Exception:  # noqa: BLE001 - cosmetic only
        return


def app_icon() -> QIcon:
    """The board's mark, shipped next to this module; a null icon when the asset is missing.

    Cosmetic only (FOUNDATION-10): a missing file must never keep the board from starting.
    """
    return QIcon(str(ICON_PATH))


def _find_task_item(tree: QTreeWidget, task_id: str, column: int) -> QTreeWidgetItem | None:
    """Find the row for ``task_id`` under any status header; ``None`` when it is gone."""
    for index in range(tree.topLevelItemCount()):
        header = tree.topLevelItem(index)
        if header is None:
            continue
        for child_index in range(header.childCount()):
            item = header.child(child_index)
            if item is not None and item.text(column) == task_id:
                return item
    return None


class _DetailSignals(QObject):
    """Carries one worker result back to the window; Qt queues it onto the GUI thread."""

    finished = Signal(int, object)


class _DetailJob(QRunnable):
    """One ``board.detail`` call off the GUI thread, tagged with its request token."""

    def __init__(self, board: Board, task: Task, token: int, signals: _DetailSignals) -> None:
        super().__init__()
        self._board = board
        self._task = task
        self._token = token
        self._signals = signals

    def run(self) -> None:
        # A worker must never raise into Qt: a failure is reported as "unavailable", not a crash.
        try:
            data: dict[str, Any] = self._board.detail(self._task)
        except Exception:  # noqa: BLE001 - the read model owns the failure mode
            data = {}
        try:
            self._signals.finished.emit(self._token, data)
        except RuntimeError:
            # The window can be destroyed while a load is in flight; its result has no receiver.
            return


class MainWindow(QMainWindow):
    """The whole UI. Construct with a refreshed board (or let it refresh)."""

    def __init__(
        self,
        board: Board,
        refresh: bool = True,
        control: Control | None = None,
        control_error: str = "",
    ) -> None:
        super().__init__()
        self.setStyleSheet(THEME)
        icon = app_icon()
        self.setWindowIcon(icon)
        QGuiApplication.setWindowIcon(icon)
        self.board = board
        self.control = control
        self.control_error = control_error
        self._current_action = ""
        self._detail_token = 0
        self._detail_task: Task | None = None
        self._detail_signals = _DetailSignals()
        self._detail_signals.finished.connect(self._apply_detail)
        if refresh:
            self.board.refresh()
        self.setWindowTitle("ProjectBoard")
        self.resize(1100, 720)
        self._build()
        self._populate()
        self._update_status()
        _dark_title_bar(self)

    # ------------------------------------------------------------------ construction

    def _build(self) -> None:
        central = QWidget(self)
        layout = QVBoxLayout(central)

        top = QHBoxLayout()
        top.addWidget(QLabel("Project"))
        self.project_box = QComboBox()
        self.project_box.currentIndexChanged.connect(self._on_project_changed)
        top.addWidget(self.project_box, 1)
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self._refresh)
        top.addWidget(self.refresh_button)
        self.models_button = QPushButton("Models...")
        self.models_button.setToolTip(
            "Choose each agent's model and see its price; saves to this project's OpenCode config."
        )
        self.models_button.clicked.connect(self._open_models)
        top.addWidget(self.models_button)
        self.status_label = QLabel("")
        self.status_label.setObjectName("status")
        top.addWidget(self.status_label)
        layout.addLayout(top)

        self.tabs = QTabWidget()
        self.tree = QTreeWidget()
        self.tree.setColumnCount(len(PROJECT_COLUMNS))
        self.tree.setHeaderLabels(list(PROJECT_COLUMNS))
        self.tree.currentItemChanged.connect(self._on_current)
        self._fit_columns(self.tree)
        self.tabs.addTab(self.tree, "Project")

        self.inbox = QTreeWidget()
        self.inbox.setColumnCount(len(INBOX_COLUMNS))
        self.inbox.setHeaderLabels(list(INBOX_COLUMNS))
        self.inbox.currentItemChanged.connect(self._on_current)
        self._fit_columns(self.inbox)
        self.tabs.addTab(self.inbox, "Waiting on me")

        self.cockpit = CockpitPanel(
            control=self.control,
            project_provider=self._selected_project,
            task_provider=self._selected_task,
            parent=self,
            error=self.control_error,
        )
        self.tabs.addTab(self.cockpit, "Chat")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        layout.addWidget(self.tabs, 3)

        banner_row = QHBoxLayout()
        self.banner = QLabel("Select a task")
        self.banner.setObjectName("banner")
        self.banner.setWordWrap(True)
        self.banner.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.banner.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        banner_row.addWidget(self.banner, 1)
        self.copy_button = QPushButton("Copy")
        self.copy_button.clicked.connect(self._copy)
        banner_row.addWidget(self.copy_button)
        layout.addLayout(banner_row)

        self.detail = QLabel("")
        self.detail.setObjectName("detail")
        self.detail.setWordWrap(True)
        self.detail.setTextFormat(Qt.TextFormat.PlainText)
        self.detail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.detail, 2)

        self.setCentralWidget(central)

    def _populate(self) -> None:
        self.project_box.blockSignals(True)
        self.project_box.clear()
        for state in self.board.states:
            self.project_box.addItem(state.project.name)
        self.project_box.blockSignals(False)
        self._render_project()
        self._render_inbox()
        self.cockpit.refresh_context()

    def _on_project_changed(self, _index: int) -> None:
        self._render_project()
        self._reconcile_selection()

    def _on_tab_changed(self, _index: int) -> None:
        self._render_inbox()
        self._reconcile_selection()

    def _reconcile_selection(self) -> None:
        """A re-render can drop a selection; the banner and the pane follow the visible tree."""
        task = _task_of(self._active_tree().currentItem())
        if task is None:
            self._clear_selection()
        else:
            self._show_task(task)
        self.cockpit.refresh_context()

    # ------------------------------------------------------------------ refresh

    def _refresh(self) -> None:
        """Re-read every project through the read model, then re-render in place (FOUNDATION-04)."""
        project_name = self.project_box.currentText()
        task_id = self._selected_task_id()
        try:
            self.board.refresh()
        except DiscoveryError as exc:
            self.status_label.setText(f"refresh failed: {exc}")
            return
        self._populate()
        self._update_status()
        self._restore_place(project_name, task_id)
        self.cockpit.refresh_context()

    def _open_models(self) -> None:
        project = self._selected_project()
        if project is None:
            self.status_label.setText("Select a project first.")
            return
        dialog = ModelsDialog(project.name, project.path, self.control, parent=self)
        dialog.exec()

    def _update_status(self) -> None:
        stamp = datetime.now().strftime(CLOCK_FORMAT)
        warnings = [
            f"{state.project.name}: {state.warning}" for state in self.board.states if state.warning
        ]
        mode = "read-only" if self.control is None else "read-only + chat control"
        self.status_label.setText(" | ".join([mode, f"refreshed {stamp}", *warnings]))

    def _restore_place(self, project_name: str, task_id: str) -> None:
        """Keep the human's place: same project by name, same task by id, or a clean slate."""
        index = self.project_box.findText(project_name)
        if index > 0:
            self.project_box.blockSignals(True)
            self.project_box.setCurrentIndex(index)
            self.project_box.blockSignals(False)
            self._render_project()
        if not task_id or not self._select_task(task_id):
            self._clear_selection()

    def _active_tree(self) -> QTreeWidget:
        return self.inbox if self.tabs.currentWidget() is self.inbox else self.tree

    def _selected_project(self) -> Project | None:
        index = self.project_box.currentIndex()
        if 0 <= index < len(self.board.states):
            return self.board.states[index].project
        return None

    def _selected_task(self) -> Task | None:
        return _task_of(self._active_tree().currentItem())

    def _selected_task_id(self) -> str:
        task = _task_of(self._active_tree().currentItem())
        return task.id if task is not None else ""

    def _select_task(self, task_id: str) -> bool:
        tree = self._active_tree()
        item = _find_task_item(tree, task_id, 1 if tree is self.inbox else 0)
        if item is None:
            return False
        tree.setCurrentItem(item)
        return True

    def _clear_selection(self) -> None:
        self._current_action = ""
        self._detail_token += 1
        self._detail_task = None
        self.banner.setText("Select a task")
        self.detail.setText("")
        self._set_gate("none")
        self.cockpit.refresh_context()

    # ------------------------------------------------------------------ rendering

    def _render_project(self) -> None:
        index = self.project_box.currentIndex()
        self.tree.clear()
        if index < 0 or index >= len(self.board.states):
            return
        state = self.board.states[index]
        if not state.tasks:
            QTreeWidgetItem(self.tree, ["(no tasks)" if not state.warning else "(unavailable)"])
            return
        self._fill(self.tree, group_by_status(state.tasks), show_project=False)
        self.tree.expandAll()

    def _render_inbox(self) -> None:
        if self.tabs.currentWidget() is not self.inbox:
            return
        self.inbox.clear()
        inbox = waiting_on_me(self.board.tasks)
        if not inbox:
            QTreeWidgetItem(self.inbox, ["(nothing waiting on you)"])
            return
        self._fill(self.inbox, group_by_status(inbox), show_project=True)
        self.inbox.expandAll()

    def _fill(self, tree: QTreeWidget, groups: dict[str, list[Task]], show_project: bool) -> None:
        waiting_column = 3 if show_project else 2
        for status, rows in groups.items():
            header = QTreeWidgetItem([f"{status.upper()}  ({len(rows)})", "", "", ""])
            header.setFlags(Qt.ItemFlag.ItemIsEnabled)
            font = header.font(0)
            font.setBold(True)
            header.setFont(0, font)
            header.setForeground(0, QBrush(QColor(STATUS_COLORS.get(status, DIM))))
            tree.addTopLevelItem(header)
            for task in rows:
                if show_project:
                    cells = [task.project, task.id, task.status, task.waiting_label]
                else:
                    cells = [task.id, task.status, task.waiting_label, task.title]
                item = QTreeWidgetItem(cells)
                item.setData(0, Qt.ItemDataRole.UserRole, task)
                if task.waiting_label == HUMAN_LABEL:
                    item.setForeground(waiting_column, QBrush(QColor(MAGENTA)))
                header.addChild(item)

    @staticmethod
    def _fit_columns(tree: QTreeWidget) -> None:
        """Size the columns to their text and let the last one fill the rest (FOUNDATION-09)."""
        header = tree.header()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)
        header.setMinimumSectionSize(40)

    # ------------------------------------------------------------------ selection / detail

    def _on_current(
        self, current: QTreeWidgetItem | None, _previous: QTreeWidgetItem | None
    ) -> None:
        task = _task_of(current)
        if task is None:
            return
        self._show_task(task)

    def _show_task(self, task: Task) -> None:
        self._current_action = task.next_action
        if task.status == "in_review":
            self.banner.setText(f"{HUMAN_LABEL}\n{task.next_action}")
        else:
            self.banner.setText(task.next_action or "(the kit gave no next action)")
        self._paint_gate(task)
        self._request_detail(task)
        self.cockpit.refresh_context()

    def _paint_gate(self, task: Task) -> None:
        """The banner's left edge says who acts: the agent, or the human (FOUNDATION-09)."""
        self._set_gate("human" if task.status == "in_review" else "agent")

    def _set_gate(self, gate: str) -> None:
        if self.banner.property("gate") == gate:
            return
        self.banner.setProperty("gate", gate)
        self.banner.style().unpolish(self.banner)
        self.banner.style().polish(self.banner)

    def _request_detail(self, task: Task) -> None:
        """Paint the loading text, then load the detail off the GUI thread (the banner is done)."""
        self._detail_token += 1
        self._detail_task = task
        self.detail.setText(LOADING_DETAIL)
        job = _DetailJob(self.board, task, self._detail_token, self._detail_signals)
        QThreadPool.globalInstance().start(job)

    def _apply_detail(self, token: int, data: object) -> None:
        """Apply a result only while the visible tree still selects the task it describes.

        Criterion 6/7: a newer selection, a refresh and a destroyed window all bump or invalidate
        the token. Every re-render reconciles the selection (``_reconcile_selection``), so a cleared
        selection also invalidates the pending result rather than stranding the pane.
        """
        task = self._detail_task
        if token != self._detail_token or task is None:
            return
        current = _task_of(self._active_tree().currentItem())
        if current is None or (current.project, current.id) != (task.project, task.id):
            return
        if not isinstance(data, dict) or not data:
            self.detail.setText(DETAIL_UNAVAILABLE)
            return
        self.detail.setText(self._detail_text(task, data))

    @staticmethod
    def _detail_text(task: Task, data: dict[str, Any]) -> str:
        files = data.get("files") or []
        last_run = data.get("last_run")
        run_path = last_run.get("path") if isinstance(last_run, dict) else None
        lines = [
            f"{task.id} - {task.title}",
            f"status {task.status}    tier {task.tier or data.get('tier', '')}"
            f"    type {task.type or data.get('type', '')}",
            f"artifact {task.artifact or data.get('artifact', '')}",
            f"verify_cycles {data.get('verify_cycles', 0)}",
            f"last run {run_path or 'none yet'}",
            "files:",
        ]
        if files:
            lines.extend(f"  {name}" for name in files)
        else:
            lines.append("  (none)")
        lines.extend(["", f"next: {task.next_action}"])
        return "\n".join(lines)

    def _copy(self) -> None:
        if self._current_action:
            QGuiApplication.clipboard().setText(self._current_action)
