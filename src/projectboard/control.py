"""Local chat control for the OpenCode service.

This module is the board's only outbound surface: it discovers the local OpenCode service, talks
to it over HTTP Basic, and exposes sessions, prompts, forms, agent/model switching and interrupt.
It is deliberately Qt-free, never runs ``aiw``, never writes a project file, and never logs the
service password or a prompt body.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from projectboard.transcript import TranscriptItem, parse_messages

DEFAULT_TIMEOUT = 15.0
SERVICE_FILE_ENV = "OPENCODE_SERVICE_FILE"
META_KEY = "projectboard"
LOOKS_GOOD = "looks good"
OPEN_PROMPT = "do the open tasks"
EXPLAIN_PROMPT = "explain the current state and what is waiting on me"


class ControlError(Exception):
    """A readable failure from the local OpenCode service."""


@dataclass(frozen=True)
class Service:
    """The local service endpoint and its Basic-auth password."""

    url: str
    password: str = field(repr=False)

    @property
    def auth_header(self) -> str:
        """The HTTP Basic header the service expects (username ``opencode``)."""
        token = base64.b64encode(f"opencode:{self.password}".encode()).decode("ascii")
        return f"Basic {token}"


def service_candidates() -> list[Path]:
    """The documented service-file search order, most specific first."""
    candidates: list[Path] = []
    override = os.environ.get(SERVICE_FILE_ENV)
    if override:
        candidates.append(Path(override).expanduser())
    state_home = os.environ.get("XDG_STATE_HOME")
    if state_home:
        candidates.append(Path(state_home) / "opencode" / "service.json")
    candidates.append(Path.home() / ".local" / "state" / "opencode" / "service.json")
    candidates.append(Path.home() / ".config" / "opencode" / "service.json")
    return candidates


def discover_service(candidates: Iterable[Path] | None = None) -> Service:
    """Find a usable service file; raise :class:`ControlError` when none is usable."""
    paths = list(candidates) if candidates is not None else service_candidates()
    for path in paths:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        url = payload.get("url")
        password = payload.get("password")
        if isinstance(url, str) and url and isinstance(password, str) and password:
            return Service(url.rstrip("/"), password)
    raise ControlError(
        "OpenCode service not found; start the desktop app or set "
        f"{SERVICE_FILE_ENV} to its service.json"
    )


def _as_text(value: Any) -> str:
    return "" if value is None else str(value)


def _error_detail(payload: Any) -> str:
    if isinstance(payload, dict):
        for key in ("message", "error", "_tag"):
            value = payload.get(key)
            if value:
                return str(value)[:200]
    return ""


class Transport(Protocol):
    """The one HTTP operation :class:`Control` needs; a fake transport plugs in for tests."""

    def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, str] | None = None,
        body: Any = None,
    ) -> Any: ...


class HttpTransport:
    """Talk to the local OpenCode service with the same Basic auth the CLI uses."""

    def __init__(self, service: Service, timeout: float = DEFAULT_TIMEOUT) -> None:
        self.service = service
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        *,
        query: dict[str, str] | None = None,
        body: Any = None,
    ) -> Any:
        url = self.service.url + path
        if query:
            url = f"{url}?{urllib.parse.urlencode(query)}"
        headers = {
            "Authorization": self.service.auth_header,
            "Accept": "application/json",
        }
        data: bytes | None = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            raise ControlError(self._http_error(method, path, exc)) from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise ControlError(
                f"cannot reach the OpenCode service at {self.service.url}: {exc}"
            ) from None
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise ControlError(f"{method} {path} returned invalid JSON") from None

    @staticmethod
    def _http_error(method: str, path: str, exc: urllib.error.HTTPError) -> str:
        detail = ""
        try:
            raw = exc.read()
        except OSError:
            raw = b""
        if raw:
            try:
                detail = _error_detail(json.loads(raw))
            except json.JSONDecodeError:
                detail = raw.decode("utf-8", "replace")[:200]
        suffix = f": {detail}" if detail else ""
        return f"{method} {path} failed with HTTP {exc.code}{suffix}"


@dataclass(frozen=True)
class ChatSession:
    """One OpenCode chat, with the projectboard role recoverable from its metadata."""

    id: str
    title: str
    agent: str
    directory: str
    updated: float = 0.0
    model: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def role(self) -> str:
        meta = self.metadata.get(META_KEY)
        if isinstance(meta, dict):
            role = meta.get("role")
            if isinstance(role, str) and role:
                return role
        return self.agent


@dataclass(frozen=True)
class Agent:
    """A primary OpenCode agent and its configured model."""

    id: str
    name: str
    model_provider: str = ""
    model_id: str = ""
    model_variant: str = ""
    description: str = ""

    @property
    def model_ref(self) -> str:
        if not self.model_provider or not self.model_id:
            return ""
        ref = f"{self.model_provider}/{self.model_id}"
        if self.model_variant:
            ref += f"#{self.model_variant}"
        return ref


@dataclass(frozen=True)
class Model:
    """One enabled chat model."""

    provider_id: str
    model_id: str
    name: str
    status: str = ""
    enabled: bool = True
    cost_input: float = 0.0
    cost_output: float = 0.0
    variants: tuple[str, ...] = ()

    @property
    def ref(self) -> str:
        return f"{self.provider_id}/{self.model_id}"

    @property
    def is_free(self) -> bool:
        return self.cost_input == 0 and self.cost_output == 0


@dataclass(frozen=True)
class FormOption:
    value: str
    label: str
    description: str = ""


@dataclass(frozen=True)
class FormField:
    key: str
    title: str
    description: str = ""
    type: str = "string"
    options: tuple[FormOption, ...] = ()
    custom: bool = False
    default: tuple[str, ...] = ()


@dataclass(frozen=True)
class AskForm:
    id: str
    session_id: str
    title: str
    fields: tuple[FormField, ...] = ()


@dataclass(frozen=True)
class ChatSnapshot:
    session: ChatSession | None
    running: bool = False
    forms: tuple[AskForm, ...] = ()
    error: str = ""


def _session_from_row(row: dict[str, Any]) -> ChatSession:
    location = row.get("location")
    directory = _as_text(location.get("directory")) if isinstance(location, dict) else ""
    model = row.get("model")
    model_ref = ""
    if isinstance(model, dict):
        provider = _as_text(model.get("providerID"))
        model_id = _as_text(model.get("id"))
        variant = _as_text(model.get("variant"))
        if provider and model_id:
            model_ref = f"{provider}/{model_id}"
            if variant:
                model_ref += f"#{variant}"
    when = row.get("time")
    updated = 0.0
    if isinstance(when, dict):
        value = when.get("updated")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            updated = float(value)
    metadata = row.get("metadata")
    return ChatSession(
        id=_as_text(row.get("id")),
        title=_as_text(row.get("title")),
        agent=_as_text(row.get("agent")),
        directory=directory,
        updated=updated,
        model=model_ref,
        metadata=metadata if isinstance(metadata, dict) else {},
    )


def _agent_from_row(row: dict[str, Any]) -> Agent:
    model = row.get("model")
    provider = model_id = variant = ""
    if isinstance(model, dict):
        provider = _as_text(model.get("providerID"))
        model_id = _as_text(model.get("id"))
        variant = _as_text(model.get("variant"))
    return Agent(
        id=_as_text(row.get("id")),
        name=_as_text(row.get("name")) or _as_text(row.get("id")),
        model_provider=provider,
        model_id=model_id,
        model_variant=variant,
        description=_as_text(row.get("description")),
    )


def _number(value: Any) -> float:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    return 0.0


def _base_cost(raw: Any) -> tuple[float, float]:
    """The base-tier input and output price per 1M tokens (a context tier is not the base)."""
    rows = raw if isinstance(raw, list) else [raw]
    for row in rows:
        if isinstance(row, dict) and "tier" not in row:
            return _number(row.get("input")), _number(row.get("output"))
    return 0.0, 0.0


def _variant_ids(raw: Any) -> tuple[str, ...]:
    if not isinstance(raw, list):
        return ()
    return tuple(
        _as_text(item.get("id")) for item in raw if isinstance(item, dict) and item.get("id")
    )


def _model_from_row(row: dict[str, Any]) -> Model:
    model_id = _as_text(row.get("modelID") or row.get("id"))
    cost_input, cost_output = _base_cost(row.get("cost"))
    return Model(
        provider_id=_as_text(row.get("providerID")),
        model_id=model_id,
        name=_as_text(row.get("name")) or model_id,
        status=_as_text(row.get("status")),
        enabled=bool(row.get("enabled")),
        cost_input=cost_input,
        cost_output=cost_output,
        variants=_variant_ids(row.get("variants")),
    )


def _form_option(row: dict[str, Any]) -> FormOption:
    value = _as_text(row.get("value"))
    return FormOption(
        value=value,
        label=_as_text(row.get("label")) or value,
        description=_as_text(row.get("description")),
    )


def _form_field(row: dict[str, Any]) -> FormField:
    raw_options = row.get("options")
    options = (
        tuple(_form_option(item) for item in raw_options if isinstance(item, dict))
        if isinstance(raw_options, list)
        else ()
    )
    raw_default = row.get("default")
    if isinstance(raw_default, list):
        default = tuple(_as_text(item) for item in raw_default if _as_text(item))
    elif isinstance(raw_default, str) and raw_default:
        default = (raw_default,)
    else:
        default = ()
    return FormField(
        key=_as_text(row.get("key")),
        title=_as_text(row.get("title")) or _as_text(row.get("key")),
        description=_as_text(row.get("description")),
        type=_as_text(row.get("type")) or "string",
        options=options,
        custom=bool(row.get("custom")),
        default=default,
    )


def _form_from_row(row: dict[str, Any]) -> AskForm:
    raw_fields = row.get("fields")
    fields = (
        tuple(_form_field(item) for item in raw_fields if isinstance(item, dict))
        if isinstance(raw_fields, list)
        else ()
    )
    return AskForm(
        id=_as_text(row.get("id")),
        session_id=_as_text(row.get("sessionID")),
        title=_as_text(row.get("title")) or "The agent is asking",
        fields=fields,
    )


def merge_looks_good(existing: str) -> str:
    """Prefill/merge rule: empty stays a prefill; text gets exactly one prefix."""
    text = existing.strip()
    if not text:
        return LOOKS_GOOD
    if text.lower().startswith(LOOKS_GOOD):
        return text
    return f"{LOOKS_GOOD}\n\n{text}"


def merge_prompt(prefix: str, existing: str) -> str:
    """Compose a button prompt with whatever the human already typed."""
    text = existing.strip()
    if not text:
        return prefix
    return f"{prefix}\n\n{text}"


class Control:
    """The typed chat operations the board's cockpit uses."""

    def __init__(self, transport: Transport) -> None:
        self.transport = transport

    @classmethod
    def discover(cls) -> Control:
        return cls(HttpTransport(discover_service()))

    @staticmethod
    def _data(payload: Any) -> Any:
        if isinstance(payload, dict) and "data" in payload:
            return payload["data"]
        return payload

    def sessions(self, limit: int = 100) -> list[ChatSession]:
        payload = self.transport.request(
            "GET", "/api/session", query={"limit": str(limit), "order": "desc"}
        )
        rows = self._data(payload)
        if not isinstance(rows, list):
            return []
        return [_session_from_row(row) for row in rows if isinstance(row, dict)]

    def session(self, session_id: str) -> ChatSession | None:
        payload = self.transport.request("GET", f"/api/session/{session_id}")
        row = self._data(payload)
        return _session_from_row(row) if isinstance(row, dict) else None

    def active(self) -> dict[str, str]:
        payload = self.transport.request("GET", "/api/session/active")
        rows = self._data(payload)
        if not isinstance(rows, dict):
            return {}
        answer: dict[str, str] = {}
        for session_id, info in rows.items():
            if isinstance(info, dict):
                answer[_as_text(session_id)] = _as_text(info.get("type")) or "running"
            elif isinstance(info, str):
                answer[_as_text(session_id)] = info
        return answer

    def agents(self, directory: str) -> list[Agent]:
        payload = self.transport.request(
            "GET", "/api/agent", query={"location[directory]": directory}
        )
        rows = self._data(payload)
        if not isinstance(rows, list):
            return []
        return [
            _agent_from_row(row)
            for row in rows
            if isinstance(row, dict) and row.get("mode") == "primary"
        ]

    def models(self, directory: str) -> list[Model]:
        payload = self.transport.request(
            "GET", "/api/model", query={"location[directory]": directory}
        )
        rows = self._data(payload)
        if not isinstance(rows, list):
            return []
        models = [
            _model_from_row(row)
            for row in rows
            if isinstance(row, dict)
            and bool(row.get("enabled"))
            and row.get("status") != "deprecated"
        ]
        return sorted(models, key=lambda item: (item.provider_id, item.name.lower(), item.model_id))

    def agent_refs(self, directory: str) -> dict[str, str]:
        """Every agent's model reference as the service reports it, subagents included."""
        payload = self.transport.request(
            "GET", "/api/agent", query={"location[directory]": directory}
        )
        rows = self._data(payload)
        if not isinstance(rows, list):
            return {}
        refs: dict[str, str] = {}
        for row in rows:
            if isinstance(row, dict):
                agent = _agent_from_row(row)
                if agent.id and agent.model_ref:
                    refs[agent.id] = agent.model_ref
        return refs

    def reload(self) -> None:
        """Ask the running service to reload its configuration.

        The service rebuilds every loaded location and cancels pending forms, so this is called only
        on an explicit human request, never from a poll or a save.
        """
        self.transport.request("POST", "/api/location/reload")

    def forms(self, session_id: str) -> tuple[AskForm, ...]:
        payload = self.transport.request("GET", f"/api/session/{session_id}/form")
        rows = self._data(payload)
        if not isinstance(rows, list):
            return ()
        return tuple(_form_from_row(row) for row in rows if isinstance(row, dict))

    def messages(self, session_id: str, limit: int = 80) -> list[TranscriptItem]:
        payload = self.transport.request(
            "GET",
            f"/api/session/{session_id}/message",
            query={"order": "desc", "limit": str(limit)},
        )
        rows = self._data(payload)
        if not isinstance(rows, list):
            return []
        return parse_messages(rows)

    def find_session(self, directory: str, role: str) -> ChatSession | None:
        matches = [
            item for item in self.sessions() if item.directory == directory and item.role == role
        ]
        if not matches:
            return None
        return max(matches, key=lambda item: item.updated)

    def ensure_session(self, directory: str, role: str, title: str = "") -> ChatSession:
        found = self.find_session(directory, role)
        if found is not None:
            return found
        name = Path(directory).name or role
        payload = self.transport.request(
            "POST",
            "/api/session",
            body={
                "title": title or f"{name} - {role}",
                "agent": role,
                "location": {"directory": directory},
                "metadata": {META_KEY: {"role": role, "project": name}},
            },
        )
        row = self._data(payload)
        if not isinstance(row, dict):
            raise ControlError("the service did not return a session")
        return _session_from_row(row)

    def send_prompt(self, session_id: str, text: str) -> None:
        if not text.strip():
            raise ControlError("cannot send an empty prompt")
        self.transport.request(
            "POST",
            f"/api/session/{session_id}/prompt",
            body={"text": text, "resume": True},
        )

    def interrupt(self, session_id: str) -> None:
        self.transport.request("POST", f"/api/session/{session_id}/interrupt")

    def reply_form(self, session_id: str, form_id: str, answer: dict[str, Any]) -> None:
        self.transport.request(
            "POST",
            f"/api/session/{session_id}/form/{form_id}/reply",
            body={"answer": answer},
        )

    def set_agent(self, session_id: str, agent: str) -> None:
        self.transport.request("POST", f"/api/session/{session_id}/agent", body={"agent": agent})

    def set_model(
        self,
        session_id: str,
        provider_id: str,
        model_id: str,
        variant: str = "",
    ) -> None:
        model: dict[str, Any] = {"providerID": provider_id, "id": model_id}
        if variant:
            model["variant"] = variant
        self.transport.request("POST", f"/api/session/{session_id}/model", body={"model": model})

    def snapshot(self, directory: str, role: str, session_id: str = "") -> ChatSnapshot:
        """Read the session, running state and pending forms for one cockpit poll."""
        session = self.session(session_id) if session_id else self.find_session(directory, role)
        if session is None:
            return ChatSnapshot(session=None)
        return ChatSnapshot(
            session=session,
            running=self.active().get(session.id) == "running",
            forms=self.forms(session.id),
        )
