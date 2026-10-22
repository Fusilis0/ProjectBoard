"""Read model for ProjectBoard.

Everything here is read-only: it runs the kit's read commands and returns plain data. It never
writes a file, never opens ``TASK.yaml`` or ``config.yaml``, and never re-derives
``next_action`` -- that wording belongs to the kit (DEC-KIT-2).

Dependencies point one way (A2): ``view -> model -> aiw --json``.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# The kit's own reading order (cmd_next), with the terminal states appended. It is a reading
# order for a human, not a priority claim about the work.
PRIORITY: tuple[str, ...] = (
    "in_progress",
    "verifying",
    "in_review",
    "approved",
    "specced",
    "draft",
    "needs_design",
    "blocked",
    "done",
    "abandoned",
)

# Statuses where the next move is the human's, not an agent's (docs/domains/foundation.md).
HUMAN_STATES = frozenset({"specced", "in_review", "blocked", "needs_design"})
AGENT_STATES = frozenset({"approved", "in_progress", "verifying"})

HUMAN_LABEL = "waiting on the human, not an agent"

DEFAULT_TIMEOUT = 20.0


class DiscoveryError(Exception):
    """The root cannot be read as a ProjectBoard root."""


@dataclass(frozen=True)
class Project:
    """One directory that contains ``.agentic/tasks/``."""

    name: str
    path: Path


@dataclass(frozen=True)
class Task:
    """One task, as the kit described it. ``next_action`` is the kit's string, untouched."""

    project: str
    id: str
    status: str
    title: str
    next_action: str
    type: str = ""
    tier: str = ""
    domain: str = ""
    kind: str = ""
    artifact: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    @property
    def waiting_on(self) -> str:
        """Who must act next. Unknown statuses fail toward the human, never toward an agent."""
        if self.status in HUMAN_STATES:
            return "human"
        if self.status in AGENT_STATES:
            return "agent"
        return "nobody"

    @property
    def waiting_label(self) -> str:
        """The words the window shows. `in_review` is the trap this spells out (foundation.md)."""
        if self.status == "in_review":
            return "human (not an agent)"
        return self.waiting_on


@dataclass
class ProjectState:
    """Everything one project contributed, including the reason it contributed nothing."""

    project: Project
    tasks: list[Task] = field(default_factory=list)
    warning: str = ""


def discover(root: str | Path) -> list[Project]:
    """Return every ``<root>/*/.agentic/tasks/`` project, sorted by name.

    ``config.yaml`` is never opened, not even as an existence probe (foundation.md).
    """
    base = Path(root).expanduser()
    if not base.is_dir():
        raise DiscoveryError(f"{base} is not a directory")
    try:
        entries = sorted(base.iterdir(), key=lambda p: p.name.lower())
    except OSError as exc:
        raise DiscoveryError(f"cannot read {base}: {exc}") from exc
    return [
        Project(entry.name, entry) for entry in entries if (entry / ".agentic" / "tasks").is_dir()
    ]


def aiw_command() -> list[str]:
    """Resolve the kit CLI: ``AIW_KIT`` (kit root) first, then ``aiw`` on ``PATH`` (Q3)."""
    kit = os.environ.get("AIW_KIT")
    if kit:
        return [sys.executable, str(Path(kit).expanduser() / "tools" / "aiw.py")]
    if os.name == "nt":
        return ["cmd", "/c", "aiw"]
    return ["aiw"]


def _as_text(value: Any) -> str:
    return "" if value is None else str(value)


def _task_from_row(project: Project, row: Any) -> Task:
    if not isinstance(row, dict):
        raise TypeError(f"expected an object, got {type(row).__name__}")
    task_id = _as_text(row.get("id"))
    return Task(
        project=project.name,
        id=task_id,
        status=_as_text(row.get("status")),
        title=_as_text(row.get("title")),
        next_action=_as_text(row.get("next_action")),
        type=_as_text(row.get("type")),
        tier=_as_text(row.get("tier")),
        domain=_as_text(row.get("domain")),
        kind=_as_text(row.get("kind")),
        artifact=_as_text(row.get("artifact")),
    )


