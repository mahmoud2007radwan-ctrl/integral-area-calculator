"""Problem details screen: description and step-by-step solution + interactive graph."""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QLabel,
    QMessageBox,
    QScrollArea,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from mathematics.base_problem import ltr, plain
from mathematics.latex_format import decimal
from resources.styles.theme import Colors

from .error_handling import show_error
from .graph_widget import GraphWidget
from .pdf_exporter import export_solution_pdf
from .widgets import Card, FormulaBox, SectionHeader, badge, button, fade_in, hbox, label

STEP_CARD_NAMES = {"result": "ResultCard", "note": "NoteCard", "check": "CheckCard"}


class StepCard(Card):
    """One explained step of the solution."""

    def __init__(self, index: int, step, parent=None) -> None:
        super().__init__(STEP_CARD_NAMES.get(step.kind, "StepCard"), spacing=10, margins=18, parent=parent)
        number = QLabel("✔" if step.kind == "result" else str(index))
        number.setObjectName("StepNumber")
        number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout_.addLayout(hbox(number, label(step.title, "CardTitle"), spacing=12))
        if step.text:
            self.add(label(step.text, "Body", selectable=True))
        if step.formulas:
            big = step.kind == "result"
            self.add(FormulaBox(step.formulas, size=18 if big else 14.5,
                                color=Colors.TEXT if not big else "#FFFFFF"))


