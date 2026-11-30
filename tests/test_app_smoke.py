"""Offscreen smoke tests for the window (FOUNDATION-03 criteria 7, 8 and 11; FOUNDATION-04).

No real project and no real kit: the window is handed a fake board, and Qt runs on the
``offscreen`` platform so the test needs no display and no human (T2).
"""

from __future__ import annotations

import os
import threading
import time
from collections.abc import Iterator
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtWidgets import QApplication, QTreeWidget, QTreeWidgetItem  # noqa: E402

from projectboard import app as app_module  # noqa: E402
from projectboard import model  # noqa: E402
from projectboard.app import (  # noqa: E402
    DETAIL_UNAVAILABLE,
    HUMAN_LABEL,
    LOADING_DETAIL,
    THEME,
    MainWindow,
)

ACCEPT = 'read .agentic/tasks/T-2/EVIDENCE.md, then aiw accept T-2 --note "..." and aiw close T-2'
APPROVE = "aiw sync T-3   (files: from SPEC), then /approve T-3"


class FakeBoard:
    """Stands in for ``model.Board``: same surface, no subprocess."""

    def __init__(self, states: list[model.ProjectState], details: dict[str, dict]) -> None:
        self.states = states
        self.details = details
        self.refreshes = 0

    def refresh(self) -> None:
        self.refreshes += 1

    @property
    def tasks(self) -> list[model.Task]:
        return [task for state in self.states for task in state.tasks]

    def detail(self, task: model.Task) -> dict:
        return self.details.get(task.id, {})


class FailingBoard(FakeBoard):
    """A board whose refresh finds the root gone; keeps whatever it already had."""

    def refresh(self) -> None:
        self.refreshes += 1
        raise model.DiscoveryError("root is gone")


def pump(app: QApplication, done, limit: int = 4000) -> bool:
    """Spin the event loop until ``done()`` or a fixed iteration cap. No sleeps, no clock (T2)."""
    for _ in range(limit):
        app.processEvents()
        if done():
            return True
    return False


def drain(app: QApplication, iterations: int = 500) -> None:
    """Process the queue a bounded number of times, for a result that must arrive but not win."""
    for _ in range(iterations):
        app.processEvents()


class SlowBoard(FakeBoard):
    """A fake whose detail loads block until the test releases them.

    It records the thread that ran the load, so a test can prove the work happens off the GUI
    thread. It never touches a widget: reading one from a worker thread is not safe in Qt (with
    a style sheet applied it crashes the process), so the window is inspected on the GUI thread
    while the load is in flight instead.
    """

    def __init__(self, states: list[model.ProjectState], details: dict[str, dict]) -> None:
        super().__init__(states, details)
        self.calls: list[str] = []
        self.thread_ids: list[int] = []
        self.finished = 0
        self.lock = threading.Lock()
        self.reached: dict[str, threading.Event] = {}
        self.gates: dict[str, threading.Event] = {}

    def reached_event(self, task_id: str) -> threading.Event:
        return self.reached.setdefault(task_id, threading.Event())

    def gate(self, task_id: str) -> threading.Event:
        return self.gates.setdefault(task_id, threading.Event())

    def wait_for(self, count: int, timeout: float = 5.0) -> bool:
        """Wait until ``count`` loads have returned, so no worker outlives its window."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.lock:
                done = self.finished
            if done >= count:
                return True
            time.sleep(0.01)
        return False

    def detail(self, task: model.Task) -> dict:
        payload = self.details.get(task.id, {})
        self.calls.append(task.id)
        self.thread_ids.append(threading.get_ident())
        self.reached_event(task.id).set()
        self.gate(task.id).wait(timeout=5)
        with self.lock:
            self.finished += 1
        return payload


class CachingBoard(FakeBoard):
    """``FakeBoard`` with ``Board``'s memo semantics, counting the loads that really happened."""

    def __init__(self, states: list[model.ProjectState], details: dict[str, dict]) -> None:
        super().__init__(states, details)
        self.loads = 0
        self.cache: dict[tuple[str, str], dict] = {}

    def refresh(self) -> None:
        super().refresh()
        self.cache.clear()

    def detail(self, task: model.Task) -> dict:
        key = (task.project, task.id)
        if key not in self.cache:
            self.loads += 1
            self.cache[key] = super().detail(task)
        return self.cache[key]


