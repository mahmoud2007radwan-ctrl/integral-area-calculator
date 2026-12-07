"""Navigation sidebar (appears on the right because the interface is RTL)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QProgressBar, QPushButton, QVBoxLayout

from .config import APP_NAME_AR, APP_NAME_EN
from .progress import ProgressTracker
from .widgets import LogoWidget, button, label

DASHBOARD = "dashboard"
FORMULAS = "formulas"
ABOUT = "about"


def problem_key(number: int) -> str:
    return f"problem{number}"


class Sidebar(QFrame):
    """Emits ``navigate(key)`` when a page is chosen and ``exit_requested`` for the exit button."""

    navigate = Signal(str)
    exit_requested = Signal()

    def __init__(self, problems, progress: ProgressTracker, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(272)
        self._progress = progress
        self._buttons: dict[str, QPushButton] = {}
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 20, 14, 16)
        layout.setSpacing(4)

        header = QHBoxLayout()
        header.setSpacing(12)
        header.addWidget(LogoWidget(46))
        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(label(APP_NAME_AR, "AppName"))
        names.addWidget(label(APP_NAME_EN, "AppTagline", wrap=False))
        header.addLayout(names, 1)
        layout.addLayout(header)
        layout.addSpacing(18)

        layout.addWidget(label("القائمة الرئيسية", "SidebarSection"))
        self._add_nav(layout, DASHBOARD, "⌂   لوحة التحكم")
        layout.addWidget(label("المسائل", "SidebarSection"))
        for problem in problems:
            self._add_nav(layout, problem_key(problem.number), f"{problem.number}   {problem.short_title}")
        layout.addWidget(label("المراجع", "SidebarSection"))
        self._add_nav(layout, FORMULAS, "∑   مرجع القوانين")
        self._add_nav(layout, ABOUT, "ⓘ   عن المشروع")
        layout.addStretch(1)

        progress_box = QFrame()
        progress_box.setObjectName("Card")
        box_layout = QVBoxLayout(progress_box)
        box_layout.setContentsMargins(14, 12, 14, 14)
        box_layout.setSpacing(8)
        self._progress_label = label("", "Body", wrap=False)
        box_layout.addWidget(self._progress_label)
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, progress.total)
        self._progress_bar.setTextVisible(False)
        box_layout.addWidget(self._progress_bar)
        layout.addWidget(progress_box)
        layout.addSpacing(10)

        exit_button = button("✕   خروج من التطبيق", "danger")
        exit_button.clicked.connect(self.exit_requested)
        layout.addWidget(exit_button)

        progress.changed.connect(self._update_progress)
        self._update_progress()

    def _add_nav(self, layout: QVBoxLayout, key: str, text: str) -> None:
        nav = QPushButton(text)
        nav.setObjectName("NavButton")
        nav.setCheckable(True)
        nav.setCursor(Qt.CursorShape.PointingHandCursor)
        nav.clicked.connect(lambda _=False, k=key: self.navigate.emit(k))
        self._group.addButton(nav)
        self._buttons[key] = nav
        layout.addWidget(nav)

    def set_current(self, key: str) -> None:
        if key in self._buttons:
            self._buttons[key].setChecked(True)

    def _update_progress(self) -> None:
        self._progress_label.setText(f"التقدّم: {self._progress.count} من {self._progress.total} مسائل مكتملة")
        self._progress_bar.setValue(self._progress.count)