class ProblemView(QWidget):
    back_requested = Signal()
    completed = Signal(int)

    REVEAL_INTERVAL_MS = 120

    def __init__(self, problem, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Page")
        self.problem = problem
        self._step_cards: list[StepCard] = []
        self._pending_steps: list = []
        self._solution_visible = False
        self._reveal_timer = QTimer(self)
        self._reveal_timer.setInterval(self.REVEAL_INTERVAL_MS)
        self._reveal_timer.timeout.connect(self._reveal_next_step)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(14)
        root.addLayout(self._build_header())
        root.addLayout(self._build_toolbar())

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        # RTL layout: the first widget is placed on the RIGHT, so the graph is
        # added first (right section) and the solution second (left section).
        self.splitter.addWidget(self._build_graph_panel())
        self.splitter.addWidget(self._build_solution_panel())
        self.splitter.setStretchFactor(0, 11)
        self.splitter.setStretchFactor(1, 10)
        root.addWidget(self.splitter, 1)
        self._update_buttons()

    # ------------------------------------------------------------- building
    def _build_header(self):
        p = self.problem
        self.result_badge = badge("", "BadgeDone")
        self.result_badge.hide()
        top = hbox(badge(f"المسألة {p.number}"), badge(p.category, "BadgeCyan"), self.result_badge,
                   spacing=8, stretch_at=3)
        layout = QVBoxLayout()
        layout.setSpacing(6)
        layout.addLayout(top)
        layout.addWidget(label(p.title, "PageTitle"))
        return layout

    def _build_toolbar(self):
        self.back_btn = button("→  العودة إلى لوحة التحكم", "ghost")
        self.show_solution_btn = button("عرض الحل", "primary", "عرض الحل التفصيلي خطوة بخطوة")
        self.hide_solution_btn = button("إخفاء الحل", tooltip="إخفاء خطوات الحل")
        self.show_graph_btn = button("عرض الرسم", "primary", "رسم المنحنى وتظليل المساحة")
        self.reset_btn = button("إعادة ضبط", tooltip="إخفاء الحل ومسح الرسم")
        self.export_btn = button("تصدير PDF", tooltip="حفظ الحل والرسم في ملف PDF")

        self.back_btn.clicked.connect(self.back_requested)
        self.show_solution_btn.clicked.connect(self.show_solution)
        self.hide_solution_btn.clicked.connect(self.hide_solution)
        self.show_graph_btn.clicked.connect(self.show_graph)
        self.reset_btn.clicked.connect(self.reset)
        self.export_btn.clicked.connect(self.export_pdf)
        return hbox(self.show_solution_btn, self.hide_solution_btn, self.show_graph_btn, self.reset_btn,
                    self.export_btn, self.back_btn, spacing=8, stretch_at=5)

    def _build_graph_panel(self) -> QWidget:
        panel = Card(spacing=10, margins=16)
        panel.add(label("التمثيل البياني", "SectionTitle"))
        panel.add(label("مرّر عجلة الفأرة للتكبير، واسحب لتحريك الرسم، وانقر مرتين لإعادة ضبط العرض.",
                        "Muted"))
        self.graph = GraphWidget()
        panel.add(self.graph, 1)
        panel.setMinimumWidth(420)
        return panel

    def _build_solution_panel(self) -> QWidget:
        p = self.problem
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setMinimumWidth(400)
        self.solution_scroll = scroll
        content = QWidget()
        content.setObjectName("Page")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(14)

        description = Card()
        description.add(label("وصف المسألة", "SectionTitle"))
        description.add(label(p.statement, "Body", selectable=True))
        description.add(label("المطلوب:", "CardTitle"))
        description.add(label("\n".join(f"• {item}" for item in p.requirements), "Body"))
        layout.addWidget(description)

        given = Card()
        given.add(label("المعطيات وفترة التكامل", "SectionTitle"))
        given.add(FormulaBox(list(p.given_latex) + [rf"x \in {p.interval_latex}"], size=16, color=Colors.ACCENT))
        if p.number == 2:
            given.add(label("حدود التكامل غير معطاة مباشرة، وإنما هي الإحداثيات السينية لنقطتي "
                            "تقاطع المنحنيين ويحسبها المحرّك تلقائياً.", "Muted"))
        layout.addWidget(given)

        self.solution_header = SectionHeader("الحل خطوة بخطوة", "حلّ رمزي دقيق باستخدام SymPy مع تحقّق عددي مستقل")
        layout.addWidget(self.solution_header)

        self.placeholder = Card()
        hint = label("الحل مخفي حالياً. اضغط «عرض الحل» لعرض خطوات الحل بالتفصيل.", "Muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder.add(hint)
        layout.addWidget(self.placeholder)

        self.steps_container = QWidget()
        self.steps_layout = QVBoxLayout(self.steps_container)
        self.steps_layout.setContentsMargins(0, 0, 0, 0)
        self.steps_layout.setSpacing(12)
        self.steps_container.hide()
        layout.addWidget(self.steps_container)
        layout.addStretch(1)
        scroll.setWidget(content)
        return scroll

    # --------------------------------------------------------------- actions
    def _solve(self):
        try:
            return self.problem.solve()
        except Exception as exc:  # noqa: BLE001 - shown to the user, never silently ignored
            show_error(self, "خطأ في الحساب", f"تعذّر حل المسألة:\n{exc}")
            return None

    def show_solution(self) -> None:
        solution = self._solve()
        if solution is None:
            return
        self._solution_visible = True
        self.placeholder.hide()
        self.steps_container.show()
        if not self._step_cards and not self._pending_steps:
            self._pending_steps = list(enumerate(solution.steps, start=1))
            self._reveal_next_step()
            self._reveal_timer.start()
        else:
            fade_in(self.steps_container, 250)
            if not self._pending_steps:
                self.completed.emit(self.problem.number)
        self._show_result_badge(solution)
        self._update_buttons()

    def _reveal_next_step(self) -> None:
        if not self._pending_steps:
            self._reveal_timer.stop()
            self.completed.emit(self.problem.number)
            return
        index, step = self._pending_steps.pop(0)
        card = StepCard(index, step)
        self._step_cards.append(card)
        self.steps_layout.addWidget(card)
        fade_in(card, 420)

    def _show_result_badge(self, solution) -> None:
        total = solution.total_area
        approx = "" if total.is_Integer else f" ≈ {decimal(total)}"
        check = "✔ تم التحقق عددياً" if solution.verified else "⚠ تحقق عددي غير متطابق"
        self.result_badge.setText(f"المساحة {ltr('A = ' + plain(total) + approx)} وحدة مربعة   •   {check}")
        self.result_badge.show()

    def hide_solution(self) -> None:
        self._solution_visible = False
        self.steps_container.hide()
        self.placeholder.show()
        self._update_buttons()

    def show_graph(self) -> None:
        solution = self._solve()
        if solution is None:
            return
        try:
            self.graph.show_graph(self.problem, solution)
        except Exception as exc:  # noqa: BLE001
            show_error(self, "خطأ في الرسم", f"تعذّر رسم المنحنى:\n{exc}")

    def reset(self) -> None:
        """Return the screen to its initial state (solution hidden, graph cleared)."""
        self._reveal_timer.stop()
        self._pending_steps = []
        for card in self._step_cards:
            self.steps_layout.removeWidget(card)
            card.deleteLater()
        self._step_cards = []
        self.hide_solution()
        self.graph.reset()
        self.result_badge.hide()
        self.solution_scroll.verticalScrollBar().setValue(0)

    def export_pdf(self) -> None:
        solution = self._solve()
        if solution is None:
            return
        default_dir = Path.home() / "Documents"
        if not default_dir.is_dir():
            default_dir = Path.home()
        default = str(default_dir / f"Integral_Area_Problem_{self.problem.number}.pdf")
        path, _ = QFileDialog.getSaveFileName(self, "تصدير الحل إلى PDF", default, "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            export_solution_pdf(self.problem, solution, path)
        except Exception as exc:  # noqa: BLE001
            QGuiApplication.restoreOverrideCursor()
            show_error(self, "تعذّر التصدير", f"لم يتم إنشاء ملف PDF:\n{exc}")
            return
        QGuiApplication.restoreOverrideCursor()
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle("تم التصدير")
        box.setText(f"تم حفظ الحل بنجاح في:\n{os.path.normpath(path)}")
        open_btn = box.addButton("فتح الملف", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("إغلاق", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() is open_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    # -------------------------------------------------------------- helpers
    def _update_buttons(self) -> None:
        self.show_solution_btn.setEnabled(not self._solution_visible)
        self.hide_solution_btn.setEnabled(self._solution_visible)

    def resizeEvent(self, event) -> None:
        vertical = self.width() < 1000
        target = Qt.Orientation.Vertical if vertical else Qt.Orientation.Horizontal
        if self.splitter.orientation() != target:
            self.splitter.setOrientation(target)
        super().resizeEvent(event)
