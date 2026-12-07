"""Problem 3 – area under the trigonometric curve f(x) = 2 sin(x) on [0, π]."""
from __future__ import annotations

import sympy as sp

from .base_problem import CurveAreaProblem, ltr, plain
from .integration_engine import X
from .latex_format import tex, tex_list
from .models import CurveAreaResult


class ProblemThree(CurveAreaProblem):
    number = 3
    title = "المساحة باستخدام التكامل المثلثي"
    short_title = "التكامل المثلثي"
    category = "دالة مثلثية"
    card_description = (
        "قوس واحد من منحنى الجيب فوق محور السينات بين 0 و π. "
        "نستخدم تكامل الدالة sin ونعوّض بقيم جيب التمام."
    )
    statement = (
        f"احسب المساحة المحصورة بين منحنى الدالة {ltr('f(x) = 2 sin(x)')} ومحور السينات "
        f"على الفترة {ltr('[0, π]')}."
    )
    requirements = (
        "رسم الدالة المثلثية.",
        "تحديد حدود التكامل.",
        "إنشاء التكامل المحدد.",
        "حساب التكامل خطوة بخطوة.",
        "عرض المساحة النهائية.",
    )
    function = 2 * sp.sin(X)
    a = sp.Integer(0)
    b = sp.pi
    expected_area = sp.Integer(4)
    graph_options = {"x_range": (-0.6, 3.75), "y_range": (-0.7, 2.7), "pi_ticks": True}

    def root_explanation(self, result: CurveAreaResult) -> str:
        roots = ", ".join(plain(r) for r in result.roots)
        return (
            f"الدالة {ltr('sin(x)')} تنعدم عند مضاعفات π الصحيحة، ومن بين هذه الحلول تقع في فترة "
            f"التكامل القيم {ltr(roots)}، وهي نفسها حدود التكامل."
        )

    def root_formulas(self, result: CurveAreaResult) -> list:
        return [
            f"{tex(result.function)} = 0",
            r"\sin x = 0 \;\Rightarrow\; x = k\pi,\quad k = 0,\, \pm 1,\, \pm 2,\, \ldots",
            tex_list(result.roots),
        ]

    def antiderivative_rules(self) -> list:
        return [
            r"\int\, k\,f(x)\,dx = k \int\, f(x)\,dx",
            r"\int\, \sin x\,dx = -\cos x + C",
            r"\cos 0 = 1,\qquad \cos \pi = -1",
        ]
