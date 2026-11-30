"""Entry point: ``python -m projectboard --root <ROOT>``.

The root is supplied at run time -- never hardcoded (Q3, D2) -- and nothing here writes.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from projectboard.control import Control, ControlError
from projectboard.model import Board, DiscoveryError


def build_parser() -> argparse.ArgumentParser:
    """The CLI: one option, the root to scan."""
    parser = argparse.ArgumentParser(
        prog="projectboard",
        description=(
            "Desktop board over the agentic workflow state of local projects, read-only over "
            "project state, with a local OpenCode chat client."
        ),
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=os.environ.get("PROJECTBOARD_ROOT"),
        help="directory whose immediate children are projects (or set PROJECTBOARD_ROOT)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse the root, load the board, show the window. Returns the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.root is None:
        parser.error("--root (or PROJECTBOARD_ROOT) is required")
    board = Board(args.root)
    try:
        board.refresh()
    except DiscoveryError as exc:
        print(f"projectboard: {exc}", file=sys.stderr)
        return 2

    control: Control | None = None
    control_error = ""
    try:
        control = Control.discover()
    except ControlError as exc:
        control_error = str(exc)

    from PySide6.QtWidgets import QApplication

    from projectboard.app import MainWindow

    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv[:1])
    window = MainWindow(
        board,
        refresh=False,
        control=control,
        control_error=control_error,
    )
    window.show()
    return int(app.exec())


if __name__ == "__main__":
    raise SystemExit(main())
