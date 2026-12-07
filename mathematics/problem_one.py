"""Problem 1 – area between the cubic f(x) = x³ − 4x and the x-axis on [−2, 2]."""
from __future__ import annotations

import sympy as sp

from .base_problem import CurveAreaProblem, ltr
from .integration_engine import X


class ProblemOne(CurveAreaProblem):
    number = 1
    title = "المساحة بين منحنى ومحور السينات"
    short_title = "منحنى ومحور السينات"
    category = "دالة كثيرة حدود من الدرجة الثالثة"
    card_description = (
        "منحنى تكعيبي يقطع محور السينات ثلاث مرات، فيكوّن منطقة فوق المحور وأخرى تحته. "
        "نقسّم التكامل عند الجذور ونجمع القيم المطلقة."
    )
    statement = (
        f"احسب المساحة الكلية المحصورة بين منحنى الدالة {ltr('f(x) = x³ − 4x')} ومحور السينات "
        f"على الفترة {ltr('[−2, 2]')}."
    )
    requirements = (
        "إيجاد نقاط تقاطع المنحنى مع محور السينات.",
        "تحديد المناطق الموجبة والسالبة.",
        "تقسيم التكامل إلى فترات مناسبة.",
        "حساب المساحة الكلية باستخدام القيم المطلقة.",
        "عرض الحل الرياضي كاملاً.",
    )
    function = X**3 - 4 * X
    a = sp.Integer(-2)
    b = sp.Integer(2)
    expected_area = sp.Integer(8)
    graph_options = {"x_range": (-2.9, 2.9), "y_range": (-4.6, 4.6)}
