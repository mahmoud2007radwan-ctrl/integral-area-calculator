"""Reference page with the integration formulas used throughout the application."""
from __future__ import annotations

from PySide6.QtWidgets import QFrame, QGridLayout, QScrollArea, QVBoxLayout, QWidget

from resources.styles.theme import Colors

from .widgets import Card, FormulaBox, label

FORMULA_SECTIONS = (
    (
        "النظرية الأساسية في التفاضل والتكامل",
        "إذا كانت F دالة أصلية للدالة المتصلة f على الفترة [a, b] فإن:",
        (r"\int_{a}^{b} f(x)\,dx = F(b) - F(a)", r"F'(x) = f(x)"),
    ),
    (
        "المساحة بين منحنى ومحور السينات",
        "نقسّم الفترة عند جذور الدالة ونجمع القيم المطلقة لتكاملات الأجزاء:",
        (
            r"A = \int_{a}^{b} \left|f(x)\right|\,dx",
            r"f(x) \geq 0 \;\Rightarrow\; A = \int_{a}^{b} f(x)\,dx",
            r"f(x) \leq 0 \;\Rightarrow\; A = -\int_{a}^{b} f(x)\,dx",
        ),
    ),
    (
        "المساحة بين منحنيين",
        "إذا كان المنحنى f فوق المنحنى g على الفترة، وa وb نقطتا التقاطع:",
        (
            r"A = \int_{a}^{b} \left[f(x) - g(x)\right]\,dx,\qquad f(x) \geq g(x)",
            r"A = \int_{a}^{b} \left|f(x) - g(x)\right|\,dx",
        ),
    ),
    (
        "قواعد التكامل الأساسية",
        "قواعد التكامل غير المحدد (C ثابت التكامل):",
        (
            r"\int\, x^{n}\,dx = \frac{x^{n+1}}{n+1} + C,\qquad n \neq -1",
            r"\int\, k\,dx = kx + C",
            r"\int\, \frac{1}{x}\,dx = \ln |x| + C",
            r"\int\, e^{x}\,dx = e^{x} + C",
        ),
    ),
    (
        "تكاملات الدوال المثلثية",
        "أهم التكاملات المثلثية وقيم شهيرة لجيب التمام:",
        (
            r"\int\, \sin x\,dx = -\cos x + C",
            r"\int\, \cos x\,dx = \sin x + C",
            r"\int\, \sec^{2} x\,dx = \tan x + C",
            r"\cos 0 = 1,\quad \cos \frac{\pi}{2} = 0,\quad \cos \pi = -1",
        ),
    ),
    (
        "خصائص التكامل المحدد",
        "خصائص تُستخدم لتقسيم التكامل وتبسيطه:",
        (
            r"\int_{a}^{b} \left[f(x) \pm g(x)\right]dx = \int_{a}^{b} f(x)\,dx \pm \int_{a}^{b} g(x)\,dx",
            r"\int_{a}^{b} k\,f(x)\,dx = k\int_{a}^{b} f(x)\,dx",
            r"\int_{a}^{b} f(x)\,dx = \int_{a}^{c} f(x)\,dx + \int_{c}^{b} f(x)\,dx",
            r"\int_{a}^{b} f(x)\,dx = -\int_{b}^{a} f(x)\,dx,\qquad \int_{a}^{a} f(x)\,dx = 0",
        ),
    ),
    (
        "تعريف التكامل المحدد (مجموع ريمان)",
        "التكامل المحدد هو نهاية مجموع مساحات مستطيلات رفيعة تحت المنحنى:",
        (
            r"\int_{a}^{b} f(x)\,dx = \lim_{n \to \infty} \sum_{k=1}^{n} f\left(x_{k}^{*}\right)\Delta x",
            r"\Delta x = \frac{b - a}{n}",
        ),
    ),
    (
        "قاعدة سمبسون (التحقق العددي)",
        "يستخدمها التطبيق للتحقق المستقل من صحة كل مساحة محسوبة رمزياً (n عدد زوجي):",
        (
            r"\int_{a}^{b} f(x)\,dx \approx \frac{h}{3}\left[f(x_0) + 4f(x_1) + 2f(x_2) + \cdots + f(x_n)\right]",
            r"h = \frac{b - a}{n}",
        ),
    ),
)


class FormulasPage(QScrollArea):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        page = QWidget()
        page.setObjectName("Page")
        self.setWidget(page)
        root = QVBoxLayout(page)
        root.setContentsMargins(32, 28, 32, 32)
        root.setSpacing(18)
        root.addWidget(label("مرجع القوانين الرياضية", "PageTitle"))
        root.addWidget(label("ملخّص للقوانين والقواعد المستخدمة في حساب المساحات بالتكامل المحدد.",
                             "PageSubtitle"))

        self._cards = []
        for title, text, formulas in FORMULA_SECTIONS:
            card = Card()
            card.add(label(title, "CardTitle"))
            card.add(label(text, "Muted"))
            card.add(FormulaBox(formulas, size=14.5, color=Colors.TEXT))
            card.layout_.addStretch(1)
            self._cards.append(card)
        self._grid = QGridLayout()
        self._grid.setSpacing(18)
        self._columns = 0
        self._arrange(2)
        root.addLayout(self._grid)
        root.addStretch(1)

    def _arrange(self, columns: int) -> None:
        if columns == self._columns:
            return
        self._columns = columns
        for card in self._cards:
            self._grid.removeWidget(card)
        for index, card in enumerate(self._cards):
            self._grid.addWidget(card, index // columns, index % columns)
        for column in range(2):
            self._grid.setColumnStretch(column, 1 if column < columns else 0)

    def resizeEvent(self, event) -> None:
        self._arrange(2 if self.viewport().width() >= 900 else 1)
        super().resizeEvent(event)
