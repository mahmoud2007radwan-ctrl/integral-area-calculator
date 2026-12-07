"""Tracks which problems the user has completed (solution fully displayed)."""
from __future__ import annotations

from PySide6.QtCore import QObject, Signal


class ProgressTracker(QObject):
    changed = Signal()

    def __init__(self, total: int, parent=None) -> None:
        super().__init__(parent)
        self.total = total
        self._completed: set[int] = set()

    def mark_completed(self, number: int) -> None:
        if number not in self._completed:
            self._completed.add(number)
            self.changed.emit()

    def is_completed(self, number: int) -> bool:
        return number in self._completed

    @property
    def count(self) -> int:
        return len(self._completed)

    @property
    def percent(self) -> int:
        return round(100 * self.count / self.total) if self.total else 0

    def reset(self) -> None:
        if self._completed:
            self._completed.clear()
            self.changed.emit()