def load_project(
    project: Project, aiw_cmd: Iterable[str] | None = None, timeout: float = DEFAULT_TIMEOUT
) -> ProjectState:
    """Run ``aiw list --all --json`` in one project. Failures become a warning, not a crash."""
    command = [*(aiw_cmd if aiw_cmd is not None else aiw_command()), "list", "--all", "--json"]
    try:
        completed = subprocess.run(
            command,
            cwd=project.path,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return ProjectState(project, warning=f"could not run aiw: {exc}")
    if completed.returncode != 0:
        lines = (completed.stderr or completed.stdout).strip().splitlines()
        tail = lines[-1] if lines else "no output"
        return ProjectState(project, warning=f"aiw exited {completed.returncode}: {tail}")
    try:
        payload = json.loads(completed.stdout)
        rows = payload["tasks"]
        if not isinstance(rows, list):
            raise TypeError("tasks is not a list")
        tasks = [_task_from_row(project, row) for row in rows]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        return ProjectState(project, warning=f"aiw returned unexpected JSON: {exc}")
    return ProjectState(project, tasks=tasks)


def load_all(
    root: str | Path, aiw_cmd: Iterable[str] | None = None, timeout: float = DEFAULT_TIMEOUT
) -> list[ProjectState]:
    """Discover the root, then load every project; one broken project never hides the rest."""
    return [load_project(project, aiw_cmd, timeout) for project in discover(root)]


def group_by_status(tasks: Iterable[Task]) -> dict[str, list[Task]]:
    """Group tasks in the kit's order, omitting empty groups (criterion 5)."""
    buckets: dict[str, list[Task]] = {status: [] for status in PRIORITY}
    for task in tasks:
        buckets.setdefault(task.status, []).append(task)
    ordered = dict(buckets)
    return {
        status: sorted(rows, key=lambda t: (t.project.lower(), t.id))
        for status, rows in ordered.items()
        if rows
    }


def waiting_on_me(tasks: Iterable[Task]) -> list[Task]:
    """Exactly the tasks whose next move is the human's, ordered for an inbox (criterion 6)."""
    inbox = [task for task in tasks if task.status in HUMAN_STATES]
    return sorted(inbox, key=lambda t: (PRIORITY.index(t.status), t.project.lower(), t.id))


def load_detail(
    project: Project,
    task_id: str,
    aiw_cmd: Iterable[str] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """``aiw show <ID> --json`` for the detail pane; ``{}`` when the kit cannot answer."""
    command = [
        *(aiw_cmd if aiw_cmd is not None else aiw_command()),
        "show",
        task_id,
        "--json",
    ]
    try:
        completed = subprocess.run(
            command,
            cwd=project.path,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if completed.returncode != 0:
            return {}
        payload = json.loads(completed.stdout)
        task = payload["task"]
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, KeyError, TypeError):
        return {}
    return task if isinstance(task, dict) else {}


class Board:
    """The window's single data source: refresh once, then read from memory."""

    def __init__(self, root: str | Path, aiw_cmd: Iterable[str] | None = None) -> None:
        self.root = Path(root).expanduser()
        self.aiw_cmd = list(aiw_cmd) if aiw_cmd is not None else None
        self.states: list[ProjectState] = []
        self._detail_cache: dict[tuple[str, str], dict[str, Any]] = {}
        self._detail_generation = 0

    def refresh(self) -> None:
        """Re-read every project; this is what invalidates the detail memo (FOUNDATION-05)."""
        states = load_all(self.root, self.aiw_cmd)
        self.states = states
        self._detail_cache.clear()
        self._detail_generation += 1

    @property
    def tasks(self) -> list[Task]:
        return [task for state in self.states for task in state.tasks]

    def project_for(self, task: Task) -> Project:
        for state in self.states:
            if state.project.name == task.project:
                return state.project
        raise KeyError(task.project)

    def detail(self, task: Task) -> dict[str, Any]:
        """``aiw show <ID> --json`` for one task.

        Memoized per ``(project, task id)`` until :meth:`refresh`, so re-selecting a task costs
        nothing; failures are not memoized and are retried on the next call. ``detail`` is called
        from a worker thread, so a load that began before a refresh must not store its result: the
        generation checked after the load is what keeps ``refresh`` the only invalidation point.
        Callers must treat the returned dict as read-only.
        """
        key = (task.project, task.id)
        cached = self._detail_cache.get(key)
        if cached is not None:
            return cached
        generation = self._detail_generation
        data = load_detail(self.project_for(task), task.id, self.aiw_cmd)
        if data and generation == self._detail_generation:
            self._detail_cache[key] = data
        return data
