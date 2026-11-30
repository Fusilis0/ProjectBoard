"""Offscreen tests for the Chat tab.

No service is contacted: ``FakeControl`` records every call and ``synchronous=True`` runs the
panel's jobs inline, so the tests need no threads, sockets, clock or display.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtCore import QEvent, Qt  # noqa: E402
from PySide6.QtGui import QKeyEvent  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QLineEdit,
    QPushButton,
)

from projectboard import control  # noqa: E402
from projectboard.cockpit import CockpitPanel, _TranscriptResult  # noqa: E402
from projectboard.control import (  # noqa: E402
    Agent,
    AskForm,
    ChatSession,
    ChatSnapshot,
    FormField,
    FormOption,
    Model,
)
from projectboard.model import Project, Task  # noqa: E402
from projectboard.transcript import TranscriptItem  # noqa: E402

DIRECTORY = "C:\\Projects\\Alpha"
PROJECT = Project("alpha", Path(DIRECTORY))
TASK = Task("alpha", "T-1", "in_progress", "build it", "next")

QUESTION = AskForm(
    "frm_1",
    "ses_worker",
    "Questions",
    (
        FormField(
            "q0",
            "Color",
            "Red or Blue?",
            "string",
            (FormOption("Red", "Red", "Choose red."), FormOption("Blue", "Blue", "Choose blue.")),
            True,
        ),
    ),
)

MULTI = AskForm(
    "frm_multi",
    "ses_worker",
    "Pick colors",
    (
        FormField(
            "q1",
            "Colors",
            "Pick one or more.",
            "multiselect",
            (FormOption("Red", "Red"), FormOption("Blue", "Blue")),
        ),
    ),
)


class FakeControl:
    """Same surface as Control, with recorded calls and canned answers."""

    def __init__(self) -> None:
        self.by_role = {
            "worker": ChatSession(
                "ses_worker",
                "Alpha - worker",
                "worker",
                DIRECTORY,
                1.0,
                "opencode/deepseek-v4.1-flash-free",
                {"projectboard": {"role": "worker"}},
            ),
            "designer": ChatSession(
                "ses_designer",
                "Alpha - designer",
                "designer",
                DIRECTORY,
                2.0,
                "opencode/beam-free#high",
                {"projectboard": {"role": "designer"}},
            ),
        }
        self.forms: tuple[AskForm, ...] = ()
        self.sent: list[str] = []
        self.replies: list[tuple[str, dict[str, Any]]] = []
        self.interrupts: list[str] = []
        self.agents_set: list[tuple[str, str]] = []
        self.models_set: list[tuple[str, str, str, str]] = []
        self.ensure_calls: list[tuple[str, str]] = []
        self.snapshots = 0
        self.catalog_calls = 0
        self.fail_catalog = False
        self.transcript: tuple[TranscriptItem, ...] = ()
        self.fail_messages = False

    def ensure_session(self, directory: str, role: str) -> ChatSession:
        self.ensure_calls.append((directory, role))
        return self.by_role[role]

    def agents(self, directory: str) -> list[Agent]:
        self.catalog_calls += 1
        if self.fail_catalog:
            raise control.ControlError("service busy")
        return [
            Agent("worker", "worker", "opencode", "deepseek-v4.1-flash-free"),
            Agent("designer", "designer", "opencode", "beam-free", "high"),
        ]

    def models(self, directory: str) -> list[Model]:
        return [
            Model("opencode", "beam-free", "Beam Free"),
            Model("opencode", "deepseek-v4.1-flash-free", "DeepSeek Free"),
        ]

    def messages(self, session_id: str, limit: int = 80) -> list[TranscriptItem]:
        if self.fail_messages:
            raise control.ControlError("service busy")
        return list(self.transcript)

    def snapshot(self, directory: str, role: str, session_id: str = "") -> ChatSnapshot:
        self.snapshots += 1
        return ChatSnapshot(session=self.by_role.get(role), running=False, forms=self.forms)

    def send_prompt(self, session_id: str, text: str) -> None:
        self.sent.append(text)

    def interrupt(self, session_id: str) -> None:
        self.interrupts.append(session_id)

    def reply_form(self, session_id: str, form_id: str, answer: dict[str, Any]) -> None:
        self.replies.append((form_id, answer))
        self.forms = ()

    def set_agent(self, session_id: str, agent: str) -> None:
        self.agents_set.append((session_id, agent))

    def set_model(
        self, session_id: str, provider_id: str, model_id: str, variant: str = ""
    ) -> None:
        self.models_set.append((session_id, provider_id, model_id, variant))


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
def fake() -> FakeControl:
    return FakeControl()


def make_panel(fake: FakeControl) -> CockpitPanel:
    panel = CockpitPanel(
        fake,
        lambda: PROJECT,
        lambda: TASK,
        synchronous=True,
    )
    panel._session = fake.by_role["worker"]
    panel._set_controls_enabled()
    return panel


def test_chat_tab_has_the_controls(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)

    assert [panel.role_box.itemData(i) for i in range(panel.role_box.count())] == [
        "worker",
        "designer",
    ]
    assert panel.send_button.text().startswith("Send")
    assert panel.looks_button.text() == "Looks good"
    assert panel.open_button.text() == "Do the open tasks"
    assert panel.explain_button.text() == "Explain status"
    assert panel.stop_button.text() == "Stop"
    assert panel.connect_button.text() == "Start / resume"
    assert panel.refresh_button.text() == "Refresh status"
    assert "only prefills" in panel.hint.text()
    assert panel.prompt.placeholderText()
    assert panel.forms_scroll.minimumHeight() >= 260
    assert panel.minimumHeight() >= 520
    panel.close()


def test_empty_looks_good_prefills_without_sending(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("")

    panel.looks_button.click()

    assert panel.prompt.toPlainText() == "looks good"
    assert fake.sent == []
    panel.close()


def test_typed_looks_good_merges_and_sends_once(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("fix the header")

    panel.looks_button.click()

    assert fake.sent == ["looks good\n\nfix the header"]
    assert panel.prompt.toPlainText() == ""
    panel.close()


def test_send_button_sends_the_typed_text(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("do the open tasks")

    panel.send_button.click()

    assert fake.sent == ["do the open tasks"]
    assert panel.prompt.toPlainText() == ""
    panel.close()


def test_do_the_open_tasks_prefills_without_sending(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("")

    panel.open_button.click()

    assert panel.prompt.toPlainText() == control.OPEN_PROMPT
    assert fake.sent == []
    panel.close()


def test_explain_status_prefills_without_sending(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("")

    panel.explain_button.click()

    assert panel.prompt.toPlainText() == control.EXPLAIN_PROMPT
    assert fake.sent == []
    panel.close()


def test_ctrl_enter_submits_the_prompt(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel.prompt.setPlainText("hello")
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)

    panel.prompt.keyPressEvent(event)

    assert fake.sent == ["hello"]
    panel.close()


def test_stop_calls_interrupt(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)

    panel.stop_button.click()

    assert fake.interrupts == ["ses_worker"]
    panel.close()


def test_option_button_replies_with_the_form_key(app: QApplication, fake: FakeControl) -> None:
    fake.forms = (QUESTION,)
    panel = make_panel(fake)
    panel._poll_now()

    red = next(button for button in panel.findChildren(QPushButton) if button.text() == "Red")
    assert red.toolTip() == "Choose red."
    red.click()

    assert fake.replies == [("frm_1", {"q0": "Red"})]
    assert panel.forms_title.isHidden()
    panel.close()


def test_multiselect_answer_sends_the_selected_values(app: QApplication, fake: FakeControl) -> None:
    fake.forms = (MULTI,)
    panel = make_panel(fake)
    panel._poll_now()

    red = next(box for box in panel.findChildren(QCheckBox) if box.text() == "Red")
    red.setChecked(True)
    answer = next(button for button in panel.findChildren(QPushButton) if button.text() == "Answer")
    answer.click()

    assert fake.replies == [("frm_multi", {"q1": ["Red"]})]
    panel.close()


def test_custom_answer_replies_with_the_typed_value(app: QApplication, fake: FakeControl) -> None:
    fake.forms = (QUESTION,)
    panel = make_panel(fake)
    panel._poll_now()

    line = next(
        field
        for field in panel.findChildren(QLineEdit)
        if field.placeholderText() == "Or type an answer"
    )
    line.setText("Green")
    answer = next(button for button in panel.findChildren(QPushButton) if button.text() == "Answer")
    answer.click()

    assert fake.replies == [("frm_1", {"q0": "Green"})]
    panel.close()


def test_role_switch_shows_the_matching_session(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)

    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    assert panel._role == "designer"
    assert "ses_designer" in panel.state_label.text()
    panel.close()


def test_connect_creates_only_when_clicked(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    assert fake.ensure_calls == []
    panel.connect_button.click()

    assert fake.ensure_calls == [(DIRECTORY, "worker")]
    assert panel._session is not None
    assert panel._session.id == "ses_worker"
    panel.close()


def test_model_switch_calls_set_model(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)
    panel.connect_button.click()
    index = panel.model_box.findData("opencode|beam-free|")
    assert index > 0

    panel.model_box.setCurrentIndex(index)

    assert fake.models_set == [("ses_worker", "opencode", "beam-free", "")]
    panel.close()


def test_agent_default_calls_set_agent(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)
    panel.connect_button.click()

    panel.model_box.setCurrentIndex(0)

    assert fake.agents_set == [("ses_worker", "worker")]
    panel.close()


def test_refresh_status_polls_the_service(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    before = fake.snapshots

    panel.refresh_button.click()

    assert fake.snapshots > before
    panel.close()


def test_task_label_shows_the_selected_task(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)

    panel.refresh_context()

    assert "T-1" in panel.task_label.text()
    assert "in_progress" in panel.task_label.text()
    panel.close()


def test_missing_control_disables_the_tab(app: QApplication) -> None:
    panel = CockpitPanel(None, lambda: PROJECT, lambda: TASK, synchronous=True)

    assert panel.prompt.isEnabled() is False
    assert panel.connect_button.isEnabled() is False
    assert "off" in panel.state_label.text().lower()
    panel.close()


def _items(panel: CockpitPanel) -> list[str]:
    return [panel.model_box.itemText(i) for i in range(panel.model_box.count())]


def test_a_discovered_designer_session_loads_its_model_list(
    app: QApplication, fake: FakeControl
) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    assert panel.model_box.isEnabled()
    assert panel.model_box.findData("opencode|beam-free|high") > 0
    assert panel.model_box.findData("opencode|beam-free|") > 0
    assert fake.catalog_calls == 1
    panel.close()


def test_start_resume_loads_the_catalog_once(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    panel.connect_button.click()
    panel._poll_now()

    assert fake.catalog_calls == 1
    panel.close()


def test_designer_role_can_switch_the_model(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)
    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    panel.model_box.setCurrentIndex(panel.model_box.findData("opencode|deepseek-v4.1-flash-free|"))

    assert fake.models_set == [("ses_designer", "opencode", "deepseek-v4.1-flash-free", "")]
    panel.close()


def test_switching_roles_repopulates_without_another_catalog_call(
    app: QApplication, fake: FakeControl
) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)
    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    panel.role_box.setCurrentIndex(0)
    panel._poll_now()

    assert panel.model_box.findData("opencode|deepseek-v4.1-flash-free|") > 0
    assert panel.model_box.findData("opencode|beam-free|high") < 0
    assert fake.catalog_calls == 1
    panel.close()


def test_a_role_without_a_chat_keeps_the_model_box_disabled(
    app: QApplication, fake: FakeControl
) -> None:
    del fake.by_role["designer"]
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    assert panel.model_box.isEnabled() is False
    assert "No designer chat yet" in panel.state_label.text()
    panel.close()


def test_a_poll_keeps_the_model_the_human_picked(app: QApplication, fake: FakeControl) -> None:
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)
    panel.role_box.setCurrentIndex(1)
    panel._poll_now()
    index = panel.model_box.findData("opencode|deepseek-v4.1-flash-free|")
    panel.model_box.setCurrentIndex(index)

    panel._poll_now()

    assert panel.model_box.currentIndex() == index
    panel.close()


def test_a_failed_model_list_says_so_and_keeps_the_default(
    app: QApplication, fake: FakeControl
) -> None:
    fake.fail_catalog = True
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    assert "model list unavailable" in panel.message.text()
    assert _items(panel) == ["Agent default"]
    panel.close()


def test_start_resume_still_connects_when_the_model_list_fails(
    app: QApplication, fake: FakeControl
) -> None:
    fake.fail_catalog = True
    panel = CockpitPanel(fake, lambda: PROJECT, lambda: TASK, synchronous=True)

    panel.connect_button.click()

    assert panel._session is not None
    assert panel._session.id == "ses_worker"
    assert "model list unavailable" in panel.message.text()
    assert _items(panel) == ["Agent default"]
    panel.close()


def test_a_poll_shows_the_session_transcript(app: QApplication, fake: FakeControl) -> None:
    fake.transcript = (
        TranscriptItem("user", "fix it"),
        TranscriptItem("tool", "shell", "completed", "git status"),
        TranscriptItem("agent", "On it."),
    )
    panel = make_panel(fake)

    panel._poll_now()

    text = panel.transcript.toPlainText()
    assert "You:\nfix it" in text
    assert "  > shell [completed] git status" in text
    assert "Agent:\nOn it." in text
    panel.close()


def test_a_transcript_failure_is_a_note_and_the_status_still_works(
    app: QApplication, fake: FakeControl
) -> None:
    fake.fail_messages = True
    panel = make_panel(fake)

    panel._poll_now()

    assert panel.transcript.toPlainText() == "transcript unavailable: service busy"
    assert "session ses_worker" in panel.state_label.text()
    panel.close()


def test_a_missing_chat_clears_the_transcript(app: QApplication, fake: FakeControl) -> None:
    fake.transcript = (TranscriptItem("agent", "worker words"),)
    panel = make_panel(fake)
    panel._poll_now()
    del fake.by_role["designer"]

    panel.role_box.setCurrentIndex(1)
    panel._poll_now()

    assert panel.transcript.toPlainText() == ""
    panel.close()


def test_a_transcript_for_another_session_is_dropped(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel._poll_now()
    other = _TranscriptResult(
        panel._poll_generation, "ses_designer", (TranscriptItem("agent", "other words"),)
    )

    panel._apply_transcript(other)

    assert "other words" not in panel.transcript.toPlainText()
    panel.close()


def test_a_transcript_from_an_older_poll_is_dropped(app: QApplication, fake: FakeControl) -> None:
    panel = make_panel(fake)
    panel._poll_now()
    stale = _TranscriptResult(-1, "ses_worker", (TranscriptItem("agent", "stale words"),))

    panel._apply_transcript(stale)

    assert "stale words" not in panel.transcript.toPlainText()
    panel.close()


def test_a_project_switch_never_shows_the_previous_projects_models(
    app: QApplication, fake: FakeControl
) -> None:
    other = Project("beta", Path("C:\\Projects\\Beta"))
    current = {"project": PROJECT}
    panel = CockpitPanel(fake, lambda: current["project"], lambda: TASK, synchronous=True)
    panel._poll_now()
    assert panel.model_box.findData("opencode|beam-free|") > 0

    current["project"] = other
    fake.fail_catalog = True
    panel.refresh_context()
    panel._poll_now()
    panel.role_box.setCurrentIndex(1)

    assert _items(panel) == ["Agent default"]
    assert "model list unavailable" in panel.message.text()
    panel.close()
