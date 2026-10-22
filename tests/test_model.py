"""Tests for the read model (FOUNDATION-03 criteria 3-6 and 11; FOUNDATION-04 refresh).

Every project is built in ``tmp_path`` and every kit answer comes from a fake ``aiw`` script,
so nothing here touches a real project, the network or the clock (T2, D5).
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path

import pytest

from projectboard import model

# The fake kit: one process, several behaviours, chosen by environment variable so a test never
# needs a real kit. It answers `list` and `show` the way DEC-KIT-2 does. `FAKE_AIW_CALLS` names a
# file that receives one line per invocation (the subcommand), so a test can count real calls.
FAKE_AIW = """\
import os
import sys
import time

mode = os.environ.get("FAKE_AIW_MODE_" + os.path.basename(os.getcwd()),
                      os.environ.get("FAKE_AIW_MODE", "ok"))
log = os.environ.get("FAKE_AIW_CALLS")
if log:
    with open(log, "a", encoding="utf-8") as handle:
        handle.write((sys.argv[1] if len(sys.argv) > 1 else "") + "\\n")
if mode == "bad_exit":
    print("boom", file=sys.stderr)
    raise SystemExit(3)
if mode == "slow":
    time.sleep(5)
if mode == "bad_json":
    print("not json")
    raise SystemExit(0)
if mode == "show_bad_exit" and len(sys.argv) > 1 and sys.argv[1] == "show":
    print("show failed", file=sys.stderr)
    raise SystemExit(2)
if len(sys.argv) > 1 and sys.argv[1] == "show":
    print(os.environ.get("FAKE_AIW_SHOW", "{}"))
else:
    print(os.environ.get("FAKE_AIW_LIST", '{"tasks": []}'))
