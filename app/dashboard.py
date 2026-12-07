"""Main dashboard: welcome, definite-integration primer, progress and problem cards."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QProgressBar,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from mathematics.base_problem import ltr
from resources.styles.theme import Colors

from .config import APP_NAME_AR, APP_NAME_EN, APP_TAGLINE
from .progress import ProgressTracker
from .widgets import Card, FormulaBox, LogoWidget, SectionHeader, add_shadow, badge, button, hbox, label


class ProblemCard(QFrame):
    """Card summarising one problem; the whole card is clickable."""

    open_requested = Signal(int)

    def __init__(self, problem, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("ProblemCard")
        self.number = problem.number
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(330)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(10)

        self.done_badge = badge("✔ مكتملة", "BadgeDone")
        self.done_badge.hide()
        layout.addLayout(hbox(badge(f"المسألة {problem.number}"), self.done_badge, spacing=8, stretch_at=2))
        layout.addWidget(label(problem.title, "CardTitle"))
        layout.addWidget(label(problem.category, "Muted"))
        layout.addWidget(FormulaBox([problem.card_formula], size=14, color=Colors.ACCENT))
        layout.addWidget(label(problem.card_description, "Body"))
        layout.addStretch(1)
        open_button = button("فتح المسألة  ←", "primary")
        open_button.clicked.connect(lambda: self.open_requested.emit(self.number))
        layout.addWidget(open_button)

        self._shadow = add_shadow(self, blur=24, alpha=90, dy=6)
        self._animation = QPropertyAnimation(self._shadow, b"blurRadius", self)
        self._animation.setDuration(220)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def set_completed(self, completed: bool) -> None:
        self.done_badge.setVisible(completed)

    def _animate_shadow(self, target: float) -> None:
        self._animation.stop()
        self._animation.setStartValue(self._shadow.blurRadius())
        self._animation.setEndValue(target)
        self._animation.start()

    def enterEvent(self, event) -> None:
        self._animate_shadow(48)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._animate_shadow(24)
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(event.position().toPoint()):
            self.open_requested.emit(self.number)
        super().mouseReleaseEvent(event)


class Dashboard(QScrollArea):
    open_problem = Signal(int)
    open_formulas = Signal()
    open_about = Signal()

    def __init__(self, problems, progress: ProgressTracker, parent=None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self._problems = problems
        self._progress = progress

        page = QWidget()
        page.setObjectName("Page")
        self.setWidget(page)
        root = QVBoxLayout(page)
        root.setContentsMargins(32, 28, 32, 32)
        root.setSpacing(22)

        root.addWidget(self._hero())
        root.addLayout(self._primer_row())

        root.addWidget(SectionHeader("المسائل الرياضية", "ثلاث مسائل محلولة بالكامل باستخدام محرّك التكامل الرمزي"))
        self.cards = []
        self._grid = QGridLayout()
        self._grid.setSpacing(18)
        for problem in problems:
            card = ProblemCard(problem)
            card.open_requested.connect(self.open_problem)
            self.cards.append(card)
        self._columns = 0
        self._arrange_cards(3)
        root.addLayout(self._grid)

        root.addWidget(self._about_section())
        root.addStretch(1)

        progress.changed.connect(self._update_progress)
        self._update_progress()

    # ----------------------------------------------------------- sections
    def _hero(self) -> QFrame:
        hero = Card("HeroCard", spacing=14, margins=30)
        top = QHBoxLayout()
        top.setSpacing(20)
        top.addWidget(LogoWidget(84), 0, Qt.AlignmentFlag.AlignTop)
        texts = QVBoxLayout()
        texts.setSpacing(6)
        texts.addWidget(label("مرحباً بك في", "HeroText"))
        texts.addWidget(label(APP_NAME_AR, "HeroTitle"))
        texts.addWidget(label(f"{APP_NAME_EN}  •  {APP_TAGLINE}", "BadgeCyan", wrap=False), 0,
                        Qt.AlignmentFlag.AlignRight)
        top.addLayout(texts, 1)
        hero.layout_.addLayout(top)
        hero.add(label(
            "تطبيق تعليمي تفاعلي يوضّح كيف نحسب المساحات باستخدام التكامل المحدد: من إيجاد نقاط "
            "التقاطع وتحديد المناطق، إلى بناء التكامل وحسابه خطوة بخطوة، مع رسومات بيانية تفاعلية "
            "وتحقّق عددي مستقل من صحة كل نتيجة.", "HeroText"))
        start = button("ابدأ بالمسألة الأولى  ←", "primary")
        start.clicked.connect(lambda: self.open_problem.emit(self._problems[0].number))
        formulas = button("مرجع القوانين", "ghost")
        formulas.clicked.connect(self.open_formulas)
        hero.layout_.addLayout(hbox(start, formulas, spacing=10, stretch_at=2))
        return hero

    def _primer_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(18)

        primer = Card()
        primer.add(label("ما هو التكامل المحدد؟", "CardTitle"))
        primer.add(label(
            f"التكامل المحدد لدالة f على الفترة {ltr('[a, b]')} يمثّل المساحة «الجبرية» بين منحنى الدالة "
            "ومحور السينات؛ تُحسب المساحات فوق المحور بإشارة موجبة وتحته بإشارة سالبة. "
            "ونحسبه بإيجاد دالة أصلية F ثم التعويض بحدّي التكامل (النظرية الأساسية في التفاضل والتكامل).",
            "Body"))
        primer.add(FormulaBox([
            r"\int_{a}^{b} f(x)\,dx = F(b) - F(a),\qquad F'(x) = f(x)",
            r"A = \int_{a}^{b} \left|f(x)\right|\,dx",
        ], size=14.5))
        primer.add(label(
            "ولحساب المساحة الحقيقية نأخذ القيمة المطلقة، أي نقسّم الفترة عند الجذور ونجمع "
            "القيم المطلقة لتكاملات الأجزاء.", "Muted"))
        row.addWidget(primer, 3)

        stats = Card()
        stats.add(label("تقدّمك في المسائل", "CardTitle"))
        self._stat_value = label("", "StatValue", wrap=False)
        stats.add(self._stat_value)
        self._stat_bar = QProgressBar()
        self._stat_bar.setRange(0, self._progress.total)
        self._stat_bar.setTextVisible(False)
        stats.add(self._stat_bar)
        self._status_labels = {}
        for problem in self._problems:
            status = label("", "Body", wrap=False)
            self._status_labels[problem.number] = (status, problem)
            stats.add(status)
        stats.add(label("تُعدّ المسألة مكتملة عند عرض حلّها خطوة بخطوة.", "Muted"))
        stats.layout_.addStretch(1)
        row.addWidget(stats, 2)
        return row

    def _about_section(self) -> QFrame:
        card = Card()
        card.add(label("عن المشروع", "CardTitle"))
        card.add(label(
            "مشروع جامعي في مادة التطبيقات الرياضية يهدف إلى توظيف التكامل المحدد في حساب المساحات، "
            "مبني بلغة Python باستخدام PySide6 للواجهة، وSymPy للحسابات الرمزية الدقيقة، وNumPy "
            "للتحقق العددي، وMatplotlib للرسومات البيانية.", "Body"))
        more = button("معلومات المشروع الكاملة", "ghost")
        more.clicked.connect(self.open_about)
        card.layout_.addLayout(hbox(more, stretch_at=1))
        return card

    # ------------------------------------------------------------ behaviour
    def _arrange_cards(self, columns: int) -> None:
        if columns == self._columns:
            return
        self._columns = columns
        for card in self.cards:
            self._grid.removeWidget(card)
        for index, card in enumerate(self.cards):
            self._grid.addWidget(card, index // columns, index % columns)
        for column in range(3):
            self._grid.setColumnStretch(column, 1 if column < columns else 0)

    def resizeEvent(self, event) -> None:
        width = self.viewport().width()
        self._arrange_cards(3 if width >= 1020 else (2 if width >= 700 else 1))
        super().resizeEvent(event)

    def _update_progress(self) -> None:
        self._stat_value.setText(f"{self._progress.count} / {self._progress.total}")
        self._stat_bar.setValue(self._progress.count)
        for number, (status, problem) in self._status_labels.items():
            done = self._progress.is_completed(number)
            mark = "✔" if done else "○"
            color = Colors.SUCCESS if done else Colors.TEXT_MUTED
            status.setText(f'<span style="color:{color};">{mark}</span>&nbsp;&nbsp;المسألة {number}: {problem.title}')
        for card in self.cards:
            card.set_completed(self._progress.is_completed(card.number))

