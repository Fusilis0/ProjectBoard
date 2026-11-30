"""Tests for the project model config reader and writer.

Every file here is synthetic and lives in ``tmp_path``; the real ``.opencode/opencode.jsonc`` is
never opened. The text uses CRLF line endings, like the real file, so byte preservation is checked.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from projectboard import modelconfig
from projectboard.modelconfig import (
    AGENT_ROLES,
    ConfigError,
    agent_models,
    apply_models,
    live_mismatch,
    parse_config,
    save_models,
    strip_jsonc,
)

SAMPLE = "\r\n".join(
    [
        "{",
        '  // a comment with "quotes" and https://example.test in it',
        '  "$schema": "https://opencode.ai/config.json",',
        '  "permissions": [',
        '    { "action": "external_directory", "resource": "*", "effect": "deny" }',
        "  ],",
        "  /* a block comment */",
        '  "agents": {',
        "    // worker comment",
        '    "worker": { "model": "opencode/deepseek-v4.1-flash-free" },',
        '    "designer": { "model": "opencode/beam-free#high" },',
        '    "technical-designer": { "model": "opencode/big-pickle" },',
        '    "verifier": { "model": "opencode/beam-free#high" },',
        '    "scout": { "model": "opencode/mimo-v2.6-flash-free" },',
        '    "scribe": { "model": "opencode/flint-40b-free" }',
        "  }",
        "}",
        "",
    ]
)


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def test_strip_jsonc_keeps_slashes_inside_strings_and_drops_comments() -> None:
    data = json.loads(strip_jsonc(SAMPLE))

    assert data["$schema"] == "https://opencode.ai/config.json"
    assert data["agents"]["worker"]["model"] == "opencode/deepseek-v4.1-flash-free"


def test_an_unterminated_block_comment_is_refused() -> None:
    with pytest.raises(ConfigError):
        strip_jsonc("{ /* never closed ")


def test_agent_models_reads_each_role() -> None:
    assert agent_models(SAMPLE) == {
        "worker": "opencode/deepseek-v4.1-flash-free",
        "designer": "opencode/beam-free#high",
        "technical-designer": "opencode/big-pickle",
        "verifier": "opencode/beam-free#high",
        "scout": "opencode/mimo-v2.6-flash-free",
        "scribe": "opencode/flint-40b-free",
    }


def test_agent_models_omits_an_absent_role() -> None:
    text = SAMPLE.replace(',\r\n    "scribe": { "model": "opencode/flint-40b-free" }', "")

    assert "scribe" not in agent_models(text)
    assert len(agent_models(text)) == 5


def test_a_config_without_an_agents_block_is_refused() -> None:
    with pytest.raises(ConfigError, match="no agents block"):
        parse_config('{ "permissions": [] }')


def test_apply_models_changes_one_role_and_keeps_every_other_byte() -> None:
    updated = apply_models(SAMPLE, {"verifier": "opencode/gpt-6-luna"})

    expected = SAMPLE.replace(
        '"verifier": { "model": "opencode/beam-free#high" }',
        '"verifier": { "model": "opencode/gpt-6-luna" }',
    )
    assert updated == expected
    assert agent_models(updated)["worker"] == "opencode/deepseek-v4.1-flash-free"


def test_apply_models_refuses_a_role_that_appears_twice() -> None:
    doubled = SAMPLE.replace(
        '    "scout":',
        '    "worker": { "model": "opencode/other" },\r\n    "scout":',
    )

    with pytest.raises(ConfigError, match="no single model line"):
        apply_models(doubled, {"worker": "opencode/claude-haiku-5-5"})


def test_apply_models_refuses_an_unknown_role() -> None:
    with pytest.raises(ConfigError, match="unknown agent"):
        apply_models(SAMPLE, {"planner": "opencode/x"})


def test_apply_models_refuses_text_that_is_not_json() -> None:
    with pytest.raises(ConfigError, match="not valid JSON"):
        apply_models("{not json", {"worker": "opencode/x"})


def test_save_models_writes_only_the_target_file_and_keeps_crlf(tmp_path: Path) -> None:
    path = _write(tmp_path / ".opencode" / "opencode.jsonc", SAMPLE)

    save_models(path, {"scribe": "opencode/flint-40b-free-2"})

    data = path.read_bytes()
    assert b'"scribe": { "model": "opencode/flint-40b-free-2" }' in data
    assert b"\r\n" in data
    assert sorted(item.name for item in path.parent.iterdir()) == ["opencode.jsonc"]


def test_save_models_refuses_when_the_file_changed_in_between(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _write(tmp_path / ".opencode" / "opencode.jsonc", SAMPLE)
    real_apply = modelconfig.apply_models

    def racing(text: str, changes: dict[str, str]) -> str:
        path.write_bytes(path.read_bytes() + b"\r\n")
        return real_apply(text, changes)

    monkeypatch.setattr(modelconfig, "apply_models", racing)

    with pytest.raises(ConfigError, match="changed while you were choosing"):
        save_models(path, {"scribe": "opencode/x"})
    assert path.read_bytes().endswith(b"\r\n") and b'"opencode/x"' not in path.read_bytes()


def test_save_models_refuses_any_file_other_than_the_project_config(tmp_path: Path) -> None:
    other = _write(tmp_path / "elsewhere" / "opencode.jsonc", SAMPLE)
    before = other.read_bytes()

    with pytest.raises(ConfigError, match="only the project's .opencode/opencode.jsonc"):
        save_models(other, {"worker": "opencode/x"})
    assert other.read_bytes() == before


def test_save_models_on_a_missing_file_raises_and_creates_nothing(tmp_path: Path) -> None:
    path = tmp_path / ".opencode" / "opencode.jsonc"

    with pytest.raises(ConfigError, match="no .opencode/opencode.jsonc"):
        save_models(path, {"worker": "opencode/x"})
    assert not path.exists()


def test_save_models_refuses_a_file_that_is_not_utf8(tmp_path: Path) -> None:
    path = tmp_path / ".opencode" / "opencode.jsonc"
    path.parent.mkdir(parents=True)
    path.write_bytes(b'{ "agents": { "worker": { "model": "\xff" } } }')

    with pytest.raises(ConfigError, match="not UTF-8"):
        save_models(path, {"worker": "opencode/x"})


def test_live_mismatch_lists_the_roles_that_differ_in_role_order() -> None:
    saved = {"worker": "a", "designer": "b", "verifier": "c"}
    live = {"worker": "a", "designer": "other"}

    assert live_mismatch(saved, live) == ["designer", "verifier"]
    assert live_mismatch(saved, {**live, "designer": "b", "verifier": "c"}) == []
    assert AGENT_ROLES[0] == "worker"


def test_the_module_imports_no_qt_no_network_and_never_names_agentic() -> None:
    source = Path(modelconfig.__file__).read_text(encoding="utf-8")

    assert "PySide6" not in source
    assert "urllib" not in source
    assert ".agentic" not in source