"""


@pytest.fixture
def fake_aiw(tmp_path: Path) -> list[str]:
    script = tmp_path / "fake_aiw.py"
    script.write_text(FAKE_AIW, encoding="utf-8")
    return [sys.executable, str(script)]


def make_project(root: Path, name: str, with_tasks: bool = True) -> Path:
    path = root / name
    path.mkdir(parents=True)
    if with_tasks:
        (path / ".agentic" / "tasks").mkdir(parents=True)
    return path


def row(task_id: str, status: str, action: str = "do it") -> dict[str, str]:
    return {
        "id": task_id,
        "status": status,
        "title": f"title of {task_id}",
        "next_action": action,
        "type": "task",
        "tier": "T1",
        "domain": "foundation",
        "kind": "task",
        "artifact": "infra",
    }


def test_discover_finds_only_projects_sorted(tmp_path: Path) -> None:
    make_project(tmp_path, "zeta")
    make_project(tmp_path, "alpha")
    make_project(tmp_path, "not-a-project", with_tasks=False)
    (tmp_path / "loose-file.txt").write_text("x", encoding="utf-8")

    found = model.discover(tmp_path)

    assert [project.name for project in found] == ["alpha", "zeta"]
    assert all(project.path.is_dir() for project in found)


def test_discover_missing_root_names_the_path(tmp_path: Path) -> None:
    missing = tmp_path / "nope"

    with pytest.raises(model.DiscoveryError) as caught:
        model.discover(missing)

    assert str(missing) in str(caught.value)


def test_load_project_parses_the_kit_json(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    project = model.Project("alpha", make_project(tmp_path, "alpha"))
    payload = {"tasks": [row("T-2", "in_review", "aiw accept T-2"), row("T-1", "done")]}
    monkeypatch.setenv("FAKE_AIW_LIST", json.dumps(payload))

    state = model.load_project(project, fake_aiw)

    assert state.warning == ""
    assert [task.id for task in state.tasks] == ["T-2", "T-1"]
    assert state.tasks[0].project == "alpha"
    assert state.tasks[0].next_action == "aiw accept T-2"
    assert state.tasks[0].tier == "T1"


def test_load_project_reports_bad_exit_as_a_warning(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    project = model.Project("alpha", make_project(tmp_path, "alpha"))
    monkeypatch.setenv("FAKE_AIW_MODE", "bad_exit")

    state = model.load_project(project, fake_aiw)

    assert state.tasks == []
    assert "exited 3" in state.warning
    assert "boom" in state.warning


def test_load_project_reports_bad_json_as_a_warning(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    project = model.Project("alpha", make_project(tmp_path, "alpha"))
    monkeypatch.setenv("FAKE_AIW_MODE", "bad_json")

    state = model.load_project(project, fake_aiw)

    assert state.tasks == []
    assert "unexpected JSON" in state.warning


def test_load_project_reports_a_timeout_as_a_warning(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    project = model.Project("alpha", make_project(tmp_path, "alpha"))
    monkeypatch.setenv("FAKE_AIW_MODE", "slow")

    state = model.load_project(project, fake_aiw, timeout=0.2)

    assert state.tasks == []
    assert "could not run aiw" in state.warning


def test_one_broken_project_does_not_hide_the_other(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    make_project(tmp_path, "good")
    make_project(tmp_path, "broken")
    monkeypatch.setenv("FAKE_AIW_LIST", '{"tasks": [{"id": "T-1", "status": "draft"}]}')
    monkeypatch.setenv("FAKE_AIW_MODE_broken", "bad_exit")

    states = model.load_all(tmp_path, fake_aiw)

    by_name = {state.project.name: state for state in states}
    assert [task.id for task in by_name["good"].tasks] == ["T-1"]
    assert by_name["good"].warning == ""
    assert by_name["broken"].tasks == []
    assert "exited 3" in by_name["broken"].warning


def test_group_by_status_uses_the_kit_order_and_omits_empty() -> None:
    tasks = [
        model.Task("p", "T-1", "done", "done one", ""),
        model.Task("p", "T-2", "in_review", "review one", "accept"),
        model.Task("p", "T-3", "in_progress", "running", "verify"),
        model.Task("p", "T-4", "in_review", "review two", "accept"),
    ]

    groups = model.group_by_status(tasks)

    assert list(groups) == ["in_progress", "in_review", "done"]
    assert [task.id for task in groups["in_review"]] == ["T-2", "T-4"]


def test_waiting_on_me_is_exactly_the_human_states() -> None:
    tasks = [
        model.Task("alpha", "T-1", "specced", "s", "approve"),
        model.Task("beta", "T-2", "in_review", "r", "accept"),
        model.Task("beta", "T-3", "blocked", "b", "resolve"),
        model.Task("alpha", "T-4", "needs_design", "n", "design"),
        model.Task("alpha", "T-5", "in_progress", "i", "verify"),
        model.Task("beta", "T-6", "done", "d", "nothing"),
    ]

    inbox = model.waiting_on_me(tasks)

    assert [task.id for task in inbox] == ["T-2", "T-1", "T-4", "T-3"]
    assert {task.project for task in inbox} == {"alpha", "beta"}


def test_load_detail_reads_the_kit_show_json(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    project = model.Project("alpha", make_project(tmp_path, "alpha"))
    shown = {
        "task": {
            "id": "T-2",
            "files": ["src/app.py"],
            "tier": "T2",
            "verify_cycles": 2,
            "last_run": {"path": ".agentic/runs/T-2-20261021-000000.log"},
        },
        "next_action": "accept",
    }
    monkeypatch.setenv("FAKE_AIW_SHOW", json.dumps(shown))

    detail = model.load_detail(project, "T-2", fake_aiw)

    assert detail["files"] == ["src/app.py"]
    assert detail["last_run"]["path"] == ".agentic/runs/T-2-20261021-000000.log"

    monkeypatch.setenv("FAKE_AIW_MODE", "bad_exit")
    assert model.load_detail(project, "T-2", fake_aiw) == {}

    monkeypatch.setenv("FAKE_AIW_MODE", "bad_json")
    assert model.load_detail(project, "T-2", fake_aiw) == {}

    monkeypatch.setenv("FAKE_AIW_MODE", "slow")
    assert model.load_detail(project, "T-2", fake_aiw, timeout=0.2) == {}


def test_board_refresh_replaces_states_from_the_kit(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    make_project(tmp_path, "alpha")
    board = model.Board(tmp_path, aiw_cmd=fake_aiw)
    monkeypatch.setenv("FAKE_AIW_LIST", json.dumps({"tasks": [row("T-1", "draft")]}))

    board.refresh()

    assert [task.status for task in board.tasks] == ["draft"]

    monkeypatch.setenv("FAKE_AIW_LIST", json.dumps({"tasks": [row("T-1", "in_review")]}))
    board.refresh()

    assert [task.status for task in board.tasks] == ["in_review"]


def test_board_refresh_keeps_the_last_read_when_the_root_vanishes(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "root"
    make_project(root, "alpha")
    board = model.Board(root, aiw_cmd=fake_aiw)
    monkeypatch.setenv("FAKE_AIW_LIST", json.dumps({"tasks": [row("T-1", "draft")]}))
    board.refresh()
    assert [task.id for task in board.tasks] == ["T-1"]

    root.rename(tmp_path / "gone")

    with pytest.raises(model.DiscoveryError):
        board.refresh()
    assert [task.id for task in board.tasks] == ["T-1"]


# ---------------------------------------------------------------- FOUNDATION-05: detail memo


def calls(log: Path, subcommand: str) -> int:
    """How many times the fake kit was really invoked with ``subcommand``."""
    if not log.exists():
        return 0
    return log.read_text(encoding="utf-8").splitlines().count(subcommand)


def detail_board(
    root: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> tuple[model.Board, model.Task, Path]:
    make_project(root, "alpha")
    log = root / "calls.log"
    monkeypatch.setenv("FAKE_AIW_CALLS", str(log))
    monkeypatch.setenv("FAKE_AIW_LIST", json.dumps({"tasks": [row("T-1", "draft")]}))
    monkeypatch.setenv("FAKE_AIW_SHOW", json.dumps({"task": {"id": "T-1", "files": ["a.py"]}}))
    board = model.Board(root, aiw_cmd=fake_aiw)
    board.refresh()
    return board, board.tasks[0], log


def test_board_detail_is_memoized_until_the_next_refresh(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    board, task, log = detail_board(tmp_path, fake_aiw, monkeypatch)

    assert board.detail(task) == {"id": "T-1", "files": ["a.py"]}
    assert board.detail(task) == {"id": "T-1", "files": ["a.py"]}
    assert calls(log, "show") == 1

    board.refresh()

    assert board.detail(task) == {"id": "T-1", "files": ["a.py"]}
    assert calls(log, "show") == 2


@pytest.mark.parametrize("mode", ["show_bad_exit", "bad_json"])
def test_board_detail_retries_a_failure_instead_of_memoizing_it(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    board, task, log = detail_board(tmp_path, fake_aiw, monkeypatch)
    monkeypatch.setenv("FAKE_AIW_MODE", mode)

    assert board.detail(task) == {}
    assert board.detail(task) == {}

    assert calls(log, "show") == 2


def test_a_load_that_started_before_a_refresh_is_not_memoized(
    tmp_path: Path, fake_aiw: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The worker thread may outlive a refresh; what it read before it must not survive it."""
    board, task, log = detail_board(tmp_path, fake_aiw, monkeypatch)
    entered = threading.Event()
    release = threading.Event()

    def stalling_detail(project: object, task_id: str, aiw_cmd: object = None, **_: object) -> dict:
        entered.set()
        release.wait(timeout=5)
        return {"id": task_id, "stale": True}

    real_detail = model.load_detail
    monkeypatch.setattr(model, "load_detail", stalling_detail)
    answer: list[dict] = []
    worker = threading.Thread(target=lambda: answer.append(board.detail(task)))
    worker.start()
    assert entered.wait(timeout=5)

    board.refresh()
    release.set()
    worker.join(timeout=5)
    monkeypatch.setattr(model, "load_detail", real_detail)

    assert answer == [{"id": "T-1", "stale": True}]
    assert board.detail(task) == {"id": "T-1", "files": ["a.py"]}
    assert calls(log, "show") == 1
