"""Read and safely change the six agents' model strings in the project's OpenCode config.

Qt-free and offline. The only write this module makes is one ``model`` string per agent inside
``.opencode/opencode.jsonc``, and only when the file parses before and after the change. Comments
and every other byte are kept, line endings included (PROJECT_RULES S6, DECISIONS 2026-11-30).
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

AGENT_ROLES = ("worker", "designer", "verifier", "technical-designer", "scout", "scribe")
CONFIG_PARTS = (".opencode", "opencode.jsonc")


class ConfigError(Exception):
    """A readable reason the config was not read or not changed."""


def config_path(project_root: Path) -> Path:
    return project_root.joinpath(*CONFIG_PARTS)


def strip_jsonc(text: str) -> str:
    """Remove ``//`` and ``/* */`` comments outside strings; what is left is plain JSON text."""
    out: list[str] = []
    index, size, in_string = 0, len(text), False
    while index < size:
        char = text[index]
        if in_string:
            out.append(char)
            if char == "\\" and index + 1 < size:
                out.append(text[index + 1])
                index += 2
                continue
            in_string = char != '"'
            index += 1
        elif char == '"':
            in_string = True
            out.append(char)
            index += 1
        elif text.startswith("//", index):
            end = text.find("\n", index)
            index = size if end < 0 else end
        elif text.startswith("/*", index):
            end = text.find("*/", index + 2)
            if end < 0:
                raise ConfigError("the config has an unterminated /* comment")
            index = end + 2
        else:
            out.append(char)
            index += 1
    return "".join(out)


def parse_config(text: str) -> dict[str, Any]:
    try:
        data = json.loads(strip_jsonc(text))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"the config is not valid JSON (line {exc.lineno})") from None
    if not isinstance(data, dict) or not isinstance(data.get("agents"), dict):
        raise ConfigError("the config has no agents block")
    return data


def agent_models(text: str) -> dict[str, str]:
    agents: dict[str, Any] = parse_config(text)["agents"]
    models: dict[str, str] = {}
    for role in AGENT_ROLES:
        entry = agents.get(role)
        model = entry.get("model") if isinstance(entry, dict) else None
        if isinstance(model, str):
            models[role] = model
    return models


def _set_one(text: str, role: str, model_ref: str) -> str:
    pattern = re.compile('("' + re.escape(role) + r'"\s*:\s*\{\s*"model"\s*:\s*")([^"]*)(")')
    if len(pattern.findall(text)) != 1:
        raise ConfigError(f"the config has no single model line for {role}")
    return pattern.sub(lambda match: match.group(1) + model_ref + match.group(3), text, count=1)


def apply_models(text: str, changes: Mapping[str, str]) -> str:
    """Return ``text`` with each changed role's model string replaced, or refuse."""
    before = agent_models(text)
    unknown = [role for role in changes if role not in AGENT_ROLES]
    if unknown:
        raise ConfigError(f"unknown agent: {unknown[0]}")
    updated = text
    for role, model_ref in changes.items():
        updated = _set_one(updated, role, model_ref)
    if agent_models(updated) != {**before, **changes}:
        raise ConfigError("the change did not validate; the config was not written")
    return updated


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError:
        raise ConfigError("the config could not be read") from None


def _replace_atomically(path: Path, data: bytes) -> None:
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".opencode-", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
        os.replace(temporary, path)
    except OSError:
        Path(temporary).unlink(missing_ok=True)
        raise ConfigError("the config could not be written") from None


def save_models(path: Path, changes: Mapping[str, str]) -> str:
    """Apply ``changes`` to the file on disk, validated and written atomically; return the text."""
    if path.parts[-2:] != CONFIG_PARTS:
        raise ConfigError("only the project's .opencode/opencode.jsonc can be changed here")
    if not path.is_file():
        raise ConfigError("this project has no .opencode/opencode.jsonc")
    original = _read(path)
    try:
        text = original.decode("utf-8")
    except UnicodeDecodeError:
        raise ConfigError("the config is not UTF-8; it was not written") from None
    updated = apply_models(text, changes)
    if _read(path) != original:
        raise ConfigError("the config changed while you were choosing; reopen the dialog")
    data = updated.encode("utf-8")
    _replace_atomically(path, data)
    return updated


def live_mismatch(saved: Mapping[str, str], live: Mapping[str, str]) -> list[str]:
    """The roles whose saved model the running service does not report, in ``AGENT_ROLES`` order."""
    return [role for role in AGENT_ROLES if saved.get(role) != live.get(role)]
