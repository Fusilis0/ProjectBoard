"""Tests for the local OpenCode control client.

Every request goes through a fake transport: no sockets, no real session, no secret. The HTTP
transport's error mapping is tested directly; the real service is exercised by the cockpit task.
"""

from __future__ import annotations

import base64
import io
import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from projectboard import control
from projectboard.transcript import TranscriptItem

SERVICE_PASSWORD = "test-password"
DIRECTORY = "C:\\Projects\\Alpha"


class FakeTransport:
    """Same surface as HttpTransport, with recorded calls and canned answers."""

    def __init__(self, answers: dict[tuple[str, str], Any] | None = None) -> None:
        self.answers = answers or {}
        self.calls: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, str] | None = None,
        body: Any = None,
    ) -> Any:
        self.calls.append({"method": method, "path": path, "query": query, "body": body})
        return self.answers.get((method, path))


def test_discover_service_reads_a_file_and_builds_basic_auth(tmp_path: Path) -> None:
    path = tmp_path / "service.json"
    path.write_text(
        json.dumps({"url": "http://127.0.0.1:9", "password": SERVICE_PASSWORD}),
        encoding="utf-8",
    )

    service = control.discover_service([path])

    assert service.url == "http://127.0.0.1:9"
    expected = base64.b64encode(f"opencode:{SERVICE_PASSWORD}".encode()).decode("ascii")
    assert service.auth_header == f"Basic {expected}"
    assert SERVICE_PASSWORD not in repr(service)


