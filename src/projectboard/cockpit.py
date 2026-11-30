"""The Chat tab: one local control surface over the OpenCode service.

The panel renders and calls ``projectboard.control``; it never reads ``.agentic/``, never builds an
``aiw`` command, and never records acceptance. "Looks good" prefills when the prompt box is empty;
if the human typed more, it merges the text and sends it.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, QTimer, Signal
from PySide6.QtGui import QHideEvent, QKeyEvent, QShowEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from projectboard.control import (
    EXPLAIN_PROMPT,
    OPEN_PROMPT,
    Agent,
    AskForm,
    ChatSession,
    ChatSnapshot,
    Control,
    ControlError,
    FormField,
    Model,
    merge_looks_good,
    merge_prompt,
)
from projectboard.model import Project, Task
from projectboard.transcript import TranscriptItem
from projectboard.transcript_pane import TranscriptPane

POLL_MS = 2000
MESSAGE_INFO = "info"
MESSAGE_ERROR = "error"


def _error_text(error: object) -> str:
    if isinstance(error, ControlError):
        return str(error)
    if isinstance(error, Exception):
        return f"{type(error).__name__}: {error}"
    return str(error or "unknown error")


class _JobSignals(QObject):
    finished = Signal(int, object, object)


class _Job(QRunnable):
    """One control call off the GUI thread, carrying its token and any failure back."""

    def __init__(self, token: int, work: Callable[[], object], signals: _JobSignals) -> None:
        super().__init__()
        self._token = token
        self._work = work
        self._signals = signals

    def run(self) -> None:
        try:
            result = self._work()
        except Exception as exc:  # noqa: BLE001 - the panel owns the failure message
            self._signals.finished.emit(self._token, None, exc)
        else:
            self._signals.finished.emit(self._token, result, None)


@dataclass(frozen=True)
class _PollResult:
    generation: int
    key: str
    snapshot: ChatSnapshot | None
    error: str = ""


@dataclass(frozen=True)
class _TranscriptResult:
    generation: int
    session_id: str
    items: tuple[TranscriptItem, ...] = ()
    error: str = ""


class PromptEdit(QPlainTextEdit):
    """A prompt box where Ctrl+Enter submits and Enter inserts a newline."""

    submitted = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        control = event.modifiers() & Qt.KeyboardModifier.ControlModifier
        if control and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.submitted.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class _CheckList(QWidget):
    """A compact multiselect list used by the form renderer."""

    def __init__(self, field: FormField, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self._boxes: list[tuple[str, QCheckBox]] = []
        for option in field.options:
            box = QCheckBox(option.label)
            box.setToolTip(option.description)
            box.setChecked(option.value in field.default)
            layout.addWidget(box)
            self._boxes.append((option.value, box))

    def values(self) -> list[str]:
        return [value for value, box in self._boxes if box.isChecked()]


class CockpitPanel(QWidget):
    """The Chat tab. Construct with a control (or None) and the current project/task providers."""

    def __init__(
        self,
        control: Control | None,
        project_provider: Callable[[], Project | None],
        task_provider: Callable[[], Task | None],
        parent: QWidget | None = None,
        error: str = "",
        synchronous: bool = False,
    ) -> None:
        super().__init__(parent)
        self.control = control
        self._project_provider = project_provider
        self._task_provider = task_provider
        self._role = "worker"
        self._session: ChatSession | None = None
        self._agents: dict[str, Agent] = {}
        self._models: list[Model] = []
        self._catalog_asked = ""
        self._catalog_directory = ""
        self._listed = ""
        self._forms: tuple[AskForm, ...] = ()
        self._busy = False
        self._pending_send = ""
        self._context_key = ""
        self._poll_generation = 0
        self._token = 0
        self._jobs: dict[int, str] = {}
        self._synchronous = synchronous
        self._signals = _JobSignals()
        self._signals.finished.connect(self._on_job_finished)
        self._timer = QTimer(self)
        self._timer.setInterval(POLL_MS)
        self._timer.timeout.connect(self._poll_now)
        self._build()
        if control is None:
            self._disable(error or "Chat control is off: no local OpenCode service.")
        else:
            self.refresh_context()
            self._set_controls_enabled()

    # ------------------------------------------------------------------ construction

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        top.addWidget(QLabel("Role"))
        self.role_box = QComboBox()
        self.role_box.addItem("Worker", "worker")
        self.role_box.addItem("Designer", "designer")
        self.role_box.currentIndexChanged.connect(self._on_role_changed)
        top.addWidget(self.role_box)
        top.addWidget(QLabel("Model"))
        self.model_box = QComboBox()
        self.model_box.setMinimumWidth(250)
        self.model_box.addItem("Agent default")
        self.model_box.currentIndexChanged.connect(self._on_model_changed)
        top.addWidget(self.model_box, 1)
        self.connect_button = QPushButton("Start / resume")
        self.connect_button.setToolTip(
            "Find the existing chat for this project and role, or create one if none exists."
        )
        self.connect_button.clicked.connect(lambda _checked=False: self._connect())
        top.addWidget(self.connect_button)
        self.refresh_button = QPushButton("Refresh status")
        self.refresh_button.setToolTip(
            "Re-read the session, whether it is running, and the agent's pending question."
        )
        self.refresh_button.clicked.connect(self._poll_now)
        top.addWidget(self.refresh_button)
        layout.addLayout(top)

        self.state_label = QLabel("No chat yet - Start / resume")
        self.state_label.setObjectName("chatState")
        self.state_label.setTextFormat(Qt.TextFormat.PlainText)
        self.state_label.setWordWrap(True)
        layout.addWidget(self.state_label)
        self.task_label = QLabel("No task selected")
        self.task_label.setObjectName("chatTask")
        self.task_label.setTextFormat(Qt.TextFormat.PlainText)
        self.task_label.setWordWrap(True)
        layout.addWidget(self.task_label)

        self.transcript_title = QLabel("Transcript")
        self.transcript_title.setObjectName("formSection")
        self.transcript_title.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.transcript_title)
        self.transcript = TranscriptPane()
        layout.addWidget(self.transcript, 3)

        self.prompt = PromptEdit()
        self.prompt.setPlaceholderText("Type a message... Ctrl+Enter sends")
        self.prompt.setFixedHeight(80)
        self.prompt.submitted.connect(self._send)
        layout.addWidget(self.prompt)

        buttons = QHBoxLayout()
        self.send_button = QPushButton("Send (Ctrl+Enter)")
        self.send_button.setToolTip("Send the text in the prompt box.")
        self.send_button.clicked.connect(lambda _checked=False: self._send())
        buttons.addWidget(self.send_button)
        self.looks_button = QPushButton("Looks good")
        self.looks_button.setToolTip(
            "Prefill 'looks good'. If you typed more, merge it and send. "
            "The worker records your words; the board never closes the task."
        )
        self.looks_button.clicked.connect(self._looks_good)
        buttons.addWidget(self.looks_button)
        self.open_button = QPushButton("Do the open tasks")
        self.open_button.setToolTip(
            "Prefill 'do the open tasks'. If you typed more, merge it and send."
        )
        self.open_button.clicked.connect(lambda _checked=False: self._compose(OPEN_PROMPT))
        buttons.addWidget(self.open_button)
        self.explain_button = QPushButton("Explain status")
        self.explain_button.setToolTip(
            "Prefill an explanation request. If you typed more, merge it and send."
        )
        self.explain_button.clicked.connect(lambda _checked=False: self._compose(EXPLAIN_PROMPT))
        buttons.addWidget(self.explain_button)
        self.stop_button = QPushButton("Stop")
        self.stop_button.setToolTip("Ask the agent to stop the current run.")
        self.stop_button.clicked.connect(self._stop)
        buttons.addWidget(self.stop_button)
        layout.addLayout(buttons)

        self.hint = QLabel(
            "Looks good only prefills. Type more and the same button merges it, then sends."
        )
        self.hint.setObjectName("chatHint")
        self.hint.setWordWrap(True)
        layout.addWidget(self.hint)
        self.message = QLabel("")
        self.message.setObjectName("chatMessage")
        self.message.setTextFormat(Qt.TextFormat.PlainText)
        self.message.setWordWrap(True)
        self.message.setProperty("kind", MESSAGE_INFO)
        layout.addWidget(self.message)

        self.forms_title = QLabel("The agent is asking")
        self.forms_title.setObjectName("formSection")
        self.forms_title.setTextFormat(Qt.TextFormat.PlainText)
        self.forms_title.setVisible(False)
        layout.addWidget(self.forms_title)
        self.forms_scroll = QScrollArea()
        self.forms_scroll.setWidgetResizable(True)
        self.forms_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.forms_scroll.setMinimumHeight(260)
        self.forms_host = QWidget()
        self.forms_layout = QVBoxLayout(self.forms_host)
        self.forms_scroll.setWidget(self.forms_host)
        self.forms_scroll.setVisible(False)
        layout.addWidget(self.forms_scroll, 2)
        self.setMinimumHeight(520)

    def _disable(self, reason: str) -> None:
        self.state_label.setText(reason)
        self.role_box.setEnabled(False)
        self.model_box.setEnabled(False)
        self.connect_button.setEnabled(False)
        self.refresh_button.setEnabled(False)
        self.prompt.setEnabled(False)
        for button in (
            self.send_button,
            self.looks_button,
            self.open_button,
            self.explain_button,
            self.stop_button,
        ):
            button.setEnabled(False)
        self.forms_title.setVisible(False)
        self.forms_scroll.setVisible(False)

    def _set_controls_enabled(self) -> None:
        live = self.control is not None
        has_session = self._session is not None
        self.role_box.setEnabled(live)
        self.model_box.setEnabled(live and has_session and not self._busy)
        self.connect_button.setEnabled(live and not self._busy)
        self.refresh_button.setEnabled(live and not self._busy)
        self.prompt.setEnabled(live and not self._busy)
        for button in (self.send_button, self.looks_button, self.open_button, self.explain_button):
            button.setEnabled(live and not self._busy)
        self.stop_button.setEnabled(live and has_session and not self._busy)

    # ------------------------------------------------------------------ context and polling

    def refresh_context(self) -> None:
        """Update the task line and reset the session when the project or role changes."""
        if self.control is None:
            return
        task = self._task_provider()
        self.task_label.setText(
            "No task selected"
            if task is None
            else f"Task: {task.id} - {task.title} [{task.status}]"
        )
        directory = self._directory()
        key = f"{directory}\0{self._role}"
        if key != self._context_key:
            self._context_key = key
            self._session = None
            self._forms = ()
            self._clear_forms()
            self.transcript.clear_session()
            self.state_label.setText(f"No {self._role} chat yet - Start / resume")
            self._set_controls_enabled()

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self.refresh_context()
        if self.control is not None:
            self._timer.start()
            self._poll_now()

    def hideEvent(self, event: QHideEvent) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def _directory(self) -> str:
        project = self._project_provider()
        return "" if project is None else str(project.path)

    def _poll_now(self) -> None:
        if self.control is None:
            return
        directory = self._directory()
        if not directory:
            self._message("Select a project first.", error=True)
            return
        role = self._role
        key = f"{directory}\0{role}"
        if key != self._context_key:
            self._context_key = key
            self._session = None
            self.transcript.clear_session()
        session_id = ""
        if (
            self._session is not None
            and self._session.directory == directory
            and self._session.role == role
        ):
            session_id = self._session.id
        self._poll_generation += 1
        generation = self._poll_generation
        client = self.control

        def work() -> _PollResult:
            try:
                snapshot = client.snapshot(directory, role, session_id)
            except Exception as exc:  # noqa: BLE001 - the tab reports, never crashes
                return _PollResult(generation, key, None, _error_text(exc))
            return _PollResult(generation, key, snapshot)

        self._start("poll", work)

    def _apply_poll(self, result: _PollResult) -> None:
        if result.generation != self._poll_generation or result.key != self._context_key:
            return
        if result.error:
            self._message(f"status unavailable: {result.error}", error=True)
            return
        snapshot = result.snapshot
        if snapshot is None:
            return
        self._session = snapshot.session
        if snapshot.session is None:
            self.state_label.setText(f"No {self._role} chat yet - Start / resume")
            self._clear_forms()
            self.transcript.clear_session()
            self._set_controls_enabled()
            return
        self.state_label.setText(self._state_text(snapshot.session, snapshot.running))
        self._forms = snapshot.forms
        self._render_forms(snapshot.forms)
        self._sync_models()
        self._request_transcript(result.generation, snapshot.session.id)
        self._set_controls_enabled()

    def _request_transcript(self, generation: int, session_id: str) -> None:
        client = self.control
        if client is None:
            return

        def work() -> _TranscriptResult:
            try:
                items = client.messages(session_id)
            except Exception as exc:  # noqa: BLE001 - the pane reports, never crashes
                return _TranscriptResult(generation, session_id, (), _error_text(exc))
            return _TranscriptResult(generation, session_id, tuple(items))

        self._start("transcript", work)

    def _apply_transcript(self, result: _TranscriptResult) -> None:
        session = self._session
        if result.generation != self._poll_generation or session is None:
            return
        if result.session_id != session.id:
            return
        if result.error:
            self.transcript.show_note(f"transcript unavailable: {result.error}")
        else:
            self.transcript.show_items(result.items)

    def _state_text(self, session: ChatSession, running: bool) -> str:
        state = "running" if running else "idle"
        parts = [f"session {session.id}", state, session.agent or self._role]
        if session.model:
            parts.append(session.model)
        return "  |  ".join(parts)

    # ------------------------------------------------------------------ jobs

    def _start(self, kind: str, work: Callable[[], object]) -> None:
        self._token += 1
        token = self._token
        self._jobs[token] = kind
        if self._synchronous:
            try:
                result = work()
            except Exception as exc:  # noqa: BLE001 - mirrored by _Job.run
                self._on_job_finished(token, None, exc)
            else:
                self._on_job_finished(token, result, None)
            return
        QThreadPool.globalInstance().start(_Job(token, work, self._signals))

    def _on_job_finished(self, token: int, result: object, error: object) -> None:
        kind = self._jobs.pop(token, "")
        if not kind:
            return
        if kind == "poll":
            if isinstance(result, _PollResult):
                self._apply_poll(result)
            return
        if kind == "connect":
            self._apply_connect(result, error)
            return
        if kind == "catalog":
            self._apply_catalog(result, error)
            return
        if kind == "transcript":
            if isinstance(result, _TranscriptResult):
                self._apply_transcript(result)
            return
        self._busy = False
        if error is not None:
            self._message(f"{kind} failed: {_error_text(error)}", error=True)
            self._set_controls_enabled()
            return
        if kind == "send":
            self.prompt.clear()
            self._message("sent")
        elif kind == "reply":
            self._message("answer sent")
        elif kind == "stop":
            self._message("stop requested")
        elif kind == "agent":
            self._message("agent default restored")
            self._populate_models()
        elif kind == "model":
            self._message("model switched")
        self._set_controls_enabled()
        self._poll_now()

    # ------------------------------------------------------------------ connect and models

    def _connect(self, send_text: str = "") -> None:
        if self.control is None:
            return
        directory = self._directory()
        if not directory:
            self._message("Select a project first.", error=True)
            return
        if self._busy:
            return
        self._pending_send = send_text
        self._busy = True
        self._set_controls_enabled()
        self._message("connecting...")
        client = self.control
        role = self._role

        def work() -> ChatSession:
            return client.ensure_session(directory, role)

        self._start("connect", work)

    def _apply_connect(self, result: object, error: object) -> None:
        self._busy = False
        if error is not None:
            self._message(f"connect failed: {_error_text(error)}", error=True)
            self._set_controls_enabled()
            return
        if not isinstance(result, ChatSession):
            self._message("connect returned no session", error=True)
            self._set_controls_enabled()
            return
        self._session = result
        self.state_label.setText(self._state_text(result, False))
        self._message(f"connected to {result.id}")
        self._sync_models()
        pending = self._pending_send
        self._pending_send = ""
        if pending:
            self._send(pending)
        else:
            self._poll_now()
        self._set_controls_enabled()

    def _sync_models(self) -> None:
        """Ask for the catalog once per project; repopulate the box only when the role changed."""
        if self.control is None:
            return
        if self._catalog_asked != self._directory():
            self._load_catalog()
        elif self._listed != self._context_key:
            self._populate_models()

    def _load_catalog(self) -> None:
        client = self.control
        directory = self._directory()
        if client is None:
            return
        self._catalog_asked = directory

        def work() -> tuple[str, list[Agent], list[Model]]:
            return directory, client.agents(directory), client.models(directory)

        self._start("catalog", work)

    def _apply_catalog(self, result: object, error: object) -> None:
        if error is not None:
            self._message(f"model list unavailable: {_error_text(error)}", error=True)
            return
        if not isinstance(result, tuple) or len(result) != 3:
            return
        directory, agents, models = result
        if directory != self._directory():
            return
        self._agents = {agent.id: agent for agent in agents if isinstance(agent, Agent)}
        self._models = [model for model in models if isinstance(model, Model)]
        self._catalog_directory = directory
        self._populate_models()

    @staticmethod
    def _model_key(provider: str, model_id: str, variant: str) -> str:
        return f"{provider}|{model_id}|{variant}"

    def _catalog(self) -> tuple[dict[str, Agent], list[Model]]:
        """A catalog counts only for the project it was loaded for; a stale one shows nothing."""
        if self._catalog_directory != self._directory():
            return {}, []
        return self._agents, self._models

    def _populate_models(self) -> None:
        agents, models = self._catalog()
        agent = agents.get(self._role)
        self.model_box.blockSignals(True)
        self.model_box.clear()
        self.model_box.addItem("Agent default")
        agent_key = ""
        if agent is not None and agent.model_ref:
            agent_key = self._model_key(agent.model_provider, agent.model_id, agent.model_variant)
            self.model_box.addItem(f"{agent.model_ref} (agent)", agent_key)
        seen: set[str] = {agent_key} if agent_key else set()
        for model in models:
            key = self._model_key(model.provider_id, model.model_id, "")
            if key in seen:
                continue
            self.model_box.addItem(f"{model.name} ({model.model_id})", key)
            seen.add(key)
        if agent_key:
            index = self.model_box.findData(agent_key)
            if index >= 0:
                self.model_box.setCurrentIndex(index)
        self.model_box.blockSignals(False)
        self._listed = self._context_key

    def _on_role_changed(self, _index: int) -> None:
        role = self.role_box.currentData()
        if isinstance(role, str) and role:
            self._role = role
        self._session = None
        self._context_key = ""
        self.refresh_context()
        self._populate_models()
        if self.isVisible() and self.control is not None:
            self._poll_now()

    def _on_model_changed(self, _index: int) -> None:
        if self.control is None or self._session is None or self._busy:
            return
        data = self.model_box.currentData()
        if not isinstance(data, str) or not data:
            self._switch_agent()
            return
        parts = data.split("|")
        if len(parts) != 3:
            return
        provider, model_id, variant = parts
        if not provider or not model_id:
            self._switch_agent()
            return
        self._busy = True
        self._set_controls_enabled()
        self._message("switching model...")
        session = self._session
        client = self.control
        self._start(
            "model",
            lambda: client.set_model(session.id, provider, model_id, variant),
        )

    def _switch_agent(self) -> None:
        if self.control is None or self._session is None:
            return
        self._busy = True
        self._set_controls_enabled()
        self._message("restoring the agent default...")
        session = self._session
        client = self.control
        self._start("agent", lambda: client.set_agent(session.id, self._role))

    # ------------------------------------------------------------------ prompt actions

    def _send(self, text: str | None = None) -> None:
        if self.control is None:
            return
        content = (text if text is not None else self.prompt.toPlainText()).strip()
        if not content:
            self._message("Type a message first.", error=True)
            return
        if self._session is None:
            self._connect(send_text=content)
            return
        if self._busy:
            return
        self._busy = True
        self._set_controls_enabled()
        self._message("sending...")
        session = self._session
        client = self.control
        self._start("send", lambda: client.send_prompt(session.id, content))

    def _looks_good(self) -> None:
        existing = self.prompt.toPlainText()
        if not existing.strip():
            self.prompt.setPlainText("looks good")
            self.prompt.setFocus()
            self._message("Prefilled. Press Send to deliver it.")
            return
        self._send(merge_looks_good(existing))

    def _compose(self, prefix: str) -> None:
        existing = self.prompt.toPlainText()
        if not existing.strip():
            self.prompt.setPlainText(prefix)
            self.prompt.setFocus()
            self._message("Prefilled. Press Send to deliver it.")
            return
        self._send(merge_prompt(prefix, existing))

    def _stop(self) -> None:
        if self.control is None or self._session is None or self._busy:
            return
        self._busy = True
        self._set_controls_enabled()
        self._message("stopping...")
        session = self._session
        client = self.control
        self._start("stop", lambda: client.interrupt(session.id))

    # ------------------------------------------------------------------ forms

    def _clear_forms(self) -> None:
        while self.forms_layout.count():
            item = self.forms_layout.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _form_button(self, text: str, tooltip: str = "") -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("formOption")
        button.setMinimumHeight(34)
        if tooltip:
            button.setToolTip(tooltip)
        return button

    def _render_forms(self, forms: tuple[AskForm, ...]) -> None:
        self._clear_forms()
        if not forms:
            self.forms_title.setVisible(False)
            self.forms_scroll.setVisible(False)
            return
        self.forms_title.setVisible(True)
        self.forms_scroll.setVisible(True)
        for form in forms:
            card = QWidget(self.forms_host)
            card_layout = QVBoxLayout(card)
            title = QLabel(form.title)
            title.setObjectName("formTitle")
            title.setTextFormat(Qt.TextFormat.PlainText)
            title.setWordWrap(True)
            card_layout.addWidget(title)
            if len(form.fields) == 1:
                self._single_field(card_layout, form, form.fields[0])
            else:
                self._multi_field(card_layout, form)
            self.forms_layout.addWidget(card)
        self.forms_layout.addStretch(1)

    def _field_label(self, layout: QVBoxLayout, field: FormField) -> None:
        label = QLabel(field.title or field.key)
        label.setObjectName("formField")
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        layout.addWidget(label)
        if field.description:
            hint = QLabel(field.description)
            hint.setObjectName("formHint")
            hint.setTextFormat(Qt.TextFormat.PlainText)
            hint.setWordWrap(True)
            layout.addWidget(hint)

    def _single_field(self, layout: QVBoxLayout, form: AskForm, field: FormField) -> None:
        self._field_label(layout, field)
        if field.type == "multiselect":
            checks = _CheckList(field, self.forms_host)
            layout.addWidget(checks)
            answer = self._form_button("Answer")
            answer.clicked.connect(
                lambda _checked=False: self._reply(form, {field.key: checks.values()})
            )
            layout.addWidget(answer)
            return
        if field.options:
            for option in field.options:
                button = self._form_button(option.label, option.description)
                button.clicked.connect(
                    lambda _checked=False, value=option.value: self._reply(form, {field.key: value})
                )
                layout.addWidget(button)
            if field.custom:
                line = QLineEdit()
                line.setPlaceholderText("Or type an answer")
                layout.addWidget(line)
                answer = self._form_button("Answer")
                answer.clicked.connect(
                    lambda _checked=False: self._reply_text(form, field, line.text())
                )
                layout.addWidget(answer)
            return
        if field.type == "boolean":
            row = QHBoxLayout()
            yes = self._form_button("Yes")
            no = self._form_button("No")
            yes.clicked.connect(lambda _checked=False: self._reply(form, {field.key: True}))
            no.clicked.connect(lambda _checked=False: self._reply(form, {field.key: False}))
            row.addWidget(yes)
            row.addWidget(no)
            layout.addLayout(row)
            return
        line = QLineEdit()
        line.setPlaceholderText(field.description or "Type an answer")
        layout.addWidget(line)
        answer = self._form_button("Answer")
        answer.clicked.connect(lambda _checked=False: self._reply_text(form, field, line.text()))
        layout.addWidget(answer)

    def _multi_field(self, layout: QVBoxLayout, form: AskForm) -> None:
        editors: list[tuple[FormField, QWidget, str]] = []
        for field in form.fields:
            self._field_label(layout, field)
            if field.type == "multiselect":
                checks = _CheckList(field, self.forms_host)
                editors.append((field, checks, "checks"))
                layout.addWidget(checks)
            elif field.options:
                combo = QComboBox()
                for option in field.options:
                    combo.addItem(option.label, option.value)
                editors.append((field, combo, "combo"))
                layout.addWidget(combo)
            elif field.type == "boolean":
                combo = QComboBox()
                combo.addItem("Yes", True)
                combo.addItem("No", False)
                editors.append((field, combo, "combo"))
                layout.addWidget(combo)
            else:
                line = QLineEdit()
                editors.append((field, line, "line"))
                layout.addWidget(line)
        answer = self._form_button("Answer")
        answer.clicked.connect(lambda _checked=False: self._reply_multi(form, editors))
        layout.addWidget(answer)

    def _reply_text(self, form: AskForm, field: FormField, text: str) -> None:
        if not text.strip():
            self._message("Type an answer first.", error=True)
            return
        value: Any = text
        if field.type == "integer":
            try:
                value = int(text)
            except ValueError:
                self._message("Enter a whole number.", error=True)
                return
        elif field.type == "number":
            try:
                value = float(text)
            except ValueError:
                self._message("Enter a number.", error=True)
                return
        self._reply(form, {field.key: value})

    def _reply_multi(self, form: AskForm, editors: list[tuple[FormField, QWidget, str]]) -> None:
        answers: dict[str, Any] = {}
        for field, widget, kind in editors:
            if kind == "checks" and isinstance(widget, _CheckList):
                answers[field.key] = widget.values()
            elif kind == "combo" and isinstance(widget, QComboBox):
                answers[field.key] = widget.currentData()
            elif kind == "line" and isinstance(widget, QLineEdit):
                answers[field.key] = widget.text().strip()
        self._reply(form, answers)

    def _reply(self, form: AskForm, answer: dict[str, Any]) -> None:
        if self.control is None or self._session is None or self._busy:
            return
        self._busy = True
        self._set_controls_enabled()
        self._message("sending answer...")
        session = self._session
        client = self.control
        self._start("reply", lambda: client.reply_form(session.id, form.id, answer))

    def _message(self, text: str, error: bool = False) -> None:
        self.message.setText(text)
        kind = MESSAGE_ERROR if error else MESSAGE_INFO
        if self.message.property("kind") != kind:
            self.message.setProperty("kind", kind)
            self.message.style().unpolish(self.message)
            self.message.style().polish(self.message)