def project(name: str, tasks: list[model.Task]) -> model.ProjectState:
    return model.ProjectState(model.Project(name, Path(name)), tasks=tasks)


@pytest.fixture(scope="module")
def app() -> QApplication:
    instance = QApplication.instance()
    return instance if instance is not None else QApplication([])


@pytest.fixture(autouse=True)
def _cleanup_widgets(app: QApplication) -> Iterator[None]:
    """Delete every top-level widget after a test so Qt teardown never races the app."""
    yield
    for widget in QApplication.topLevelWidgets():
        widget.close()
        widget.deleteLater()
    app.processEvents()


@pytest.fixture
def board() -> FakeBoard:
    review = model.Task(
        "alpha",
        "T-2",
        "in_review",
        "review the diff",
        ACCEPT,
        type="normal",
        tier="T2",
        artifact="user_visible",
    )
    running = model.Task("alpha", "T-1", "in_progress", "build it", "aiw verify T-1")
    specced = model.Task("beta", "T-3", "specced", "approve me", APPROVE)
    done = model.Task("beta", "T-4", "done", "old", "nothing")
    details = {
        "T-2": {
            "files": ["src/app.py", "tests/test_app_smoke.py"],
            "tier": "T2",
            "type": "normal",
            "verify_cycles": 2,
            "last_run": {"path": ".agentic/runs/T-2-20261021-000000.log"},
        }
    }
    return FakeBoard(
        [project("alpha", [running, review]), project("beta", [specced, done])], details
    )


def find(tree: QTreeWidget, task_id: str, column: int) -> QTreeWidgetItem:
    for index in range(tree.topLevelItemCount()):
        header = tree.topLevelItem(index)
        for child_index in range(header.childCount()):
            item = header.child(child_index)
            if item.text(column) == task_id:
                return item
    raise AssertionError(f"{task_id} is not in the tree")


def headers(tree: QTreeWidget) -> list[str]:
    return [tree.topLevelItem(i).text(0) for i in range(tree.topLevelItemCount())]


def test_window_groups_tasks_and_shows_the_kit_action(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board)

    assert [window.project_box.itemText(i) for i in range(window.project_box.count())] == [
        "alpha",
        "beta",
    ]
    assert headers(window.tree) == ["IN_PROGRESS  (1)", "IN_REVIEW  (1)"]

    window.tree.setCurrentItem(find(window.tree, "T-2", 0))

    assert ACCEPT in window.banner.text()
    assert HUMAN_LABEL in window.banner.text()
    assert find(window.tree, "T-2", 0).text(2) == "human (not an agent)"
    assert pump(app, lambda: "src/app.py" in window.detail.text())
    assert "verify_cycles 2" in window.detail.text()
    assert "T-2-20261021-000000.log" in window.detail.text()

    window.copy_button.click()
    assert QGuiApplication.clipboard().text() == ACCEPT
    window.close()


def test_broken_project_renders_a_warning(app: QApplication) -> None:
    broken = model.ProjectState(
        model.Project("broken", Path("broken")), tasks=[], warning="aiw exited 3: boom"
    )
    window = MainWindow(FakeBoard([broken], {}))

    assert "broken: aiw exited 3: boom" in window.status_label.text()
    assert headers(window.tree) == ["(unavailable)"]
    window.close()


def test_waiting_on_me_is_cross_project(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board)
    window.tabs.setCurrentIndex(1)

    assert headers(window.inbox) == ["IN_REVIEW  (1)", "SPECCED  (1)"]
    review = find(window.inbox, "T-2", 1)
    assert review.text(0) == "alpha"
    assert review.text(2) == "in_review"
    assert review.text(3) == "human (not an agent)"
    assert find(window.inbox, "T-3", 1).text(0) == "beta"

    window.inbox.setCurrentItem(review)
    assert window.banner.text().startswith(HUMAN_LABEL)
    window.close()


# ---------------------------------------------------------------- FOUNDATION-04: refresh


