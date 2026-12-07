"""Global error handling: unexpected exceptions are logged and shown politely."""
from __future__ import annotations

import datetime
import os
import sys
import tempfile
import traceback
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from .config import ORGANIZATION


def log_directory() -> Path:
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    path = Path(base) / ORGANIZATION
    path.mkdir(parents=True, exist_ok=True)
    return path


def log_exception(exc_type, exc_value, exc_tb) -> Path | None:
    try:
        path = log_directory() / "error.log"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"\n=== {datetime.datetime.now():%Y-%m-%d %H:%M:%S} ===\n")
            handle.writelines(traceback.format_exception(exc_type, exc_value, exc_tb))
        return path
    except OSError:
        return None


def show_error(parent, title: str, message: str, details: str = "") -> None:
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Critical)
    box.setWindowTitle(title)
    box.setText(message)
    if details:
        box.setDetailedText(details)
    box.exec()


def install_exception_hook() -> None:
    """Show unexpected errors in a dialog instead of silently closing the EXE."""

    def hook(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        path = log_exception(exc_type, exc_value, exc_tb)
        details = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        if QApplication.instance() is not None:
            note = f"\nتم حفظ تفاصيل الخطأ في:\n{path}" if path else ""
            show_error(
                QApplication.activeWindow(),
                "خطأ غير متوقع",
                f"حدث خطأ غير متوقع، ويمكنك متابعة استخدام التطبيق.\n{exc_value}{note}",
                details,
            )
        else:
            sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = hook
