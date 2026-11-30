"""Offscreen tests for the Models dialog.

No service is contacted: ``FakeControl`` answers the three calls the dialog makes, the jobs run
inline (``synchronous=True``), and every config file is synthetic and lives in ``tmp_path``.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication, QComboBox  # noqa: E402

from projectboard.control import ControlError, Model  # noqa: E402
from projectboard.models_dialog import ModelsDialog  # noqa: E402

CONFIG = "\r\n".join(
    [
        "{",
        "  // project config",
        '  "agents": {',
        '    "worker": { "model": "opencode/claude-haiku-5-5" },',
        '    "designer": { "model": "opencode/claude-haiku-5-5#high" },',
        '    "verifier": { "model": "opencode/gpt-6-luna" },',
        '    "technical-designer": { "model": "opencode/muse-ember-1.0" },',
        '    "scout": { "model": "opencode/mimo-v2.6-flash-free" },',
        '    "scribe": { "model": "opencode/flint-40b-free" }',
        "  }",
        "}",
        "",
    ]
)

LIVE = {
    "worker": "opencode/claude-haiku-5-5",
    "designer": "opencode/claude-haiku-5-5#high",
    "verifier": "opencode/gpt-6-luna",
    "technical-designer": "opencode/muse-ember-1.0",
    "scout": "opencode/mimo-v2.6-flash-free",
    "scribe": "opencode/flint-40b-free",
}

MODELS = [
    Model(
        provider_id="opencode",
        model_id="claude-haiku-5-5",
        name="Claude Haiku 5.5",
        status="active",
        enabled=True,
        cost_input=0.1,
        cost_output=0.5,
        variants=("none", "high"),
    ),
    Model(
        provider_id="opencode",
        model_id="gpt-6-luna",
        name="GPT-6 Luna",
        status="active",
        enabled=True,
        cost_input=0.1,
        cost_output=0.5,
    ),
    Model(
        provider_id="opencode",
        model_id="flint-40b-free",
        name="Flint 40B Free",
        status="active",
        enabled=True,
    ),
]


class FakeControl:
    """The three service calls the dialog makes, with canned answers and a recorded reload."""

    def __init__(self) -> None:
        self.catalog: list[Model] = list(MODELS)
        self.live: dict[str, str] = dict(LIVE)
        self.fail_models = False
        self.reloads = 0
        self.reload_sets: dict[str, str] | None = None

    def models(self, directory: str) -> list[Model]:
        if self.fail_models:
            raise ControlError("service busy")
        return list(self.catalog)

    def agent_refs(self, directory: str) -> dict[str, str]:
        return dict(self.live)

    def reload(self) -> None:
        self.reloads += 1
        if self.reload_sets is not None:
            self.live = dict(self.reload_sets)


@pytest.fixture(scope="module")
def app() -> QApplication:
    instance = QApplication.instance()
    return instance if instance is not None else QApplication([])


@pytest.fixture(autouse=True)
def _cleanup_widgets(app: QApplication) -> Iterator[None]:
    yield
    for widget in QApplication.topLevelWidgets():
        widget.close()
        widget.deleteLater()
    app.processEvents()


@pytest.fixture
def root(tmp_path: Path) -> Path:
    config = tmp_path / ".opencode" / "opencode.jsonc"
    config.parent.mkdir()
    config.write_bytes(CONFIG.encode("utf-8"))
    return tmp_path


@pytest.fixture
def control() -> FakeControl:
    return FakeControl()


def _open(root: Path, control: FakeControl | None) -> ModelsDialog:
    client: Any = control
    return ModelsDialog("ProjectBoard", root, client, synchronous=True)


def _model_box(dialog: ModelsDialog, role: str) -> QComboBox:
    return dialog._rows[role][0]


def _variant_box(dialog: ModelsDialog, role: str) -> QComboBox:
    return dialog._rows[role][1]


def _config_bytes(root: Path) -> bytes:
    return (root / ".opencode" / "opencode.jsonc").read_bytes()


def test_the_list_shows_free_and_paid_models_with_their_prices(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, control)

    items = [
        _model_box(dialog, "worker").itemText(i)
        for i in range(_model_box(dialog, "worker").count())
    ]

    assert "Claude Haiku 5.5 (claude-haiku-5-5) - $0.10 in / $0.50 out per 1M" in items
    assert "Flint 40B Free (flint-40b-free) - free" in items
    dialog.close()


def test_the_current_choices_come_from_the_file(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, control)

    assert _model_box(dialog, "designer").currentData() == "opencode/claude-haiku-5-5"
    assert _variant_box(dialog, "designer").currentData() == "high"
    assert _variant_box(dialog, "worker").currentData() == ""
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_changing_one_role_saves_only_that_role(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, control)
    index = _model_box(dialog, "designer").findData("opencode/gpt-6-luna")
    _model_box(dialog, "designer").setCurrentIndex(index)
    assert dialog.save_button.isEnabled() is True

    dialog.save_button.click()

    data = _config_bytes(root)
    assert b'"designer": { "model": "opencode/gpt-6-luna" }' in data
    assert b'"worker": { "model": "opencode/claude-haiku-5-5" }' in data
    assert b"\r\n" in data
    assert "still reports the old model for: designer" in dialog.status.text()
    dialog.close()


def test_a_service_on_the_old_model_offers_a_reload_that_then_matches(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    control.reload_sets = {**LIVE, "designer": "opencode/gpt-6-luna"}
    dialog = _open(root, control)
    _model_box(dialog, "designer").setCurrentIndex(
        _model_box(dialog, "designer").findData("opencode/gpt-6-luna")
    )
    dialog.save_button.click()
    assert dialog.reload_button.isHidden() is False

    dialog.reload_button.click()

    assert control.reloads == 1
    assert "reports the saved models" in dialog.status.text()
    assert dialog.reload_button.isHidden() is True
    dialog.close()


def test_a_service_that_already_matches_offers_no_reload(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, control)

    assert "reports the saved models" in dialog.status.text()
    assert dialog.reload_button.isHidden() is True
    dialog.close()


def test_the_service_off_says_so_and_disables_save(app: QApplication, root: Path) -> None:
    dialog = _open(root, None)

    assert "service is off" in dialog.status.text()
    assert dialog.save_button.isEnabled() is False
    assert _model_box(dialog, "worker").count() == 0
    dialog.close()


def test_no_config_file_says_so_and_disables_save(
    app: QApplication, tmp_path: Path, control: FakeControl
) -> None:
    dialog = _open(tmp_path, control)

    assert "has no .opencode/opencode.jsonc" in dialog.status.text()
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_an_unreadable_model_list_disables_save(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    control.fail_models = True

    dialog = _open(root, control)

    assert "model list could not be read: service busy" in dialog.status.text()
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_an_unreadable_config_says_so_and_disables_save(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    (root / ".opencode" / "opencode.jsonc").write_bytes(b"\xff\xfe not utf-8")

    dialog = _open(root, control)

    assert "The config could not be read" in dialog.status.text()
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_a_result_that_arrives_after_close_is_dropped(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, None)
    dialog.close()

    dialog._on_done("catalog", (list(MODELS), dict(LIVE)), None)

    assert _model_box(dialog, "worker").count() == 0
    assert dialog.save_button.isEnabled() is False


def test_a_config_made_invalid_after_opening_is_refused_on_save(
    app: QApplication, root: Path, control: FakeControl
) -> None:
    dialog = _open(root, control)
    _model_box(dialog, "designer").setCurrentIndex(
        _model_box(dialog, "designer").findData("opencode/gpt-6-luna")
    )
    (root / ".opencode" / "opencode.jsonc").write_bytes(b"{ not json")

    dialog.save_button.click()

    assert "not valid JSON" in dialog.status.text()
    assert _config_bytes(root) == b"{ not json"
    dialog.close()