def test_refresh_reloads_in_place_and_keeps_the_place(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board, refresh=False)
    window.project_box.setCurrentIndex(1)
    window.tree.setCurrentItem(find(window.tree, "T-3", 0))
    assert find(window.tree, "T-3", 0).text(1) == "specced"

    alpha = board.states[0]
    beta = project(
        "beta",
        [
            model.Task("beta", "T-3", "approved", "approve me", "approved"),
            model.Task("beta", "T-4", "done", "old", "nothing"),
        ],
    )
    board.states = [alpha, beta]

    window.refresh_button.click()

    assert board.refreshes == 1
    assert window.project_box.currentText() == "beta"
    assert find(window.tree, "T-3", 0).text(1) == "approved"
    assert window.tree.currentItem() is not None
    assert window.banner.text() == "approved"
    assert "read-only" in window.status_label.text()
    assert "refreshed" in window.status_label.text()

    window.tabs.setCurrentIndex(1)
    assert headers(window.inbox) == ["IN_REVIEW  (1)"]
    window.close()


def test_refresh_clears_a_selection_that_disappeared(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board, refresh=False)
    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert "aiw verify T-1" in window.banner.text()

    beta = board.states[1]
    board.states = [
        project("alpha", [model.Task("alpha", "T-2", "in_review", "review the diff", ACCEPT)]),
        beta,
    ]

    window.refresh_button.click()

    assert window.tree.currentItem() is None
    assert window.banner.text() == "Select a task"
    assert window.detail.text() == ""
    assert find(window.tree, "T-2", 0).text(0) == "T-2"
    window.close()


def test_refresh_failure_keeps_the_rows_and_reports(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(FailingBoard(board.states, board.details), refresh=False)
    before = headers(window.tree)

    window.refresh_button.click()

    assert "refresh failed" in window.status_label.text()
    assert "root is gone" in window.status_label.text()
    assert headers(window.tree) == before
    assert find(window.tree, "T-1", 0).text(0) == "T-1"
    window.close()


def test_refresh_falls_back_when_the_selected_project_is_gone(
    app: QApplication, board: FakeBoard
) -> None:
    window = MainWindow(board, refresh=False)
    window.project_box.setCurrentIndex(1)
    assert window.project_box.currentText() == "beta"

    board.states = [board.states[0]]
    window.refresh_button.click()

    assert window.project_box.currentText() == "alpha"
    assert headers(window.tree) == ["IN_PROGRESS  (1)", "IN_REVIEW  (1)"]
    window.close()


def test_refresh_keeps_project_warnings_in_the_status_label(app: QApplication) -> None:
    broken = model.ProjectState(
        model.Project("broken", Path("broken")), tasks=[], warning="aiw exited 3: boom"
    )
    window = MainWindow(FakeBoard([broken], {}), refresh=False)

    window.refresh_button.click()

    label = window.status_label.text()
    assert "read-only" in label
    assert "refreshed" in label
    assert "broken: aiw exited 3: boom" in label
    window.close()


# ---------------------------------------------------------------- FOUNDATION-05: async detail


def test_selection_paints_the_banner_before_the_detail_load(
    app: QApplication, board: FakeBoard
) -> None:
    slow = SlowBoard(board.states, {"T-1": {"files": ["src/app.py"]}})
    window = MainWindow(slow, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))

    assert slow.reached_event("T-1").wait(timeout=5)
    # The load is in flight and the window already shows the new task and the loading text.
    # That is all this can prove: it cannot show that the paint happened strictly before the
    # call started - that needs a widget read from the worker thread, which crashes Qt once a
    # style sheet is applied. V4 step 4 puts the strict order in front of the human.
    assert window.banner.text() == "aiw verify T-1"
    assert window.detail.text() == LOADING_DETAIL
    assert slow.calls == ["T-1"]
    assert slow.thread_ids[0] != threading.get_ident()

    slow.gate("T-1").set()
    assert slow.wait_for(1)
    assert pump(app, lambda: "src/app.py" in window.detail.text())
    assert "T-1 - build it" in window.detail.text()
    assert slow.calls == ["T-1"]
    assert window.banner.text() == "aiw verify T-1"
    window.close()


