"""Problem 2 – area between the parabola f(x) = x² + 2 and the line g(x) = 2x + 2."""
from __future__ import annotations

import sympy as sp

from .base_problem import Problem, ltr, plain, plain_interval
from .integration_engine import X
from .latex_format import tex, tex_integral, tex_interval, tex_list, tex_paren, tex_substitution
from .models import BetweenAreaResult, Step


class ProblemTwo(Problem):
    number = 2
    title = "المساحة بين منحنيين"
    short_title = "المساحة بين منحنيين"
    category = "قطع مكافئ ومستقيم"
    card_description = (
        "قطع مكافئ ومستقيم يتقاطعان في نقطتين. نوجد نقاط التقاطع، ونحدد الدالة العليا، "
        "ثم نكامل الفرق بينهما."
    )
    statement = (
        f"احسب مساحة المنطقة المحصورة بين منحنى الدالة {ltr('f(x) = x² + 2')} "
        f"والمستقيم {ltr('g(x) = 2x + 2')}."
    )
    requirements = (
        "حساب نقاط التقاطع.",
        "تحديد الدالة التي تقع فوق الأخرى.",
        "إنشاء التكامل المحدد.",
        "حساب المساحة المحصورة.",
        "عرض الخطوات الرياضية.",
    )
    f = X**2 + 2
    g = 2 * X + 2
    expected_area = sp.Rational(4, 3)
    graph_options = {"x_range": (-1.3, 3.3), "y_range": (-0.6, 10.0)}

    @property
    def given_latex(self) -> tuple:
        return (f"f(x) = {tex(self.f)}", f"g(x) = {tex(self.g)}")

    @property
    def card_formula(self) -> str:
        return rf"f(x) = {tex(self.f)},\quad g(x) = {tex(self.g)}"

    @property
    def interval_latex(self) -> str:
        solution = self.solve().result
        return tex_interval(solution.a, solution.b)

    def _compute(self) -> BetweenAreaResult:
        return self.engine.area_between(self.f, self.g)

    def _name(self, expr) -> str:
        return "f" if expr == self.f else "g"

    def _build_steps(self, result: BetweenAreaResult) -> list:
        f, g, x = result.f, result.g, self.x
        steps = [Step(
            title="المعطيات",
            text="لدينا دالتان، والمطلوب حساب مساحة المنطقة المحصورة بين منحنييهما:",
            formulas=(f"f(x) = {tex(f)}", f"g(x) = {tex(g)}"),
        )]

        difference = sp.expand(f - g)
        xs = [p[0] for p in result.intersections]
        formulas = ["f(x) = g(x)", f"{tex(f)} = {tex(g)}", f"{tex(difference)} = 0"]
        factored = sp.factor(difference)
        if factored != difference:
            formulas.append(f"{tex(factored)} = 0")
        formulas.append(tex_list(xs))
        for xi, yi in result.intersections:
            formulas.append(
                rf"x = {tex(xi)} \;\Rightarrow\; y = f\left({tex(xi)}\right) = "
                rf"{tex_substitution(f, x, xi)} = {tex(yi)}"
            )
        points_text = "، ".join(ltr(f"({plain(px)}, {plain(py)})") for px, py in result.intersections)
        steps.append(Step(
            title="حساب نقاط التقاطع",
            text=(
                "نقاط التقاطع هي النقاط التي تتساوى فيها قيمتا الدالتين، لذلك نساوي " + ltr("f(x)") + " بـ " + ltr("g(x)") + " "
                "وننقل جميع الحدود إلى طرف واحد ثم نحلّل إلى العوامل.\n"
                f"نقاط التقاطع هي: {points_text}، وهي حدود التكامل."
            ),
            formulas=tuple(formulas),
        ))

        lines, formulas = [], []
        for region in result.regions:
            t = region.test_point
            f_t, g_t = self.engine.evaluate(f, t), self.engine.evaluate(g, t)
            upper, lower = self._name(region.upper), self._name(region.lower)
            formulas.append(rf"f\left({tex(t)}\right) = {tex_substitution(f, x, t)} = {tex(f_t)}")
            formulas.append(rf"g\left({tex(t)}\right) = {tex_substitution(g, x, t)} = {tex(g_t)}")
            formulas.append(rf"{upper}\left({tex(t)}\right) > {lower}\left({tex(t)}\right)")
            lines.append(
                f"• على الفترة {plain_interval(region.left, region.right)} تقع الدالة "
                f"{ltr(upper + '(x)')} فوق الدالة {ltr(lower + '(x)')}."
            )
        steps.append(Step(
            title="تحديد الدالة العليا والدالة السفلى",
            text="نختار نقطة اختبار بين نقطتي التقاطع ونقارن قيمتي الدالتين عندها:\n" + "\n".join(lines),
            formulas=tuple(formulas),
        ))

        setup = []
        for region in result.regions:
            upper, lower = self._name(region.upper), self._name(region.lower)
            lo, hi = tex(region.left), tex(region.right)
            setup.append(
                rf"A = \int_{{{lo}}}^{{{hi}}} \left[{upper}(x) - {lower}(x)\right]\,dx"
                rf" = \int_{{{lo}}}^{{{hi}}} \left[\left({tex(region.upper)}\right) - \left({tex(region.lower)}\right)\right]\,dx"
            )
            setup.append(f"A = {tex_integral(region.integrand, region.left, region.right)}")
        steps.append(Step(
            title="إنشاء التكامل المحدد",
            text="مساحة المنطقة بين منحنيين تساوي تكامل (الدالة العليا − الدالة السفلى) "
            "بين نقطتي التقاطع، ثم نبسّط المقدار داخل التكامل:",
            formulas=tuple(setup),
        ))

        area_terms = []
        for region in result.regions:
            H = region.antiderivative
            lo, hi = region.left, region.right
            H_hi, H_lo = self.engine.evaluate(H, hi), self.engine.evaluate(H, lo)
            steps.append(Step(
                title="إيجاد الدالة الأصلية",
                text="نكامل كل حد على حدة باستخدام قاعدة القوة:",
                formulas=(
                    r"\int\, x^{n}\,dx = \frac{x^{n+1}}{n+1} + C",
                    rf"H(x) = \int\, \left({tex(region.integrand)}\right)\,dx = {tex(H)}",
                ),
            ))
            steps.append(Step(
                title=f"حساب التكامل على الفترة {plain_interval(lo, hi)}",
                text="نعوّض بحدّي التكامل في الدالة الأصلية ونطرح (النظرية الأساسية في التفاضل والتكامل):",
                formulas=(
                    rf"A = \left[{tex(H)}\right]_{{{tex(lo)}}}^{{{tex(hi)}}} = H\left({tex(hi)}\right) - H\left({tex(lo)}\right)",
                    rf"H\left({tex(hi)}\right) = {tex_substitution(H, x, hi)} = {tex(H_hi)}",
                    rf"H\left({tex(lo)}\right) = {tex_substitution(H, x, lo)} = {tex(H_lo)}",
                    rf"A = {tex_paren(H_hi)} - {tex_paren(H_lo)} = {tex(region.integral)}",
                ),
            ))
            area_terms.append(tex(region.integral))

        steps.extend(self._area_result_steps(result, area_terms))
        return steps