def test_discover_service_skips_unusable_files_and_raises(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text("{not json", encoding="utf-8")
    no_password = tmp_path / "no-password.json"
    no_password.write_text('{"url": "http://127.0.0.1:9"}', encoding="utf-8")

    with pytest.raises(control.ControlError):
        control.discover_service([invalid, no_password])


def test_service_candidates_honour_the_override(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "service.json"
    monkeypatch.setenv(control.SERVICE_FILE_ENV, str(path))

    assert control.service_candidates()[0] == path


def test_sessions_parse_location_role_and_model() -> None:
    payload = {
        "data": [
            {
                "id": "ses_1",
                "title": "Alpha - worker",
                "agent": "worker",
                "location": {"directory": DIRECTORY},
                "time": {"updated": 42},
                "model": {"providerID": "opencode", "id": "deepseek-v4.1-flash-free"},
                "metadata": {"projectboard": {"role": "worker"}},
            }
        ]
    }
    transport = FakeTransport({("GET", "/api/session"): payload})

    sessions = control.Control(transport).sessions()

    assert [item.id for item in sessions] == ["ses_1"]
    assert sessions[0].directory == DIRECTORY
    assert sessions[0].role == "worker"
    assert sessions[0].updated == 42
    assert sessions[0].model == "opencode/deepseek-v4.1-flash-free"


def test_active_parses_the_session_map() -> None:
    payload = {"data": {"ses_1": {"type": "running"}, "ses_2": {"type": "idle"}}}
    transport = FakeTransport({("GET", "/api/session/active"): payload})

    assert control.Control(transport).active() == {"ses_1": "running", "ses_2": "idle"}


def test_agents_keep_primary_agents_and_their_models() -> None:
    payload = {
        "location": {"directory": DIRECTORY},
        "data": [
            {
                "id": "worker",
                "name": "worker",
                "mode": "primary",
                "model": {"providerID": "opencode", "id": "deepseek-v4.1-flash-free"},
            },
            {"id": "hidden", "name": "hidden", "mode": "subagent"},
        ],
    }
    transport = FakeTransport({("GET", "/api/agent"): payload})

    agents = control.Control(transport).agents(DIRECTORY)

    assert [item.id for item in agents] == ["worker"]
    assert agents[0].model_ref == "opencode/deepseek-v4.1-flash-free"


def test_models_keep_enabled_non_deprecated_models() -> None:
    payload = {
        "data": [
            {
                "id": "beam-free",
                "modelID": "beam-free",
                "providerID": "opencode",
                "name": "Beam Free",
                "status": "active",
                "enabled": True,
            },
            {
                "id": "old",
                "modelID": "old",
                "providerID": "opencode",
                "name": "Old",
                "status": "deprecated",
                "enabled": True,
            },
            {
                "id": "off",
                "modelID": "off",
                "providerID": "opencode",
                "name": "Off",
                "status": "active",
                "enabled": False,
            },
        ]
    }
    transport = FakeTransport({("GET", "/api/model"): payload})

    models = control.Control(transport).models(DIRECTORY)

    assert [item.model_id for item in models] == ["beam-free"]
    assert models[0].ref == "opencode/beam-free"


def test_forms_parse_the_real_question_shape() -> None:
    payload = {
        "data": [
            {
                "id": "frm_1",
                "sessionID": "ses_1",
                "title": "Questions",
                "fields": [
                    {
                        "key": "q0",
                        "title": "Color",
                        "description": "Red or Blue?",
                        "type": "string",
                        "options": [
                            {"value": "Red", "label": "Red", "description": "Choose red."},
                            {"value": "Blue", "label": "Blue", "description": "Choose blue."},
                        ],
                        "custom": True,
                    }
                ],
            }
        ]
    }
    transport = FakeTransport({("GET", "/api/session/ses_1/form"): payload})

    forms = control.Control(transport).forms("ses_1")

    assert len(forms) == 1
    field = forms[0].fields[0]
    assert field.key == "q0"
    assert field.type == "string"
    assert field.custom is True
    assert [option.value for option in field.options] == ["Red", "Blue"]
    assert field.options[0].description == "Choose red."


def test_ensure_session_reuses_a_matching_chat_without_posting() -> None:
    payload = {
        "data": [
            {
                "id": "ses_1",
                "agent": "worker",
                "location": {"directory": DIRECTORY},
                "time": {"updated": 5},
                "metadata": {"projectboard": {"role": "worker"}},
            }
        ]
    }
    transport = FakeTransport({("GET", "/api/session"): payload})

    session = control.Control(transport).ensure_session(DIRECTORY, "worker")

    assert session.id == "ses_1"
    assert [call["method"] for call in transport.calls] == ["GET"]


def test_ensure_session_creates_with_location_and_metadata() -> None:
    created = {
        "data": {
            "id": "ses_new",
            "agent": "designer",
            "location": {"directory": DIRECTORY},
            "metadata": {"projectboard": {"role": "designer", "project": "Alpha"}},
        }
    }
    transport = FakeTransport(
        {
            ("GET", "/api/session"): {"data": []},
            ("POST", "/api/session"): created,
        }
    )

    session = control.Control(transport).ensure_session(DIRECTORY, "designer")

    assert session.id == "ses_new"
    assert transport.calls[-1]["method"] == "POST"
    assert transport.calls[-1]["body"] == {
        "title": "Alpha - designer",
        "agent": "designer",
        "location": {"directory": DIRECTORY},
        "metadata": {"projectboard": {"role": "designer", "project": "Alpha"}},
    }


def test_prompt_interrupt_form_reply_agent_and_model_bodies() -> None:
    transport = FakeTransport()
    client = control.Control(transport)

    client.send_prompt("ses_1", "do the open tasks")
    client.interrupt("ses_1")
    client.reply_form("ses_1", "frm_1", {"q0": "Red"})
    client.set_agent("ses_1", "designer")
    client.set_model("ses_1", "opencode", "beam-free", "high")

    assert transport.calls == [
        {
            "method": "POST",
            "path": "/api/session/ses_1/prompt",
            "query": None,
            "body": {"text": "do the open tasks", "resume": True},
        },
        {
            "method": "POST",
            "path": "/api/session/ses_1/interrupt",
            "query": None,
            "body": None,
        },
        {
            "method": "POST",
            "path": "/api/session/ses_1/form/frm_1/reply",
            "query": None,
            "body": {"answer": {"q0": "Red"}},
        },
        {
            "method": "POST",
            "path": "/api/session/ses_1/agent",
            "query": None,
            "body": {"agent": "designer"},
        },
        {
            "method": "POST",
            "path": "/api/session/ses_1/model",
            "query": None,
            "body": {"model": {"providerID": "opencode", "id": "beam-free", "variant": "high"}},
        },
    ]


def test_send_prompt_refuses_an_empty_text() -> None:
    with pytest.raises(control.ControlError):
        control.Control(FakeTransport()).send_prompt("ses_1", "   ")


@pytest.mark.parametrize(
    ("existing", "expected"),
    [
        ("", "looks good"),
        ("fix the header", "looks good\n\nfix the header"),
        ("looks good but fix the header", "looks good but fix the header"),
        ("  Looks good  ", "Looks good"),
    ],
)
def test_merge_looks_good(existing: str, expected: str) -> None:
    assert control.merge_looks_good(existing) == expected


def test_merge_prompt_keeps_the_human_text_after_the_prefix() -> None:
    assert control.merge_prompt(control.OPEN_PROMPT, "") == "do the open tasks"
    assert control.merge_prompt(control.OPEN_PROMPT, "start with docs") == (
        "do the open tasks\n\nstart with docs"
    )


def test_http_error_names_the_status_and_keeps_the_password_out() -> None:
    error = urllib.error.HTTPError(
        "http://127.0.0.1:9/api/info",
        401,
        "Unauthorized",
        {},
        io.BytesIO(b'{"message":"bad token"}'),
    )

    message = control.HttpTransport._http_error("GET", "/api/info", error)

    assert "401" in message
    assert "bad token" in message
    assert SERVICE_PASSWORD not in message


def test_http_transport_maps_a_network_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: Any, **kwargs: Any) -> Any:
        raise urllib.error.URLError("down")

    monkeypatch.setattr(urllib.request, "urlopen", fail)
    transport = control.HttpTransport(control.Service("http://127.0.0.1:9", SERVICE_PASSWORD))

    with pytest.raises(control.ControlError) as caught:
        transport.request("GET", "/api/info")

    assert "cannot reach" in str(caught.value)
    assert SERVICE_PASSWORD not in str(caught.value)


def test_agent_refs_include_subagents_and_skip_rows_without_a_model() -> None:
    payload = {
        "data": [
            {
                "id": "worker",
                "mode": "primary",
                "model": {"providerID": "opencode", "id": "claude-haiku-5-5"},
            },
            {
                "id": "verifier",
                "mode": "subagent",
                "model": {"providerID": "opencode", "id": "gpt-6-luna"},
            },
            {"id": "nomodel", "mode": "subagent"},
        ]
    }
    transport = FakeTransport({("GET", "/api/agent"): payload})

    refs = control.Control(transport).agent_refs(DIRECTORY)

    assert refs == {"worker": "opencode/claude-haiku-5-5", "verifier": "opencode/gpt-6-luna"}
    assert transport.calls[0]["query"] == {"location[directory]": DIRECTORY}


def test_reload_posts_to_the_location_reload_endpoint() -> None:
    transport = FakeTransport()

    control.Control(transport).reload()

    assert transport.calls == [
        {"method": "POST", "path": "/api/location/reload", "query": None, "body": None}
    ]


def test_models_read_the_base_price_and_the_variants() -> None:
    payload = {
        "data": [
            {
                "id": "claude-haiku-5-5",
                "modelID": "claude-haiku-5-5",
                "providerID": "opencode",
                "name": "Claude Haiku 5.5",
                "status": "active",
                "enabled": True,
                "cost": [
                    {"input": 0.1, "output": 0.5, "cache": {"read": 0.01, "write": 0.125}},
                    {"tier": {"type": "context", "size": 100000}, "input": 0.5, "output": 2.5},
                ],
                "variants": [{"id": "none"}, {"id": "high"}],
            },
            {
                "id": "flint-40b-free",
                "modelID": "flint-40b-free",
                "providerID": "opencode",
                "name": "Flint 40B Free",
                "status": "active",
                "enabled": True,
                "cost": {"input": 0, "output": 0, "cache": {"read": 0, "write": 0}},
            },
        ]
    }
    transport = FakeTransport({("GET", "/api/model"): payload})

    models = {item.model_id: item for item in control.Control(transport).models(DIRECTORY)}

    haiku = models["claude-haiku-5-5"]
    assert (haiku.cost_input, haiku.cost_output) == (0.1, 0.5)
    assert haiku.variants == ("none", "high")
    assert haiku.is_free is False
    assert models["flint-40b-free"].is_free is True


class FailingTransport:
    """A transport whose every call fails the way a service error does."""

    def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, str] | None = None,
        body: Any = None,
    ) -> Any:
        raise control.ControlError(f"{method} {path} failed with HTTP 404")