def test_a_late_detail_cannot_overwrite_a_newer_selection(
    app: QApplication, board: FakeBoard
) -> None:
    details = {"T-1": {"files": ["one.py"]}, "T-2": {"files": ["two.py"]}}
    slow = SlowBoard(board.states, details)
    window = MainWindow(slow, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert slow.reached_event("T-1").wait(timeout=5)
    window.tree.setCurrentItem(find(window.tree, "T-2", 0))
    assert slow.reached_event("T-2").wait(timeout=5)

    slow.gate("T-2").set()
    assert pump(app, lambda: "two.py" in window.detail.text())
    slow.gate("T-1").set()
    assert slow.wait_for(2)
    drain(app)  # bounded drain: give the stale result its chance to arrive and lose

    assert "two.py" in window.detail.text()
    assert "one.py" not in window.detail.text()
    assert window.banner.text().startswith(HUMAN_LABEL)
    window.close()


def test_refresh_discards_a_detail_requested_before_it(app: QApplication, board: FakeBoard) -> None:
    details = {"T-1": {"files": ["old.py"]}}
    slow = SlowBoard(board.states, details)
    window = MainWindow(slow, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert slow.reached_event("T-1").wait(timeout=5)

    details["T-1"] = {"files": ["new.py"]}
    window.refresh_button.click()
    assert pump(app, lambda: slow.calls.count("T-1") == 2)

    slow.gate("T-1").set()
    assert slow.wait_for(2)
    assert pump(app, lambda: "new.py" in window.detail.text())

    assert "new.py" in window.detail.text()
    assert "old.py" not in window.detail.text()
    window.close()


def test_a_tab_switch_clears_the_banner_and_drops_the_pending_detail(
    app: QApplication, board: FakeBoard
) -> None:
    slow = SlowBoard(board.states, {"T-1": {"files": ["one.py"]}})
    window = MainWindow(slow, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert slow.reached_event("T-1").wait(timeout=5)

    window.tabs.setCurrentWidget(window.inbox)  # the inbox has no selection of its own

    assert window.banner.text() == "Select a task"
    assert window.detail.text() == ""

    slow.gate("T-1").set()
    assert slow.wait_for(1)
    drain(app)

    assert window.detail.text() == ""
    assert window.banner.text() == "Select a task"
    window.close()


def test_switching_back_re_shows_the_selection_of_the_visible_tab(
    app: QApplication, board: FakeBoard
) -> None:
    details = {"T-1": {"files": ["one.py"]}, "T-2": {"files": ["two.py"]}}
    slow = SlowBoard(board.states, details)
    window = MainWindow(slow, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert slow.reached_event("T-1").wait(timeout=5)

    window.tabs.setCurrentWidget(window.inbox)
    window.inbox.setCurrentItem(find(window.inbox, "T-2", 1))
    assert slow.reached_event("T-2").wait(timeout=5)
    slow.gate("T-2").set()
    assert pump(app, lambda: "two.py" in window.detail.text())

    window.tabs.setCurrentWidget(window.tree)

    assert window.banner.text() == "aiw verify T-1"
    slow.gate("T-1").set()
    assert slow.wait_for(2)
    assert pump(app, lambda: "one.py" in window.detail.text())
    assert "two.py" not in window.detail.text()
    window.close()


def test_switching_project_clears_a_selection_from_the_old_one(
    app: QApplication, board: FakeBoard
) -> None:
    window = MainWindow(board, refresh=False)
    window.tree.setCurrentItem(find(window.tree, "T-1", 0))

    window.project_box.setCurrentIndex(1)

    assert window.banner.text() == "Select a task"
    assert window.detail.text() == ""
    drain(app)
    assert window.detail.text() == ""
    window.close()


def test_the_window_carries_the_terminal_skin(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board, refresh=False)

    assert window.styleSheet() == THEME
    assert window.banner.objectName() == "banner"
    assert window.detail.objectName() == "detail"
    assert window.status_label.objectName() == "status"

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert window.banner.property("gate") == "agent"
    window.tree.setCurrentItem(find(window.tree, "T-2", 0))
    assert window.banner.property("gate") == "human"
    window.close()


def test_the_window_carries_the_board_icon(app: QApplication, board: FakeBoard) -> None:
    window = MainWindow(board, refresh=False)

    assert not window.windowIcon().isNull()
    assert window.windowIcon().availableSizes()
    window.close()


def test_a_missing_icon_does_not_stop_the_board(
    monkeypatch: pytest.MonkeyPatch, app: QApplication, board: FakeBoard
) -> None:
    monkeypatch.setattr(app_module, "ICON_PATH", Path("no-such-icon.ico"))

    window = MainWindow(board, refresh=False)

    assert window.windowIcon().isNull()
    window.close()

    # Undo the patch before restoring, or the restore would re-apply the null icon app-wide.
    monkeypatch.undo()
    QGuiApplication.setWindowIcon(app_module.app_icon())


def test_reselecting_a_task_uses_the_memo_and_refresh_invalidates_it(
    app: QApplication, board: FakeBoard
) -> None:
    details = {"T-1": {"files": ["one.py"]}, "T-2": {"files": ["two.py"]}}
    caching = CachingBoard(board.states, details)
    window = MainWindow(caching, refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert pump(app, lambda: "T-1 - build it" in window.detail.text())
    window.tree.setCurrentItem(find(window.tree, "T-2", 0))
    assert pump(app, lambda: "T-2 - review the diff" in window.detail.text())
    assert caching.loads == 2

    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert pump(app, lambda: "T-1 - build it" in window.detail.text())
    assert caching.loads == 2

    window.refresh_button.click()
    assert pump(app, lambda: "T-1 - build it" in window.detail.text())
    assert caching.loads == 3
    window.close()


def test_a_failed_detail_shows_unavailable_and_keeps_the_banner(app: QApplication) -> None:
    tasks = [model.Task("alpha", "T-9", "in_progress", "gone", "aiw verify T-9")]
    window = MainWindow(CachingBoard([project("alpha", tasks)], {}), refresh=False)

    window.tree.setCurrentItem(find(window.tree, "T-9", 0))

    assert pump(app, lambda: window.detail.text() == DETAIL_UNAVAILABLE)
    assert window.banner.text() == "aiw verify T-9"
    window.close()


def test_closing_with_a_detail_in_flight_is_safe(app: QApplication, board: FakeBoard) -> None:
    slow = SlowBoard(board.states, board.details)
    window = MainWindow(slow, refresh=False)
    window.show()
    window.tree.setCurrentItem(find(window.tree, "T-1", 0))
    assert slow.reached_event("T-1").wait(timeout=5)

    window.close()
    window.deleteLater()
    app.processEvents()

    slow.gate("T-1").set()
    assert slow.wait_for(1)
    drain(app)

    assert slow.calls == ["T-1"]


def test_the_window_has_a_chat_tab_and_disables_it_without_a_control(
    app: QApplication, board: FakeBoard
) -> None:
    window = MainWindow(board, refresh=False)

    assert window.tabs.count() == 3
    assert window.tabs.tabText(2) == "Chat"
    assert window.cockpit.prompt.isEnabled() is False
    assert "off" in window.cockpit.state_label.text().lower()
    window.close()


def test_the_models_button_says_so_without_a_project(app: QApplication) -> None:
    window = MainWindow(FakeBoard([], {}), refresh=False)

    window.models_button.click()

    assert window.models_button.text() == "Models..."
    assert window.status_label.text() == "Select a project first."
    window.close()


def test_the_models_button_opens_the_dialog_for_the_selected_project(
    app: QApplication, board: FakeBoard, monkeypatch: pytest.MonkeyPatch
) -> None:
    opened: list[tuple[str, Path]] = []

    class RecordingDialog:
        def __init__(self, name: str, root: Path, control: object, parent: object = None) -> None:
            opened.append((name, root))

        def exec(self) -> int:
            return 0

    monkeypatch.setattr(app_module, "ModelsDialog", RecordingDialog)
    window = MainWindow(board, refresh=False)

    window.models_button.click()

    assert opened == [("alpha", Path("alpha"))]
    window.close()
