"""Main window: sidebar navigation + animated page stack."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QWidget,
)

from mathematics import create_problems

from .about_page import AboutPage
from .config import APP_NAME_AR, APP_NAME_EN, APP_VERSION
from .dashboard import Dashboard
from .formulas_page import FormulasPage
from .navigation import ABOUT, DASHBOARD, FORMULAS, Sidebar, problem_key
from .problem_view import ProblemView
from .progress import ProgressTracker
from .widgets import app_icon


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME_AR} — {APP_NAME_EN} {APP_VERSION}")
        self.setWindowIcon(app_icon())
        self.setMinimumSize(980, 640)

        self.problems = create_problems()
        self._problems_by_number = {p.number: p for p in self.problems}
        self.progress = ProgressTracker(len(self.problems), self)
        self._pages: dict[str, QWidget] = {}
        self._animation: QPropertyAnimation | None = None

        root = QWidget()
        root.setObjectName("Root")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar(self.problems, self.progress)
        self.sidebar.navigate.connect(self.navigate)
        self.sidebar.exit_requested.connect(self.confirm_exit)
        self.stack = QStackedWidget()
        layout.addWidget(self.sidebar)  # RTL: the sidebar is shown on the right
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        dashboard = Dashboard(self.problems, self.progress)
        dashboard.open_problem.connect(lambda n: self.navigate(problem_key(n)))
        dashboard.open_formulas.connect(lambda: self.navigate(FORMULAS))
        dashboard.open_about.connect(lambda: self.navigate(ABOUT))
        self._register(DASHBOARD, dashboard)

        QShortcut(QKeySequence("Ctrl+Q"), self, activated=self.confirm_exit)
        QShortcut(QKeySequence("Alt+Home"), self, activated=lambda: self.navigate(DASHBOARD))
        self.navigate(DASHBOARD, animate=False)
        self._center_on_screen()

    # ------------------------------------------------------------ pages
    def _register(self, key: str, page: QWidget) -> QWidget:
        self._pages[key] = page
        self.stack.addWidget(page)
        return page

    def _page(self, key: str) -> QWidget:
        """Pages other than the dashboard are created on first use (faster start-up)."""
        if key in self._pages:
            return self._pages[key]
        if key == FORMULAS:
            return self._register(key, FormulasPage())
        if key == ABOUT:
            return self._register(key, AboutPage())
        for number, problem in self._problems_by_number.items():
            if key == problem_key(number):
                view = ProblemView(problem)
                view.back_requested.connect(lambda: self.navigate(DASHBOARD))
                view.completed.connect(self.progress.mark_completed)
                return self._register(key, view)
        raise KeyError(f"Unknown page: {key}")

    def navigate(self, key: str, animate: bool = True) -> None:
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            page = self._page(key)
        finally:
            QGuiApplication.restoreOverrideCursor()
        self.sidebar.set_current(key)
        if self.stack.currentWidget() is page:
            return
        self.stack.setCurrentWidget(page)
        if animate:
            self._fade(page)

    def _fade(self, page: QWidget) -> None:
        if self._animation is not None:
            self._animation.stop()
        effect = QGraphicsOpacityEffect(page)
        page.setGraphicsEffect(effect)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(260)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.finished.connect(lambda: page.setGraphicsEffect(None))
        animation.start()
        self._animation = animation

    # ------------------------------------------------------------- window
    def _center_on_screen(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        width = min(1440, int(area.width() * 0.92))
        height = min(900, int(area.height() * 0.9))
        self.resize(max(width, self.minimumWidth()), max(height, self.minimumHeight()))
        frame = self.frameGeometry()
        frame.moveCenter(area.center())
        self.move(frame.topLeft())

    def confirm_exit(self) -> None:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle("خروج")
        box.setText("هل تريد الخروج من التطبيق؟")
        yes = box.addButton("خروج", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("إلغاء", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is yes:
            QApplication.instance().quit()
