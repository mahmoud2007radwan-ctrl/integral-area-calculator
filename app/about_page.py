"""Project information page."""
from __future__ import annotations

import platform
import sys

import matplotlib
import numpy
import PySide6
import sympy
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from .config import APP_NAME_AR, APP_NAME_EN, APP_TAGLINE, APP_VERSION, PROJECT_INFO
from .widgets import Card, LogoWidget, badge, label

OBJECTIVES = (
    "توظيف التكامل المحدد في حساب المساحات المحصورة بين المنحنيات ومحور السينات.",
    "عرض الحل الرياضي خطوة بخطوة بصيغة رياضية واضحة ومقروءة.",
    "ربط الحل الجبري بالتمثيل البياني لتوضيح معنى المساحة هندسياً.",
    "التحقق من صحة النتائج بطريقتين مستقلتين: رمزية (SymPy) وعددية (قاعدة سمبسون).",
)

FEATURES = (
    "محرّك تكامل رمزي يحسب الجذور ونقاط التقاطع والتكاملات المحددة دون نتائج مكتوبة مسبقاً.",
    "رسومات بيانية تفاعلية مع تظليل المساحات وتكبير وتحريك وقراءة للإحداثيات.",
    "عرض متحرّك لخطوات الحل، ومؤشر تقدّم للمسائل المكتملة.",
    "مرجع شامل لقوانين التكامل المستخدمة.",
    "تصدير الحل الكامل مع الرسم إلى ملف PDF.",
    "واجهة عربية حديثة تدعم الكتابة من اليمين إلى اليسار، وتطبيق مستقل بملف EXE واحد.",
)

ARCHITECTURE = (
    ("mathematics", "محرّك التكامل (SymPy + NumPy) ونماذج البيانات والمسائل الثلاث."),
    ("visualization", "محرّك الرسومات (Matplotlib) وتحويل الصيغ الرياضية إلى صور."),
    ("app", "واجهة المستخدم (PySide6): لوحة التحكم، شاشة المسألة، التنقّل، التصدير."),
    ("resources", "ألوان التصميم وأنماط الواجهة."),
)


class AboutPage(QScrollArea):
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

        hero = Card("HeroCard", margins=28)
        row = QHBoxLayout()
        row.setSpacing(20)
        row.addWidget(LogoWidget(76), 0, Qt.AlignmentFlag.AlignTop)
        names = QVBoxLayout()
        names.addWidget(label(APP_NAME_AR, "HeroTitle"))
        names.addWidget(label(f"{APP_NAME_EN}  —  الإصدار {APP_VERSION}", "HeroText"))
        names.addWidget(label(APP_TAGLINE, "HeroText"))
        row.addLayout(names, 1)
        hero.layout_.addLayout(row)
        root.addWidget(hero)

        info = [(key, value) for key, value in PROJECT_INFO.items() if value]
        if info:
            card = Card()
            card.add(label("معلومات المشروع", "CardTitle"))
            grid = QGridLayout()
            grid.setHorizontalSpacing(24)
            grid.setVerticalSpacing(8)
            for index, (key, value) in enumerate(info):
                grid.addWidget(label(key + ":", "Muted", wrap=False), index, 0)
                grid.addWidget(label(value, "Body"), index, 1)
            grid.setColumnStretch(1, 1)
            card.layout_.addLayout(grid)
            root.addWidget(card)

        idea = Card()
        idea.add(label("فكرة المشروع", "CardTitle"))
        idea.add(label(
            "يقدّم هذا التطبيق ثلاث مسائل تطبيقية على حساب المساحات باستخدام التكامل المحدد: المساحة "
            "بين منحنى تكعيبي ومحور السينات، والمساحة بين قطع مكافئ ومستقيم، والمساحة تحت منحنى دالة "
            "مثلثية. يتم حل كل مسألة فعلياً بمحرّك رياضي رمزي، وتُعرض الخطوات مع الرسم البياني والتحقق العددي.",
            "Body"))
        root.addWidget(idea)

        lists = QHBoxLayout()
        lists.setSpacing(18)
        lists.addWidget(self._list_card("أهداف المشروع", OBJECTIVES))
        lists.addWidget(self._list_card("مميزات التطبيق", FEATURES))
        root.addLayout(lists)

        tech = Card()
        tech.add(label("التقنيات المستخدمة", "CardTitle"))
        chips = QHBoxLayout()
        chips.setSpacing(8)
        for name, version in (
            ("Python", platform.python_version()),
            ("PySide6", PySide6.__version__),
            ("SymPy", sympy.__version__),
            ("NumPy", numpy.__version__),
            ("Matplotlib", matplotlib.__version__),
            ("PyInstaller", "--onefile"),
        ):
            chips.addWidget(badge(f"{name}  {version}", "BadgeCyan"))
        chips.addStretch(1)
        tech.layout_.addLayout(chips)
        root.addWidget(tech)

        arch = Card()
        arch.add(label("بنية البرنامج", "CardTitle"))
        grid = QGridLayout()
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(10)
        for index, (package, description) in enumerate(ARCHITECTURE):
            grid.addWidget(badge(package), index, 0)
            grid.addWidget(label(description, "Body"), index, 1)
        grid.setColumnStretch(1, 1)
        arch.layout_.addLayout(grid)
        root.addWidget(arch)

        root.addWidget(label(f"يعمل على: {platform.system()} {platform.release()}  •  Python {sys.version.split()[0]}",
                             "Muted"))
        root.addStretch(1)

    @staticmethod
    def _list_card(title: str, items) -> Card:
        card = Card()
        card.add(label(title, "CardTitle"))
        for item in items:
            card.add(label(f"•  {item}", "Body"))
        card.layout_.addStretch(1)
        return card