def test_messages_request_the_newest_first_page_and_return_it_oldest_first() -> None:
    payload = {
        "data": [
            {"type": "user", "text": "fix it"},
            {"type": "assistant", "content": [{"type": "text", "text": "On it."}]},
        ],
        "cursor": {"previous": None, "next": None},
    }
    transport = FakeTransport({("GET", "/api/session/ses_1/message"): payload})

    items = control.Control(transport).messages("ses_1")

    assert transport.calls == [
        {
            "method": "GET",
            "path": "/api/session/ses_1/message",
            "query": {"order": "desc", "limit": "80"},
            "body": None,
        }
    ]
    assert items == [TranscriptItem("agent", "On it."), TranscriptItem("user", "fix it")]


def test_messages_give_an_empty_list_for_an_empty_payload() -> None:
    assert control.Control(FakeTransport()).messages("ses_1") == []


def test_messages_propagate_a_service_error() -> None:
    with pytest.raises(control.ControlError):
        control.Control(FailingTransport()).messages("ses_1")


def test_control_module_has_no_qt_import() -> None:
    source = Path(control.__file__).read_text(encoding="utf-8")

    assert "PySide6" not in source
    assert "PyQt" not in source


def test_snapshot_reads_session_running_state_and_forms() -> None:
    transport = FakeTransport(
        {
            ("GET", "/api/session/ses_1"): {
                "data": {
                    "id": "ses_1",
                    "agent": "worker",
                    "location": {"directory": DIRECTORY},
                }
            },
            ("GET", "/api/session/active"): {"data": {"ses_1": {"type": "running"}}},
            ("GET", "/api/session/ses_1/form"): {"data": []},
        }
    )

    snapshot = control.Control(transport).snapshot(DIRECTORY, "worker", "ses_1")

    assert snapshot.session is not None
    assert snapshot.session.id == "ses_1"
    assert snapshot.running is True
    assert snapshot.forms == ()


def test_snapshot_without_a_session_does_not_poll_further() -> None:
    transport = FakeTransport({("GET", "/api/session"): {"data": []}})

    snapshot = control.Control(transport).snapshot(DIRECTORY, "worker")

    assert snapshot.session is None
    assert [call["path"] for call in transport.calls] == ["/api/session"]
