"""The Models dialog: choose each agent's model, see its price, and save it to the project config.

The dialog reads the six agents' models from the project's ``.opencode/opencode.jsonc`` and the
enabled catalog from the local service. It writes only through ``modelconfig.save_models``
(PROJECT_RULES S6). Saving never reloads the service: when the running service reports a different
model, the dialog says so and offers the reload as a separate click.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from projectboard.control import Control, Model
from projectboard.modelconfig import (
    AGENT_ROLES,
    ConfigError,
    agent_models,
    config_path,
    live_mismatch,
    save_models,
)

NOT_SET = "(not set)"
DEFAULT_VARIANT = "(default)"
ERROR_STYLE = "color: #ff6b6b;"


def price_text(model: Model | None) -> str:
    if model is None:
        return ""
    if model.is_free:
        return "free"
    return f"${model.cost_input:.2f} in / ${model.cost_output:.2f} out per 1M"


def _error_text(error: object) -> str:
    if isinstance(error, Exception):
        return str(error)
    return str(error or "unknown error")


class _Done(QObject):
    """Carries one worker result back to the dialog; Qt queues it onto the GUI thread."""

    finished = Signal(str, object, object)


class _Call(QRunnable):
    """One service call off the GUI thread, reported under its kind."""

    def __init__(self, kind: str, work: Callable[[], object], done: _Done) -> None:
        super().__init__()
        self._kind = kind
        self._work = work
        self._done = done

    def run(self) -> None:
        try:
            result = self._work()
        except Exception as exc:  # noqa: BLE001 - the dialog reports the failure
            self._emit(None, exc)
        else:
            self._emit(result, None)

    def _emit(self, result: object, error: object) -> None:
        try:
            self._done.finished.emit(self._kind, result, error)
        except RuntimeError:
            return


class ModelsDialog(QDialog):
    """One row per agent role: model, variant and price; Save writes only the changed roles."""

    def __init__(
        self,
        project_name: str,
        root: Path,
        control: Control | None,
        parent: QWidget | None = None,
        synchronous: bool = False,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Models - {project_name}")
        self.resize(680, 460)
        self.control = control
        self.directory = str(root)
        self.config = config_path(root)
        self._synchronous = synchronous
        self._done = _Done()
        self._done.finished.connect(self._on_done)
        self._models: list[Model] = []
        self._by_ref: dict[str, Model] = {}
        self._saved: dict[str, str] = {}
        self._writable = False
        self._catalog_ready = False
        self._pending_prefix = ""
        self._closed = False
        self._rows: dict[str, tuple[QComboBox, QComboBox, QLabel]] = {}
        self._build()
        self._load_config()
        if control is None:
            self._note("The OpenCode service is off, so the model list is unavailable.", error=True)
        elif self._writable:
            self._start("catalog", lambda: self._fetch(control))
        self._refresh_save()

    # ------------------------------------------------------------------ construction

    def _build(self) -> None:
        layout = QVBoxLayout(self)
        hint = QLabel(
            "Choose the model each agent uses. Prices are per 1M tokens, input / output, "
            "base tier. Save writes only this project's .opencode/opencode.jsonc."
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)
        grid = QGridLayout()
        for column, title in enumerate(("Agent", "Model", "Variant", "Price")):
            grid.addWidget(QLabel(title), 0, column)
        for row, role in enumerate(AGENT_ROLES, start=1):
            model_box = QComboBox()
            variant_box = QComboBox()
            price = QLabel("")
            model_box.currentIndexChanged.connect(lambda _i, r=role: self._on_model(r))
            variant_box.currentIndexChanged.connect(lambda _i: self._refresh_save())
            grid.addWidget(QLabel(role), row, 0)
            grid.addWidget(model_box, row, 1)
            grid.addWidget(variant_box, row, 2)
            grid.addWidget(price, row, 3)
            self._rows[role] = (model_box, variant_box, price)
        layout.addLayout(grid)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        self.reload_button = QPushButton("Reload service config")
        self.reload_button.setToolTip(
            "Reloads the running OpenCode service; this cancels pending questions."
        )
        self.reload_button.clicked.connect(self._reload)
        self.reload_button.setVisible(False)
        buttons.addWidget(self.reload_button)
        buttons.addStretch(1)
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self._save)
        buttons.addWidget(self.save_button)
        close = QPushButton("Close")
        close.clicked.connect(self.close)
        buttons.addWidget(close)
        layout.addLayout(buttons)

    def _load_config(self) -> None:
        if not self.config.is_file():
            self._note(
                "This project has no .opencode/opencode.jsonc, so there is nothing to change."
            )
            return
        try:
            text = self.config.read_text(encoding="utf-8")
            self._saved = agent_models(text)
        except (OSError, UnicodeDecodeError, ConfigError) as exc:
            self._note(f"The config could not be read: {_error_text(exc)}", error=True)
            return
        self._writable = True
        for role in AGENT_ROLES:
            self._rows[role][0].setEnabled(False)
            self._rows[role][1].setEnabled(False)

    # ------------------------------------------------------------------ catalog and rows

    def _fetch(self, client: Control) -> tuple[list[Model], dict[str, str]]:
        return client.models(self.directory), client.agent_refs(self.directory)

    def _apply_catalog(self, result: object) -> None:
        if not isinstance(result, tuple) or len(result) != 2:
            return
        models, refs = result
        self._models = [model for model in models if isinstance(model, Model)]
        self._by_ref = {model.ref: model for model in self._models}
        self._catalog_ready = True
        for role in AGENT_ROLES:
            self._rows[role][0].setEnabled(True)
            self._rows[role][1].setEnabled(True)
            self._populate_role(role)
        self._apply_live(refs)

    def _populate_role(self, role: str) -> None:
        model_box, _variant_box, _price = self._rows[role]
        current = self._saved.get(role, "")
        base = current.partition("#")[0]
        model_box.blockSignals(True)
        model_box.clear()
        if not current:
            model_box.addItem(NOT_SET, "")
        for model in self._models:
            model_box.addItem(f"{model.name} ({model.model_id}) - {price_text(model)}", model.ref)
        if base and model_box.findData(base) < 0:
            model_box.addItem(f"{base} (not in catalog)", base)
        model_box.setCurrentIndex(max(model_box.findData(base), 0))
        model_box.blockSignals(False)
        self._fill_variants(role, current.partition("#")[2])

    def _fill_variants(self, role: str, variant: str) -> None:
        model_box, variant_box, price = self._rows[role]
        model = self._by_ref.get(str(model_box.currentData()))
        variant_box.blockSignals(True)
        variant_box.clear()
        variant_box.addItem(DEFAULT_VARIANT, "")
        for item in model.variants if model is not None else ():
            variant_box.addItem(item, item)
        if variant and variant_box.findData(variant) < 0:
            variant_box.addItem(f"{variant} (not in catalog)", variant)
        variant_box.setCurrentIndex(max(variant_box.findData(variant), 0))
        variant_box.blockSignals(False)
        price.setText(price_text(model))

    def _on_model(self, role: str) -> None:
        self._fill_variants(role, "")
        self._refresh_save()

    def _chosen(self, role: str) -> str:
        model_box, variant_box, _price = self._rows[role]
        base = str(model_box.currentData() or "")
        variant = str(variant_box.currentData() or "")
        if not base:
            return ""
        return f"{base}#{variant}" if variant else base

    def _changes(self) -> dict[str, str]:
        changes: dict[str, str] = {}
        for role in AGENT_ROLES:
            chosen = self._chosen(role)
            if chosen and chosen != self._saved.get(role, ""):
                changes[role] = chosen
        return changes

    def _refresh_save(self) -> None:
        self.save_button.setEnabled(
            self._writable and self._catalog_ready and bool(self._changes())
        )

    # ------------------------------------------------------------------ save and reload

    def _save(self) -> None:
        changes = self._changes()
        if not changes:
            return
        try:
            text = save_models(self.config, changes)
        except ConfigError as exc:
            self._note(str(exc), error=True)
            return
        self._saved = agent_models(text)
        self._pending_prefix = f"Saved {len(changes)} change(s) to .opencode/opencode.jsonc. "
        self._refresh_save()
        self._check_live()

    def _check_live(self) -> None:
        client = self.control
        if client is None:
            self._note(
                self._pending_prefix
                + "The OpenCode service is off; the models apply when it starts."
            )
            self._pending_prefix = ""
            return
        self._start("live", lambda: client.agent_refs(self.directory))

    def _reload(self) -> None:
        client = self.control
        if client is None:
            return

        def work() -> dict[str, str]:
            client.reload()
            return client.agent_refs(self.directory)

        self._pending_prefix = "Reloaded the service. "
        self._start("live", work)

    def _apply_live(self, refs: object) -> None:
        if not isinstance(refs, dict):
            return
        live = {str(key): str(value) for key, value in refs.items()}
        mismatch = live_mismatch(self._saved, live)
        self.reload_button.setVisible(bool(mismatch))
        prefix, self._pending_prefix = self._pending_prefix, ""
        if mismatch:
            self._note(
                prefix
                + "The running OpenCode service still reports the old model for: "
                + ", ".join(mismatch)
                + ". Reload its configuration to apply; this cancels pending questions."
            )
        else:
            self._note(prefix + "The running OpenCode service reports the saved models.")

    # ------------------------------------------------------------------ jobs

    def _start(self, kind: str, work: Callable[[], object]) -> None:
        if self._synchronous:
            try:
                result = work()
            except Exception as exc:  # noqa: BLE001 - mirrored by _Call.run
                self._on_done(kind, None, exc)
            else:
                self._on_done(kind, result, None)
            return
        QThreadPool.globalInstance().start(_Call(kind, work, self._done))

    def done(self, result: int) -> None:
        self._closed = True
        super().done(result)

    def closeEvent(self, event: QCloseEvent) -> None:
        self._closed = True
        super().closeEvent(event)

    def _on_done(self, kind: str, result: object, error: object) -> None:
        if self._closed:
            return
        if error is not None:
            if kind == "catalog":
                self._note(f"The model list could not be read: {_error_text(error)}", error=True)
            else:
                prefix, self._pending_prefix = self._pending_prefix, ""
                self._note(
                    f"{prefix}The running service did not answer: {_error_text(error)}", error=True
                )
            return
        if kind == "catalog":
            self._apply_catalog(result)
        else:
            self._apply_live(result)

    def _note(self, text: str, error: bool = False) -> None:
        self.status.setText(text)
        self.status.setStyleSheet(ERROR_STYLE if error else "")
